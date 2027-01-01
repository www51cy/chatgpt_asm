# U1H10 预注册契约（持续输入下功能保持/再生与分阶段旧新生产继承）

- 任务 ID：`U1H12_CONSUMED_DEPENDENCY_RECURSIVE_MECHANISM_FORMATION_AND_PERSISTENT_REPRODUCTION_CONSTRUCTION`
- 角色：B/C/Codex（执行）；受 A 裁决 `decisions/A_U1H9_AUDIT_ADJUDICATION_CORRECTION_AND_U1H12_CONSUMED_DEPENDENCY_RECURSIVE_MECHANISM_FORMATION_AND_PERSISTENT_REPRODUCTION_CONSTRUCTION_TASK.md` 约束。
- 输入基座：`34042a63c8a2becf604f97a65b347c3570dbee64`（A 绑定 U1H10 后 HEAD）。
- 冻结机器：`bases/U1-R/` 只读；固定原档 `artifacts/U1_R_G1/world.jsonl.gz` 只读（SHA256 `4b938e583df5334783964badc241ccb0b234dada79842f7012c4936964fab04c`）。
- 预注册文件（本文件、`candidate/candidate_ord2.py`、`u1h10_runner.py`、`u1h10_pins.json`）必须先单独提交并推送；在该提交存在且 `U1H12_PREREG_COMMIT` 指向它之前，禁止任何 U1H10 机器转移。执行后禁止改契约/判据/参数/扩窗/隐藏重跑；错误或负结果按原样提交停回 A。

## 1. 固定有限矩阵

固定起点取已提交 G1 记录 `idx=44`（record tick 40965，profile `unified`，segment `store/writer/segments/000000696321-000000696592.jsonl.gz`，image base tick40966，cursor=5，tape 长8剩余3；固定合法状态/历史，非自然原始开局/自然谱系；不使用 U1H9 的 idx76 矩阵）。每臂3步（ticks40966,40967,40968），baseline 对应 G1 记录 `idx=45,46,47`：

1. `baseline_current`：冻结 `u1r.step`（G1 行为）。
2. `candidate_ord_actual`：独立候选 `U1-R-ORD-2`，mode=`actual`，record=True。
3. `candidate_ord_oldword_control`：同一候选 mode=`oldword_control`（诊断旧词解码反事实，不声称阳性）。
4. `candidate_ord_actual_record_false`：同一候选 mode=`actual`，`record=False` 状态对照（用于验证 `record=False` 与 True 后继状态一致）。

总调用数 `1 opening × 4 arms × 3 steps = 12`。baseline 3步须逐字段回核 G1 紧随记录（tick/before/after/status/accepted/offered/relation_changes/pre_rel/activation/conflict/cost）。

## 2. 候选唯一通用规则 `U1-R-ORD-2`

**U1H11 有序读-发布规则**：对最终并集同字段多值写，若全部写者形成单一有向 read-to-write 因果路径（每个后写 relation 在该字段的 stage1 读取来源正好是前写 producer 且读取值等于前写值、值变化、路径覆盖全部写者、单一终写者），则按生成次序允许该有序链并只提交路径终写者的唯一终值，旧值作为被新关系真实读取的中间版本记录在 `ord_ordered_chains`/proposed staged versions；无依赖独立竞争写或生命周期写冲突仍作为 unresolved conflict 原子回退。该规则优先探索单值寄存器先读中间再发布唯一终值，不新增存储格/永久多版本；四类端到端负控（循环互证、拒绝生产者悬空、同值异源、独立竞争写）经候选 `commit_probe` 完整事务探针实际拒绝/回退。

不改冻结 `bases/U1-R/`；候选不关闭宽字符输入、不保护指定窗口/材料格、不设 UID/slot/地址/词特例、不加跨拍私有版本存储或覆盖输入。规则：

1. **一阶冻结**：完全使用冻结 `prepare`、历史差分激活与 `_compose_derived` 得 `X,A1,rows1,status1,cost1`。
2. **原始材料词变化扫描**：每步全部 active actor/profile 窗口比较 `X` 与 `rows1` 的四格词，记录 `old_word→new_word` 与改变词格。
3. **通用资格候选**：仅对 `X[j,S]=2`、同次首轮 `rows1[j,S]=3` 且存在 raw word change 的 active actor j：资格解码 basis 仅恢复 `(j,S)=2`（控制模式额外把改变词格还原为 X），逐改变窗口调用冻结 `rel.derive`。新词关系须非 None、writes 非空且含非 S 写入、派生 word 等于实际新词；reads 来源只能是：
   - `(j,S)` 读值等于合法前像 `X[j,S]`（记 `qualification_preimage_S`）；
   - 其他字段属于 A1 写者字段时，读值等于 `rows1` 实际值并绑定全部 A1 写者 relation id（`stage1`）；
   - 否则等于合法前像（`pre`）。
   且至少一个 changed material read（9≤field<101、X≠rows1、由 A1 写者提供）。
4. **提案/提交严格分离与全局来源闭包**：
   - 提案记录 `ord_proposed`：raw changes、attempts、proposed qualifications/new relations/superseded ids/lifecycle writes、staged_versions（每个涉及字段列 old_versions/old_values、new_versions/new_values、old_new_value_conflict、read_by_proposed_new）。
   - 资格提案默认 supersede：改变窗口旧词 A1 关系 + 该 actor 所有写 `(j,S)` 的 A1 关系；保留其余 A1 关系。构造 kept stage1 与 stage2 新关系 entries，调用全局 `validate_global_sources`：检查**全部** entries 的 read_sources：
     * `pre`/`qualification_preimage_S` 值等于前像；stage>1 若字段属于 stage1 写字段而用 `pre` 则 `same_value_source_substitution` 拒绝；
     * `stage1` 来源的全部声明生产者必须在最终 entries 中存在（缺失= `dangling_producer`）、stage 小于消费者、writer 值匹配、生成图无环；全部节点必须从 preimage 根可达；任何 violation 失败。
   - 最终写并集（kept+new+lifecycle）任何字段多值冲突或 `legal` 失败或全局来源验证失败→整笔**原子回退冻结首轮**（`ord_committed.applied=false`，committed qualifications/new/superseded/lifecycle 均为空，fallback reason 记录原型；`ord_proposed` 保留提案但不计入提交；最终 S 与实际 rows 一致）。
   - 只有全部通过才 `applied=true`，提交 new accepted/lifecycle `(j,S)=2,(j,FAULT)=0`，保留旧关系，并记录 committed；不得把提案当资格步骤。
5. **record=False**：与 record=True 走同一 `_compute` 状态逻辑，仅返回/不返回 ledger；runner 第4臂验证每步 after/rows 与 record=True actual 一致。
6. **成本**：`scan_cost=|active|×|windows|`；`attempt_cost=Σ资格派生尝试(1+len(reads)或1)`；`closure_cost=Σ_{kept stage1+proposed stage2 entries}(1+len(reads)+len(writes))`（有提案时计）；`staged_cost=proposed_staged_versions字段数`；`lifecycle_cost=2×实际提交资格数`（回退为0）；`extra=五者之和`，`cost=cost1+extra`，超 GRANT 报错；全部工作显式计价。

## 3. 事前判据

- **C1a 提案局部材料词解码/读取证据**：actual 有 raw word change 且至少一条 attempt decision=true，记录实际新词、派生 kind/writes、changed material read sources。仅提案，不独立算能力。
- **C1 已提交新词关系真实生产**：actual 至少一条 `ord_committed.applied=true` 的 committed new_accepted 关系满足非空 writes（含非 S）、word 等于实际新词、changed material read sources 非空且全为普通材料字段、其全部声明生产者仍在最终 accepted 且 writes 在最终 rows 实际生效。
- **C2 持续输入下功能保持/再生+后继消费改变下一次生产**：在 C1 提交基础上，同一连续历史其后每一步 candidate actual `status=COMMIT`、accepted writes>0 且出现 committed qualification 或实际 successor 生产消费；必须跨输入改写仍有真实后继生产。仅主体存活/同值写不算。
- **C3 分阶段旧新版本继承与共同生产**：所有含 raw word change 或 committed 的步骤，`staged_versions` 含 old/new versions 与 old_new_value_conflict/read_by_proposed_new 记录；且至少一步 `applied=true` 同时有 committed new_accepted、旧版本被新关系读取的 old_versions、committed superseded/保留旧关系实际生产，旧新联合并有限后继；回退步骤必须标 applied=false/无 committed，不得以提案冒充。
- **C4 端到端闭包/负控/record_False/分账/成本**：候选 `validate_global_sources` 对构造循环互证、拒绝生产者悬空、同值异源三负控全部 `ok=false`（runner 记录）；record_false 臂每步 after/rows 与 actual 相同；每一事件提案/提交严格分离（applied=false 时 committed 各列表为空、committed.final_S 等于实际 rows S；applied=true 时状态一致）；成本公式逐项精确等于记录；C/Q 状态无错误改标。
- **C5 旧词诊断控制**：oldword_control 每一步 rows/accepted 等于 baseline，`applied=false`、committed new 为空；raw changes 记录与 actual 同拍一致（不要求每拍有变化）。

`pre_registered_positive_chain = C1 ∧ C2 ∧ C3 ∧ C4 ∧ C5`（C1a 仅报告提案证据，不单独构成阳性）。全真才有限工程阳性；否则按实记录阴性/错误，停回 A。即使阳性仅固定合法输入有限工程证据，不证明自然/Stage9/10/M9/H2/D04。

## 4. Fail-closed pins 与顺序

`u1h10_pins.json` 固定 G1 SHA、7冻结源 SHA、本契约/候选/runner SHA。runner 运行前须：`U1H12_PREREG_COMMIT` 为40位存在提交；预注册四文件相对该提交无差异；重算并等于 pins 声明的 G1/source/contract/candidate/runner 哈希；任失败立即退出不执行任何转移。只执行一次固定矩阵；结果/ledger/测试/数学/报告在预注册提交后的独立提交中提交；执行后禁止改契约/判据/参数/扩窗/重跑；错误/负结果原样停回 A。

## 5. 边界

仅固定已提交合法输入上的12次有限调用（9次记录演化+3次record=False状态对照）；无自然原始开局/自然谱系/云/无界搜索/新预算/READY/M9/H2/Stage9/10/D04；不重跑 U1H6/U1H7 矩阵、不把 U1H8 旧扫描/U1H5邻接/U1H9结果当新阳性、不扩旧样本、不重复 MAV-1/MLC-1 固定矩阵、不修执行器门禁、不抽象旧代数/合成/自然；不改冻结基座/旧证据/A 文件；未跟踪 `uh2_i08_v8_target_fixture_g8zr8pk8/` 不触碰不提交。

## U1H12 追加判据与消耗依赖规则

有序写依赖边仅使用冻结 derive 的 audit.consumed 真实消费字段；old_only 写前记录不得作为因果边。commit_probe 负控须包含 cycle、dangling、same_value、independent_competition 与 old_only_pseudo_dependency 五类且全部拒绝。C3 预注册为至少一步 applied 的有序发布含旧版本读/staged与committed记录，不要求所有原始词变化步骤均 applied；C5 要求 oldword_control rows/accepted 等于 baseline 且无 committed gain，同时逐拍报告 raw change 数量差异不要求相等。C6 机制再形成与持续再生产：须有已提交有序结果或机器新材料继续成为新加工机制条件并产生第二次有效生产及保持/再生；本固定3步窗口若不足须按事实阴性并给结构缺口，不伪称递归积累。整体阳性 = C1∧C2∧C3∧C4∧C5∧C6。
