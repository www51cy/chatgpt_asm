# A · Q-GAP13-5 UC-1 修正与 RM-1：U1-R 真实关系—材料程序候选预注册

- 角色：A（科研经理）；基线 HEAD：`ccc78b70d9fa072ea449479ba0a12df21bc9117c`。
- 输入：AUD-135—139；[UC-1 v2 结果](../artifacts/U1_R_UNIFIED/unified_material_uc1/RESULT.md)；[RM-1 预注册结果](../artifacts/U1_R_UNIFIED/u1r_relation_material_candidate/RESULT.md)、[rm1_prereg.json](../artifacts/U1_R_UNIFIED/u1r_relation_material_candidate/rm1_prereg.json)、[构造脚本](../artifacts/U1_R_UNIFIED/u1r_relation_material_candidate/construct_rm1.py)、[授权执行器](../artifacts/U1_R_UNIFIED/u1r_relation_material_candidate/run_rm1_after_admission.py)。
- 边界：UC-1 为有限数学；RM-1 为**实际 U1-R 状态/程序种子的版本化预注册，零 U1-R 转移执行、零自然运行**；未改冻结基座/入口/GRANT/旧证据；独立 D 准入前不执行。

## 一、§58 五问

1. **为什么产生这一步**：AUD-130—134 接受 UC-1 无损修正但指出「外围数学构造尚未转化为 U1-R 实际整机」。AUD-135—139 进一步确认 UC1 v2 52/52 无损共轭、修复编码域/事件记录；同时明确下一轮不能再交付独立数学模型或桥接规范，应交付综合已有资产形成的实际 U1-R 基础组合构造，并在准入后以真实计算检验。
2. **继承什么**：UC1 v2 的无损同源表示思想（不新增关系位/专用 D1 指针）；R5B 旧/新端口及有限域；BR-W 组合产生能力、§178/§180 加工结果进入后继、R5B/F3 历史条件、UC1 解码；冻结 `u1r` 源码（state/physics/relations/transition SHA 固定）与 Q-GAP13-2a 旧 F 域。
3. **新科学问题**：在真实未修改 U1-R 中，能否不使用新增字段/指令，而仅用现有内容/程序格与原生 `derive` 关系写，令一次关系加工结果改变下一次关系派生的规则字并产生可检验的状态/输出差异？能否把它交付为独立 D 可准入的版本化候选，而不是模型？
4. **成功增量**：本轮交付 RM-1 真实 U1-R World/HistoryWorld 种子预注册：window48 WRITE 经 P0=63 写程序 cell63=2；window60 字由 `[1,0,0,0]`（NEXT0）变为 `[1,0,0,2]`（ZERO0）；静态合法 state/history、checkpoint restore、源 SHA 固定并给出三拍预期；不新增字段/opcode、不改 kernel；同时 UC1 修复 AUD-136 非法 `(h3=1,r=0)` 编码拒绝、AUD-137 记录 2→1 翻转事件。
5. **失败/反证与停止**：预注册阶段未执行，不能宣称候选通过或获得新能力。D 准入后执行若三拍轨迹/关系语义不匹配预期、旧 F 回归变化、资源/Q/观察/检查点失败，则立即停该候选并记录反证，不修阈值/不重跑/不改 kernel；若仅证明既有词可改变下一词，不升格为自然组织、功能增量、递归或 92 格结论。停止继续外围 UC 模型或桥接文档。

## 二、AUD-135—139 处置

| 编号 | 处理 |
|---|---|
| AUD-135 | 接受。UC-1 v2 在 CF-1 26 可达状态上双射、52/52 共轭，`D1={0→1,1→2,2→1}` 精确恢复翻转；任意有限输入序列的行为保持由该有限转换同构归纳成立。 |
| AUD-136 | 接受并修复。`encode_cf1` 现只在 `(h3,r)∈{(0,0),(0,1),(1,1)}` 接受，显式拒绝 `(1,0)`；新增检查 `encoding_rejects_nonreachable_h3_r=True`。 |
| AUD-137 | 接受并修复。`run` 轨迹新增 `flip_back_2_to_1` 字段，`011000000` 中 2→1 翻转已记录；观察记录不遗漏重复加工。 |
| AUD-138 | 接受。UC1 v2 是等价编码，不增加新组合能力/生产功能/资源节省；54/27 状态均需≥5位编码26可达状态。 |
| AUD-139 | 接受并推进。交付 RM-1 实际 U1-R 种子/程序构造与预注册（未执行）；它是版本化候选配置而非独立模型；内核未改/无新字段，待独立 D 准入和用户授权后执行真实三拍验证；不作能力/自然声明。 |

## 三、RM-1 预注册内容（实际 U1-R）

- 固定背景：冻结 `bases/U1-R/src/u1r/`（4个核心源码 SHA 固定），profile=`compat`，tick=0，tape=`(ABSENT,ABSENT,ABSENT)`，cursor=0，credit=0。
- 完整状态：三槽，slot1 active `E=1,S=2,P0=63,R0=2`，其余 free(0)；内容格0..47全0；程序区11字：filler `[2,1,0,0]`（op7 unsupported），window48 `[0,2,0,1]`（WRITE op2 arg1 self），window60 `[1,0,0,0]`（NEXT0）。
- 初始 history：base rows 的合法副本，仅 active slot cell63（field `M+63=72`）为1（base=0），为合法非空初始 delta 提供种子；公开、有限，不冒充原始空白自然开局。
- 零转移校验通过：base/history `legal`；`HistoryWorld` 构造与 checkpoint restore 精确；种子 digest `c90d8d...` / HistoryWorld digest `90ad89...`；详见 prereg JSON。
- 关系—材料统一机制：window48 的 WRITE 写程序 cell63（field72）0→2；同 cell 属于 window60 的4-trit字，下一拍 window60 由 NEXT0 变为 ZERO0 并写 P0=0；无新字段/位/单元/指令、无硬编码 D1 指令、无外部解码器；全部使用现有 op2/op3/`derive`/`_compose_derived`/`evolve_history`。
- 未执行的三拍预期：step1 WRITE→field72=2 与 NEXT0→P0=64；step2 ZERO0→P0=0（window48 写 field73=2 no-op）；step3 window48 在 P0=0 写内容 field9=2，window60 不激活。待 D 准入后用 `run_rm1_after_admission.py --execute-after-d-admission` 实际核验。
- 旧 F/Q/边界：kernel 未改动，旧 `verify_single_engine.py` 回归仍通过；没有改冻结基座/入口/GRANT/旧证据；候选是带公开预置程序字的工程种子试验，非自然原始开局、非新机制/功能增量/92格结论；资源、观察、检查点实际验证待准入。

## 四、下一步

1. **独立 D 准入**：审查 RM-1 的源 SHA、初始 World/HistoryWorld、程序语义、预期轨迹、旧 F 保持与执行器隔离（无 D 参数必拒绝）；确认固定 W/K/Y、观察、资源/Q、停止与反证条件。
2. **用户明确授权后才能真实执行一次三拍**：运行 `run_rm1_after_admission.py`；对比实际 event/state 与 prereg 预期，核对 checkpoint/观察非干扰/成本/Q；若失败保留失败，不改阈值、不重跑、不改 U1-R。
3. 不启动自然运行、不建立并行当前机器、不继续 UC 外围模型/桥接规范。MAP S01 记录 UC1 修正与 RM-1 U1-R 预注册（无新增节点/边），快照指向本研究成果提交。
