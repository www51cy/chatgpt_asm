# A · Q-GAP13-5 AUD-633—638处置、产品使能显式检查与形成/激活极小性分离（零转移）

- 角色：A；基线 HEAD `7650f5a3`（D审计提交；受审提交 `0d67ceeb`）。
- 输入：[D审计AUD-633—638](../science/Q-GAP13-5_UH2_CONTINUOUS/PRODUCT_ENABLING_AUDIT.md)、[产品使能分析v2](../science/Q-GAP13-5_UH2_CONTINUOUS/existing_product_enabling_analysis.json)（SHA256 `52ef1510…`）。
- 结论：**接受AUD-633—638 LIMITED ACCEPTANCE；确认第二端点delta空/{15}/{15}/空、cost40709/40696/40696/40709、cursor=tape=3；pre_rel重跑物理未解/arg7 gate事件区分。修连续enables=false identity/context-only true、固定accepted写15=2(0→2)、US1目标15检查、wide跨拍UNKNOWN非false、after/before链接与无中间物理。新增条件激活极小性：fixed三支持{9,12}，空0/{9}3/{12}3/双3→支持冗余；continuous{11}空0/{11}3；材料形成独立：恢复field9→op8不支持、恢复field12→even child WRITE CHILD0；两材料改变对精确保留self WRITE arg1必要而激活支持冗余。因果依赖模型分形成/激活/选中上下文/提交效应。无补依赖耗尽后证据非不可能；无新运行/预算/网格/目标；GAP13/共同Φ OPEN。**

## 一、AUD-633—635更正

- **AUD-633**：接受费用/support与距离修正；pre_rel当pre-step重跑物理仍为未解假设（baseline匹配archive）；arg7第二阶段gate事件`[0,46,0,0]`确认事件区分即使值不改。
- **AUD-634**：D独立1224第二端点row/history比较：第二次后剩余delta空、`{(0,15)}`、`{(0,15)}`、空；成本40709、40696、40696、40709；cursor=tape=3；无第三物理step；本分析记录一致。
- **AUD-635**：归档fixed/continuous after/before链接匹配；首拍实际改变正好下一delta；无中间input/gate/release；第二拍改变分别field15 0→2（fixed）与field12 0→2（continuous）；三关系全accepted。
  - continuous两拍offered edge身份相同（actor/address/kind/writes），改变的是资格/上下文；原`enables_different_productive_relation=true`若指身份误导，已改`identity=false`、`changes_eligibility_or_context_only=true`，上下文输出效应另列true。

## 二、条件激活极小性与材料形成分离（AUD-636落实）

- **固定链call1支持极小性**：三关系effective support均`{9,12}`；delta子集测试：空→激活0；`{9}`→3；`{12}`→3；`{9,12}`→3。两历史产品联合观测但任一单独delta在材料固定时已足够→激活支持冗余。
- **连续链call1**：三关系支持均`{11}`；空→0；`{11}`→3→固定上下文中唯一历史差必要且充分。
- 以上为历史归一化数学，不是移除材料产品或实际写者干预。
- **材料形成分离（fixed word）**：
  - 当前`[0,2,0,1]`：op2 WRITE arg1 self；
  - 仅恢复field9到旧值2→`[2,2,0,1]`：op8 UNSUPPORTED；
  - 仅恢复field12到旧值0→`[0,2,0,0]`：op2 WRITE arg0 even child，CHILD=0 child-unavailable；
  - 因此两材料改变对精确self WRITE arg1必要，而激活历史支持冗余。
  - 区分：材料形成、激活、选中上下文、提交效应；不可由激活冗余推断材料改变非必要。

## 三、显式检查与因果依赖模型（AUD-637落实）

- 修既有使能脚本显式检查：
  - fixed：after==before、无中间input/gate/age、accepted actor0 addr0存在、写`[0,15]=2`、实际提交改变pre0→2；
  - continuous：offered身份相同、accepted3、实际changed写字段12 0→2；
  - US1：both target `[0,15] 0→2`为true，onlyB/onlyC relation_changes空→单贡献不足；
  - wide：跨拍补依赖改`UNKNOWN/NOT_OBSERVED`（无后续同事件调用，缺席非不可能）。
- 无耗尽后再补依赖的归档证据，不是结构不可能；因果依赖模型分形成/激活/选中上下文/提交效应，分别干预，不混同单一干预。
- 无新机器运行/预算/网格/预装目标；GAP-13/U10/共同Φ OPEN；MAP无节点边变化，9b/10未通过。

## 四、裁决与下一步

- 接受AUD-633—638；完成产品使能显式检查/条件激活极小性/材料形成分离/因果模型综合；不建UH-3/新候选源码、不申请或消耗预算、不重跑、不改冻结/旧入口/GRANT/旧证据。
- 下一步（零转移）：可基于形成/激活/上下文/提交四层因果模型，在既有fixed/continuous/US1或允许物理源上构造更精确的使能条件或有界障碍；不机械重复奇偶/词普查、不自动运行；任何实际候选/实验须新预注册+独立D准入+用户明确授权。


## 后续更正（AUD-639—644，2026-12-25）

- 固定变化谓词收紧为显式存在/值/pre/accepted/新offer/链接/phase provenance/独立阶段；连续真值改由结构与读值差推导；child不可用由CHILD=0 resolve None推导；支持子集改独立eff/delta并对子集运行纯阶段模型；US1单贡献改target15特异；四层模型改可执行结果；完成3×2条件矩阵与归档四调用全匹配。详见 [AUD-639—644](A_UH2_AUD639_644_FOUR_LAYER_EXECUTABLE_AND_CONDITIONAL_GRID.md)。
