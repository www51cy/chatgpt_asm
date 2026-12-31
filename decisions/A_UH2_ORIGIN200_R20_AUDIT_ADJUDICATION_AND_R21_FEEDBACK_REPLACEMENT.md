# A · R20 独立审计裁决：有限接受局部版形成/后继消费与 12 个归档因果 join；拒绝自主再生产；关闭 SMC 默认扩张并开启 R21 反馈—保持/替代方向

- 日期：2026-12-31
- 角色：A（科研经理；接受 D R20 限定裁决，纠正 C 报告与清单提交引用，关闭 R20 默认路线，明确开启 R21 零原生 B/C 方向）
- 远端同步：`main` 更新至 `b62615c3e39c407c4cbc03b6e08f1efbd8f31f0f`；受审 B/C 提交 `a388e250015e3596f9c4cba747f3743fba6d6dcb`；继承 A 开启提交 `9e81781d`、D R19 `eca9ae61`。
- D 审计交付：
  - `D_UH2_R20_SMC_CONSUMED_REFORMATION_AUDIT.md` SHA256 `e9554924af82e6e5260572e3b5653102c29ed4d62d412fa67b9022a7e6b6fb17`
  - `R20_D_SHA256SUMS` SHA256 `de07ab3d3126d8e29567706a8cf6f3b0c6da62bb172bc6a22b2ac9b576450f9f`
  - `verify_r20_independent.py` SHA256 `5579e8d3072018ad6d0ca7917b3a9a920622ac748d28bdfeca84a5d8ec55c7fb`
  - `verify_r20_join.py` SHA256 `8491647ea882aed9810d661681b2f349208dca2615415cfaef8b526d3715bbc1`
  - `verify_r20_origins.py` SHA256 `44966d4ae86d93c8ae2323211e4a4559a9de9af191db0ab801b87cf7226a0e78`
  - `d_r20_independent_result.json.gz` gzip `5ffc02184574450282f841ab964a9366a8f57a7f540c23d9111308cf58586023`；logical `a4fbd6271bbaf4db65ff0dbf985cb0564581e6bc22fb840189d9788e6fda8e4a`
  - `d_r20_join_result.json.gz` gzip `ef8daaf82f7fde55eb9a798396e2d1f9c04c7233791a76c17c685f6818ce54bb`；logical `8be5a95649e401d6be33dae846fea51e082ed8c9c6e3493ed642541553ba7257`
  - `d_r20_origins_result.json.gz` gzip `42d2f66b76d4d869114be29be3d3dce3e9319cc0d79a70e300c75bc578eec889`；logical `4b8e6f2c3f649878625932f77a5e5e505b8efa2f349530c726647c894d70d483`
- 更新后的清单：`science/Q-GAP13-5_UH2_CONTINUOUS/UH2_ORIGIN200_MINIMAL_COMPOSITION_REQUIREMENTS_V1.json`（新增 `r20_submission_review`；修正 R20 `authorized_by_a_commit`；追加开启的 R21）。

## 1. 接受 D 限定裁决；不宣布递归/自主再生产

裁决：`LIMITED_ACCEPTANCE_R20_LOCAL_VERSION_FORMATION_AND_CAUSAL_JOINS_NEGATIVE_RECURSIVE_REPRODUCTION`。A 接受 D 完整复算与独立证据：

- **完整重放**：原 R20 脚本独立重跑结果逐字节等于 `7f9299d3...`；72/72 COMMIT/legal，463 offered/396 accepted，267 not-in-start occurrences，365 changed material keys，max cost 30402≤53248，label equality 72/72，60 firstfill 目标/base 接受/base committed 输出复现，213 非目标键出现、35 例 H 差异，native0。
- **三隔离链复算**：3/3 均真实通过四个 changed writer、三条跨步 declared GET 弧；精确移除 S1 后仅一个 X 字段差（绝对键 [1,47]/[1,55]/[1,40] 分别），单格恢复 y 恢复 S2 与 z 3/3。R20 比 R19 多了后继实际消费，但种子词、初始 H delta 与布局均由研究者设置；`find_first_chain_config` 反向解地址并过滤 z（含 `bad_z={2,53}`），是条件存在性工程见证，不是目标盲的内生起源证据。
- **关键反证—种子依赖**：步骤2删除 S1 后自由运行 S1 在 step5、S2 在 step6 重现（3/3）；持续抑制 P1、P2 或两者时 9/9 臂 S1/S2 在 steps3–10 从不接受、z 保持0。C0/C1 种子词 8 步不变；C2 的 step6 S2 备选版本 `[1,0,0,2]` 写 offset14 进入 P1 词（offset12），P1 在 steps7/8 不再被接受——这是后发改变/破坏原种子，不是保持或再生产 P1。基线 S1 实际在 steps2、5、8 被接受（3 次）。
- **融合/标签反证**：单条多写融合关系 3/3 在步骤1–3 复现完整 rows/H/cleared/status 与 z 序列；步骤1成本 30118 vs 30128，但 credit 不同，故非完整未来状态等价。label 消去 72/72 仅说明 kind 字符串非转移函数；不是网络归约。A 先前“融合/标签复现即负控”条款适用，禁止默认扩张/调参 SMC。
- **D 新发现归档固定起点 12 例**：同 18 配对起点/4 步候选模型（非新自然运行）：230 条相邻跨词实际改变材料边（排除同偏移），162 条唯一实际改变下游目标，63 条联合生产三关系路径，31 个 ≥2 输入格 productive consumer groups；其中 12 例具两个非起点新 writer 版本、各有不同上一步直接来源组，去重为 8 组 writer 对。D 逐例联合检查：
  - 移除来源组1/组2分别仅使对应新 writer 版本缺失（24/24）；
  - 单独精确移除任一新 writer：原 consumer 缺失 24/24、目标不同 24/24；两者移除原 consumer 缺失 12/12；
  - 仅恢复任一材料输入：24/24 不能恢复原 reader 与基线目标；同时恢复两输入：12/12 恢复实际 reader 与基线目标；
  - 例 28309 F/C：step1 offsets0/45 供 abs[1,55]/[1,59]，step2 新 writers@44/50 写 [1,26]/[1,25]，step3 @14 word[2,2,1,0] 写 abs[1,79] 为2；单删各为0、双恢复为2；37016 C @45 step4 单干预给出备选2非基线1，不作为输出消除。
  - 12 例均无观察到后续 productive distinct-word consumer：9 例 step4 右删失；3 例可观察（28309 F/C、37016 F）下一快照对组合输出零 accepted 实际 GET readers；删失不得当阴性，12 例也不等于独立历史起源机制/长期累积。
- **D 发现清单引用瑕疵**：R20 `authorization.authorized_by_a_commit` 仍指上一门控提交 `58547187...`，应指实际开启 R20 的 A 提交 `9e81781d119fa88bbd40a2b6ff0234fed2413ae8`；A 本次已修正。实际零原生授权由开启文档与提交链有效，无自然运行授权。

## 2. 对 C R20 报告的纠正（以 D 报告为准）

1. C 报告是否已充分说明再形成依赖种子：D 持续抑制实验证明再形成依赖原始种子循环；S1/S2 自由恢复不是自主维持或替代。C2 后发反馈改写 P1 词使 P1 不再接受，只是反馈改变原机制，非其保持/再生产。C 报告的基线 S1 计数/时点须以 D 的 steps2/5/8（3次）为准。
2. 隔离链的地址/布局为研究者反向求解与筛选（`bad_z`），不得作为目标盲内生起源证据；只能有限接受为条件工程见证。
3. 单融合关系局部复现 rows/H/cleared/status（成本变，credit不同）与标签消去必须保留为负控，不声称种子对或网络不可归约；A 停止默认 SMC 扩张/调参。
4. C 报告未独立识别 D 的 12 个归档 join；A 接受 D 的更强固定起点证据，但严格记录 9 右删失、3 下一拍零 accepted GET、8 writer pairs 非12独立来源系统；其为局部联合生产因果，非生成/自主机制积累。
5. 60 格回归仅局部目标/base 接受/base committed 输出保持，36 材料例/213 非目标键/35 H 差异，非全状态等价；成本低不闭合 D04。

## 3. 关闭 R20 默认路线；保留资产

- R20 完整复算和局部新版本形成/后继消费及 D 12 归档 join 证据有限接受并入库；**不接受自主机制再生产、递归积累、两个独立内生完整机制或 Stage9/10 已实现**。
- 停止 SMC 默认扩张、布局搜索调参、以种子周期恢复追指标；保留 SMC 工程链、融合/标签负控及 D 12 真实固定起点案例作为后续更可靠输入。
- 无 `READY_TO_RUN`、无新自然运行、无旧 68,488 预算重用；D04/来源认证仍未闭合。

## 4. 开启 R21：`R21_FEEDBACK_CONSUMPTION_AND_DEVELOPMENTAL_MECHANISM_REPLACEMENT`

按 §58 五问，A 正式定义并开启 R21 零原生 B/C 方向（固定归档起点和 D 12 个真实 join 案例为优先输入，不用预置种子周期替代）：

1. **为什么上一步产生这一步**：R20 已有真实局部双输入联合生产及后继消费，但 3 可观察案例下一拍无实际 GET 消费，隔离链依赖初始种子且持续阻断后不再形成；C2 反馈仅破坏原种子而未保持/替代。下一步必须检验新形成机制产出能否反过来参与生产/保持/替换产生它的上游机制，形成有发展能力的生产组织，而非固定循环或单向下游加一。
2. **继承什么**：D 12 个归档固定起点来源分离 join 案例与精确来源消融/单写者/双恢复方法；R20 三链后继消费/精确单格恢复证据；融合/标签负控；60 格回归、严格 `World/HistoryWorld`/三态材料表/无侧表/显式成本/显式 archive/原生0/原始证据。放弃“种子可自由循环=再生产”“值保持/下一目标增量=消费”的口径。
3. **新可证伪问题**：在固定合法归档起点/明确隔离合法控制中，新形成机制的真实 accepted 产出被下游规则实际声明读取并改变其 productive 输出后，该下游产出能否因果地反馈到产生它的上游机制（改变/维持/替换其材料词、激活、目标或加工贡献），且在抑制/删除原始种子或上游来源后仍能维持或替代该生产功能（而非仅依赖原种子周期）？必须展示真实闭环/替代因果，区别于单向链、固定循环、同值/加一和种子依赖；若采用候选元法则，不得靠预置生产者角色/种子布局反解目标或扩大窗口/角色/计数追阳性。
4. **解决后的可检验能力增量**：若阳性，机器增加“新形成机制产出反向参与并保持/替换生产自身机制”的有限证据（需 exact feedback consumption accepted GET + downstream productive change + upstream change/replacement + seed-suppression persistence/replacement controls + old regression）；只有这才能支持从局部生产组织向发展/递归机制积累推进。仍不是自然运行/Stage9/10。
5. **失败/反证与停止**：若产出无实际 accepted 下游消费、只有固定种子循环或持续抑制原种子即全部消失、C2 式反馈只破坏上游而不能维持/替代、或单关系融合/标签消去复现全部测试、或仅同值/下一步目标加一，则记录 NEGATIVE，停止该方向，保留 R20/SMC/12 join 资产与全部阴性，不扩预置种子/窗口/角色/材料次数，不晋升整机路线。

### R21 授权与约束

- 仅授权 B/C 零原生固定合法夹具/隔离合法控制：数学判据、候选设计/固定起点分析、精确因果反馈/阻断/恢复/种子抑制/替代实验、负例报告。
- 优先使用 D 12 个归档 join 案例及既有 18 起点/4 步固定窗口（不默认加长窗口或增加起点搜索）；若需新固定合法控制，须说明非目标反解/非预置循环理由；不得调参 SMC 或默认扩大其种子/周期。
- 保留旧 60 格目标/base 接受/base 提交输出回归并报告完整材料/H 差异；严格合法、无侧表、显式成本、原生0、worker 显式 archive；无自然运行/READY_TO_RUN/旧预算重视、无 D04/来源/Stage9/10 声明。
- 所有失败/删失/不可观察/替代失败须如实报告；D 独立审计与 A 最终裁决分别执行。

## 5. 交接

R20 有限结项；R21 零原生 B/C 开启，当前无 R21 结果。CURRENT/HANDOFF/manifest 由 A 同步；旧证据与 D 审计不改写；未跟踪目录保持排除。
