# U1-R-UB-1 · 材料定义窗口组合（MDWC v1）零转移构造预注册

- 角色：A；输入 AUD-244—248 审计边界与用户“直接进入实际构造”的明确要求；**本轮零机器转移、零自然运行、未获独立D准入、未获用户执行授权**。
- 候选源码：[unified_basis_v1.py](../../../bases/U1-R/src/u1r/unified_basis_v1.py) SHA256 `6d29d53d905734f4f379a0689808b459194c6fc67f24e670eddce5088fb8d63c`；入口 `u1r.unified_basis_v1.step_ub1`；checkpoint `U1-R-G1-UB1/v1`。
- 预注册：[candidate_prereg.json](candidate_prereg.json) SHA256 `4842dbab02a4c911b57972fd34cb324fbbd2a3a02ca3b64a5c01fb26a3c18f7e`；构造脚本：[construct_candidate.py](construct_candidate.py)；固定16次门控执行器（未执行）：[run_ub1_validation_after_admission.py](run_ub1_validation_after_admission.py)。

## 1. 候选规律（版本化假设，不是已证统一律）

继承冻结 U1-R 的完整状态/物理/derive/reads∩delta激活/H'=X/资源/观察与G0-G1检查点，仅改变同快照**材料字段异值冲突**的取值来源：

- 非材料冲突、含非三元值(HOLE/非0,1,2)的材料冲突保持冻结整条写者拒绝；
- 对材料字段 `(a,f)` 的 distinct 三元值集合 `V`（`|V|>1`），结果**不是主机端算术公式**，而是读取该字段所在对齐四格窗口的普通材料内容作为局部表：
  - 窗口基址 `base = 4*((f-M)//4)`，表字 `table_word = X[a][M+base:M+base+4]`；
  - 四个非单元素子集按固定索引读取对应trit：`{0,1}->0, {0,2}->1, {1,2}->2, {0,1,2}->3`；
  - `result = table_word[index]`；若该trit不是三元值则视为不可组合并整条拒绝。
- 无新增字段、无新操作码、无目标专属地址/模板、无主机端“公式选择解释器”。表本身是普通可变材料，普通关系写入可改表并改变后续组合结果；单值写保持幂等。
- `profile='unified'` 继承冻结 derive 对0..88材料窗口的扫描，普通内容格可直接形成关系；`compat` 保留48..88程序窗口旧边界。
- 摘要成本：每个被组合的材料冲突字段 `4+2|V|`（抽象包络，非D04证明）；requested/charged/compare/composition分账。

明确边界：UB-1 **不是**已成立的统一基础组合律，也不声称唯一、结合、可递归累积或自然形成。固定窗口对齐和四子集索引是本候选的固定测试接口（AUD-244/245/246边界），不是“所有可能规律”的结论。92/3槽/102字段作为当前版本化试验台继承（AUD-247仍未完成接口反演）；旧F完整域、完整下游生产、D04成本与自然运行均未证。

## 2. 种子与静态预测（零转移纯快照预检）

`construct_candidate.py` 仅构造种子、验证 `legal` 与 `UB1World` checkpoint roundtrip，并用冻结 `prepare/derive/cost` 及候选纯组合辅助函数做只读快照预检；**未调用** `step_ub1`/`advance_ub1`/`u1r.step`/`evolve_history`/`World._successor`。`candidate_transition_calls_executed=0, legacy_transition_calls_executed=0`。

| 种子 | 目的 | 候选静态预测 | legacy静态预测 |
|---|---|---|---|
| `S_table_new_value` | 表槽0=2 解 `{0,1}` | 结果2，A.cell1 `0→2`，committed2，cost24545/credit28703 | 冲突`[[0,10]]`全拒，cost24537/credit28711 |
| `S_table_control_slot1` | 同冲突，表槽0=1 | 结果1，A.cell1 `2→1`，cost24545/28703 | 冲突全拒，24537/28711 |
| `S_table_set02_index1` | `{0,2}`用索引1/窗口基址4 | 表字`[0,1,0,0]`→结果1，A.cell4 `0→1`，24545/28703 | 冲突`[[0,13]]`全拒，24537/28711 |
| `S_no_conflict_control` | 单写兼容控制 | 与legacy均写A.cell1 `0→2`，cost17869/35379，无table lookup | 同左 |
| `S_nonmaterial_conflict_control` | R0 READ/LOAD非材料冲突 | 冲突`[[0,4]]`整组拒绝，committed0，无table lookup，17877/35371 | 同左 |
| `S_unified_content_rule` | unified profile内容窗口0编码WRITE关系 | 内容窗口0产生唯一关系，写A.cell6 `0→2`，cost27085/26163 | 同左（冻结unified语义） |
| `S_table_update_chain` | 普通关系先改表再改变组合 | step1 C写A.cell0 `1→2`并解A.cell1 `{0,1}`→1；step2表字`[2,1,0,0]`解为2，A.cell1 `1→2`；两步cost31213/credit22035 | step1仅C写cell0，A/B冲突拒；step2停滞cell1=0；cost31205/credit22043 |

链静态因果：候选 step1 `table_word=[1,0,0,0], result=1` → 普通关系C写 table cell A.cell0 `1→2` → step2 `table_word=[2,1,0,0], result=2`；legacy两拍均不产生cell1联合结果。所有预测仅静态，未实际执行。

## 3. 固定门控执行器（待独立D+用户授权）

`run_ub1_validation_after_admission.py` 硬绑定 prereg SHA、候选源码 SHA、冻结7源码/2 ROM与自身executor SHA；D schema `u1r-ub1-d-admission-v1` / decision `ADMIT_UB1_VALIDATION_16` / `d_audit_commit` 40hex；用户 schema `u1r-ub1-user-authorization-v1` / budget_calls=16 / authorized=true。固定16次=6单种子×2臂(12)+2拍链×2臂(4)。无两者精确匹配时exit1、零转移、零结果文件（已测usage refusal）。

## 4. 边界与下一步

- 本轮实际交付：同U1-R包内版本化候选源码+零转移预注册+门控执行器；**不**自行生成D准入或用户授权，不执行任何转移，不替换冻结基座/旧入口，不修改CB-1/T8/CB-2。
- 下一步必须由独立D在运行前审查并提交准入身份，再由用户明确授权，才可执行固定16次；不得重跑/扩预算/擅自进入自然运行。
- 若UB-1被D否定或实际失败，须保留事件与原因，按AUD-242区分具体反例与OPEN；不把本候选视为最终统一基础组合律。

## 5. AUD-249—253 审计处置与AUD-252零转移可达性核验

- 裁决见 [A_UB1_AUD249_253_SCOPE_AND_REACHABILITY.md](../../../decisions/A_UB1_AUD249_253_SCOPE_AND_REACHABILITY.md)。UB-1源码（`6d29d53d…`）、预注册（`4842dbab…`）与执行器（`9de7d4a1…`）保持精确版本不变；未执行机器转移。
- **实验声明范围**：固定16次只验证材料定义窗口组合、单写/非材料边界、unified内容规则及“已激活冲突关系的后续组合结果可受普通表写入影响”。**不**验证组合表变化独立激活后继关系（AUD-249），**不**验证严格单变量表因果隔离（AUD-250：两表对照种子同时改变cell0与目标cell1），**不**解决顺序/重复/来源被集合压缩的问题（AUD-251），不证旧F/下游/自然。
- **AUD-252零转移核验**：脚本 [audit_aud252_reachability.py](audit_aud252_reachability.py)，结果 [aud252_reachability_result.json](aud252_reachability_result.json)，状态 `AUD252_NATIVE_LEGAL_PATH_UNREACHABLE`。256个4-trit字分类中81个三元操作字；合法live行92格置HOLE全部非法；7种子纯 `prepare` 输出均legal且live行无HOLE；三元材料写者仅WRITE_SELF（live self）与WRITE_CHILD（live或唯一PARENT归属pending，同actor同R0不能形成异值），ALLOC/HALT材料值均为HOLE=3；任何非三元材料冲突在表组合前整条拒绝；81个live三元表字×4索引均三元。故拒绝后重查表在本域恒三元，`_compose_ub1`非三元异常分支在冻结原生合法derive下不可达。边界：非原生人工状态/未来接口变更不在证明内；核验本身零机器转移，不是执行。
- **AUD-253**：执行器仅校验准入文件字段与40hex commit，不验证独立D来源；本轮审计未签发执行准入凭证，故保持待独立D精确版本准入+用户明确授权后再执行固定16次。

## 6. AUD-252独立复核、AUD-254边界与当前执行阻塞

- 独立审计复核AUD-252限定PASS：接受256字分类/state-legality/native-writer限定排除，不扩大为全状态空间或整机安全证明（AUD-254）；UB-1精确源码`6d29d53d…`、预注册`4842dbab…`、执行器`9de7d4a1…`未改。
- 独立审计记录固定16次（8候选+8legacy）科学准入意见LIMITED ACCEPTANCE；但明确“尚未向远端写入正式D准入凭证”“实际执行待远端独立D凭证及用户授权”。按AUD-235治理纠正，A不得自行转录D凭证；审计中的“用户执行授权可使用”只是建议模板，非用户本人明确授权。因此本轮BLOCKED：未生成D/user凭证、未运行执行器、零机器转移。
- 解除阻塞见裁决 [A_UB1_AUD254_ACCEPTANCE_AND_EXECUTION_BLOCKED.md](../../../decisions/A_UB1_AUD254_ACCEPTANCE_AND_EXECUTION_BLOCKED.md)；须独立D提交精确版本准入凭证+用户本人明确授权后，才执行固定16次一次。

## 7. 独立D准入/用户授权后固定16次实际计算（PASS_UB1_VALIDATION_16）

- 独立D审计提交 `c619d669c5799d3544a49a2588c23bc788919b09`、D准入凭证提交 `0040db9106e3b43bcad8c6bd17fc7c673264785b`（[D_ADMISSION_UB1_V1.json](D_ADMISSION_UB1_V1.json)）、用户授权凭证提交 `b6c140b31148c755b4615cd3d27827758e878328`（[USER_AUTHORIZATION_UB1_V1.json](USER_AUTHORIZATION_UB1_V1.json)）已入库并在本地完整依赖恢复后核对：候选源码`6d29d53d…`、预注册`4842dbab…`、执行器`9de7d4a1…`及冻结7源码/2 ROM哈希全部匹配。
- 原环境阻塞状态 [UB1_EXECUTION_STATUS.json](UB1_EXECUTION_STATUS.json)（SHA `8547f846…`，0/16）保持历史不可变；本地依赖齐备后按一次性授权调用执行器 **恰一次**，结果 [validation_16_result.json](validation_16_result.json) SHA256 `c1ddb0a4e77f6b2051efbbb5745e46f6e1866759280ed35042416923a30359bf`，`state=PASS_UB1_VALIDATION_16`、`executed=true`、`total_calls=16`、`calls_attempted=16`，11项checks全true，16事件全部COMMIT且16不同after身份。最终状态 [UB1_EXECUTION_FINAL_STATUS.json](UB1_EXECUTION_FINAL_STATUS.json) 记录one-shot已消耗、无重跑。
- 实际结果复核静态预测：
  - `S_table_new_value`：候选表字`[2,0,0,0]`解`{0,1}`→2，A.cell1 `0→2`，cost24545/credit28703；legacy冲突`[[0,10]]`全拒，cost24537/28711。
  - `S_table_control_slot1`：候选表字`[1,2,0,0]`→1，A.cell1 `2→1`，24545/28703；legacy冲突全拒24537/28711。
  - `S_table_set02_index1`：候选窗口基址4表字`[0,1,0,0]`索引1→1，A.cell4 `0→1`，24545/28703；legacy冲突`[[0,13]]`全拒。
  - `S_no_conflict_control`：候选/legacy均写A.cell1 `0→2`，cost17869/credit35379，无table lookup。
  - `S_nonmaterial_conflict_control`：R0非材料冲突`[[0,4]]`整组拒绝、committed0，cost17877/credit35371，与legacy一致。
  - `S_unified_content_rule`：unified内容窗口0形成唯一WRITE关系，写A.cell6 `0→2`，cost27085/credit26163，候选/legacy一致（兼容对照，非新能力）。
  - `S_table_update_chain`：step1候选C写A.cell0 `1→2`并解A.cell1 `{0,1}`→1（表字`[1,0,0,0]`），relation_changes含`[0,9]:1→2`与`[0,10]:0→1`，cost31213/credit22035；step2表字变`[2,1,0,0]`，同一冲突结果变2，A.cell1 `1→2`，cost31213/22035；legacy step1冲突拒A/B仅C写cell0，step2停滞cell1=0，cost31205/credit22043。实际验证了普通材料表写入改变下一拍已激活冲突的组合结果；**不**验证表变化独立激活（AUD249）、单变量隔离（AUD250）或顺序/重复/来源保留（AUD251）。
- 证据边界：固定16次有限工程实测，非自然/原始开局/一般定理，不证旧F完整保持、完整下游材料生产、D04完整成本或递归积累；候选精确版本未改，冻结基座/旧入口/GRANT/旧证据未改。后续独立事后D审计待；不重跑、不扩预算、不重跑CB-1/T8、不建UB-2/CB-2。

## 8. 事后独立审计（AUD-255—259）与综合II约束

- 接受事后独立审计LIMITED ACCEPTANCE并结项UB-1固定16次：AUD-255事件/身份/版本保持PASS；AUD-256材料定义组合及普通材料写入改变后继组合结果有限PASS；AUD-257历史反馈通过但机制形成/独立激活OPEN；AUD-258固定资源有限PASS；AUD-259治理限定PASS（执行器无独立持久化防重跑机制，已一次性消耗不再重跑）。
- 综合II约束（详见[A裁决](../../../decisions/A_UB1_POST_AUDIT_255_259_AND_SYNTHESIS_II.md)）：若材料条件影响组合输出，必须原生进入关系reads/reads∩delta/比较成本，否则只是主机端激活后查表；贡献顺序/重数/来源若可能影响后继须保留或证明等价，不能默认为set压缩；四格窗口/固定索引/92格/3槽是候选接口非基础公理；下一可反驳命题是“仅条件材料历史变化即可经同一原生激活律改变后继实际加工”，不通过增加表激活模块解决。零新转移、不建UB-2/CB-2、不重跑UB-1/T8。
