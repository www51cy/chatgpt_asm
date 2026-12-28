# D · UH2 origin200 v12 独立终审（推送前 CAS 白名单修复）

- 日期：2026-12-28
- 角色：D（独立审计；未参与 v12 实现）
- 受审提交：`dc4988135dd5f1681d4515d2f1c5b7114df7bfa7`（父提交 `f630cb86c4f44a6f09b25ca31f6b092cb1667da5`）
- 输入裁决：`decisions/A_UH2_V12_PREPUSH_WHITELIST_FIX.md`（SHA256 `355477999b39effaf23de44dc3273d8932f1688131580806599be834b000b5c3`）
- 复核对象：v11 独立 D 否决的剩余 P0（`Publisher.transition` 在锁定 `cas()` 已推送后才发现白名单错误）
- 裁决：**`ADMIT`**

**裁决边界**：`ADMIT` 仅针对精确提交 `dc498813` 的 v12 工程候选及其独立可验证行为。本次未写正式 D admission JSON，未运行原生 `u1r.step`/`advance`/`evolve`，未创建真实 claim、生产 ref 或真实凭证，未联系真实远端，也未授予用户 68488 拍一次性运行授权。`ADMIT` 不表示 68488 全程容量已证明，仅表示在本次检查范围内未发现剩余 P0/P1 工程阻断。

---

## 1. 精确版本与哈希核对

在 `/root/chatgpt_asm` 和由固定提交导出的 `/root/uh2_v12_isolated` 中分别核对 SHA256，均与用户给定值及 A 决策一致：

| 对象 | SHA256 |
|---|---|
| runner v12 `uh2_origin200_long_runner.py` | `f59bfc4edadb5ad1011f2a3930986d000938708972cd44de83b0ab8ca30ce116` |
| I08 适配器 v12 `uh2_i08_segment_publication.py` | `f50c3855b2f7e8b1d2e37442150a54fc4a8990a9e9f8bceb68b51b8527564ca8` |
| verifier v12 `verify_uh2_origin200_long_runner.py` | `62b7208d17d5a4c5504c74ab166eecd4dec936b55fbe94b7f3c455ab5a55e832` |
| v12 preflight 结果（提交值） | `fc5153e915161df5b8570ef036d1488d7531ffe908f4d1fbdf4831bf428555a7` |
| v12 决策 `A_UH2_V12_PREPUSH_WHITELIST_FIX.md` | `355477999b39effaf23de44dc3273d8932f1688131580806599be834b000b5c3` |
| 集成 verifier（沿用 v11 文件，未改） | `f3f4abde5a371436eb5c6e6db8f6bd56e8ee8c706cf1169262c5585db1e0bc82` |
| 集成结果（提交值） | `3cc9303b3dfdd840f9a5e14bf4200ef2efbfa2dfee714c50d115aa7b322a927d` |

隔离方法：

```bash
rm -rf /root/uh2_v12_isolated && mkdir -p /root/uh2_v12_isolated
git archive dc4988135dd5f1681d4515d2f1c5b7114df7bfa7 | tar -x -C /root/uh2_v12_isolated
```

工作树核对：`HEAD=dc4988135dd5f1681d4515d2f1c5b7114df7bfa7`，`git diff HEAD -- CURRENT.md HANDOFF.md` 为空；跟踪树无改动，仅有预存的未跟踪目录 `uh2_i08_v8_target_fixture_g8zr8pk8/` 和本报告。未修改冻结物理、旧证据、`CURRENT.md`、`HANDOFF.md`。

v11→v12 差异范围为：适配器改写 `Publisher.transition`（新增 `git_raw`、`_status_lines`、`_diff_map`，不再调用 `ns['cas']`）；runner 仅更新 `ENGINEERING_LOCKS` 中适配器 SHA；verifier 更新 runner SHA 并新增两项推送前负控；另有 A 归档 v11 D 报告/测试及 v12 结果文件。

---

## 2. 源码级核对：推送前检查顺序与单调白名单

直接读取 `science/Q-GAP13-5_UH2_CONTINUOUS/uh2_i08_segment_publication.py` 第 203–220、329–396 行，v12 `Publisher.transition` 的实际执行顺序为：

1. 校验 `self.expected` 为 40 位十六进制；校验 writer `HEAD == old_expected`；校验远端 `status == old_expected`。
2. 校验 `git status --porcelain --untracked-files=all -- data` 必须为空（拒绝预存未跟踪/修改路径）。
3. PUBLISHED 阶段先复核前一 STAGED 工作树内容。
4. 校验 `extra` 路径全为 `data/` 下路径、非 `STATE`、无 `..`；PUBLISHED 禁止 `extra`。
5. 只写白名单 `extra` 路径和 `STATE`；写后 `git status` 路径集合必须精确等于预期，代码仅允许 `??` 与 ` M`。
6. 显式 `git add -- <allowed paths>`；提交前 `git diff --cached --name-status HEAD` 必须精确等于 `{extra 路径: A, STATE: M}`；再检查 staging 后状态无额外路径、无异常状态。
7. 提交后校验父提交为 `old_expected`、`git diff --name-status old target` 精确等于预期映射、对每个 `extra` 及 `STATE` 用 `git cat-file blob target:path` 逐字节复核、writer 工作树干净。
8. 推送前再次校验远端 head == `old_expected`；仅在全部检查通过后执行非强制 `git push origin HEAD:ref`，随后回读远端 tip == `target`。

`self.ns['cas']` 的调用已从 `transition` 移除。独立测试将 `p.ns['cas']` 替换为抛错函数后，3 段正常发布仍成功完成，直接证明正常路径未调用锁定 `cas()`。

边界说明（不构成本次阻断）：`transition` 的 `extra` 形状校验只到 `data/` 前缀层级，当前段路径形状由 `publish()` 内部构造保证；推送 refspec 使用 `HEAD:ref` 而非显式已校验 SHA，在正常单进程文件系统漂移模型下已由提交树/字节/干净/远端复核覆盖，但不对同一 writer 内并发改写 Git ref 的对抗模型作原子性承诺。见 §6。

---

## 3. 独立运行的 v12 preflight 与集成 verifier

### 3.1 v12 preflight（51 tests）

实际命令（隔离 checkout）：

```bash
cd /root/uh2_v12_isolated/science/Q-GAP13-5_UH2_CONTINUOUS
PYTHONHASHSEED=1 python3 -I verify_uh2_origin200_long_runner.py \
  > /root/uh2_v12_preflight_stdout.txt \
  2> /root/uh2_v12_preflight_stderr.txt
```

结果：exit 0；stdout 为

```text
runner f59bfc4edadb5ad1011f2a3930986d000938708972cd44de83b0ab8ca30ce116 tests 51 guard_armed 16 native_calls=0
```

生成结果文件 SHA256：`ecc407033c05b7fe04e6600581c91523cd46e5676e1cf5a6c79b961a1a77bf89`。与提交值 `fc5153e9...` 的差异仅为隔离路径长度引起的两个结果字节计数（`bounded_success_bytes` 816 vs 806，`bounded_failure_bytes` 832 vs 822），全部 51 个 test 字段、`guard_armed=16`、`guard_forbidden=0`、`native_calls=0`、`external_admission=false`、`real_global_claim_created=false` 均一致。

关键测试均实际执行并通过：

- `prepush_untracked_probe_rejected`：错误 `writer not clean before transition: ?? data/segment_00002/unexpected_probe.bin`，`remote_tip_unchanged=true`。
- `prepush_late_drift_rejected`：注入旧段对象路径，错误 `unexpected path before staging: data/segment_00001/objects/2b8e74cd...`，`remote_tip_unchanged=true`。
- `cross_segment_corruption_rejected`、`published_integrity_corruption_rejected` 等原有回归仍在 51 项内通过。
- `bounded_tmpfs_isolated_receipt`、`git_filter_fallback_refused`、`git_scratch_prewrite_reservation_refused`、`production_initialize_before_first_step`、`long_536_receipt_chain_bounded`、`terminal_receipt_chain_loss_rejected` 等 P0-1/P0-3 项均通过。

### 3.2 集成 verifier（沿用 v11 脚本对 v12 重跑）

实际命令（脚本通过 sibling import 加载模块，故不使用 `-I`；全程零原生）：

```bash
cd /root/uh2_v12_isolated/science/Q-GAP13-5_UH2_CONTINUOUS
PYTHONHASHSEED=1 python3 verify_uh2_i08_segment_integration_v11.py \
  > /root/uh2_v12_integration_out.json \
  2> /root/uh2_v12_integration_err.txt
```

结果：exit 0；输出 SHA256 `ef1f6064c5cb353cf31a6bacb08175533a7f7bc8104ae99ead0633216a6818c7`；`schema=UH2_I08_V11_INTEGRATION_FIXTURE_1`，`native_calls=0`，`real_global_claim_created=false`，观察器计数 `age_one=gate_one=input_one=192`。

- `successful_replay`：`replay_callbacks=10`、`recorded_event_json_and_checkpoint_equal=10`、`verified_fields=470`、`archive_equal=true`、`archive_files=45`、3 段/3 回执、`remote_phase=PUBLISHED`。
- `interruption_after_staged`：`replay_callbacks=4`、`remote_phase=STAGED`、`failed_receipt=FAILED`、`storage_uncertain=true`、`retry_refused=true`、`scratch_preserved=true`。
- `terminal_receipt_loss`：删除首段回执后终局失败，`failed_receipt=FAILED`、`present_count=2`、错误包含 `missing_count=1`。
- `moved_residual`：保留残留与紧急回执，后续写入拒绝。

与提交的集成结果相比，除去不同隔离检出的 fixture 路径、由墙钟时间产生的 Git 提交/回执链哈希，以及依赖路径长度的 `logical_bytes` 66408 vs 66318，全部功能字段一致；无残留 tmpfs 挂载。

---

## 4. 独立 D 测试夹具：两个旧反例、正常发布及 P0-1/P0-3 回归

自建独立测试脚本位于仓库外 `/root/d_v12_audit/d_v12_independent_tests.py`（SHA256 `7aaddc47e596ea11a90996c5ff4cedb5a43e1a72e74f79e687a1c33bbe4edb34`），结果位于 `/root/d_v12_audit/d_v12_independent_tests_result.json`（SHA256 `8a5768619da51798fc4a208c5caecb0ac8380c4c7930c37268f1be629ac8f242`）。实际命令：

```bash
mkdir -p /root/d_v12_audit/work && cd /root/d_v12_audit
PYTHONHASHSEED=1 python3 -I d_v12_independent_tests.py \
  > /root/d_v12_audit/d_v12_independent_tests_result.json \
  2> /root/d_v12_audit/d_v12_independent_tests.err
```

结果：exit 0；`native_calls=0`；`guard_u1r_calls=104193`（拦截/审计计数，非原生调用）；`real_global_claim_created=false`；`production_ref_created=false`；`real_remote_contact=false`；除 §3 外复核三项代码 SHA 均匹配（集成 verifier 记录为 `f3f4abde...`）。

### 4.1 正常两段/多段合法发布

`normal_3_segment`：

- 3 段均先后成功 `STAGED`/`PUBLISHED`，`remote_state_phase=PUBLISHED`、`remote_state_seq=3`、`remote_state_count=3`。
- 远端提交数 7（初始 UNARMED + 3×(STAGED+PUBLISHED)）；回执 3 份；`terminal_complete=true`、`chain_valid=true`、`chain_complete=true`、`chain_links=[true,true,true]`、`present_count=3`。
- 观察到的每段阶段与形状均合法，`observed_shape_errors=[]`。
- 最终 tip 上 3 段累计 17 个旧段 blob 全部字节不变（`old_blobs_immutable=17`）。
- `locked_cas_called=false`：锁定 `ns['cas']` 被替换为抛错函数仍正常完成全部发布。

### 4.2 v11 两个反例的 v12 复验

1. **STAGED 前未跟踪探针**（`untracked_before_staged`）：在第二段 STAGED 前于 writer 放入 `data/segment_00002/unexpected_probe.bin`。v12 在 push 前拒绝，错误 `writer not clean before transition: ?? data/segment_00002/unexpected_probe.bin`。远端 tip 保持第一段 PUBLISHED 提交（before=after），远端提交数保持 3，`remote_has_probe=false`，第二段回执不存在，第一段回执不变，`p_failed=true`、`p_seq=1`、`p_expected` 与本地 HEAD 均不变，scratch 保留。无非法新提交产生。
2. **预检后旧段对象漂移**（`late_old_object_drift_after_precheck`）：在干净状态预检之后、写入/提交前，物化并翻转旧段对象 `data/segment_00001/objects/2b8e74cd254a3903d6497903d6953b93d0e89b285b1a5f7bb713eea6d8f1d6b4`。v12 在 push 前拒绝，错误 `unexpected path before staging: data/segment_00001/objects/2b8e...`。`rejected_before_push=true`；远端 tip before=after（`8b92591e...`，提交数 3），远端旧 blob SHA256 保持 `2b8e74cd...`，`remote_has_injected_change=false`，`remote_state_phase=PUBLISHED`，第二段回执不存在，本地 HEAD 与 `p_expected` 不变，scratch 保留。无非法新提交产生。

### 4.3 额外时间窗与字节篡改测试（独立扩展）

- `untracked_after_precheck`：干净预检后注入 `data/segment_00002/late_probe.bin`，在写前状态检查被 `unexpected path before staging` 拒绝；远端 tip/提交数不变，无第二段回执，本地 HEAD 不变。
- `old_object_drift_before_add`：写后、`git add` 前修改旧段对象，在 staging 后状态检查被 `unexpected path after staging` 拒绝；远端不变。
- `old_object_drift_at_commit`：commit 前修改旧段对象，提交后工作树检查报 `writer dirty after commit:  M data/segment_00001/objects/2b8e...`；本地 HEAD 虽前进但未 push，远端 tip/提交数/旧 blob 不变，无第二段回执。
- `tampered_new_path_before_add`：隐藏 hook 在 `git add` 前篡改 `data/segment_00002/manifest.json`，被 `committed extra bytes mismatch: data/segment_00002/manifest.json` 拒绝；本地 commit 未推送，远端 tip/提交数不变，`remote_has_bad_manifest=false`。
- `tampered_state_before_add`：隐藏 hook 在 `git add` 前篡改 `STATE`，被 `committed STATE bytes mismatch` 拒绝；远端不变。

以上覆盖“写前—写后—staging—commit—push 前”的不变式：任何拒绝均发生在 `git push` 之前，不会改写远端 tip。

### 4.4 P0-1 未回退检查

`bounded_scratch_and_filter`：

- 4 MiB 有界 tmpfs scratch 写 5 MiB 触发 `ENOSPC`（errno 28）；scratch 使用量精确封顶 4,194,304 B；主文件系统 logical/allocated 均为 0；失败回执写入主 FS 且状态 `FAILED`、`errors=[]`。
- 非 tmpfs 无界生产 scratch 被拒绝：`production requires bounded git scratch filesystem`。
- 4 MiB tmpfs 上预写 reservation 110,362,624 B 被拒绝：`git scratch reservation exceeds bounded scratch filesystem free space`；ref 未创建、initialized=false、主 ledger 0。
- 24 MiB tmpfs 上生产 `initialize` 成功；`state_phase=UNARMED`，远端 ls-remote ref 匹配，scratch used=274,432 B，主 FS logical/allocated=0，`bounds_ok=true`。本次运行的 init commit 为 `aaac64ff6639fdb2c575847ccc4829cb2d50c32c`（提交哈希含运行时间，跨运行可变，不作为固定证据）。
- 关闭 filter 支持时 `git` fetch 被拒绝：`Git server does not support blob filter; refusing degraded full-history fetch`；远端 ref 不变，回执目录不存在，scratch 保留。
- 三次测试后挂载扫描均为 `[]`；最终主机 `mount` 扫描亦无 `d-v12`、`uh2`、`PUBLISH_SCRATCH` 残留。

### 4.5 P0-3 未回退检查

`terminal_receipt_chain`：

- 删除首段回执：`missing_first=[1]`、`present_count=1`、`terminal_complete=false`。
- 回执字节翻转/截断：`chain_valid=false`、`complete=false`、`terminal_complete=false`，`error_count=2`。
- 预期段数不匹配：`missing_first=[3]`、`present_count=2`、`complete=false`。
- 额外段形状文件：`complete=false`、`terminal_complete=false`（由数量门禁拒绝）；额外非段文件进入 `unexpected_files=["extra.txt"]` 并拒绝。
- 远端 tip 回退：`remote_matches_expected=false`、`terminal_complete=false`。
- 远端 ref 缺失：`remote_error="remote ref status"`、`terminal_complete=false`。
- 恢复健康链后：`chain_valid=true`、`complete=true`、`terminal_complete=true`。

---

## 5. 容量与资源算术复核

独立测试从 v12 常量重新计算并与预检值核对一致：

- `budget=68488`，`segment_size=128`，536 段。
- 每拍上界：attempt 4096 + event 65536 + boundary 16384 + verified 4096 = 90,112 B/拍。
- 单同步副本最坏：`6,171,590,656 B`；双副本最坏：`12,343,181,312 B`。
- `STORAGE_BOUND=9,546,563,584 B`；双副本超出 `2,796,617,728 B`。
- 有界 Git scratch 文件系统 `536,870,912 B`；每段预留 `110,362,624 B`；初始化预留 `16,777,216 B`；回执预留 `1,048,576 B`。

结论边界：v12 **没有证明 68,488 拍全程容量必然足够**；同步双副本最坏上界仍超 `STORAGE_BOUND`，超限只能安全停止/失败而不继续写入。512 MiB tmpfs 仅证明 scratch 有界，不代表真实 GitHub 远端全程配额、吞吐、留存或网络故障均已验证；本次未进行真实 GitHub 小样本运行。

---

## 6. 保留边界与不阻断理由

1. **未证明 68488 全程容量**：如上；属于预注册停止/失败语义边界，不是本次推送前白名单修复的 P0/P1 回归。
2. **未测真实 GitHub 端点**：全部测试使用隔离 `file://` bare Git 夹具和合成 authority，未接触生产 remote、真实 claim 或凭证。真实目标环境容量/配额/留存仍待用户授权并另行实测。
3. **Git 推送最终原子性窗口**：v12 在 push 前完成多重检查，但仍采用 `git push origin HEAD:ref`；若同一 writer 中存在并发 Git 进程在最终检查与 push 之间改写 `HEAD`/ref，理论上可发出未经该次检查的提交。正常单进程、私有有界 tmpfs 文件系统漂移模型不含此对抗条件；本次递归注入均于 push 前拒绝。建议后续如扩展威胁模型，可改用显式已验证 `target:ref`；当前记录为边界而非阻断。
4. **`extra` 路径形状校验范围**：`transition` 仅强制 `data/` 前缀、非 `STATE`、无 `..`；具体当前段路径由 `publish()` 构造，且提交后由 diff 白名单与 `cat-file` 字节复核兜底。当前无外部调用面，不构成阻断。
5. **tmpfs 生命周期**：runner 按设计保留失败 scratch 供审计，不自动卸载；生产清理属于运维边界。审计确认本次无残留挂载。
6. **`terminal_receipt_chain` 额外段形状文件**：数量门禁使 `complete=false`/`terminal_complete=false`，但 `unexpected_files` 列表为空（仅名称为额外非段文件时列出）。终局门禁拒绝结论正确，不作为阻断。
7. **原生状态**：本次零原生调用；`native_calls=0`、`guard_forbidden=0`、真实 claim 路径不存在、生产 ref 未由本审计创建。

---

## 7. 最终结论

- **裁决：`ADMIT`**。精确 v12 提交 `dc4988135dd5f1681d4515d2f1c5b7114df7bfa7` 已独立验证：
  - 所有指定文件与决策哈希匹配；
  - `Publisher.transition` 不再调用锁定 `cas()`，并在 push 前完成写前/working tree/精确 index/提交树/提交字节/干净/远端 head 全部白名单检查；
  - v11 两项反例及额外篡改窗口全部在 push 前拒绝，远端 tip 与提交数保持不变，无非法远端新提交；
  - 正常 3 段合法发布成功，旧 blob 全部不可变，回执链完整，锁定 `cas()` 替换为抛错函数仍成功；
  - v12 verifier 51 tests、guard 16/0、native 0；集成 verifier 及独立夹具通过；P0-1/P0-3 未回退；无残留 tmpfs。
- **阻断项**：本次检查范围内无剩余 P0/P1 阻断。
- **保留事项**：68488 全程容量、真实 GitHub 端点及用户一次性运行授权均未验证/未授予；正式 D admission JSON 未写；本报告仅留工作树，未提交。
