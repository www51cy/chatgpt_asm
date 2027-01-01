# U1H9 材料组织—执行资格—生命周期—持续生产耦合：候选 MLC-1 形式与一次固定矩阵实际结果

- 任务：`U1H9_MATERIAL_ORGANIZATION_LIFECYCLE_READER_AND_CONTINUOUS_PRODUCTION_COUPLING_CONSTRUCTION`
- 角色：B 形式/结构 + C/Codex 独立候选与固定输入有界实际构造（待 D 独立审计、A 裁决）
- 输入基座：`412ecd5fd978bd2f1b6a37e4a014b0a362ab98ed`
- 预注册单独提交（先于任何 U1H9 机器转移）：`2101b080bfc7b704c45b01340900f3abaf0f8bc1`
- 候选：`artifacts/U1H9_MATERIAL_ORGANIZATION_LIFECYCLE_READER_AND_CONTINUOUS_PRODUCTION_COUPLING_CONSTRUCTION/candidate/candidate_mlc1.py`
- 结果：`.../u1h9_result.json` SHA256 `16de0f99b9c8b3fa1712a449e1c56e915a797e2f1519453cafed0f7bee7ec6f8`
- ledger：`.../u1h9_events.jsonl.gz` SHA256 `b7f04f5ce9aaa4443699bbb0c515d3221040322f6c3f8d8b4a06b619bd68a867`
- 静态测试：`.../test_u1h9.py` 7/7 通过（只读执行结果/ledger/G1，不执行新转移）
- runner 原样状态：`U1H9_PREREGISTERED_MATRIX_NO_POSITIVE_CHAIN`；9 转移、无错误、baseline 与 G1 三条记录一致；`positive_chain_count=0`。本说明严格区分实际执行事实、正式预注册判据结果与实现/判据缺陷，不做事后修补或重跑。

## 1. 候选 MLC-1 定义（实际运行版本）

冻结第一轮 `prepare/差分激活/_compose_derived` 不变。第一轮 COMMIT 后：

1. 对所有 active actor/窗口比较 `X` 与 `rows1` 四格材料词，记录真实原始词变化（不限于两端 offered 关系）。
2. 仅对满足 `X[j,S]=2`、同次首轮 `rows1[j,S]=3` 且存在真实 raw word change 的 actor j 通用考虑资格化。构建资格解码状态仅将 `(j,S)` 置 2；对改变窗口调用冻结 `derive`。不按 UID/slot/地址/固定词白名单特设。
3. 新词关系准入要求：`derive` 非 None、`writes` 非空且含至少一个非 S 写出；派生 `word` 等于实际改变后的四格材料词；reads 来源只能是资格前置 `(j,S)=X[j,S]=2`、A1 写者提供的实际 `rows1` 值（绑定 A1 producer id）、或合法前像值；且 reads 至少包含一个普通材料字段（9≤field<101）、该字段被 A1 改变且 source 为 A1 producer。
4. 资格化时显式 supersede：该 actor 改变窗口的旧词 A1 关系，以及所有写 `(j,S)` 的 A1 accepted 关系（HALT 生命周期效果由新词资格化取代；精确记录 superseded relation/reasons/conflicts，不隐藏旧功能损失）；其余 A1 accepted 保留；加入新词关系；写通用生命周期 `(j,S)=2,(j,FAULT)=0`。若最终并集字段多值冲突或 `legal` 失败，则整笔回退到冻结第一轮结果（不产生部分状态）。
5. 诊断模式 `oldword_control`：资格解码 basis 中把改变词格还原为前像 X 作为材料反事实；不声称阳性。
6. 成本：`scan_cost=|active|×|windows|`；`attempt_cost=Σ(1+|reads| 或1)`；`lifecycle_cost=2×资格化actor数`；超 GRANT 抛错。实际执行成本结果被 ledger 记录。

## 2. 固定矩阵实际结果（FACT，9 次连续转移）

固定 `G1 idx=76`（tick41061 unified image base tick41062 cursor5 tape8），3 步 ticks41062–41064，arms baseline / candidate actual / oldword control。Baseline 逐字段匹配 G1 记录77/78/79。

### 2.1 Step0 tick41062：真实材料词变化获资格并实际生产（局部有限正事件）

- candidate actual：`raw_word_changes` actor1 window28 旧词 `[1,2,2,2]`（1222）→ 新词 `[1,0,2,2]`（1022，ZERO0）；A1 同次有 4 条 HALT 写 S=3（S1:1:0/28/72/80）以及 ZERO0@12、WRITE@32/56/76 等 8 条。
- 资格化结果：actor1 `rows1_S=3 → final_S=2`，`FAULT=0`；新词关系 `ZERO0@28` 被冻结 `derive` 派生并接受，writes `(1,2)=0`；读取改变材料 `[1,38]=0`（A1 producers `S1:1:32`,`S1:1:56`，均在最终 accepted 存活）；旧非 HALT 四条（ZERO0@12、WRITE@32/56/76）保留并写入最终 rows；旧四条 HALT 被精确 supersede（reasons 含 old_word_at_changed_window / S_lifecycle_superseded_by_requalification），冲突字段 `[1,4]` 记录。
- Baseline step0：同词变化与 4 HALT 均接受，最终 actor1 S=3；candidate final S=2 与之真实不同。C1 正式判据 **true**（真实材料词读取且有根生产）。
- 但成立范围有限：新关系写 `P0=0`，baseline 已有 ZERO0@12 写 P0=0；状态差异主要是生命周期 S=2 vs3；旧 HALT 生产后果（S=3）被取代，非完整旧功能保持。

### 2.2 Step1 tick41063：新词资格尝试与旧保留写冲突，原子回退

- candidate actual 在 step0 后 S=2 活跃；step1 raw word actor1 window0 `[1,2,2,2]→[0,2,2,2]`（0222，WRITE）出现。
- 资格尝试产生冻结关系 WRITE@0，写出 `(0,9)=1`，其 reads 含改变材料 `[1,9]=0`（A1 producers S1:1:20/56）等，attempt decision=true；但保留旧关系 WRITE@76 拟写 `(0,9)=0`，最终并集字段 `[0,9]` 多值冲突，候选按预注册规则原子回退到冻结第一轮结果：`mlc_new_accepted=[]`、`mlc_lifecycle_writes=[]`、最终 actor1 S=3、8 条首轮 accepted 生效；`mlc_status=QUALIFICATION_FALLBACK_CONFLICT_OR_ILLEGAL`。
- 这直接造成 C2 后续失效：step2 起始 `S_pre=3`，无新词变化，accepted 为空、write_count=0。连续生命期读者/后继生产未成立，C2 正式 **false**。这同时是真实的旧/新写资源竞争反证：新词关系与保留旧 WRITE@76 争 `[0,9]`，通用回退保住了旧函数但新机制不能继续，反之若替换旧写则旧功能损失；无通用版本化/协调规则时无法共同持续。

### 2.3 Step2 tick41064：无新词、无生产

candidate actual `mlc_status=NO_RAW_WORD_CHANGE`，pre_rel actor1 S=3，accepted=[]，无 writes；baseline 同 tick 有 10 条 accepted（含 LOAD@4 等）但 candidate 因前一步回退状态不同/停滞而无对应生产。C2 判据明确 false。

### 2.4 旧词诊断控制臂

oldword_control 每步 rows/accepted 与 baseline 逐字段相同；step0 raw change 存在但资格尝试派生回旧词 HALT（`word_not_actual_changed_material_word`），无资格/无新关系；step1 无 raw change（baseline 也 accepted 空）；step2 raw change 存在但 oldword 派生 None；无资格/新关系。C4 正式判据因 runner 要求**每步**都有 raw_word_changes，而 step1 baseline/control 本身无 raw change，导致 C4 正式 false；实际控制臂的对照含义（无新词解码→无资格/与 baseline 状态一致）成立，但预注册文字/判据实现过宽已按原样披露。

## 3. 正式判据结果与缺陷披露（不得事后修）

- C1 = **true**（step0 真实材料词读取+有根新关系生产）。
- C2 = **false（实质失败）**：step1 竞争回退使 actor S=3、step2 accepted/writes=0，未形成连续活跃读者与后继生产。
- C3 = **false（runner/记录 schema 缺陷）**：`c3_details` 中 kept_present/kept_writes/conflicts_recorded/kept_nonhalt_count>0 均 true，唯一失败是 runner 要求 `mlc_superseded` 每项含 `"note"`，候选把 note 写在 `mlc_conflicts`，`mlc_superseded` 只有 `producer_id/reasons/relation`；旧关系损失已显式记录，但形式判据按原样失败。
- C4 = **false（判据实现/文字过宽）**：runner 要求每步 raw_word_changes 非空；baseline/control step1 本身无 raw change，故失败；实际控制臂 rows/accepted 与 baseline 全同、无资格/新关系。
- `pre_registered_positive_chain=false`，状态 `U1H9_PREREGISTERED_MATRIX_NO_POSITIVE_CHAIN`；没有执行后改判据、改 runner/候选、扩窗或重跑。C3/C4 缺陷为下一轮构造/契约设计教训，不把 C1 局部事件冒充预注册阳性或完整能力。

## 4. 结构性结论与边界

- **实际新增有限局部证据**：step0 真正以机器材料词 `1222→1022`（ZERO0）获得通用条件资格化，actor S3→2、新词关系真实被冻结 derive 读取产生 P0=0，旧非 HALT 函数保留，旧 HALT 被精确 supersede 记录；相对基线 S=3 有实际生命周期状态差。不是视图公式、不是静态扫描、不是旧证据重放。
- **实质未闭合**：step1 新词关系写 `[0,9]=1` 与保留旧 WRITE@76 `[0,9]=0` 冲突，按通用规则原子回退后 actor 回到 halted、step2 无生产；因此未形成“持续活跃读者+后继生产”，也未实现旧/新功能共同持续发展。需要通用冲突/版本化/时序协调或最小组合变化，禁止固定旧优先/删除 HALT/保活特例/语法合法当功能。
- 范围：仅固定1合法起点×3臂×3步=9次工程转移；非自然/自然谱系/Stage9/10/M9/H2/D04；未重跑 U1H6/U1H7 矩阵、未把 U1H5 邻接候选当阳性；冻结基座、旧证据、A 文件未改；未触碰 `uh2_i08_v8_target_fixture_g8zr8pk8/`。待 D 独立审计与 A 裁决。
