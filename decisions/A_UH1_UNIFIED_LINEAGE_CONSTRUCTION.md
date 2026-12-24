# A · Q-GAP13-5 UH-1 统一历史/条件/材料律候选实际构造（零转移）

- 角色：A（科研经理）；基线 HEAD `3221d52f6e0be30a9832bbcf5c76880540130dd3`。
- 输入：AUD-304—308（UR-1负资产结项；AUD306区分有限状态Q与初始预装R0；AUD307不缩小为规则装配；AUD308不预先固定规则槽；从既有U1-R资产生长统一构造）。
- 结论：**交付同U1-R状态lineage新版本化候选U1-R-UH-1及5步零转移预注册，不再建立新符号解释器。接受AUD305表述纠正：UR-1此前零执行，所谓预装释放均为源码分析/静态预测结论而非实验结果；UR-1 RESULT顶部状态已显式标为WITHDRAWN（历史说明保留）。**

## 一、AUD-304—308落实

- AUD304/305：UR1源码/预注册/执行器保持；撤回状态保留；明确所有UR1行为结论均为源码+静态分析，没有实际执行。RESULT顶部标注撤回状态。
- AUD306：目标不是突破有限合法状态Q，而是检查规则/组织是否属于Q但不在初始完整预装集合R0；UH-1沿用既有U1-R状态/derive，不嵌套完整目标规则；`S_uh_rule_chain`目标规则window0由普通B/C写cell0/cell3从无效word装配形成，非初始完整规则。
- AUD307：UH-1不是只做规则装配：它在同一u1r状态转移中同时纳入历史差异保留/读取清除、材料表条件组合、普通材料规则形成与后继加工，作为整合三/四类证据的初版统一候选；不宣称已完全统一基础物理。
- AUD308：未预先固定新规则槽/字段/优先级scaffold；继承既有3×102行/四格derive实现（作为当前实验平台，不是基础公理），也未把UR1任意Token长度/嵌套规则带入。

## 二、实际构造

- 源码：[`bases/U1-R/src/u1r/unified_history_v1.py`](../bases/U1-R/src/u1r/unified_history_v1.py) SHA256 `18453890519091b120a0bb852939494f43edd51b70884bd1221eaa6ae125892f`；候选 `U1-R-UH-1`，checkpoint `U1-R-G1-UH1/v1`，入口 `step_uh1`；旧`u1r.step`/冻结核心未改。
- 依赖同包既有纯函数（哈希写入预注册）：`unified_basis_v1.py` `6d29d53d…` 材料窗口表组合；`combination_v1.py` `6b4306a8…` 潜伏历史保持。UH-1将二者与unified材料规则窗口组合在同一3×102行状态转移及checkpoint中，不新建独立Token/解释器状态空间。
- 预注册：[candidate_prereg.json](../artifacts/U1_R_UNIFIED/unified_history_v1/candidate_prereg.json) SHA256 `471dd94331d483be83851477a047c8dfac5b73df684fda4b026383a309ff60b5`；构造脚本 [construct_candidate.py](../artifacts/U1_R_UNIFIED/unified_history_v1/construct_candidate.py)；结果 [RESULT.md](../artifacts/U1_R_UNIFIED/unified_history_v1/RESULT.md)。
- 三seed五步静态预检（零转移，未调用`step_uh1`/`advance_uh1`）：
  - `S_uh_latent`（1步）：无关系、无材料变化，`latent_retained=[[1,9]]`，cost18136/credit35112——历史差异保留；
  - `S_uh_table_chain`（2步）：step1三关系提交，表字`[1,0,0,0]`解`{0,1}→1`并普通C写表cell0 `1→2`，cost31489/credit21759；step2表字`[2,1,0,0]`同冲突→2，A.cell1 `1→2`，cost31489/21759；accepted读取清除历史delta；
  - `S_uh_rule_chain`（2步）：step1 B/C两普通写使内容window0成为新WRITE规则并写cell0/cell3，cost40688/credit12560；step2新规则与B/C三关系提交写cell6 `0→2`，cost40697/credit12551；所有变化/成本与预测一致仅静态。
- 固定预算5次，尚未生成门控执行器/凭证，无执行；下一步须独立D审查此候选及是否补充固定5次执行器，再经用户授权决定执行。

## 三、边界

- UH-1是单一U1-R状态lineage的整合候选，不是统一基础组合物理完成；它仍依赖既有四格/92格/control实现和抽象成本，未证明这些是最小必然形式或可替代；未建立旧F完整保持/自然形成/递归积累证明；不拼接历史候选为自然谱系。
- 不修补UR-1、不运行其8步、不建US-2/US-3/UB-2/CB-2；不重跑已结项实验/T8、不改冻结U1-R/旧入口/GRANT/旧证据；MAP保持v0.5 DRAFT无节点边变化，S01 IN_PROGRESS、GAP-13/U10 OPEN，阶段9b/10未通过。
