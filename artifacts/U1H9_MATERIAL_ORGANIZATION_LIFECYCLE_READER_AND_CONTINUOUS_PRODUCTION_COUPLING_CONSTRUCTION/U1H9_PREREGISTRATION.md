# U1H9 预注册契约（材料组织—执行资格—生命周期—持续生产耦合）

- 任务 ID：`U1H9_MATERIAL_ORGANIZATION_LIFECYCLE_READER_AND_CONTINUOUS_PRODUCTION_COUPLING_CONSTRUCTION`
- 角色：B/C/Codex（执行）；受 A 裁决 `decisions/A_U1H8_AUDIT_ADJUDICATION_CORRECTION_AND_U1H9_MATERIAL_ORGANIZATION_LIFECYCLE_READER_AND_CONTINUOUS_PRODUCTION_COUPLING_CONSTRUCTION_TASK.md` 约束。
- 输入基座：`412ecd5fd978bd2f1b6a37e4a014b0a362ab98ed`（A 绑定 U1H9 后 HEAD）。
- 冻结机器：`bases/U1-R/` 只读；固定原档 `artifacts/U1_R_G1/world.jsonl.gz` 只读（SHA256 `4b938e583df5334783964badc241ccb0b234dada79842f7012c4936964fab04c`）。
- 预注册文件（本文件、`candidate/candidate_mlc1.py`、`u1h9_runner.py`、`u1h9_pins.json`）必须先单独提交并推送；在该提交存在且 `U1H9_PREREG_COMMIT` 指向它之前，禁止任何 U1H9 机器转移。执行后禁止改契约/判据/参数/扩窗/隐藏重跑；错误或负结果按原样提交停回 A。

## 1. 固定有限矩阵

固定起点仅取已提交 G1 记录 `idx=76`（record tick 41061，profile `unified`，segment `store/writer/segments/000000697953-000000698224.jsonl.gz`，image base tick 41062，cursor=5，tape 长8，剩余3个符号；固定合法状态与历史，绝非自然原始开局/自然谱系）。每臂运行 3 步（ticks 41062,41063,41064），基线事件对应 G1 记录 `idx=77,78,79`：

1. `baseline_current`：冻结 `u1r.step`（G1 行为）。
2. `candidate_mlc_actual`：独立候选 `U1-R-MLC-1`，mode=`actual`。
3. `candidate_mlc_oldword_control`：同一候选，mode=`oldword_control`（仅在资格解码临时 basis 中把已改变词格还原为前像 X 作为诊断材料反事实；不是阳性臂，不改变冻结基座）。

总工程转移数固定 `1 opening × 3 arms × 3 steps = 9`。baseline 臂须逐字段回核 G1 紧随 3 条记录（tick/before/after/status/accepted/offered/relation_changes/pre_rel/activation/conflict/cost）。

## 2. 候选唯一通用规则 `U1-R-MLC-1`

不改冻结 `bases/U1-R/`；候选模块仅实现通用材料词—生命周期耦合规则：

1. **一阶冻结**：完全使用冻结 `prepare`、历史差分激活与 `_compose_derived` 得 `X, A1, rows1, status1, cost1`。
2. **真实原始词变化扫描**：对每步所有 active slot、profile 全部窗口比较 `X` 与 `rows1` 的四格材料词；记录 `old_word→new_word` 及改变词格（原始材料词变化，不限于两端 offered 关系）。
3. **通用资格候选条件**：只对满足 `X[j,S]==2` 且同次首轮 `rows1[j,S]==3`（被接受写驻停）的 active actor j，且存在真实 raw word change 窗口的 actor，构建资格解码 basis：仅将 `(j,S)` 置 2（其余保持 rows1；`oldword_control` 模式额外把该窗口改变词格还原为 X 值作为诊断对照），逐改变窗口调用冻结 `rel.derive(qrows, j,k,t,occ,active)`。不按 UID/window/地址/固定词白名单特设。
4. **二阶关系准入**：要求冻结派生结果非 None、`writes` 非空且含至少一个非 `(j,S)` 的写出字段（防止仅生命周期自循环）；`r2.word` 必须等于该窗口实际新四格词 `new_word`；所有 reads 来源必须是：
   - `(j,S)` 读值等于合法前像 `X[j,S]=2`（明确记为 `qualification_preimage_S`，这是候选通用生命周期前置条件，不是 stage1 A1 写者）；
   - 其他字段若属于 A1 写者字段，读值必须等于 `rows1` 实际值且绑定全部 A1 写者 relation id；
   - 否则必须等于合法前像 `X` 值；禁止悬空/值不匹配。
   且 reads 至少含一个由 A1 改变的材料字段（`9≤field<101`、`X` 与 `rows1` 值不同、有 A1 写者）；源生产者须在将保留的 A1 accepted 中存活。
5. **资格化与显式冲突**：若某 actor 有有效新词关系，则通用地 supersede（精确记录原因与旧关系）：
   - 该 actor 在改变窗口上的旧词 A1 关系；
   - 该 actor 所有写入 `(j,S)` 的 A1 accepted 关系（HALT 生命周期效果被新词资格化取代，记录 exact conflict/supersede，不隐藏旧功能损失）；
   保留其余 A1 accepted 旧关系；加入新词关系；对资格化 actor 写入通用生命周期 `(j,S)=2,(j,FAULT)=0`。若最终写值并集出现任何字段多值冲突或 `legal` 失败，则整笔资格化回退至冻结第一轮 `rows1/A1`（原子回退，不留下部分状态）；不删除 HALT 规则，不无条件保活不满足条件的个体。
6. **成本**：`scan_cost=|active|×|windows|`；`attempt_cost=Σ_{资格派生尝试}(1+|reads(r)|或1)`；`lifecycle_cost=2×资格化actor数`（每个写 S 与 FAULT 两字段）；`extra_cost=scan_cost+attempt_cost+lifecycle_cost`；`cost=cost1+extra_cost`，超 GRANT 按错误记录；不把未计扫描与尝试当免费。

## 3. 事前判据

对固定起点计算以下合取，禁止事后修改：

- **C1 材料词真实形成→有效新关系读取/生产**：actual 存在至少一个实际 raw word change 步骤；每个被接受新词关系 `mlc_new_accepted` 都有非空 writes、词等于实际改变后的四格词，其 `changed_material_read_sources` 非空且全为普通材料字段（9≤field<101）并绑定在最终 accepted 中存活的 A1 生产者；其 writes 在最终 rows 实际生效；新关系不得仅为 S 写。
- **C2 生命周期资格持续/后继生产**：存在至少一个 `mlc_qualifications` 步骤（资格后 actor `S=2, FAULT=0`）；该步骤之后同一连续历史的每一步 candidate actual 均 `status=COMMIT`、至少有非空 writes 的 accepted 关系，且资格化 actor 在后续 `pre_rel` 中保持 `S=2`（真实活跃读者/后继生产，非仅同拍 accepted）。
- **C3 旧/新原子提交与显式冲突**：资格步骤中记录完整 superseded 列表/冲突；所有未被 supersede 的 A1 accepted 关系仍出现在最终 accepted，其 writes 仍在最终 rows；至少保留一条旧非 HALT 函数；若旧 HALT/S 或旧词被 supersede，必须精确记录（不宣称完整旧功能保持，记录实际旧功能损失）；资格步骤最终 rows 与 `accepted` 与 ledger 一致。
- **C4 旧词材料反事实控制**：控制臂每步记录 raw word changes，但 `mlc_qualifications`/`mlc_new_accepted` 为空、accepted 与 rows 均等于 baseline 同 tick（只允许成本差异，不得把诊断 basis 当阳性）。

`pre_registered_positive_chain = C1 ∧ C2 ∧ C3 ∧ C4`。只有全真才标有限工程阳性；否则按实记录阴性/错误，停回 A。即使阳性也只证明固定合法输入上的有限工程构造，不证明自然原始开局、自然谱系、M9/H2、Stage9/10 或 D04。

## 4. Fail-closed pins 与顺序

`u1h9_pins.json` 固定 G1 SHA、7 个冻结源文件 SHA、本契约/候选/runner SHA。runner 运行前必须：

1. `U1H9_PREREG_COMMIT` 为 40 位存在提交；
2. 预注册四文件相对该提交无差异（`git diff --quiet`）；
3. 重新计算并等于 pins 声明的 G1/source/contract/candidate/runner 期望哈希；
4. 任一失败立即退出，不执行任何转移。

只执行一次固定矩阵；结果/ledger/测试/数学/报告在预注册提交后的独立提交中提交。执行后禁止改契约/判据/参数/扩窗/重跑；错误/负结果原样停回 A。

## 5. 边界

仅固定已提交合法输入上的 9 次有限工程转移；无自然原始开局/自然谱系/云/无界搜索/新预算/READY/M9/H2/Stage9/10/D04；不重跑 U1H6/U1H7 矩阵、不把 U1H8 旧扫描或 U1H5 邻接 SEAL/LOAD 当阳性、不扩 U1H5/U1H6 样本、不重复 MAV-1、不修执行器门禁、不使用抽象旧代数/合成夹具/自然运行替代；不改冻结基座/旧证据/A 文件；未跟踪 `uh2_i08_v8_target_fixture_g8zr8pk8/` 不触碰不提交。
