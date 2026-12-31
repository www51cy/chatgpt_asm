# M6 机器构造与零原生评估报告：无预授权标签的内生入口、统一主体版本语义与内部递归规则形成

- 日期：2026-12-31
- 角色：B/C/Codex 联合成果（候选/评估/测试/数学）；独立 D 审计与 A 裁决尚未进行
- 输入提交：`53f6aa31918ff082554783fbc70b42d1c4128bdf`
- 任务：`M6_ENDOGENOUS_MATERIAL_TO_ORGANIZATION_ENTRY_UNIFIED_SUBJECT_VERSION_SEMANTICS_AND_INTERNAL_RULE_FORMATION`
- 状态：**候选工程评估完成（M6_ENDOGENOUS_ENTRY_UNIFIED_SEMANTICS_PASS）；待独立 D 审计/A 裁决；零新自然运行，无 READY_TO_RUN，Stage9/10 未过**
- 交付：
  - 合同 [M6_CANDIDATE_CONTRACT.md](../../artifacts/M6_ENDOGENOUS_ENTRY_UNIFIED_SEMANTICS/M6_CANDIDATE_CONTRACT.md)
  - 数学 [M6_ENDOGENOUS_ENTRY_UNIFIED_SUBJECT_VERSION_AND_INTERNAL_RULE_FORMATION.md](../../mathematics/M6_ENDOGENOUS_ENTRY_UNIFIED_SUBJECT_VERSION_AND_INTERNAL_RULE_FORMATION.md)
  - 候选源码 `artifacts/M6_ENDOGENOUS_ENTRY_UNIFIED_SEMANTICS/m6_candidate.py` SHA256 `3e9ec639c59330de936b99e874825163aad40a113b81acbc13b98cf657c202f0`
  - 评估 `evaluate_m6_candidate.py` SHA256 `0beddbe12e57dec71460ae9cb04894849a0a88be06894f834cd19cf8be27e824`
  - 测试 `test_m6_candidate.py` SHA256 `cece7c29d14dbb150b95bd27cd8545dc3e6020e1dc9d97981c908b6e169d9ec9`
  - 结果 `m6_capability_result.json` SHA256 `b0081db7d22a13304e886bd48528ef257b9381be7c4ceb6ee84951cd8840b04e`

## 1. §58 五问回复

1. **为何产生 M6**：D M5 证明实际 accepted 写足迹/同值版本/混合库存拒绝/动态位置/参数规则族有限有效，但阻断：组织资格要求预授权 `GENESIS/SINGLE` 标签，普通 INIT 永不触发；旧核心写/SEAL 后仍用旧前像 units 生产；7/7 语义非法版本被 restore 接受，伪造未来版本无生产获反馈；双写者仅保留最后来源、资源界缺失。A 关闭 M5-v1 并暂停局部迭代，要求普通材料内生入口、统一主体版本语义、严格版本域/生产证书、内部递归规则形成。
2. **继承什么**：M5 写足迹/混合库存/动态位置/参数规则族资产与 D 反证；D 7非法版本、核心写、SEAL、双写者、伪造未来反馈；冻结 U1-R 真实 transition/accepted 写/生命周期/archive；M1–M4/R1–R22 反证；D04/Stage/无自然边界。
3. **新问题**：普通全 INIT 材料如何经真实旧加工成为可执行组织而不靠专用标签；旧核心写/生命周期如何立即约束当前资格；完整状态版本域如何拒绝非法/伪造并绑定当拍实际生产；新规则如何由内部材料/版本/贡献形成并进入下一轮再形成。
4. **能力增量**：M6 固定域实测普通全 INIT 部分 P/F 经旧真实 accepted WRITE 填核心 HOLE→OLD_ACCEPTED_FILL 后在**同一 POST-OLD 当前快照**识别并生产/形成/反馈；普通三拍形成B/C/D并进入后继 accepted 生产；旧核心写改变签名后无陈旧生产；SEAL S1→S2 后整步跳过旧后继精确；严格版本域9/9非法恢复拒绝、未来 provenance 反馈失败且无当拍生产不能复活 token；双写者两码保留；内部阻断改变新规则P并递归影响后续形成。
5. **失败如何修正**：若 D/A 判定普通部分材料入口仍预置夹具、固定元规律/递归不足、旧新一致性仅post-old分组仲裁、写者资源/同值核心资格边界不成立，应按 NEGATIVE/边界记录，不扩充种子/角色/槽/窗口/27扫描、不自然运行，保留反证。

## 2. 实测结果（FACT，来自已提交结果 JSON）

命令 `python3 -I artifacts/M6_ENDOGENOUS_ENTRY_UNIFIED_SEMANTICS/evaluate_m6_candidate.py`；测试 `python3 -I artifacts/M6_ENDOGENOUS_ENTRY_UNIFIED_SEMANTICS/test_m6_candidate.py` 输出 `M6_TESTS_PASS`；**13/13 门通过**，`status=M6_ENDOGENOUS_ENTRY_UNIFIED_SEMANTICS_PASS`。

### 2.1 无预授权标签的普通材料内生入口
- 初态 `make_endogenous_fixture`：合法普通 `compat` 状态；92格 provenance 全 `INIT(tick0,seq0,writer0,value)`，**无 GENESIS/SINGLE/专用种子标签**；row1 P完整、F2为HOLE(3)，初始识别单元0。
- 同拍冻结旧物理真实 accepted WRITE：row0 active parent WRITE relation 实际接受，写 row1 格58（F2）为 `sig_a=1`；旧观察记录 accepted 关系；最终格58保持1。
- 旧写版本：prov[58] 由 INIT 更新为 `tick1,seq1,kind=OLD_ACCEPTED_FILL, writers正旧写者码,value1`。
- Post-old 统一当前快照识别 source base52，core kinds `[INIT,INIT,INIT,INIT,OLD_ACCEPTED_FILL,INIT]`；同拍 active 事件 `M6_PRODUCE base52`、`M6_FORM base0`、`M6_FEEDBACK base52`；最终单元 `[0,52]`；成本51。
- 对照 `complete_signed_init_no_fill`：普通完整签名 P/F + 全 INIT，旧写为同值 `OLD_ACCEPTED_WRITE`（非HOLE填充），识别0、触发false、无事件；证明资格来自实际旧填充加工而非内容预置标签。

### 2.2 统一当前主体/版本/生命周期语义
- **旧核心写控制**（步1后源52/形成B0，attach真实旧writer目标核心系数53值0/1/2）：
  - 3/3 旧 accepted 写存在且最终格53保持旧值；
  - 值1/2（改变系数）使 F 签名失效：post-old 不识别 source52、无 `M6_PRODUCE base52`，记录 `M6_INVALID_SIGNATURE_REJECT base52`；B@0仍作为独立当前有效机制生产/形成；**不使用旧前像 units**；
  - 值0（同值、当前P/签名不变）source52当前仍有效并按当前值生产，核心 fill谱系F2仍在；非陈旧前像。
- **旧 SEAL 生命周期控制**：合法旧父真实 SEAL accepted，row1 S1→S2出生完成；M6 `scope_post_old_S1=false`、trigger=false、events=[]、最终 inner digest 与旧后继完全相等、材料差[]；不再修改新生主体。
- **双写者同值来源**：两个真实旧 WRITE 同拍写目标60值0，accepted 2关系；commit `old_writes_by_cell` 保留两写者码 `[12071740,13067068]`，最终 prov[60].writers 保留两不同正码（升序+固定填充），旧值0保持。

### 2.3 严格版本域与当前生产证书
- **严格 domain 非法控制**：9/9 重新计算 hash 一致的 checkpoint 篡改被 restore 拒绝：
  - 负 tick、未来 tick99、负 seq、未知 kind、空 writers、value99、版本值≠材料、seq>MAX_SEQ、writers码超界；
  - 错误分别为 provenance tick/seq/kind/writer/value domain。
- **伪造/无当前生产反馈**：
  - 将产品 provenance 改为未来 tick2 的伪造 checkpoints restore 被拒（`provenance tick domain`）；
  - 从合法步1状态单键使 source52 token=0（产品三格仍保留合法步1 provenance），下一拍 source52无当拍 `M6_PRODUCE`；反馈记录 `M6_FEEDBACK_SOURCE_INVALID`、attributed=false、token保持0，未复活；证明反馈必须同时满足当拍 accepted production occurrence 与当前版本/值证书。
- 完整状态版本域固定：92条×固定5元组×固定8写者槽；`MAX_SEQ=4096`、`MAX_WRITER_CODE=999999999`；无变长字符串/无界序列/外部侧表。

### 2.4 内部规则形成与递归再形成
- 普通三拍：
  - 步1：source52生产→形成B@0→source52反馈；单元`[0,52]`，成本51；
  - 步2：B@0+source52同时生产/反馈→形成C@12；单元`[0,12,52]`，成本65；
  - 步3：B@0+C@12+source52同时生产/反馈→形成D@24；单元`[0,12,24,52]`，成本78；
  - 形成B/C/D实际进入下一拍 accepted 生产与反馈。
- 因果阻断：步2单独阻断B@0 或 source52，有效产品集合分别为`[52]`/`[0]`，形成P分别变为 `[1,2,0,1]`/`[1,2,1,0]`@12（正常 `[1,1,2,1]`）；步3阻断C@12 使下一形成P变为 `[1,0,1,2]`@24（正常 `[1,1,0,2]`）。形成机制确实进入下一轮再形成条件。

### 2.5 状态派生、观察、成本、旧档案
- 两不同合法初态（source52/P(1,0,0,0) vs source0/P(1,1,2,0)）：最终组织位置/形成位置/规则不同（`[0,52]` vs `[0,12]`，形成@0 vs@12）。
- 单材料合法扰动：source0初态空白格12置0，形成位置12→16。
- token0/1/2：3种运行时操作数R、3种生产输出、3种形成P。
- 规则系数秩分布纯算术：27系数秩1/2/3 = 3/15/9（保留D M5 729有限族事实）。
- 认证320旧档案：触发0/320；inner digest/旧观察/H/credit 320/320精确；record True/False完整状态一致；旧 provenance 按旧实际写/状态变化更新（非触发零候选成本）。
- 观察非干扰：record True/False inner/complete digest、prov、credit、H、checkpoint完全一致；record False无事件/obs。
- checkpoint 绑定候选源码/冻结pins/结构/成本/inner+prov；outer hash/structure/core pins/candidate source/prov schema篡改全拒绝；roundtrip state/prov/checkpoint一致。
- 单键 `with_material_cell` 只改1材料格+1 prov条目(kind SINGLE)，H/credit不变；核心资格排除 SINGLE。
- 显式成本项覆盖 scan21/producer/formation/feedback/arbitration/version_update/old_version_update/conflict/commit；步1/2/3成本51/65/78，credit差额逐拍等于成本总和；默认archive最小credit14610；辅助边界和合成压力对称拒绝；非触发档案成本0。

## 3. 边界、NEGATIVE 风险与待审计

- **入口夹具边界**：内生入口仍是研究者配置的普通部分 P/F 与真实旧writer程序，经实际旧accepted填充核心 HOLE 触发；不是任意全空/任意普通 INIT 状态或自然开局自发形成。旧档案320触发0/320是有限事实，不是所有普通状态的不可达证明；反向，本候选仅有限入口构造，不外推普遍开放。
- **资格强度**：核心六格至少一格 `OLD_ACCEPTED_FILL`/`M6_FORM` 且无 SINGLE 即可识别，其他核心可仍为 INIT；是较弱“实际填充参与”资格，不是全部核心由加工形成；同值旧写保留既有 fill/form 谱系，属于显式谱系规则。
- **固定元法则/递归强度**：对齐网格4/span11/product offset8/统一解码与形成公式仍为固定设计；内部递归是贡献集合/参数依赖与再形成，未证明任意新语言/元律/开放演化；可能仍有代数约化。
- **旧新事务语义**：冻结旧步先执行后，在 post-old 当前快照进行分组预提交仲裁；组冲突整组拒绝（无部分贡献），旧中间 observe.after 与最终 digest 分开；不是把冻结关系组合器重写为单事务的形式化同事务证明。
- **资源/来源**：写者集固定8槽，>8 fail-closed；写者码为固定整数编码，事件账本映射语义；MAX_SEQ界；hash 为完整性校验非恶意宿主密钥认证；双写者仅保留联合码集，不保留每写者独立值历史。
- **成本**：非触发档案旧 provenance 更新不收费以保持旧credit精确；触发拍成本为抽象分项，D04真实微动作/来源准入未过。
- 无自然运行/READY/旧预算重用/冻结修改；Stage9/10未过；待独立D审计绑定提交后A裁决。
