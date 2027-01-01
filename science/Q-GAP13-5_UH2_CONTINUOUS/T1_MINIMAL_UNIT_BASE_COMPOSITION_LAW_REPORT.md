# T1 报告：最小单元基础组合规律的核判据、保留路径与递归积累结构刻画

- 任务：`T1_MINIMAL_UNIT_BASE_COMPOSITION_LAW_FOR_MECHANISM_FORMATION_RETENTION_REUSE_RECOMBINATION_AND_RECURSION`
- 角色：C 机器/结构分析（B 数学文档同轮；Codex 工件）
- 输入提交：`main` `23556cf9f675fd79d3fdfb30bdf467162752c79e`（T1 开启 `ae0ea1890e618a9add2afdb14ec897d8e7c1052d`）
- 交付目录：`artifacts/T1_MINIMAL_UNIT_BASE_COMPOSITION_LAW/`
  - `t1_structure_checker.py` SHA256 `35fb833e0431e8555e66248060afd4ae9daca66f68fd5b452df3252e78b3c812`
  - `test_t1_structure.py`（`T1_TESTS_PASS`）
  - `t1_result.json` SHA256 `b8226f4fa4ae60ffe58d39ed943c4efc075653ed0d2e8b7a6cc0d56e0af18c91`
  - `T1_CONTRACT.md`
- 数学主文：`mathematics/T1_MINIMAL_UNIT_BASE_COMPOSITION_LAW_STRUCTURAL_CHARACTERIZATION.md`
- 状态：`T1_BASE_COMPOSITION_LAW_STRUCTURAL_CHARACTERIZATION_DELIVERED`（零原生结构理论/抽象见证；非机器实现/非原生可达/非Stage验收）。

## 1. 执行边界

实际执行：
1. `python3 -I artifacts/T1_MINIMAL_UNIT_BASE_COMPOSITION_LAW/test_t1_structure.py` → `T1_TESTS_PASS`；
2. `python3 -I .../t1_structure_checker.py` 生成 `t1_result.json`；
3. `tools/check_repository.py` 全 PASS，`tools/test_root_contracts.py` 5 tests OK。

`natural_run=false`、`ready_to_run=false`、`native_step_calls=0`；无合成夹具执行、无旧 O1/P1 27R/729 代数重算、无归档扫描、无执行器/门禁/预算/READY/M9/H2/Stage9/10/D04；未改冻结基座/旧证据/旧P1v3；未触碰 `uh2_i08_v8_target_fixture_g8zr8pk8/`。10 项前 D 审计原件 SHA 核验通过。

## 2. 结构定理与结果

1. **Factorization Kernel Criterion**：组合/消费关系保持声明有效等价类当且仅当诱导映射 `I/~_I → S/~_Obs` 单射（无核）；任何非同类的同观测纤维都是静默贡献消失。旧P非零权抵消、q-only丢失、V/W产品-机制差异（D-P1V2-03：V=W规则1/27、consumer输出2/27）统一归为声明商上的核是否为空，而非孤立公式事故。
2. **Retention Path Necessity**：源产物被覆写/释放后，后继消费者能依赖历史贡献的必要条件是存在从源类到后继可读可观察状态的合法可访问路径（材料/机制/版本/读取关系，成本/生命周期/观察合法，不经过已删源或免费隐藏H/事件日志）。N1/O1/P1的固定H重定向、人工重建、被动库存、受保护markers冲突分别违反路径/资格/合法读取，不否定科学方向。
3. **Joint Coexistence Capacity**：需要同时区分旧功能类与新贡献类时，联合状态/消费者像容量须 ≥ 联合商大小（多通道为乘积容量）；单通道不足必鸽巢核。满秩 `(P,q)` 729=3^6 对 canonical7 余2格9态的不足只是固定布局有界事实，非所有架构必须扩92格。
4. **抽象最小见证（非机器夹具）**：抽象状态以两条三元可读机制通道记录 `(o,n)∈{0,1,2}²` 共9类；形成/消费保持 `(o,n)`，源产物清除后直接源读失效但机制通道保留全部9类；组合 `(o1,n1)∘(o2,n2)=(o1,n2)` 保持旧投影并加入新贡献；再入闭合。验证无核注入、旧功能清除后保持、re-entry闭包9态；单三元通道仅3态越9类有3个各3类的核纤维（鸽巢），双三元通道实现9态。此见证证明抽象上五性质非空且单通道不足是容量定理，不是机器不可能。
5. **Recursive Accumulation Structure**：给出有限递归机制积累闭包的五个充要结构条件（内生形成、旧机制投影无核、新贡献独立、合法持久/再入、资源/历史右同余/观察非干扰）；抽象上必要且充分；当前机器具体实现/自然可达仍未证明。
6. **对当前机器的最小结构指向/可检验预测**：
   - 候选须明确有限声明商 `I/~_I` 并证明形成+真实消费者联合无核；不要求完整历史身份/全旧轨迹同拍。
   - 机制贡献须经合法完整状态可访问路径保留/版本化并实际被后继读取，列真实成本/访问/生命周期；H残留/事件日志/隐藏缓存/被动库存/重建tick-H不算。
   - 联合旧/新需足够可区分状态（单通道或联合多通道证明，不预设92格扩张/槽/标签）；形成机制须成为后续形成/重组一等输入（re-entry），不能仅产品token。
   - P1–P5可检验预测写入result/math doc，用于未来候选及其后续独立机器/原生授权；不把抽象见证冒充机器能力。
- 新结构增量：上述核判据、合法保留路径必要条件、联合容量与抽象最小见证、递归机制充要结构刻画与预测，不是复述旧反例/旧代数。

## 3. 边界与下一步

- 本结果零原生、纯数学/结构分析与小型抽象证书检查；无机器候选实现、无原生/自然/预算/Stage9/10进展；不修改冻结基座/旧证据；旧执行器路线保持关闭，不启动P1-v4/门禁/合成夹具。
- D 独立审计、A 最终裁决；若未来基于T1提出机器候选，须按P1–P5给出声明商/无核/合法路径/re-entry/资源预测并另立精确候选/合法前像/预算/授权；若只能重述旧反证或无法落到可检验结构条件，则 NO_NEW_INCREMENT/NEGATIVE 暂停。
