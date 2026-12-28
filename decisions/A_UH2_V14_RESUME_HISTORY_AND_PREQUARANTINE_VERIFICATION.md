# A · UH2 v14：续传历史远端核验与隔离前全量只读校验

- 日期：2026-12-28
- 继承：独立 D v13 否决 `D_UH2_ORIGIN200_V13_FINAL_REVIEW.md`（SHA256 `a08a631950b13b1ab4a300741729083a921a08ef5d9fb666145405d91529a10d`）、v13 提交 `c5e848c49eb75cfcefce721f44eefacbaf0bca9f`、用户续传/并发要求。
- 角色：A（工程候选作者）；不是独立 D 准入，也不是用户新一次性授权。
- 裁决：**V14_RESUME_HARDENING_CANDIDATE_FOR_INDEPENDENT_D / BLOCKED_NOT_ADMITTED**。

## 1. D v13 两项实际反例与 v14 修复

### P1-A 伪造 receipt 前史被接受
- 新增 `Publisher.verify_resume_history`：在 `attach_resume` 中建立独立裸/稀疏 clone，完整获取生产 ref 的 commit/tree 历史；验证：
  1. 每个 receipt 的 `staged` 与 `published` commit 均存在；
  2. `staged^ == previous_published_commit`、`published^ == staged`；首段 `previous_published_commit` 必须为根 commit 且是最终 published 的祖先；逐段形成真实 Git 父链，末 commit 等于 confirmed published/remote tip；
  3. 最终 published 树中每个 `data/segment_NNNNN/manifest.json` 存在；其字节 SHA256 等于 receipt `manifest_sha256`，解析出的 `anchor`、`segment`、`end` 分别等于 receipt 的 `head`、段号、`count`。
- 该历史核验在 `Publisher.attach_resume` 阶段执行，且现在早于任何 local/cold 目录移动。
- 负控：伪造 receipt1 `previous_published_commit` 为不存在 commit、同步改写 receipt 链后，v14 在 attach 阶段拒绝；archive/cold 未变、无 quarantine、无 native step、失败回执写出（`resume_forged_receipt_history_rejected_no_quarantine`）。

### P1-B 续传拒绝前已移动未发布段且无失败回执
- 重排 `run_authorized(resume=True)`：
  1. 先只读执行 `verify_existing_claims`、`resume_read_prefix`（仅读取 receipt 链/本地 CLOSE）、`attach_resume`（远端 state/history/tip），全部通过前不移动任何 archive/cold 文件、不创建 quarantine；
  2. 只有上述全部通过后，才调用 `resume_restore_prefix` 将 >K 段移入 `<result>.RESUME_QUARANTINE/resume_NNNN/...`、审计前缀并恢复 boundary world；
  3. 任何续传前校验失败均由统一失败路径写出有界失败回执（`state=FAILED`），原 archive/cold 逐字节不变，无 quarantine/journal、无 native 调用。
- 负控：篡改现有 claim 一字节后 resume 拒绝并写出失败回执；失败前后 archive/cold inventory 字节一致，无 RESUME_QUARANTINE 目录、无 RESUME 日志、无原生步（`resume_invalid_claim_no_quarantine_failure_receipt`）。

## 2. 实现与验证

| 对象 | SHA256 |
|---|---|
| runner v14 | `2129c12fadd36c9433aa17f7504c24f34a189ab1901b07846182c53ab2d59b25` |
| I08 适配器 | `c7a40a5a601e03262c84c3ad2524e89f56d5cd9052b6f84958854b0e1b1e56d5` |
| verifier v14 | `622212c7cf8159e3fdfc088d15a7a48ce3b3f934298f2ce18421b2424dff48db` |
| v14 preflight | `d2985bc89f76a26e30206800ffea07cb9244a7a2537278616ca7c99fa04dc194` |
| v14 集成重跑结果 | `9493ceac154f2a055627b27b03edef9b6c3c19f813fcc157bc581551f36f1922` |

- `PYTHONHASHSEED=1/2` 两次运行 v14 verifier：退出 0、结果逐字节一致；**54 tests**（v13 52 + 2 新续传负控）、guard 16/0、`native_calls=0`、真实 v13/v14 全局 claim 未创建、`native_admitted=false`；15 冻结锁 + 5 工程锁通过。
- 既有的正常 K=1/K=2 续传、重复续传、quarantine、local/cold 不一致、远端 state/tip/staged 错配、receipt 缺失/乱序/非规范、536 段终局链、P0-1/P0-2/P0-3 与容量算术测试全部保留并通过。
- 并发保持：生产 2 线程仅并行 gzip event/boundary；原生 `step_uh2` 仍严格单线程顺序；集成/并发失败注入无下一拍、无重试、资源/回执行为不变。
- 旧 v12 运行证据、claims、tmpfs scratch 及旧 v12 全局 claim 保留不动；v13/v14 使用新 global claim 路径 `/var/tmp/uh2_origin200_global_one_shot_claim_v13.json`（当前不存在）。
- 独立 D v13 报告及独立测试脚本/结果已归档：`D_UH2_ORIGIN200_V13_FINAL_REVIEW.md`、`d_v13_resume_tests.py`、`d_v13_concurrency_tests.py`、`d_v13_regression_tests.py` 及对应 result JSON。

## 3. 当前阻断与下一步

1. **BLOCKED_NOT_ADMITTED**。v14 尚未由独立 D 对精确 v14 复审准入，也无用户针对 v14 新 SHA/新 run_id 的绑定一次性授权。旧 v12 授权已消耗，不能继承；v13 未获 D 准入。
2. 下一步由独立 D 对精确 v14 提交（`verify_resume_history` 远端父链/manifest 绑定、先只读校验后 quarantine 的顺序、失败回执/无副作用负控、全部 54 项、并发/容量边界）复审；若 D 通过，再需用户对 v14 精确 SHA、新 `run_id`（建议 `uh2-origin200-20261228-02`）、新路径/新 global claim 的明确一次性授权。
3. 容量/真实端点边界仍保留：最坏双副本逐拍 12,343,181,312 B > STORAGE_BOUND 9,546,563,584 B；真实 GitHub 68488 全程容量/吞吐未证；续传只从最后远端 PUBLISHED 整段边界恢复并隔离未发布段，不保证不会丢失最多 127 步计算。GAP13/U10/共同 Φ OPEN，Stage 9b/10 未通过。
