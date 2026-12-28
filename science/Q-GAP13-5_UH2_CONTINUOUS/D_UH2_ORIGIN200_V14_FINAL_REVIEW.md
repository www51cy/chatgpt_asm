# D · UH2 origin200 v14 独立复审

- 角色：独立 D 审计
- 输入提交：`d838d74aaae0e6fa3d0b21133d558c4810752b60`（`main`）
- 前序审查：`D_UH2_ORIGIN200_V13_FINAL_REVIEW.md`（SHA256 `a08a631950b13b1ab4a300741729083a921a08ef5d9fb666145405d91529a10d`，`BLOCKED`）
- 约束：零原生运行；未修改冻结物理/旧证据/`CURRENT.md`/`HANDOFF.md`；未创建真实 claim、生产 ref、真实凭证或 D admission JSON；未提交。
- 裁决：**`BLOCKED`（不 ADMIT 精确 v14 `d838d74aaae0e6fa3d0b21133d558c4810752b60`）**

## 1. 精确版本与独立运行

| 对象 | SHA256 |
|---|---|
| runner | `2129c12fadd36c9433aa17f7504c24f34a189ab1901b07846182c53ab2d59b25` |
| I08 adapter | `c7a40a5a601e03262c84c3ad2524e89f56d5cd9052b6f84958854b0e1b1e56d5` |
| verifier | `622212c7cf8159e3fdfc088d15a7a48ce3b3f934298f2ce18421b2424dff48db` |
| 集成 verifier | `f3f4abde5a371436eb5c6e6db8f6bd56e8ee8c706cf1169262c5585db1e0bc82` |
| committed preflight | `d2985bc89f76a26e30206800ffea07cb9244a7a2537278616ca7c99fa04dc194` |
| committed integration result | `9493ceac154f2a055627b27b03edef9b6c3c19f813fcc157bc581551f36f1922` |
| A v14 decision | `d38bde51d3f9398c2cb9019cb136fb982c6215226a3ee56280a2bda39752b645` |

- 在干净 `git archive d838d74a` 工作区 `/root/uh2_v14_isolated` 独立运行 v14 verifier：exit 0，stderr 空；`runner 2129c12f... tests 54 guard_armed 16 native_calls=0`。独立生成的 preflight JSON SHA256 `af1f1ad800aa757ebf468b557684494fddd4bf1d4269d6a52884e13166d19ac2`，与 committed 版仅因工作区路径长度不同导致两处 `bounded_*_bytes` 相差 10 字节（832/822、816/806），54 项测试和全部语义字段一致。
- 独立运行集成 verifier：exit 0，stderr 空；stdout 规范化前文件 SHA256 `4c4838e112405bf4c30b3ce80bea60209267c3609a7847c79b6d7852b5178e9`。成功、cold-failure、receipt-loss、迁移残件四场景均符合既有预期；除 Git commit hash/路径/volume 等非确定性字段和隔离路径长度造成的 90 字节存储计数差异外，与 committed `9493ceac...` 语义一致。

## 2. 独立审计算法

所有审计脚本与夹具位于仓库外 `/root/d_v14_audit/`；只用 `file://` 一次性裸仓和临时目录，捕获 U1-R 原生入口，`native_calls=0`，未接触真实 GitHub/生产 ref/凭证。

| 脚本 | 脚本 SHA256 | 结果 SHA256 |
|---|---|---|
| `d_v14_resume_tests.py` | `b3a34a368a90bed41ac57d7fe6789de13201485a9fcf13fba2f90786121bf203` | `b7e2168b00b1f12dea156e2d633b733408ad9100a349ac37a9e31d0c5b45dfd0` |
| `d_v14_concurrency_tests.py` | `89495b1da02ed8e522cb824e6f867055a1903ab0bf1f1bac8f5eb9d9cefc0ed2` | `af10c5e04614b81d1dad255123e3eba19082942f3ee184bc5aeecff584917923` |
| `d_v14_regression_tests.py` | `2afe1c2738bf00a079075fee4747e570d3b490ec4bd3c43ee16c4012de606d21` | `96b43c4bcc73d4c1c323e19d6fcfa145ab9be0b1f826884c66a1e762cd9efdec` |

三项均 exit 0、stderr 空；`real_global_claim_created=false`、`production_ref_created=false`、`real_remote_contact=false`。回归脚本仅在审计进程内中和 `os.fsync` 以避免共享主机 journal 等待，不改变语义或写盘结果。

## 3. 已确认修复的 v13 P1-A/P1-B

- **本地单独伪造 receipt 前史被拒绝**：审计构造并覆盖了 K=1/K=2 首段 `previous_published_commit` 为不存在 commit、中间 receipt `staged/published/manifest` 篡改、末/非末 receipt manifest SHA256 篡改、用远端已有真实 commit 但父链错误替换 staged/published、以及强制推送后伪造 manifest 的 anchor/segment/end/缺失四类不一致。全部在 `attach_resume` 阶段拒绝，`calls=[]`、archive/cold 逐字节未变、无 quarantine/journal、写 FAILED 失败回执。错误包括 `Git operation failed: rev-list exit=128`、`staged parent is not previous published`、`published manifest sha256 mismatch 1`、`published manifest anchor/segment/count mismatch 1`、`published manifest missing 1`。
- **全部 35 个 claim 攻击在 quarantine 前拒绝**：缺全局/本地/远端 claim、字节或规范形式错误、timestamp/身份/run_id/root/host/paths/budget/policy/schema/state 等篡改均 `FAILED`、`calls=[]`、本地与冷归档逐字节不变、无 quarantine、无 journal。
- **生产路径顺序负控**：在无 tmpfs 挂载的单元替身/fake scratch、file:// 条件下，production=True 的无效 claim 在 scratch 调用前拒绝（`scratch_calls=[]`）；production=True 的伪造前史在创建 scratch 后、quarantine 前拒绝（`Git operation failed: rev-list exit=128`），两种均无 archive/cold 变化、无 quarantine/journal、无 native 调用。
- **正常/旧功能回归**：K=1/K=2 续传、重复续传 `resume_index=2`、local/cold 前缀恢复、536 段终局链、远端 state/tip/staged 不匹配、cold/local 不一致、已有 result 拒绝均按预期；受控并发实测仍仅两个 `ThreadPoolExecutor` 线程并行 gzip event/boundary，原生步全在 MainThread 严格顺序，archive 与串行基线逐字节一致；线程异常停步且无下一拍/重试/残留线程；P0 回归、受限 tmpfs/ENOSPC、推送前漂移/未跟踪/篡改检查、终局回执负控全部通过；无测试残留挂载。

## 4. 阻断缺陷 P1：续传后失败路径的资源账本错误且缺失 quarantine 追踪

**实测反例（生产与普通模式均复现）**：K=1 已发布前缀 + 未发布 `segment_00002`；篡改冷归档 `segment_00001/verified_00001.json` 末尾一字节（加空格），执行 resume。所有前置只读校验（claim、receipt 链、远端 history/state/tip）通过，随后 `resume_restore_prefix` 先把 `segment_00002` 从 local/cold 移入 `result.json.RESUME_QUARANTINE/resume_0001/`，再审计前缀，因 `close manifest` 失败，进入统一失败处理并写出 `state=FAILED`。

- 文件安全方面确实保留了未发布字节：`quarantine_exists=true`、5 个 quarantine 文件存在，local/cold 都被改动但原字节未删除，`SystemExit(2)`，无 journal、无 native 调用（`calls=[]`）。
- **失败回执资源账本错误**：production 结果 `storage_before_receipt` 为 `logical_bytes=0`、`allocated_bytes=0`、`effective_logical_bytes=0`、`tracked_paths=0`、`uncertain_operations=0`、`accounting_uncertain=false`；实际现场 local+cold+quarantine 仍有 `23,270` 逻辑字节（其中 quarantine `157` 字节），全部未计入且未标不确定。普通模式实际 `23,260` 逻辑字节（quarantine `147`），回执只记录 scratch clone 的 `102,788` 字节/135 paths，local、cold、quarantine 下 tracked paths 均为 0，`accounting_uncertain=false`。
- **失败回执缺失隔离位置/移动清单**：结果中不存在 `resume_quarantine`、`resume_moved_paths`、`resume_index`、`resumed_from_*`；只能靠固定命名约定猜测目录位置。与正常成功后结果（包含这些字段并 reconcile 账本）不一致。

源码定位：

- `uh2_origin200_long_runner.py:737-762` 的 `resume_restore_prefix` 在任何 audit/boundary 校验前移动所有 >K 段；失败时不返回已移动列表，调用方无法更新 result。
- `uh2_origin200_long_runner.py:863-866` 只有在 `resume_restore_prefix` 成功返回后才更新 `resume_*` 字段并 `storage.reconcile_tree(local/remote/quarantine)`；`run_authorized` 的失败处理 `1046-1058` 直接取 `storage.snapshot()`，既不扫描现场，也不设置 `accounting_uncertain` 或写入 quarantine/moved 信息。
- 这违反 A 自身 v13 设计（隔离路径/逐项移动记录、恢复前缀扫描入总账、失败残件 accounting_uncertain）以及续传失败路径“资源账本/残件/失败回执满足既有约束”。实际恢复运行遇到冷段落损、磁盘错误、checkpoint/boundary 不匹配等均会触发，非纯测试伪影。

## 5. 远端历史核验覆盖与可复现信任边界绕过

- **覆盖度**：`Publisher.verify_resume_history`（adapter `172-211`）确实遍历 receipts `1..seq`，核对每条 commitment SHA/父链、首条根 commit 且是 final 祖先、最终 tip 树中各 manifest 存在/字节 SHA/`anchor`/`segment`/`end`、末父链等于 expected_published；随后 `attach_resume` 核对远端 PUBLISHED STATE 与 tip。对“只改本地 receipt 或只改远端 ref”的普通伪造，v14 已封堵。
- **可绕过反例（一致伪造远端 ref + 本地 receipt）**：审计构造一次性远端历史，将实际根 commit 后追加自造 staged commit、伪造 manifest（字段与 receipt 一致且 SHA 匹配，但 `files=[]`、`dirs=[]`、无任何段 payload）、自造 published commit，force-push 到测试 ref，并同步重写本地 receipt 的 staged/published/manifest/STATE。`verify_resume_history` **全部通过**，resume 接着执行并 `PASS_FIXTURE_REPLAY_ONLY_NOT_ADMITTED`、调用 `[5..10]`、`terminal_complete=true`、journal/quarantine 正常生成，最终远端 tip 树仍是空的伪造 manifest。
- **原因/边界**：`verify_resume_history` 只检查最终树中稀疏取出的 manifest 的 SHA 和三个摘要字段，不检查 manifest 的 `files/dirs` 与实际段内容，不检查中间提交树，也没有任何外部固定（D/user 授权/预注册）的初始根 commit/期望树作为信任锚；`verify_resume_history(self, local, ...)` 的 `local` 参数未使用。因此若同时具备远端 ref 强推能力和本地 receipt 改写能力，伪造的 manifest/commit 仍可绕过。该反例不否定 v13 本地单侧的 P1-A 修复，但不能声称远端历史核验在远端被一致替换时证明真实 PUBLISHED 内容；若威胁模型不允许远端分支被强推，应明确写入边界，否则需要外部锚定/内容核验。

## 6. 容量、旧证据与工作树

- 容量边界保留：`BUDGET=68488`、`SEGMENT_SIZE=128`（536 段）、CAPS `{attempt:4096,event:65536,boundary:16384,verified:4096}`、`single=6,171,590,656`、`dual=12,343,181,312`、`STORAGE_BOUND=9,546,563,584`、`dual` 超限 `2,796,617,728` B；`GIT_SCRATCH_FS_BYTES=536,870,912`、`RECEIPT_RESERVE=1,048,576`。68488 全程真实 GitHub 容量仍未证，不能把模型/preflight 当容量证明。
- 旧 v12 证据快照 3967 个文件复核 `changed=0, missing=0`；旧 v12 global claim `/var/tmp/uh2_origin200_global_one_shot_claim.json` SHA256 仍为 `c2b9e8ac17beeefed0d8ef9e917e72141b93539835081e095083da1211d42ede`。v13/v14 global claim `/var/tmp/uh2_origin200_global_one_shot_claim_v13.json` 仍不存在。
- 无测试残留 tmpfs 挂载；仅剩预先存在的旧 v12 scratch 挂载 `/root/uh2_origin200_run_20261228_01/result.json.PUBLISH_SCRATCH`。`/root/chatgpt_asm` 仅保留审计前已有未跟踪 `uh2_i08_v8_target_fixture_g8zr8pk8/` 及本报告；无提交、无正式 D admission JSON。

## 7. 裁决摘要与复现

**`BLOCKED`**：

1. **P1（新增阻断）**：`resume_restore_prefix` 在完成前缀校验前移动 >K 段；失败回执不包含 quarantine/moved 信息，production 回执资源账本为 0 且 `accounting_uncertain=false`，实际残留 local/cold/quarantine 字节全未入账。需要失败路径可追踪地记录已移动项、扫描/quarantine 记账并标不确定（或在移动前完成全部审计且以可恢复事务方式处理），再复审。
2. **信任边界反例（高风险，需明确锚定或接受边界）**：一致伪造远端 ref 历史/空 manifest + 本地 receipt 可通过 `verify_resume_history` 并成功续传；当前无外部根 commit/tree 信任锚，也未核对 manifest 文件清单/实际 payload。

v14 已独立确认修复 v13 本地单侧 P1-A 和 P1-B；上述阻断项不抵消这些修复，但在修复并复审前不能 ADMIT 精确 v14。

复现（仓库外，不提交）：

```bash
python3 -I /root/d_v14_audit/d_v14_resume_tests.py
python3 -I /root/d_v14_audit/d_v14_concurrency_tests.py
python3 -I /root/d_v14_audit/d_v14_regression_tests.py
```
