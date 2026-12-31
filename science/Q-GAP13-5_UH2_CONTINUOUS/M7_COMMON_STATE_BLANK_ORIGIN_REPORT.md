# M7 机器构造与零原生评估报告：冻结共同状态、全合法域容量、无累计寿命闭包与全空白原始材料组织

- 日期：2026-12-31
- 角色：B/C/Codex 联合成果（候选/评估/测试/数学）；独立 D 审计与 A 裁决尚未进行
- 输入提交：`518aa3e27e49ddc64463b8346469a08ea6e5e07e`
- 任务：`M7_WHOLE_MACHINE_COMMON_STATE_IDENTITY_RESOURCE_LAW_AND_ORIGINAL_MATERIAL_ORGANIZATION_RECONSTRUCTION`
- 状态：**候选工程评估完成（M7_COMMON_STATE_BLANK_ORIGIN_PASS）；待独立 D 审计/A 裁决；零新自然运行，无 READY_TO_RUN，Stage9/10 未过**
- 交付：
  - 合同 [M7_CANDIDATE_CONTRACT.md](../../artifacts/M7_COMMON_STATE_IDENTITY_RESOURCE_LAW/M7_CANDIDATE_CONTRACT.md)
  - 数学 [M7_COMMON_FROZEN_STATE_BLANK_ORIGIN_AND_RESOURCE_CLOSURE.md](../../mathematics/M7_COMMON_FROZEN_STATE_BLANK_ORIGIN_AND_RESOURCE_CLOSURE.md)
  - 候选源码 `artifacts/M7_COMMON_STATE_IDENTITY_RESOURCE_LAW/m7_candidate.py` SHA256 `d0522530dd44093a4ab7250a478070a717ed3b68fc88df74791b885c97a839f7`
  - 评估 `evaluate_m7_candidate.py` SHA256 `46579747ab083ffe1d9fd0fe1344faf111cedf34eaeb1c4bfeb1aaa1d9c18dd6`
  - 测试 `test_m7_candidate.py` SHA256 `b3923bd4594ea2a7a9dd1fb4dcff8802f2bf424532e46c49baf16cd671bc2564`
  - 结果 `m7_capability_result.json` SHA256 `55bba5cc0880489de7561a92ff508a990f2a5ab7b15ff81f016fd625dbf2f3e5`

## 1. §58 五问回复

1. **为何产生 M7**：D M6 证明普通旧写填核心的内生入口与有限递归，但反证：MAX_WRITERS=8 拒合法旧机 9/10/11 写者及非触发9控制；MAX_SEQ=4096 形成全历史累计寿命；语义错误 provenance/单格标签交换仍授权组织；入口仍 7/8 预置规则字。根因是局部候选外挂有限元数据，不是共同状态/身份/资源律。
2. **继承什么**：M6 内生填充/当前快照/生产证书/有限递归正反证；D M6 8–11 写者、4096 边界、4 语义坏来源、标签交换反证；M1–M5/R1–R22 资产与反证；冻结 U1-R 全合法域状态/转移/关系/历史/生命周期/资源/观察/archive 与 D04/Stage 边界。
3. **新问题**：能否去除所有附加 provenance/seq/writer 状态，使共同状态等于冻结完整状态从而全合法旧域容量/历史长度闭包；用当前状态不变量+当前转移生产事件替代可变标签；从全空白材料经真实旧加工形成组织并固定资源内持续运行/更新？
4. **能力增量**：M7 固定域实测全旧 writer 容量 8/9/10/11 精确通过；高 tick 状态继续无累计寿命；全空白 row1材料经真实旧程序半区 WRITE 合成首规则单元、移除激活/改供值/内容半区对照阻断；9步固定测试至7单元饱和后持续生产/反馈、状态大小恒定；模型无 provenance 字段可注入（额外字段拒）；旧核心写/SEAL/混合库存/当前生产证书/因果阻断单键恢复保持。
5. **失败如何修正**：若 D/A 判定无历史标签方案不满足历史来源资格（预置签名状态无法区分）、程序半区/稀疏域限定过窄、饱和后无真更新/替换/开放演化、旧新仍 post-old 分组仲裁/成本 D04 未过，应按 NEGATIVE/边界记录，不扩阈值/加标签/加角色槽/重复旧夹具/自然运行；固定域阴性不外推一般不可能。

## 2. 实测结果（FACT，来自已提交结果 JSON）

命令 `python3 -I artifacts/M7_COMMON_STATE_IDENTITY_RESOURCE_LAW/evaluate_m7_candidate.py`；测试 `python3 -I .../test_m7_candidate.py` 输出 `M7_TESTS_PASS`；**11/11 门通过**，`status=M7_COMMON_STATE_BLANK_ORIGIN_PASS`。

### 2.1 共同状态=冻结 HistoryWorld，无容量/累计寿命状态
- `M7World` 唯一字段 `state`；完整镜像只有 `inner`（冻结 HistoryWorld image）；无 provenance 标签、writer 数组、seq/epoch 计数器、外部侧表。
- Checkpoint 文档仅允许固定候选/结构/源码/ROM pins/inner 字段；注入 `provenance` 字段（即使重算 outer hash）被 schema 拒绝；结构/core pins/源码/outer hash 篡改全拒绝；同 inner 两次 step 行为一致；record True/False inner/complete/credit/H/checkpoint一致。
- 容量：D M6 式合法密集旧 parent n=8/9/10/11 真实同意 WRITE（目标80值1、首填）：
  - 8/9/10/11 冻结旧 step 全部接受（旧信用 34764/34750/34736/34722），旧首填/字段最终保持；
  - M7 record True/False 全部精确接受，无任何 writer bound 拒绝；trigger=false，inner 与旧后继完全相等。
- 历史长度边界：从合法状态 tick=1,000,000 冻结旧 step 与 M7 同进 tick=1,000,001，无 seq/cumulative state 耗尽；complete 大小约1902字节；无 `MAX_WRITERS`/`MAX_SEQ` 常量。
- 旧档案：认证320前像 trigger0/320；inner digest/旧观察/H/credit 320/320精确；record False/True完整状态一致。

### 2.2 全空白原始材料内生组织形成
- `make_blank_origin_fixture`：合法普通 `compat` 状态，row1 S1材料92格全HOLE（无预置P/F、无有效规则字、无标签）；row0 active parent 为冻结旧程序，首拍真实WRITE向row1程序半区格90写值1。
- 初态识别单元0；冻结旧 step 接受真实 WRITE 写格90=1；候选以该实际 old 材料写为原料，按统一 payload+R 合成规则 P/F，在首个空span base0 形成 unit@0（事件 `M7_FORM_OLD_MATERIAL_ORIGIN`，P `[1,1,0,2]`）；旧写格90=1端到端保持。
- 精确因果：
  - 仅移除 R0 历史激活差异 → 旧真写为空，M7 trigger=false、events=[]、inner精确old；
  - 旧供值由1改2 → 形成 P 变为 `[1,2,0,0]`，实际写值因果改变形成规则；
  - 旧写落在内容半区 offset5（<48）→ 不合成组织，trigger=false、events=[]。
- 后续普通：步2 unit0生产、形成unit12、反馈；步3 units0/12生产、形成unit24、反馈；步4–7形成至 base72 共7单元饱和；步8/9 全部7单元继续 `M7_PRODUCE`/`M7_FEEDBACK`，每步 complete 大小恒1906字节，无累计计数器；旧写格90保护保持。

### 2.3 当前生产证书、无标签来源与库存
- 生产/反馈均要求本拍 `accepted_production` 当前转移存在且实际材料==当拍输出；无持久 provenance 字段可伪造/交换：
  - 注入 provenance 的 hash 一致 checkpoint 被拒；
  - 单键使 token0 后无当前当拍生产 → 无反馈、token0不复活；
  - 阻断 unit0生产+旧写占据其产品格8并阻断其余生产 → 有效产品空，记录 `M7_RAW_INVENTORY_NOT_EFFECTIVE_PRODUCT`，不形成、不归因；旧格8保持。
- 旧核心写改变 unit0 系数破坏签名 → post-old 不识别unit0、无unit0生产、旧字段保持；旧 SEAL S1→S2 → scope=false、trigger=false、events=[]、inner精确old；双同值旧写2关系接受、旧值保持、观察保留两写者（状态无 writer 字段）。

### 2.4 因果更新/再形成/反馈恢复与工程
- 阻断 unit12 生产：下一形成 P 从正常 `[1,2,1,1]` 变为 `[1,0,2,1]`；同时阻断 unit0/12 → 不形成；形成规则依赖实际当前有效生产集。
- 反馈阻断 unit12 后 token=0；单键 `with_material_cell(12,1)` 仅1材料格变化、H/credit不变；下一拍 unit12恢复生产并反馈 token1。
- 输入 token0/1/2 产生3种运行时R与3种形成P。
- 显式成本项 scan21/producer4/formation4/feedback2/arbitration组1/conflict/old_footprint_check/commit2；步1/2/3成本29/37/44，credit差额逐拍等于总成本；辅助边界和合成 FORMATION_COST 压力对称拒绝对称；默认archive最小credit14610。
- 输出/旧账本：旧 accepted footprint 全字段/首填最终对账；旧中间 digest/final digest分开；record True/False一致；checkpoint往返一致。

## 3. 边界、NEGATIVE 风险与待审计

- **无历史标签的来源取舍**：M7取消所有 provenance 字段，资格由当前合法冻结状态物质不变量（签名P/F/空穴/H）决定，形成/反馈由当前转移 accepted production事件认证，因此无标签交换/字段伪造通道；但恢复一个“预置合法签名P/F”状态也会被当作当前组织，无法认证其历史是否曾由真实加工形成。若 D/A 要求持久历史来源认证，此方案可能被判不足；这是当前状态语义 vs 历史认证的显式边界。
- **入口域限定**：仅当 row1 全HOLE且本拍真实旧写落在程序半区(offset≥48)时合成首规则；内容半区(offset<48)写不触发。这利用冻结48内容+44程序结构，是固定候选域限定，不是任意目标选择；从绝对无程序/无旧写的空宇宙不能自然产生。初始仍依赖普通冻结旧 parent 程序（非候选规则字/标签）。
- **稀疏域与饱和**：识别要求材料至少一个HOLE、仅在稀疏域激活，以保持密集old档案精确。固定92格最多7单元；饱和后生产/反馈持续但没有清除旧单元并同址替换/递归产生全新规则网络的机制；只展示阻断/反馈/材料扰动改变后续形成；不宣称开放演化。
- **固定元法则**：对齐网格4/span11/product offset8/系数解码/形成公式/程序半区限定均为研究者固定元法则；无学习/随机/目标反解；独立D可测代数/边界反证。
- **旧新提交**：仍冻结旧步后post-old分组预提交仲裁，非代冻结关系组合器形式化单事务；旧multi-writer联合来源只在当前观察账本不落状态；成本抽象D04未过；Stage9/10/自然未过。待D审计后A裁决。
