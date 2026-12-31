# J1 合同：选定关系 J1-R1 的严格可达性反证与工程约束校验

- 日期：2026-12-31
- 角色：B 数学 + Codex 有限验证；非新机器候选实现、零自然运行/READY
- 输入提交：`00625a994546596abbff26c19f9a6d848b6f5665`
- 状态：J1 选定关系严格条件/信息论反证 + 工程约束校验完成（`J1_SPECIFIC_RELATION_REFUTATION_PASS` / `J1_TESTS_PASS`）；无新机器构造；待 D/A
- 交付：
  - 数学：`mathematics/J1_MULTI_SOURCE_RULE_IDENTITY_REACHABILITY_REFUTATION.md`
  - 规范：本文件
  - Checker：`j1_refutation_checker.py` SHA256 `efc56466ef12d88ec09c7e747f1416c926817b8368815e5c8d7cbddf274da39e`
  - 结果：`j1_refutation_result.json` SHA256 `985ce75c61e22e2f15655f12411b7f2ef10f163fd39901e79b0e067934b8863e`
  - 测试：`test_j1_refutation.py` SHA256 `8f47f156b8774c67d05cffc0d8c102679a4273681c23857cb92c93edf932098a`（`J1_TESTS_PASS`）
  - 报告：`science/Q-GAP13-5_UH2_CONTINUOUS/J1_SPECIFIC_RELATION_REACHABILITY_REPORT.md`

## 1. 选定具体关系（来自 M4/M8 真实失败）
**J1-R1**：单个 3-trit 形成规则词 `P=(p1,p2,p3)∈F_3^3`（27状态）必须由两个独立三态源向量 `x,y∈F_3^3` 确定形成，并完整联合保留/可辨两个源的全部来源信息（L3 联合来源独立/可恢复），即要求单射 `Φ:(F_3^3)^2→F_3^3`。
- 域 729 源对，值域27规则词；鸽巢/基数：任何确定性 `Φ` 必有碰撞，最大原像至少27；不可能单射。
- M8 `x+y`：27输出/每27原像；第3/6生产者权重0 mod3 连单源灵敏都失败（D 18/30）；D H1精确结构键4347≠函数身份27，217 distinct keys/48多payload，同READ键可写1/0。
- **范围严格限定**：只排除当前单3-trit规则词载体的完整联合来源身份；不排除有损/条件因果贡献 L4；不证明任何新组织一般不可能；不推出92格必须改变；改为完整联合身份至少需729状态（6 trits）或等价多词/多单元身份载体+消费者解析，属基础关系/状态语义改变。

## 2. 工程约束校验（继承D G1/H1）
- 固定归档 gzip/logical SHA、320唯一记录；绑定 D M8/F1/F2/G1/H1 原件/结果哈希；M1–M8目录实际非空；空证据根/缺原件被拒（修复H1只查目录）。
- 严格JSON/状态：拒绝NaN/±Infinity/重复键；深freeze隔离；合法基础状态可restore；D H1全部11项非法变更被冻结 `HistoryWorld.restore` 拒绝。
- 采用D精确4,347关系键/217/48/964/355事实，不以50,301松界作精确计数。
- 零机器step调用、零自然运行、无M9/READY/Stage9/10/D04。

## 3. 边界
交付为针对J1-R1的严格可达性反证与工程校验，不是新机器候选/真实消费者/新功能实现；无自然运行；不自动H2/M9/扩格/加槽/标签/旧夹具；固定域反证不外推一般开放演化不可能。
