# U1H9 材料组织—执行资格—生命周期—持续生产耦合：实际执行报告

- 任务：`U1H9_MATERIAL_ORGANIZATION_LIFECYCLE_READER_AND_CONTINUOUS_PRODUCTION_COUPLING_CONSTRUCTION`
- 角色：B 形式/结构 + C/Codex 独立候选与固定输入有界实际构造（待 D 独立审计、A 最终裁决）
- 输入基座：`412ecd5fd978bd2f1b6a37e4a014b0a362ab98ed`
- 预注册单独提交（先于执行）：`2101b080bfc7b704c45b01340900f3abaf0f8bc1`
- A 裁决：`decisions/A_U1H8_AUDIT_ADJUDICATION_CORRECTION_AND_U1H9_MATERIAL_ORGANIZATION_LIFECYCLE_READER_AND_CONTINUOUS_PRODUCTION_COUPLING_CONSTRUCTION_TASK.md`
- 执行类型：固定已提交 G1 `idx=76`（tick41061 unified image tick41062 cursor5 tape8）1起点×3臂×3步=9次连续工程转移；非自然/非合成/非旧代数/无预算/无 READY；执行一次，无重跑/无后改契约或判据。
- 交付：
  - `artifacts/U1H9_MATERIAL_ORGANIZATION_LIFECYCLE_READER_AND_CONTINUOUS_PRODUCTION_COUPLING_CONSTRUCTION/U1H9_PREREGISTRATION.md`
  - `.../candidate/candidate_mlc1.py`
  - `.../u1h9_runner.py`
  - `.../u1h9_pins.json`（SHA256 `62a739b4e1e7039c0e7a3d61a1e86ce827da286980ee6a0c3729ce1ad2c66d4a`）
  - `.../u1h9_result.json`（SHA256 `16de0f99b9c8b3fa1712a449e1c56e915a797e2f1519453cafed0f7bee7ec6f8`）
  - `.../u1h9_events.jsonl.gz`（SHA256 `b7f04f5ce9aaa4443699bbb0c515d3221040322f6c3f8d8b4a06b619bd68a867`）
  - `.../test_u1h9.py`（7/7 静态通过；只读结果/ledger/G1，不执行转移）
  - `mathematics/U1H9_MATERIAL_ORGANIZATION_LIFECYCLE_READER_AND_CONTINUOUS_PRODUCTION_COUPLING_CONSTRUCTION.md`
- runner 原样状态：`U1H9_PREREGISTERED_MATRIX_NO_POSITIVE_CHAIN`；`errors=[]`；`transitions=9`；`pins_ok=true`；baseline 3 步逐字段匹配 G1 记录77/78/79；`positive_chain_count=0`。

## 1. 本轮实际执行结果

候选 `U1-R-MLC-1`：冻结首轮后，仅对真实 raw material word change 且同次 S2→3 驻停的 active actor 通用做生命周期资格化：仅在资格解码状态恢复 `(j,S)=2`，用冻结 `derive` 读实际新词；有效新词关系须有非空非 S 写出、word 等于实际改变后四格词、changed material reads 有活跃 A1 生产者来源；资格化显式 supersede 旧词窗口关系与该 actor 的 S 写者（记录 exact conflicts），写通用 S=2/FAULT=0，其余旧关系保留；若并集冲突/非法则整笔原子回退冻结首轮。`oldword_control` 仅用于诊断旧词解码反事实。

- **step0 tick41062（局部真实新事件）**：candidate actual 观察到 actor1 window28 raw word `[1,2,2,2]`(1222)→`[1,0,2,2]`(1022 ZERO0)。资格化 actor1：`rows1_S=3 → final_S=2`、`FAULT=0`；接受新词冻结关系 `ZERO0@28` 写 `(1,2)=0`，reads 真实消费改变材料 `[1,38]=0`（生产者为最终保留的 A1 `S1:1:32`、`S1:1:56`）；保留旧非 HALT 四条（ZERO0@12、WRITE@32/56/76）并生效；supersede 旧四条 HALT（S1:1:0/28/72/80），精确记录 `old_word_at_changed_window`/`S_lifecycle_superseded_by_requalification` 与字段冲突 `[1,4]`；最终 actor1 S=2 而 baseline S=3。C1 正式 **true**。candidate step0 成本29786 vs baseline29754；新增成本显式计入 scan/attempt/lifecycle。旧 HALT 功能损失已公开记录，非完整旧功能保持；新写 P0=0 数值与既有 ZERO0@12 相同，主要状态差为生命周期 S=2 vs3。
- **step1 tick41063（真实冲突回退）**：candidate 从 S=2 活跃状态出发，出现 raw word actor1 window0 `[1,2,2,2]→[0,2,2,2]`(0222 WRITE)。资格尝试派生新关系 WRITE@0 写 `(0,9)=1`（reads 含 A1 改变材料 `[1,9]=0` 等）；但保留的旧关系 WRITE@76 写 `(0,9)=0`，最终联合写字段 `[0,9]` 多值冲突，候选按事前规则原子回退首轮：`mlc_status=QUALIFICATION_FALLBACK_CONFLICT_OR_ILLEGAL`、`mlc_new_accepted=[]`、`mlc_lifecycle_writes=[]`、最终 actor1 `S_after=3`、首轮 8 条 accepted 生效。step2 pre `S=3`，无新 raw change，`accepted=[]`、`write_count=0`、无后继生产。故连续活跃读者/后继生产未成立，C2 正式 **false（实质失败）**；同时也暴露通用组合冲突：新词生产与保留旧 WRITE@76 争同一字段，通用回退保旧但新机制停止，无版本化/时序/通用仲裁则不能共同持续。
- **step2 tick41064**：candidate `NO_RAW_WORD_CHANGE`，actor1 S=3 无 accepted；baseline 同拍 accepted10 条（旧轨迹），candidate 因 step1 回退与 S=3 无对应生产。
- **oldword_control**：三步 rows/accepted 与 baseline 逐字段相同；step0 raw change 存在但旧词派生 HALT 被拒（`word_not_actual_changed_material_word`）；step1 无 raw change；step2 raw change 存在但旧词派生 None；全程无资格/新关系。

## 2. 正式判据结果与原样披露的缺陷（未事后修改/重跑）

| 判据 | runner 结果 | 说明 |
|---|---|---|
| C1 材料词真实形成→有效新关系读取/生产 | **true** | step0 raw word 1222→1022 ZERO0，新关系写 P0=0，changed material read `[1,38]=0` 来自最终保留的 A1 生产者 S1:1:32/56，writes 在最终 rows 生效 |
| C2 生命周期资格持续/后继生产 | **false（实质）** | step0 资格后 step1 冲突回退致 S_after=3；step2 S_pre=3、accepted=[]、write_count=0 |
| C3 旧/新原子提交与显式冲突 | **false（runner/记录 schema 缺陷）** | kept_present/kept_writes/conflicts_recorded/kept_nonhalt_count>0 均 true；唯一失败是 runner 要求 `mlc_superseded` 每项含 `note`，候选将 note 放 `mlc_conflicts`，superseded 只含 producer_id/reasons/relation；旧关系/损失已记录，按原样保留 formal false |
| C4 旧词材料反事实控制 | **false（判据/文字过宽）** | runner 要求每一步 raw_word_changes 非空；baseline/control step1 本身 accepted=[] 无 raw change，故失败；控制臂三步 rows/accepted 与 baseline 全同且无资格/新关系，诊断含义成立但正式判据按原样 false |

`pre_registered_positive_chain=false`，无重跑/无修改契约/候选/runner/判据；上述 C3/C4 为本轮实现与预注册文字缺陷，不修饰为阳性；C2 为真实科学失败。

## 3. 结论与边界

- 本轮实际连续执行了9次固定输入工程转移：在 step0 得到真实的“机器材料词改变→通用资格化生命周期 S2→2→冻结 derive真实读取新词 ZERO0 写 P0=0、旧非 HALT 函数保留、旧 HALT 精确记录被取代”的有限局部证据；不是静态扫描/视图映射/语法合法冒充执行。但 step1 新词写与保留旧写冲突导致原子回退、actor 重新 S=3，step2 无生产，未形成持续活跃读者/后继生产，也未实现旧/新功能共同持续发展。故不能宣称 U1H9 新机器能力成立；无自然/Stage9/10/M9/H2/D04。
- 结构断点：单一通用对称回退在无版本化/时序/仲裁时无法同时保留旧写 `(0,9)=0` 与新词生产 `(0,9)=1`，导致新词生命周期资格无法跨拍持续；后续需通用组合规律而非删除 HALT/固定旧优先/保活特例/专用 UID-地址/语法合法当功能。
- 未修改冻结 `bases/U1-R/`、旧证据、A 文件；未重跑 U1H6/U1H7 矩阵、未把 U1H8 旧扫描/U1H5 邻接 SEAL/LOAD 当阳性、未扩 U1H5/U1H6 样本、未触碰 `uh2_i08_v8_target_fixture_g8zr8pk8/`。7/7 静态测试通过；待 D 独立审计与 A 最终裁决。
