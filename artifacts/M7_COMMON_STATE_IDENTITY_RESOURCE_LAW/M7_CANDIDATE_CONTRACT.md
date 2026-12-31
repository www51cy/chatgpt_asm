# M7-C 候选合同：无附加状态/无标签的冻结合法域继承、空白原始材料组织生成与固定资源持续运行

- 日期：2026-12-31
- 角色：Codex/C 候选实现/接口/测试；B 数学见 [M7_COMMON_FROZEN_STATE_BLANK_ORIGIN_AND_RESOURCE_CLOSURE.md](../../mathematics/M7_COMMON_FROZEN_STATE_BLANK_ORIGIN_AND_RESOURCE_CLOSURE.md)；科学报告见 [M7_COMMON_STATE_BLANK_ORIGIN_REPORT.md](../../science/Q-GAP13-5_UH2_CONTINUOUS/M7_COMMON_STATE_BLANK_ORIGIN_REPORT.md)
- 输入提交：`518aa3e27e49ddc64463b8346469a08ea6e5e07e`
- 状态：M7 第一版零新自然运行工程候选；待独立 D 审计/A 裁决；不授权自然运行/READY/Stage9/10
- 实现：`artifacts/M7_COMMON_STATE_IDENTITY_RESOURCE_LAW/m7_candidate.py` SHA256 `d0522530dd44093a4ab7250a478070a717ed3b68fc88df74791b885c97a839f7`
- 评估：`evaluate_m7_candidate.py` SHA256 `46579747ab083ffe1d9fd0fe1344faf111cedf34eaeb1c4bfeb1aaa1d9c18dd6`
- 测试：`test_m7_candidate.py` SHA256 `b3923bd4594ea2a7a9dd1fb4dcff8802f2bf424532e46c49baf16cd671bc2564`（`python3 -I` 输出 `M7_TESTS_PASS`）
- 结果：`m7_capability_result.json` SHA256 `55bba5cc0880489de7561a92ff508a990f2a5ab7b15ff81f016fd625dbf2f3e5`

## 1. 共同完整状态：仅冻结 HistoryWorld

- `M7World` 唯一字段是完整冻结 `u1r.state.HistoryWorld`（3行/92材料格/H）；**不存** per-cell provenance 标签、writer 集合、累计 seq、epoch 计数器或任何候选附加字段。完整状态即冻结状态，大小与历史长度无关。
- checkpoints 绑定 candidate_id/law/结构/成本/候选源码 SHA/冻结7源+ROM pins + inner U1R-G1 checkpoint；restore：
  - 严格仅接受上述字段集合；任何注入 `provenance` 等额外字段（即使重算外层 hash）以 schema error 拒绝；
  - inner 由冻结 `HistoryWorld.restore` 验证合法；无自建 provenance 标量域可伪造；
  - 同 inner 状态行为确定性一致，无可变标签交换通道。
- 每个 step（record True/False）都调用冻结 `u1r.step`；record=False 只抑制返回观察/事件，状态与 record=True 完整一致。旧 accepted 写足迹仅为本拍临时观察数据，不写入完整状态，因而不存在 writer 容量阈值或累计寿命上限；旧冻结转移的任意合法写者数/历史长度全部被接受。

## 2. 冻结全合法域与容量/资源闭包

- 无 `MAX_WRITERS`/`MAX_SEQ` 或等价候选容量：状态容量就是冻结合法域（3行/92格/程序/relation）。
- 密集/全无空洞材料状态（`HOLE not in material`）候选识别返回空，M7 不触发，精确返回冻结 old 后继/旧观察/credit/H；record True/False 一致。稀疏含空洞状态仅在 row1 post-old S=1 作用域内处理。
- 实测：D M6 真实旧 parent n=8/9/10/11 同意 WRITE（目标80、价值1、firstfill）全部被冻结接受；M7 record True/False 全部接受、inner/旧后继精确一致、旧字段/首填端到端保持，无容量拒绝；非触发/密集控制同。
- 高 tick 合法状态（tick=1,000,000）冻结旧 step 与 M7 都成功进入 tick 1,000,001；complete image 字段仅 `inner`，大小约1902字节；无累计序号状态可耗尽。
- 候选额外成本仅为该拍操作分项（scan21/producer/formation/feedback/arbitration/conflict/old_footprint_field/commit），不从旧 credit 扣永久元数据费用；触发步1/2/3成本29/37/44，credit差额精确等于总成本；默认archive最小credit14610；D04完整成本/来源未过标边界。

## 3. 无预置规则字的空白原始材料组织形成

- 合法 fixture `make_blank_origin_fixture`：
  - row1 S=1子体材料92格全为 HOLE（全空白，无任何预置 P/F/有效规则主体/标签）；
  - row0 active parent 是冻结普通机器程序，真实 WRITE instruction 在首拍向 row1 程序区目标格90写入实际值1；无候选规则字/来源标签。
- 冻结旧 step 接受真实 WRITE 后，候选在 post-old 当前快照以**本拍实际 old accepted 材料写**为原料触发统一规则合成：
  - 条件：pre-state row1全HOLE、post-old S=1、无已识别单元、本拍真实 old accepted 材料写至少一笔落在冻结程序半区（offset>=48；冻结材料48内容+44程序结构）；内容半区offset<48写不触发规则合成。
  - 合成 payload 由实际 old 材料写列表（cell/value顺序加权+cell偏移）与运行时R统一计算 P/F；写入首个内容无关的全HOLE对齐span（base0，span0..10）；old写目标格90受实际 accepted footprint 保护不被覆盖。
  - 触发后成功形成 unit@0（`M7_FORM_OLD_MATERIAL_ORIGIN`），最终材料保留旧写 cell90=1。
- 精确因果反证：仅移除R0历史激活差异 → old accepted材料写为空 → M7 trigger=false、无事件、inner精确等于冻结 old 后继；old实际供值由1改2 → 形成 `P_new` 从 `[1,1,0,2]` 变 `[1,2,0,0]`；内容半区old写offset5 → 不合成组织（events=[]，trigger=false）。无GENESIS/来源标签，入口来自真实旧加工。

## 4. 组织识别、生产、形成、反馈与当前生产证书

- 识别：仅当材料至少有1个 HOLE（稀疏/未写满域）时，在21个对齐位置0,4,..80扫描非重叠span11；P/F完整且F为P内容签名即识别；单元位置/产品区(b+8..10)/空位形成位置均由材料内容/空位决定，无固定角色表/通道表/专用op公式。
- 运行时R = (input_token mod3, (当前材料三态和+上一关系前H材料三态和) mod3, tick mod3)；统一 `eval_rule(P,R)` 系数多项式（模3）。
- 阶段（post-old S=1）：
  1. 所有完整已识别 ready 单元在各自内容位置产品区同时生产，消费token；不同单元产品区不交；写提案组若与受保护旧实际写足迹相交则提交前整组拒绝，不消费token/不改旧值。
  2. 形成：若存在空位span：
     - 有本拍当前 accepted 生产有效产品 → 按base排序加权 payload+源系数和+R 生成新P/F，写入空位，记录 `M7_FORM`；
     - 否则若为全HOLE空白起点且本拍有程序半区真实old材料写 → 由实际旧写合成首单元 `M7_FORM_OLD_MATERIAL_ORIGIN`。
  3. 反馈：仅对本拍实际 accepted production（`accepted_production`当前转移字典）且实际产品材料等于当拍 `eval_rule` 期望输出的单元恢复token并推进ack；否则记录 `M7_FEEDBACK_SOURCE_INVALID`，不恢复。恢复出的状态没有 provenance 标签可供伪造；旧产品材料存留但无当拍生产不会触发反馈。
- 作用域：post-old row1 S!=1（如旧SEAL S1→S2）整步跳过，返回旧精确后继，无候选事件/写。

## 5. 持续运行、更新与反馈

- 普通9拍固定测试：步1空白旧写→形成unit0；步2 unit0生产/形成unit12/反馈；步3 units0/12生产/形成unit24/反馈；逐步形成至7个单元占满冻结空间；第8/9拍无新空位但全部7单元继续实际生产/反馈， 状态大小每步恒定1906字节（同schema）；无累计计数器耗尽。
- 单机制因果：阻断unit12生产则下一形成P改变（`[1,0,2,1]` vs正常`[1,2,1,1]`）；同时阻断unit0/12则无形成；反馈阻断unit12保持token0，单键恢复token=1仅改1材料格/H/credit不变，下一拍恢复生产反馈。
- 混合库存/无当前生产：旧真实写占据unit0产品格8并阻断unit0生产，同时阻断其余生产，产品通道完整但无有效当前生产 → `M7_RAW_INVENTORY_NOT_EFFECTIVE_PRODUCT`，不形成、不归因。
- 旧核心写/生命周期：旧真实写改变unit0核心系数破坏签名→post-old不再识别unit0，无unit0生产，旧字段保持；旧SEAL S1→S2→scope=false、trigger=false、events=[]、inner精确旧后继。双同值旧写接受2关系，旧写值保持，观察账本保留两写者（状态本身不存标签）。
- 观察/检查点：record True/False inner/complete/credit/H/checkpoint一致；record=False无事件/obs；checkpoint往返一致；outer hash/结构/核心源码/pins/额外provenance字段拒绝；单键X-only仅1材料格变化，H/credit不变。

## 6. 明确边界/未闭合

- **无持久历史来源标签**：M7以当前完整冻结状态的物质不变量（签名 P/F、空位、H）决定资格，以当前转移实际 accepted 生产事件作为形成/反馈证书；不保存或声称过去形成历史的认证。因此 D M6 的4类 provenance 字段伪造/标签交换在该设计中无字段可改（额外字段被拒）；但恢复一个“预置已签名P/F”的合法冻结状态会被当作当前组织，无法区分其是否曾由形成产生——这是当前状态语义的边界，不是历史认证。
- **入口程序半区限定**：空白起点规则合成仅由冻结合法 old 写落在程序半区offset>=48触发；内容半区offset<48不触发。该区分利用冻结48内容/44程序结构，不是任意目标选择，但仍是候选法则的固定域限定；不是从绝对空机无程序自然产生。
- **组织饱和/更新**：固定92格最多7个非重叠span单元；空间饱和后可持续生产/反馈/阻断/单键恢复，但没有清除旧单元并在同址完全替换新单元的机制；形成规则依赖贡献集合/阻断变化，未证明任意规则网络改写或开放进化。
- **固定元法则**：21对齐网格、span11、product offset8、系数解码/形成公式、程序半区限定仍是研究者固定设计；无随机/学习/目标反解；独立 D 可作代数/边界反证。
- **旧写账本**：old accepted footprint/多写者仅当前 observable，不落状态；双写者历史联合来源不在完整状态中；旧冻结与候选提交仍为post-old分组仲裁，非重写冻结关系组合器形式化单事务；成本抽象D04未过；D04/source/Stage9/10未过；无自然运行/READY。
