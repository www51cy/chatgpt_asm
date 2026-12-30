# A · R14 审计裁决：共同供值纠正、R0 中介因果与 R15 新形成规则自身执行结构

- 日期：2026-12-30
- 角色：A（科研经理；接受 D R14 限定审计与纠正，收口 SWC 专项反馈验证，保留有限资产并更新 R15 下一关）
- 远端同步：`main` 更新至 `5163c06c47934a5a1cdcb79f3db6a3bd002847ff`；受审 B/C 提交 `5ea1db7e330d42125dbcbd1a942d4b9191c8e208`；继承 D `4fc5006f`、A `203d6b3f`。
- D 审计交付：
  - `D_UH2_R14_FACTOR_FEEDBACK_CAUSAL_AUDIT.md`（SHA256 `d8ffb50d94cd980bdbce62e04b6d501ba12f8a1cac2caac61a1eb1f767c33486`）
  - `verify_r14_factor_scope.py`（`94539014fecfd35fc8b2ba6efef53749c62dceb4af1914488af4b7ce22b22561`）及 `d_r14_factor_scope_result.json`（`a224ca9e7579e80d8c77f4f2345432a0e39eee31e82daea23225acb16240deac`）
  - `verify_r14_feedback_necessity.py`（`d8473b440960b916dbd473d3cb9a0132eec9a8a58df8a14b0b4fc6da75c02279`）及 `d_r14_feedback_necessity_result.json.gz`（gzip `78d333a5f480f8faf43e475ea735e1b4bf6e7c7990ce1e7952970b40fad1dddd`；解压 `b2ed735bf3b9ca03a80e2f13e4236397dea2e968f3cbe15853f61a4bba5f9399`）
  - `verify_r14_r0_mediation.py`（`a53b1676005dd7f00e6d4de3ef74a9291eae9240f8167171a02f94a35ea3d3ae`）及 `d_r14_r0_mediation_result.json`（`ebc627080b6dbcf5c216fef86d70bd3d0c900a9e2c6062427301dc04cdda4419`）
- 更新后的构造/验证输入：`science/Q-GAP13-5_UH2_CONTINUOUS/UH2_ORIGIN200_MINIMAL_COMPOSITION_REQUIREMENTS_V1.json`（新 SHA256 `895fcacb71ee28cd1bbd0499196c9891c3e0731d569685e0755fc2c5ee1dbbef`）。

## 1. 接受 D 限定裁决

裁决：`LIMITED_ACCEPTANCE_R14_FACTOR_INTERACTION_AND_SHARED_SUPPLY_MEDIATION_ONLY`。接受六臂 432 步复算逐字节一致、101 个生产事件交叉认证、六臂 60/60 局部回归、12/12 真实供值读取、34 SWC 材料写关系（全部 even arg）、固定样本内滑动窗口×双奇偶 WRITE 交互产生材料加工与反馈、以及 R0 中介因果；拒绝“独立自维持机制/递归机制积累/新规则已实际执行”的结论。

## 2. 关键纠偏

1. **因素交互仅在固定 18 起点加工/反馈范围成立，不是普遍历史材料写必要条件**：60 历史首填快照中 D 找到 aligned_both 1 例（step19182 `[1,53]` aligned even arg0）与 sliding_odd 1 例（step37439 `[1,43]` odd arg5）接受材料写，但均为同值写 f9=0→0，移除后 X/H 不变、首填保持；不能说两因素对所有历史材料写普遍必要，也不能据此证明单因素有新功能。
2. **共同供值而非 f9 单源闭环**：三个反馈事件各有 4 个 f9 供值者，但 36596/37018 另有 f10 同值供体 `[1,12] CWR_LOAD`；37020 的 R0 先前已为1。移除全部 f9 供值者后当拍行矩阵不变（36596/37018 仍由 f10 供值，37020 无变化）；37018 额外 H 差3键未造成后续两拍行矩阵差异。12 次真实供值读取不能计作12项独立功能或证明 f9 写回链是必要自维持机制。
3. **R0 中介因果成立但依赖共享供值条件**：37018 后像干预：原态 37019/37020 f9/R0=1/1；移除全部 R0 写 token→0/0；原态仅设 R0=0→0/0；移除后仅恢复 R0=1→1/1。确立“共同材料供值→R0 有效形成→后继 WRITE→材料改变”。f9×f10 3×3 干预中仅对角 (0,0)/(1,1)/(2,2) 得 R0 0/1/2，其余六格 R0=0（控制字段冲突全拒/激活条件），是固定前态的组合条件，非普遍恒等函数。
4. **新形成规则自身执行断点**：37016 f9 所在偏移0窗口四拍 pre_rel 语义 READ→SEAL→READ→SEAL；两次 READ 仅 offered 0 accepted，两次 SEAL 无 token；真正执行供值/写回的是其他已有规则位置。发生内容变化的局部规则本身没有执行，不能以词变化、signature 变化或新完整位置等同新规则功能/可继承机制。
5. **接口/回归边界**：`per_start` 的 new_pos/changed_words 实际写累计值非逐拍；`token_signature_changed_steps` 混合动态读写值且跳过空前集，不是规则身份变更计数；反馈扫描用 r.reads 成员资格而非解码 payload（D 已精确验证12/12，但后续须按数据依赖）；60/60 仍为局部组合层回归，不是完整来源→生产→继承全路径；来源认证与 D04 未闭合。

## 3. A 裁决与 R15 方向

接受 D 建议：**结束 SWC 专项反馈验证**，将其保留为有限局部材料输出/共同供值/R0 中介研究资产；不再默认扩大滑动窗口、填孔、控制 token、固定观察窗或重复反馈统计；不晋升 MUSC2。Manifest 新增 `r14_audit` 与 `R15_NEWLY_FORMED_RULE_EXECUTION_STRUCTURE`。

下一关为不同最小组合结构研究，核心必须解决：**新形成的材料规则自身真正执行并改变后继加工/生成条件，且有效机制能保持、重组、再次生产**。B/C 零原生候选/原型必须给出时间有序证据链：

1. 识别运行开始后新形成的规则词/位置（不是开始时已存在/可执行规则）；
2. 新规则自身（不是其他既有规则）在后继固定拍被解码、读取、offered/accepted；
3. 其执行因果改变非目标材料/供值/加工或生成条件（配对干预）；
4. 改变后的有效规则可被保持、重组，或再次用于形成新规则/后代机制，区分既有规则下的值振荡/重复反馈。

必须保留严格 `World/HistoryWorld`、合法三态材料表、60格历史局部生产回归与 R13/R14 反馈/竞争/阴性证据；不得把 92 格、槽位、新完整位置固定为所有未来机器必要条件；不得预装目标规则映射、预选未来目标、降低出生守卫、强制填孔或扩张窗口。来源认证与完整 D04 在候选选定后精准闭合；无 `READY_TO_RUN`、无新自然运行，旧 68,488 预算不重用，Stage 9/10 未通过。B/C 成果需独立 D 审计后由 A 再裁决。
