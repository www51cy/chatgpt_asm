# D · 独立科学审计员｜M7-T-F 失败后审与 M7-T-F2 稳定宿主重建候选审计（BLOCKED：A候选字节不一致）

审计日：2026-12-17。审计对象：A 纠偏 `8eb345e25706d78828e3e08f83faa823434befc0`（`STABLE_HOST_CORRECTION.md`）、失败证据提交 `03ba1cb700823a6fe83dfa09ba3cf2a2e97fc119`（`live132_sliced/`）、原 frozen 候选 `27fd927062874b47d7df9f5881b030693aa352c3`（`m7tf/`）、执行者提交 `1ee2ceca887e0904325194132637fb737c21d161`（`m7tf2/`）。D 未修改 A 文档、原 frozen 源码或任何旧证据；未创建批准；未执行 `slice132.py run` 或任何机器推进；未新增参考/事务/归档。

## 一句结论

**失败原始证据与两次调用边界经 D 独立回读/复算成立；`m7tf2/` 按书面规格重建的候选在读取范围内功能守卫与只读验证通过，且其 `verify_candidate.py` 输出与提交 `result.json` 逐字节相同。但执行者重建的 `slice132.py`、`PROTOCOL.md`、`verify_candidate.py`、`result.json` SHA256 全部不等于 A 在 `STABLE_HOST_CORRECTION.md` 声明的本地候选 SHA256，且 A 本地 ZIP 不在仓库或本机；`STABLE_HOST_CORRECTION.md` §10 的精确字节同一性条件未满足。D 对“A 精确冻结候选”不出具 READY；本任务返回 A 另裁为 BLOCKED，不生成 live 批准、不执行六段正向计算。**

## 1. 失败原始证据与两次调用授权边界（独立复核）

- 对 `live132_sliced/` 独立运行 `python3 -B verify_failure.py .`，退出 0，stdout 与提交 `verified.json` 逐字节相同；`SHA256SUMS` 全部通过。批准 SHA256 `24f7b16e98c633bcdc335abfaee373cdf0d08745790d3a7d34c669a945f9e6a7`，由旧授权 `0dfdd6ef4787b0068c4c1250a7af7195e4529d66` 参数加 `a_authorization_commit=0dfdd6ef…` 生成一次；旧冻结 `slice132.py` `be34ce12…`、`PROTOCOL.md` `27208c5a…` 与提交/授权一致。
- 两次调用：`precondition_failure/slice-0.external.json` 实记 2.215061324 s、exit 1，stderr 显示锁文件打开因 WORK 父目录不存在 `FileNotFoundError`；该次未创建工作场/锁/marker/ASM 状态。执行者随后补建父目录，第二次（实际切片0）外部墙钟 15.19860664 s、GNU time 0:15.19、RSS 109196 KiB、exit 1，stderr 为旧 `slice132.py:94 ValueError: no time reserve for mutating group`，未进入任何变更加权操作组。原授权“任何失败停止、不重试”的字面边界与第二次调用存在偏差，A 保留两份原件并交 D 后审；D 确认两次均未发生 machine advance/权威事务/参考/归档，失败副本封存完整，记录偏差但不构成证据完整性阻断或成功追认。
- 终点独立 SQLite 复核（`verified.json` / `verify_failure.py`）：数据库 SHA `eac170968250cd1f63e721b80dc5235000493d26e00441e94e673ebfe216dd53` 与源相同，`integrity=ok`；七表 `units=2241, issued=2240, obs=2239, archives=132, requests=4610, publication=1, conflicts=0`；末单元 `i=2240, rev=4610, h=e8f379f3…, z=5f08fd8c…`；末归档 `i=2227, rev=4585, h=8a778448…`；publication `(7, 0682a458…)`；末请求 token `{u:2240, a:2227, v:4610, locked:false, unit:e8f379f3…, archive:8a778448…}`；无 `TF_CUT-*`、无 `TF_OPERATIONS.jsonl`、无切片1..5执行。原 SOURCE 2359 文件/11 目录保持（`inventory.json` 0e953880…）。

## 2. `m7tf2/` 重建候选独立核验

- 原 `m7tf/` 未改：`slice132.py` `be34ce127c00ec98e642cba83ca3ac57335d11e5e2e1ce53bceae69fe26e6bd3`、`PROTOCOL.md` `27208c5a984da9b9be955a44654028e7df9e34d44b8c1559a3796c7d01020819` 复核一致。新目录独立提交于 `1ee2ceca`。
- 按 `STABLE_HOST_CORRECTION.md` 书面限定规格重建：六切点/操作序列完全保持；`plan` 输出与 `m7tf/plan.json` 及本地 `plan.json` 逐字节相同；替换 decision 为 `A_SLICE132_TF2_AFTER_D_READY`；绑定失败提交 `03ba1cb7…`、宿主 `d282-run` 与 `host_environment_git_blob 32d4e14a…`；显式要求 WORK 父目录存在；读取已入库 `external_host_preflight_20261217/environment.json` 核 hostname/machine-id/boot-id（`d282-run` / `e801c4db…` / `9afa5472-…`）；去除 12 秒启动与 20 秒结束成功/失败门，保留内部 `elapsed_s` 记录与外部计时；`source_check`、原件/物理/参考/观察/归档函数及其余守卫未改。
- 独立重跑 `verify_candidate.py ROOT SOURCE EVIDENCE`，退出 0，stdout 与提交 `result.json` 逐字节相同；`m7tf2/SHA256SUMS` 全部通过。只读 `source_check` 通过（2359 文件/11 目录、DB `eac17096…`、参考 `6ed7b9bd…`）；四既有参考链 `362440c0…/c36189e1…/037b82c0…/6f36b002…` 保持；缺批准与旧 `live132_sliced/logs/approval.json` 两负例均 exit 1、`NO_NEW_AUTHORIZATION`、未建场/锁；四项隔离类别（不存在 WORK 父目录、错 hostname/machine-id/boot-id、slice -1、slice 6）在 mock gate 且禁止进入 `source_check` 下全部拒绝；无正向运行、0 advance/事务/参考。

## 3. 阻断性条件：A 候选 SHA 不一致

- A 声明本地候选：`ASM_M7_TF2_STABLE_HOST_CANDIDATE_DELTA.zip` 12137 B SHA `05ce1e44a8d9aa2d0b5f8dd715b28401e69e24a057583eba3136d37d6e6eb04a`，六处精确文本改动，旧计划输出逐字节相同等；A 明确该源码远端写入未成功、本地候选未入库。D 在仓库/Git对象/本机未找到该 ZIP 或其成员。
- 实际重建 SHA 与 A 声明逐项比较：

| 文件 | A 声明 SHA256 | 实际重建 SHA256 | 相同 |
|---|---|---|---|
| `slice132.py` | `f7b55af712d9a6299cc4132bf71da7ec8e100b42ef038b2e4ece4050b5b8ddf6` | `9c7af0bbc9313b0e3239deade29de8c751e78bcdb3d98ec8dea5e0b6196fa155` | 否 |
| `PROTOCOL.md` | `6a0ad939ea067e25f3fd75fbd23f1f87139b45d77d4b2f6a4aeef2501c7df465` | `865f36b86f7448f661f07b1b2ed2b68d828314fc4584adeb35264e181d95db49` | 否 |
| `verify_candidate.py` | `d764aeb447336c1a86f75e79579a7d66cc937734e7fbe7ac5645f88c96905d32` | `e9bae9451e1bbb9c95f3b6396d5da7498b4efcc820cd781c61dc28ed305cc624` | 否 |
| `result.json` | `b30635bf0c304b90b8d5fd546bde957c576cf9d02d23b1701f9f2a6d69dead04` | `6fec9957cb09113f26ca1fd6670dc08fb504c0874f89ec7057a1e80f42ccbeb5` | 否 |

- 因 A 本地字节不可得，无法列出与 A 候选的逐字节文本差异；只能确认按书面规格重建结果不等于 A 声明哈希。按 `STABLE_HOST_CORRECTION.md`“若重建字节不等于本地候选，必须明确实际差异并交A另裁，不得自称相同”：该差异本身就是 §10 的硬阻断——A 精确候选未以字节形式入库，D 无法对“该精确冻结候选”签发 READY；不得以功能等价替代 SHA 同一性条件。

## 4. 正式裁决

- **失败原始证据完整性与两次调用边界**：PASS（复核输出逐字节相同；无推进/事务/参考；两次记录如实保留；第二次与旧“失败即停”字面偏差已登记，交 A/D 后审记录，不追认为成功）。
- **`m7tf2/` 重建候选只读资格与守卫**：PASS（按书面规格；`plan` 逐字节同；只读 `source_check` 通过；缺/旧批准两负例与四项隔离守卫通过；0 正向执行）。
- **A 本地候选字节同一性条件**：FAIL / NOT MET（上述两文件 SHA 不一致且 A ZIP 不在本机；无法声称同一）。
- **阻断性缺陷**：有（§10 条件未满足）。**结论**：D 不出具 live READY；本任务 **BLOCKED** 返回 A 另裁（需 A 提供/新提交与 A 声明 SHA 逐字节一致的候选，并由 D 重新独立核验后另裁）。未生成新批准；未执行六切片 0..5；实际终点保持 U2240/A2227/v4610；M5 仍唯一正式权威；9a 有界、9b/10 与 I1/I2 未过；冻结物理、CI/部署暂停。
