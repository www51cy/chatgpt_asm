# D · UH2 原始开机长程运行器 v5 独立零原生复审

- 角色：D（独立科学审计；不修改 CURRENT/HANDOFF，不改冻结物理，不签发准入）
- 日期：2026-12-27
- 执行授权：`D-UH2-V5-ZERO-NATIVE-REVIEW-01`
- 受审提交：`168e44079c7ce222e77ec4c2b85edf683583f40d`
- 对照静态审计：`c27c6c726a6291903bcfa18b18024201828c6361`（`D_UH2_ORIGIN200_RUNNER_V5_STATIC_AUDIT.md`）
- 隔离工作树：`git worktree add --detach ... 168e44079c7ce222e77ec4c2b85edf683583f40d`
- 测试程序：`science/Q-GAP13-5_UH2_CONTINUOUS/d_v5_independent_review_harness.py`（SHA256 `1bbd1044a670c359748bf6e5a801614b09a4ecceb8d7c04e21eae1c5244aeedb`）
- 原始日志/结果：`science/Q-GAP13-5_UH2_CONTINUOUS/d_v5_independent_review_raw.json`（SHA256 `c0b04be0179b90287c39e4815920242d59c2d97e1b4c220bd149585143ba4b7d`）
- 最终裁决：**BLOCKED_NOT_ADMITTED（维持）**；D1/D2/D4 外部阻断未满足，D3 出现已实测短写未被拒绝的新反例。无原生机器转移，无真实准入，未启动 68488 拍，未创建真实全局 claim，未消耗用户授权。

## 1. 独立计算的证据身份

在隔离提交 `168e44079c7ce222e77ec4c2b85edf683583f40d` 核验，未使用主工作树活文件代替：

| 对象 | 实测 SHA256 | 与声明/静态审计 |
|---|---|---|
| runner v5 | `d62c778c564a2b2e363edcf77366e91689f38c85e29d8231c7c279797207ba68`（blob `5fdb18315a570bd2e937f19ea69b7f786e52619f`） | 一致 |
| verifier | `1822e58b2be1bebdddbf13e68c92b7acf74144c4d5f32f23637a23b747440573`（blob `d26a305579864d9b450886b89c16293a392a0dfa`） | 一致 |
| v5 preflight | `71791395990057b46f754450f62d1947d52082c2df4c4c5998ac4e0808fc2009`（blob `c7431f2caf1c90d16abd9953a75c709faccc053b`） | 一致；两次重算后字节相同 |
| 原始根 gzip | `fecfe43a156bd41a37630eea64c791fb15fcaf2c9a334ff90fb0e7f60a179a5f` | 一致 |
| 原始根解压规范字节 | `e941beb38a11d2e982d01ee6ea7f766b7c52b25b011717a77772fbbd7309c75e` | 一致 |
| 分段归档接口 | `ee683b473fe8a5aea755364754f250daaee0272818c95a41e6f66e51b1b48a4e` | 一致 |
| 生命周期观察器 | `4c5647f68bdf06acdac658c46fe32d6e919dd43b255083dd9c607b58bd506f9e` | 一致 |

已读隔离提交的 README、CHARTER、AGENTS、GOVERNANCE、PROJECT_MAP、CURRENT、HANDOFF 及相关冻结源码；受审工作树未改动。隔离提交文件 SHA256：
- README `dfa40a4c0fec1fcaafc84bc6d51a03bb285139404d08ca468847d9277aee6552`
- CHARTER `84c87250bced405042de9ebf1a060ea5c9e124c7ed36bab2cd829ada4779bd6a`
- AGENTS `6c0ea4e2fd66cf4fb9e22b74c7e586cb5b68340c3069bd60129277259c93f46b`
- GOVERNANCE `8302c9e1b1bac79409f490a73409913e5f110469726e7c187f18424f9bdaa1a7`
- PROJECT_MAP `c28bdff2a3be47e4f418a693a3d4ba0b90c4a647980288800f05413ebb1fb7a5`
- CURRENT `70ec41164700a5d2d2705910caa1615dcbd9dd1f82d247a3c50ff9f09523fd55`
- HANDOFF `0c8ff6033a7666ef212ae62c507fadf3b022dfdef348966ad6965aad5d867736`

## 2. 原生转移入口检查与零原生防护

检查了 `bases/U1-R/src/u1r/` 中相关转移入口及 runner 的调用链：

- `u1r/__init__.py`: `step`, `advance_state`
- `u1r/transition.py`: `physical`, `prepare`, `evolve`, `advance_state`, `evolve_history`, `_decoded_expression`, `_formation_permit`
- `u1r/physics.py`: `input_one`, `age_one`, `gate_one`, `widened`
- `u1r/unified_history_v2.py`: `step_uh2`, `advance_uh2`, `_evolve_uh2`（只读 `restore_uh2`/`checkpoint_uh2` 为根检查所需，明确豁免）
- 同包历史/候选模块：`step_*`, `advance_*`, `_evolve_*`, `_prepare_composition`, `evolve_history`, `shared_prepare`, `step_law`, `_input_one`, `_physical`, `_successor` 等
- runner：默认 `step_fn = uh.step_uh2`；本复审所有执行均未调用该默认路径或任何上述入口；fake-step 仅存在于隔离临时目录的拒绝机制测试中。

独立 `sitecustomize.py`（SHA256 `2222c966a425691c9d625e2da76dda9f47cc140373cbf6e6b4e57e80acb35352`）在 harness 进程及每个子进程启动时安装 profile guard，对上述命名入口在进入函数体前抛 `D_NATIVE_TRAP_FORBIDDEN` 并写原始日志。结果：所有日志 `FORBIDDEN=[]`；verifier 两次各 `ARMED=9`；合成 Git 正例 `ARMED=1`；harness 自身 `ARMED=1`。该防护是对本轮所有 Python 进程的独立附加检查，不替代 runner 的 `--preflight-only` 内部 guard。

## 3. 独立运行现有 verifier 两次

命令：`PYTHONPATH=<trapdir> python3 -B <隔离工作树>/science/Q-GAP13-5_UH2_CONTINUOUS/verify_uh2_origin200_long_runner.py`，共两次。

- 两次均退出 0，stdout：`runner d62c778c... negatives 11 preflight_ok`
- 两次均 `native_calls=0`、`negatives=11`；preflight 结果文件重算后 SHA256 均 `71791395990057b46f754450f62d1947d52082c2df4c4c5998ac4e0808fc2009`，与提交前逐字节相同。
- 每次 trap `ARMED=9`, `FORBIDDEN=[]`；两次结束后 `/var/tmp/uh2_origin200_global_one_shot_claim.json` 均不存在，`/var/tmp/*.UH2_FAILURE_UNCERTAIN.json` 前后均空。
- 结论：A 宣称的 11 个负控与零原生属于**可复算 FACT**（在隔离环境与本复审 trap 下）。但见 §4，原有夹具的部分负控分支覆盖不真。

## 4. D1：合成 Git 正向链结构验证与夹具覆盖修正

在临时隔离 Git 仓库中构造**仅用于结构验证的合成凭证**（仓库外 disposable，绝不提交到真实仓库，绝不执行 runner execute）：基线提交 `c0` 含 runner/frozen/root；审计报告提交 `c1`；D 准入载体提交 `cd`；用户授权提交 `cu`。以 `--validate-authority-only` 调用：

- 退出 0；stdout：`{"valid":true,"d_admission_sha256":"3b71c562...","runner_sha256":"d62c778c...","user_authorization_sha256":"e1c8690e..."}`。
- 合成仓库六条绑定路径均不存在；真实全局 claim 不存在；trap `ARMED=1`, `FORBIDDEN=[]`。
- 这证明 **D1 提交哈希自引用已在结构上解除**，链 `reviewed_commit → d_audit_commit → d_admission_commit → user_authorization_commit` 的本地 blob/祖先校验可正向到达。

分支专属负控（文件均置于隔离仓库 `ROOT` 内，避免路径检查抢先拒绝）：

| 负控 | 实际到达/结果 |
|---|---|
| 现有夹具式：D 或 U 在仓库外 | `REFUSED: authority source/path error: authority file must be committed under repository root`（在 schema/commit 前拒绝） |
| D schema 错误（仓库内 uncommitted） | `REFUSED: D schema/decision mismatch` |
| 伪造 commit（仓库内） | `REFUSED: D/admission commit does not exist in repository` |
| D 载体 blob 被改动（已提交旧 blob 对照） | `REFUSED: D admission file not identical to committed blob at d_admission_commit` |
| 审计报告 hash 错误（提交到新载体） | `REFUSED: D audit report blob/hash mismatch at d_audit_commit` |
| 载体提交不含该 D 路径 | `EXC:ValueError:git check failed: show <commit>:<path>`（fail-closed，但不是受控 `REFUSED`） |

由此证实 D 静态审计指出的夹具缺陷：原 verifier 的 `wrong_schema` 与 `fake_commit_under_repo_refused` 可因 D/U 路径在仓库外而在路径预检处提前拒绝，不能证明目标 schema/commit 分支被覆盖。本复审 harness 的仓库内分支夹具修正了该覆盖；仍**未验证也不得声称**可信发布者身份认证。D1 外部发布者认证阻断保持；合成 fixture 不是真实准入凭证。

## 5. D2：唯一性/远端 claim 身份

不变事实：`/var/tmp/uh2_origin200_global_one_shot_claim.json` 是单宿主本地文件，`create_claim` 仍为本地 `O_EXCL`；无跨宿主共享/认证 claim 服务，无远端身份验证。D 静态审计结论保持：跨宿主、删除、回滚与未认证远端挂载风险未解决。本复审确认未创建该真实全局 claim；所有 claim 测试均在临时目录（host fallback 仅测试失败回执文件，且清理）。

## 6. D3：短写、fsync、宿主回退与全部失败

在隔离提交上直接测试 `create_claim` / `persist_failure_receipt` / `run_authorized` 的 fake-step/拒绝路径：

1. **短写（FACT，阻断反例）**：注入 `os.write` 仅返回 5 字节。对 36 字节 payload 调用 `create_claim`：**未抛异常**，文件仅 5 字节 `3031323334`，返回值等于 5 字节部分内容的 SHA256 `c565fe03...`，不等于完整 payload SHA256 `74e7e5bb...`。原因：`create_claim` 未检查 `os.write` 返回值，`short_write_rejected=false`。若发生在真实 claim，调用方将把截断 claim 当作成功写入。该反例使 D3 仍阻断。
2. **fsync 失败**：直接 `create_claim` 首轮 fsync 注入 `EIO`，抛出 `OSError`；文件已存在且为完整 36 字节（无清理/回滚）。集成测试在 `run_authorized` 第一个全局 claim 的 fsync 注入失败：退出 2，fake-step 调用 0，全局 claim 文件已存在 661 字节，local/remote claim 不存在；结果 `state=FAILED, attempt_count=0, error="[Errno 5] injected first fsync failure"`。状态为“claim 文件已创建但创建调用失败”的不确定状态，后续不可重试语义需显式识别。
3. **宿主回退**：主结果和同目录回退路径都不可写（父路径为普通文件）时，`persist_failure_receipt` 成功写入 `/var/tmp/<unique>.UH2_FAILURE_UNCERTAIN.json`，解析 `state=FAILED`，记录两条 `FileExistsError`，本复审验证后删除该唯一测试文件；真实全局 claim 不存在。
4. **全部回退失败**：三种候选写入均注入 `ENOSPC` 时，helper 抛 `RuntimeError: failure receipt could not be persisted` 并列出 3 个 target；直接测试无残留主/兄弟结果；`run_authorized` 集成中 fake-step 调用 0，无 result/claim 文件，抛 `fatal: ... failure receipt persistence failed`。
5. **D3b 夹具修正**：原 verifier 的 D3b 夹具在注入前依赖真实宿主空闲磁盘；本复审在受控 `shutil.disk_usage`（64 GiB）下运行，注入主结果写入失败，fake step 恰好 1 次，退出 2，同目录 `.FAILURE_FALLBACK.json` 落盘且 `state=FAILED`、`error=FAKE_STEP_NO_NATIVE_D3B`，主结果不存在。覆盖缺口已在独立 harness 修正。

## 7. D4：逻辑/实际块/隔离计账与远端故障边界

在隔离临时路径用 `uh2_segment_archive.begin` 与 runner 计账函数实测：

- `begin` 在 local 与 remote 各写 `boundary_00000.json.gz` 5845 字节 + `identity.json` 218 字节，各 6063 字节、合计 **12126 逻辑字节**；runner `local_bytes/total_bytes` 从 0 开始，未计入这 12126 字节。`allocated_tree_bytes([local,remote])` 实测 24576 字节（含块分配）。D 静态审计“逻辑计账遗漏 begin/root metadata”为 FACT。
- 隔离区写到 `result.parent/QUARANTINE`（不在 local/remote 根内）：`persist_oversize_quarantine` 返回 10160 逻辑字节（文件 16384 块分配字节）；`allocated_tree_bytes([local,remote])` 保持 24576，不含隔离区；额外计入隔离目录后为 40960。claim/result 等外部文件同样不进入 runner 的 `allocated_tree_bytes`（8 字节 claim 文件占 4096 块）。D 静态审计“allocated 只覆盖 local/remote，不含隔离/claim/receipt”为 FACT。
- 256 个 1 字节小文件：逻辑 256 字节，`st_blocks*512` 实际 1048576 字节（4096×）。因此镜像前仅用逻辑字节的 `total_bytes + seg_logical` 不能保证镜像前实际块占用不越界；镜像后才执行 `allocated_tree_bytes` 检查，D 静态审计“镜像后才检查 total 预算”结构成立。
- 远端故障边界（**仅宿主注入、可丢弃路径，不是实际远端存储验收**）：`mirror_segment` 在第二个文件 persist 注入 `ENOSPC` 时抛 `OSError`，远端 segment 留下第一个 `a.bin` 部分镜像（`partial_remote_remains=true`），无清理；`check_resources` 在模拟 remote 低空间与 local 低空间时均抛 `disk free below remaining storage bound + reserve`；对同一 `st_dev` 的本地路径作为 remote 时检查通过（不验证独立远端设备/挂载身份）。真实远端存储失联/ENOSPC/块占用仍未实测，D4 阻断保持。

## 8. D5 与最终裁决

D5：维持上一轮撤回错误历史根链结论；本轮未声称完整根链恢复；原始根 68488 tape 与 JCC1b 10 事件根差异保持。

**逐项裁决**

| 项 | 独立复审裁决 |
|---|---|
| D1 结构自引用 | PARTIAL：合成隔离 Git 正向 `--validate-authority-only` 通过；分支夹具覆盖修正；发布者身份认证仍阻断；载体不含路径时出现未受控 `ValueError`（fail-closed） |
| D2 | BLOCKED：本地 `/var/tmp` 单宿主 claim，无跨宿主/回滚/远端身份认证 |
| D3 | **BLOCKED（新反例）**：短写未被拒绝（36→5 字节仍返回成功 SHA）；fsync 失败后 claim 文件残留（等价集成状态）；宿主回退与全失败回退已实测，D3b 夹具修正 |
| D4 | BLOCKED：begin root metadata 逻辑未计入；隔离/claim/receipt 不在 allocated 根集合；块占用可达逻辑 4096×，镜像后才查 allocated；真实远端存储/失联未验证 |
| D5 | 维持撤回；无完整根链主张 |

最终：**BLOCKED_NOT_ADMITTED**。本轮完成独立实际计算、原始日志、哈希与测试 harness 归档，但任何原生 68488 运行仍禁止；需要 A/D 后续处理短写校验、claim 不确定状态、完整资源计账以及外部可信发布者/远端存储/跨宿主 claim 条件。本复审未修改 CURRENT/HANDOFF，未生成真实准入凭证，未消耗用户一次性运行预算。

## 复算命令

```
git worktree add --detach <tmp-checkout> 168e44079c7ce222e77ec4c2b85edf683583f40d
D_NATIVE_TRAP_LOG=<tmp>/trap_harness.log PYTHONPATH=<trapdir> \
  python3 -B science/Q-GAP13-5_UH2_CONTINUOUS/d_v5_independent_review_harness.py \
  --checkout <tmp-checkout> --out <tmp>/raw_result.json --trapdir <trapdir>
```

harness 首行调用 `write_sitecustomize` 生成防护；若首跑前需 trap 自身，先按 harness `write_sitecustomize` 写入 `<trapdir>/sitecustomize.py`。harness 所有原生/临时路径均在 disposable 目录，结束时清理；`/var/tmp` 唯一 host fallback 文件在测试中删除，真实全局 claim 始终不存在。
