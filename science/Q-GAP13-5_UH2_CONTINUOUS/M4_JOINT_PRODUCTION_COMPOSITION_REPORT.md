# M4 机器构造与零原生评估报告：联合提交所有权、无人工干预多机制共存与运行时功能重组

- 日期：2026-12-31
- 角色：B/C/Codex 联合工程成果（候选/评估/测试/数学约束）；独立 D 审计与 A 最终裁决尚未进行
- 输入提交：`cc453fd2d675de3df8cf0f6a8f7e7e5f8a7061db`
- 任务：`M4_JOINT_COMMITTED_PRODUCTION_COMPOSITION_AND_UNSUPERVISED_MECHANISM_COEXISTENCE`
- 状态：**候选工程评估完成（M4_JOINT_COMPOSITION_PASS）；待 D 独立审计/A 裁决；零新自然运行，无 READY_TO_RUN，Stage 9/10 未过**
- 交付：
  - 合同 [M4_CANDIDATE_CONTRACT.md](../../artifacts/M4_JOINT_PRODUCTION_COMPOSITION/M4_CANDIDATE_CONTRACT.md)
  - 数学 [M4_JOINT_COMMIT_OWNERSHIP_AND_RUNTIME_RECOMBINATION.md](../../mathematics/M4_JOINT_COMMIT_OWNERSHIP_AND_RUNTIME_RECOMBINATION.md)
  - 候选源码 `artifacts/M4_JOINT_PRODUCTION_COMPOSITION/m4_candidate.py` SHA256 `06cfcbd33fa54ebd7012b0973ae8b811f62d4bb245e91f3a19be0b5ca6c7117b`
  - 评估 `evaluate_m4_candidate.py` SHA256 `fd06cf7f2cdb2b88d41e5d66e3a613194478ce551e98fd4da020bed358e26d6b`
  - 测试 `test_m4_candidate.py` SHA256 `902a0bb55dbee033735c53a68a4b6a6a8c346c8c3cb48debef7b15f8bc8a38a3`
  - 结果 `m4_capability_result.json` SHA256 `1e49cf050cc607b8a465de064bc8829bb3d2bed2990683d8153c2427fd880ce5`

## 1. §58 五问回复

1. **为何产生 M4**：D M3 独立审计确认 active 320 旧档案精确保持与 27 非复制固定算子形成是有限工程资产，但普通第2/3拍 A(Y)+B(Z) 27/27 公共输出冲突、需研究者手动清零 A token 后 B 才生产；D 9 个真实旧 WRITE/首填控制中 6/9 最终提交值被后置 M3 层覆盖；原形成拍旧 accepted/firstfill=0；T 固定常量输出非运行时功能；签名阶段不逐单位执行，无效签名 B 仍可生产反馈；成本抽象。根因是两套生产没有联合提交/所有权/组合关系。
2. **继承什么**：冻结 U1-R 真实转移/旧观察/旧历史与320 archive；M3 320 active 回归工程目标、非复制形成/公共消费/反馈与工程修复；D M3 两阻断反例（27普通冲突、9旧写覆盖）及无效签名/成本/中间账本边界；M2 公共材料/空白形成/729跨单位；M1/R1-R22 反证与 D04/Stage 边界。
3. **新问题**：如何在同一 active 合法状态中让旧真实已提交写保持到最终，并让多个不同加工单位无需人工关源同时真实提交、由实际公共材料组合形成新功能，而且新功能受运行时输入/材料条件驱动而非固定常量。
4. **能力增量**：M4 候选固定域实现 320/320旧档案精确；D 9/9旧真实写/首填端到端保持且候选同拍也提交；27/27源普通第2/3拍 A+B→A+B+C 无冲突同时生产反馈；token/旧公共材料变化使输出3种；两通道组合驱动 C；无效签名不执行；全成本项明确。阳性支持继续独立审计该联合组合候选，不等于自然准入。
5. **失败如何修正**：若 D/A 证明材料差保护不足、冻结旧提交后追加不构成联合组合、独立通道仅并排无整体组织/来源转换、固定算子不构成功能重组或成本/签名边界不成立，应降级/记 NEGATIVE 并停止扩容调参，保留反例；固定有限域结果不外推一般不可能或 Stage 9/10。

## 2. 实测结果（FACT，来自已提交评估 JSON）

命令 `python3 -I artifacts/M4_JOINT_PRODUCTION_COMPOSITION/evaluate_m4_candidate.py`；测试 `python3 -I artifacts/M4_JOINT_PRODUCTION_COMPOSITION/test_m4_candidate.py` 输出 `M4_TESTS_PASS`；**18/18 门通过**，`status=M4_JOINT_COMPOSITION_PASS`。

### 2.1 旧档案 active 精确继承（保留 M3 有限资产）
- `artifacts/U1_R_G1/world.jsonl.gz` SHA256 `4b938e58…`、解压 SHA256 `519b0ad2…` 经 SHA256SUMS 认证，40窗320前像。
- M4 active record=True：320/320合法，320/320 digest 与旧后像一致，320/320 旧观察规范相等（完整旧输入/AGE/GATE/关系/账本返回），H/credit 320/320相等；trigger命中0/320；record=False 320/320状态/credit/no obs一致。
- 无兼容关闭开关；每个 active step 实际调用冻结 `u1r.step/advance_state`，如实报告，不称 native=0。

### 2.2 D 9 旧真实已提交写/首填保持并同拍联合提交
- 复现 D 相同合法旧 writer 夹具形状（compat parent真实 WRITE到 row1材料80/81/82，值0/1/2，旧 `u1r.step` 真实接受关系+首填）：
  - 9/9 旧 accepted 关系存在、旧首填逐项保持；9/9 最终提交材料值等于旧阶段值（0/1/2），所有旧 accepted 材料字段最终值匹配；
  - 合并 commit 记录 `old_protected_material_cells`、`old_accepted_write_fields_end_to_end_preserved=true`、`old_firstfill_end_to_end_preserved=true`、`unified_final_material_delta` owner=`old_protected`；
  - 候选同时在该拍实际提交到未保护产品通道/形成 B（9/9 `candidate_writes_present`），旧公共格不变；
  - 旧写值0/1/2 通过 `runtime_ctx` 改变候选 A 输出3种映射 `{[1,2,0],[2,1,1],[0,0,2]}`：旧生产结果成为新加工运行时条件，不是被丢弃后伪造旧账本。
- 旧观察中间 `after` digest 与最终 `commit.final_digest` 分开记录；中间 digest 不冒充最终；最终 delta owner明确。
- 若旧真实 WRITE 目标改为候选通道 PRODUCT_A 格60（所有权冲突控制）：旧值0保持、候选通道被阻断不写、A token保持1、记录 `M4_OWNERSHIP_BLOCK`，无覆盖。

### 2.3 无人工干预普通多机制共存（直接回应 D 27 冲突）
- 首态仅源 A（base0），B(base8)/C(base16)空白、产品通道全空；普通 `step()`：
  - 步1：A 生产 `proc(Y,ctx)=(2,1,1)`到产品A通道；B 从实际产品A材料形成新映射 `(2,2,0)`（≠源 map、P词非源、F动态签名）；A 经公共通道反馈恢复 token；成本21；旧观察完整返回。
  - 步2（未人工关源、未覆盖）：A 与 B **同时**生产（base `[0,8]`，各自通道 `[2,1,1]` 与 `[0,1,0]`），A、B 同时反馈恢复；C 由实际产品A/B双通道 `combine` 形成新映射 `(0,2,1)`（与A/B映射均不同）；0冲突/所有权事件；成本27。
  - 步3（未干预）：A、B、C **三者同时**生产（base `[0,8,16]`，输出 `[2,1,1],[0,1,0],[1,1,1]`）并三者反馈恢复；0冲突；成本29。
- 27 个实际源 P payload 全量：27/27 步1形成B且 B map≠源 map；27/27 步2 A+B生产、A+B反馈、C组合；27/27 步3 A+B+C生产且三反馈；普通事件冲突数总计0；无须研究者清零任何 token。此直接对照 D M3 27/27普通第2/3拍冲突失败。

### 2.4 运行时功能性与组合/公共材料因果
- 同一初态不同外部合法 token 0/1/2：ctx=0/1/2，A 输出映射3种、形成 B 映射3种。
- 旧公共材料输入 `(0/1/2,HOLE,HOLE)`：ctx 3种、A 输出3种，且旧公共材料格三例全部保持不变（候选不写80..82）。
- D9 旧写值0/1/2：旧写保留同时候选输出3种（见2.2）。
- 组合因果：反事实覆盖产品B通道为 `(0,0,0)` 后，C 形成映射从基线 `(0,2,1)` 变为 `(0,1,1)`，证明组合读实际公共材料；覆盖产品A通道后 A 反馈 mismatch/token0，同时 B 仍由实际覆盖材料形成对应 propagate(0,0,0) 映射。
- 逐单位签名强制：D 同款无效签名 B（P `(1,2,2,0)`, F `(1,0,0,0)` 错误签名）存在于源 A 触发状态时，B 不生产、不反馈、产品B通道保持 HOLE，记录 `M4_INVALID_SIGNATURE_REJECT`；修复 M3 仅存在性触发不一致。
- 反馈阻断 base0：A 产生产品但 token0不恢复、B恢复；单键 `with_material_cell(0,1)` 仅1格差、H/credit不变、合法；下一普通步 A 再次生产并反馈恢复。形成阻断 base16：C保持空白，A/B仍普通生产；形成阻断记录。
- 下一冻结历史差分：M4步1最终改变的12个材料格（[5,8..15,60..62]）全部出现在下一冻结 `u1r.step` 的 observation delta 中；候选提交进入旧状态差分，不是仅观察旁路。

### 2.5 工程/成本/观察/身份
- 成本项明确：`scan=3, ownership_check=3, clear=3, producer, formation, feedback, conflict, commit=2`；步1/2/3总成本21/27/29，credit 差额逐拍精确等于总成本；旧冻结阶段信用刷新不改。默认 archive 最小 legacy 继承 credit=14610 >默认成本，默认拒绝不可达；`_charge_credit` 边界正确，临时合成高成本压力 record True/False 对称抛 `M4 credit insufficient`（合成测试非真实耗尽）。
- record True/False inner digest/材料/H/credit/checkpoint相等；record=False无事件、无观察。
- checkpoint 绑定候选源码 SHA、冻结7源文件+sha48/microprogram pins、结构/成本/law、inner U1-R-G1 checkpoint；outer hash/structure/core pins/候选源 hash 篡改均拒绝。
- 单键 X-only H/credit保持；结构/合法状态经冻结 `st.legal`；无侧表/无隐藏输入/无预置目标。

## 3. 边界、NEGATIVE 风险与待独立审计

- **旧写保护范围**：protected 由初始与冻结后继材料值差确定；D 9 控制均为 HOLE→三态变化全覆盖，但若旧 accepted 写回与初始相同的同值，该格不在 protected，未一般保护；不宣称所有旧写类型闭合。
- **提交结构**：M4 先执行完整冻结旧转移作为旧提交，再在不相交未保护格追加候选提交；最终状态、旧值保持、统一 commit ledger、下一冻结 delta 已对账，但不是重写冻结关系组合器为单次形式化同事务；旧观察 `after` 明确标为中间冻结阶段 digest，非最终 digest。独立 D/A 若判定这仍属后置层不满足“联合提交”必要形式，应记 NEGATIVE/边界。
- **组织强度**：三固定角色/三固定产品通道（均在既有92格内，无新增状态容量）让不同单位并排真实提交，C组合两通道结果；仍属研究者设计固定算子与固定小域，不是学习获得元律、任意组织或来源自主转换；未证明动态所有权/路由/自形成新通道。
- **签名**：签名词仍9种/27映射，P词唯一编码映射；资格由 P完整性+签名共同判定，签名不是唯一映射身份。
- **成本**：成本为抽象分项（覆盖扫描/所有权/清空/生产/形成/反馈/冲突/提交），非 D04 微动作真实成本；D04 未过。
- **自然/阶段**：零新自然运行、无 READY、旧预算未重用、冻结基座/证据/CURRENT/HANDOFF/manifest 未改；Stage 9/10 未过。本结果仅有限固定夹具与旧档案，待独立 D 审计绑定提交后 A 最终裁决。
