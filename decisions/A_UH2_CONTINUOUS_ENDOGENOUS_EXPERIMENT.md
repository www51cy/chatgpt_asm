# A · Q-GAP13-5 连续内生因果实验交付（UH-2原源码、单字段对照，零转移预注册）

- 角色：A；基线 HEAD `5c69e65c15c4f79c4b2b24ccfc78cabf28ec5a86`。
- 依据：UH-2 固定8次事后审计 LIMITED ACCEPTANCE；同意结项、不重跑、不建 UH-3，也不回到抽象代数/契约循环。直接把“机器自身加工结果成为后继条件/历史”转化为同一 UH-2 物理下的连续可测实验。
- 本次不修改 UH-2 源码（SHA `1802885a…`），不覆盖已结项 `candidate_prereg.json`，而是新增连续实验预注册与独立门控执行器（区分于已消耗的8次预算）。

## 实际交付

1. 新连续实验预注册：`continuous_prereg.json` SHA256 `af747095c5259412d98792e9da3a0f416ad5196dbcc3de5e3a79ad2fa744a2e0`。
   - 固定 `profile='unified'`，两组种子、各2拍、候选UH-2与冻结unified对照两臂，总预算 `2×2×2=8` 次（区别于已消耗的前8次）。
   - 主种子 `S_endogenous_cond_chain`：初始仅实验给 C.P0 历史差以让 C 的第1拍普通WRITE启动；第1拍 C 把表窗口材料 `A.cell2` 从0写到2（保持window0字 `[2,1,2,0]` 仍op7不支持，不预装新规则字）；第2拍由**第1拍机器写造成的历史delta** `(0,11):0→2` 激活A/B冲突（目标A.cell3本身在第1拍未变），冲突 `{1,2}` 经表窗口索引2读取A.cell2新值2，写 `A.cell3 0→2`。静态预检：候选step2 committed3、changes `[[[0,12],0,2]]`；冻结对照第2拍不会激活A/B，cell3不变。
   - 单字段严格对照 `S_endogenous_no_table_write`：与主种子唯一差异为 `C.R0` 从2改为0（因初始cell2=0，C第1拍仍激活但仍写0、无材料变化）；因此第1拍没有产生表窗口历史delta，第2拍A/B不被激活、cell3保持0。消除“预置初始历史差”的解释，证明因果链必须靠第1拍机器普通写入产生条件历史。
2. 门控执行器：`run_uh2_continuous_after_admission.py` SHA256 `30ed653777f0aae1656950ee8aa11bd1a10a0837d86d0bc59ba84290d17edaed`。
   - D schema `u1r-uh2-continuous-d-admission-v1`、decision `ADMIT_UH2_CONTINUOUS_8`、绑定新预注册SHA与执行器SHA；用户 schema `u1r-uh2-continuous-user-authorization-v1`、budget_calls=8。
   - **内建持久一次性声明**：在验证准入后、任何机器转移前，以 `O_EXCL` 写入并fsync `UH2_CONTINUOUS_ONE_SHOT_CLAIM.json`及目录；claim或结果文件已存在则拒绝（防重跑），无法静默重新运行。
   - 用既有已审 `summary_from_event/compare_summary` 对全部8次事件逐字段与预注册比较并检查连续身份；usage refusal exit1和静态一致性检查通过。
3. 构造脚本：`construct_continuous.py` 仅建合法种子/检查点与纯快照预检，未调用 `step_uh2`/`u1r.step`；新增文件已加入 `SHA256SUMS`。

## 边界与下一步

- 本轮新增的是**实验源码与严格对照的预注册**，非实际运行结果；固定UH-2源码未改。全部种子同一固定unified配置。
- 若实际通过，有限支持：机器第1拍普通材料加工形成的表条件差异可成为第2拍有效历史并触发组合加工；单字段R0对照排除预置delta解释。仍非共同基础Φ、自然形成、完整旧F、递归或D04证明。
- 下一步必须由独立D审查并提交绑定新连续 prereg/runner 的运行前准入，再经用户明确授权后执行一次固定8次；A不自转D凭证、不自行授权；不重跑已消耗的U-H2前8次、不建UH-3/US-2等、不改冻结/旧入口/GRANT/旧证据；MAP保持DRAFT无节点边变化，9b/10未通过。
