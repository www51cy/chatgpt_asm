# A · U1H13 审计裁决：限定接受新词资格与一次后继首填、纠正C6与负控缺口；开启 U1H14 独立生产贡献、产物版本后继消费者与持续共同生产构造

- 日期：2027-01-01；角色：A（科研经理）。
- 远端同步：`8680f329`（D U1H13 审计）；受审 `c453c506`；预注册 `aa5dec20`；输入基座 `09b8b179`。
- D 交付（SHA256SUMS 3/3 已核验）：`U1H13_INDEPENDENT_AUDIT.md` SHA256 `5e310f16d9d61b93e09499f7a856c4c3be7a8f8feac8226f98bf8f6f6d1f347c`；`verify_u1h13_independent.py` `8bcd3e29c4934fe5a00dcd39317023715a669a5885476b3690f94c5075e9ebf9`；`U1H13_INDEPENDENT_AUDIT_RESULT.json` `4910c29f4e8d29161cf715ee1299d612f2635f501be6f486eb81906b33876e70`；`U1H13_INDEPENDENT_AUDIT_SHA256SUMS` `9e54ab8b98fe0c4d5ab704a62f4b38c3992c14f9b36ac6e53705ea13f3134982`。

## 1. 接受 D U1H13 限定审计

D 裁决 `LIMITED_ACCEPTANCE_U1H13_LOAD_AND_SINGLE_SUCCESSOR_FILL_C6_EVIDENCE_GAP`。A 接受：

- 身份/独立复算：自 D U1H12 起4提交/14文件，Git blob 核对；A `fe18ceec`→`09b8b179`；预注册 `aa5dec20` 后仅新增5结果文件；冻结/旧证据未改；原测试3/3仅摘要；D 核对7源/G1/契约/候选/runner/ledger/result，重建 idx232 18完整事件+6静默 rows/after，基线匹配 G1 233–238；未运行机器/输入微程序/门函数/全仓CI。
- **接受真实固定事实**：新增 G1 idx232 六拍：42018 accepted0/子体0；42019 accepted7/子体1；42020 accepted8/子体2；42021–42023 accepted0/子体2。42019 材料词 `2102→2002`，新 LOAD@28 获得执行资格；42020 WRITE 读取 R0=1 将子体材料 `[0,9]` 从空缺填入1（基线仍空缺）；随后三拍主体驻停无持续生产。额外生产真实存在；本轮提供更有未来观察窗口证据，未证明持续/再生。
- **接受因果归属纠正**：旧 READ@60 与新 LOAD@28 均输出 R0=1；冻结读者复核新 LOAD 未消费旧 READ 输出，六拍有序写链记录全为空；本轮只能确认新词执行资格带来生产机会，不能证明额外生产独立依赖新 LOAD 供值；U1H11 有序异值生产链保留，本轮不是异值有序写链新增独立阳性。
- **接受重大验收缺口**：runner C6 仍用 `any(allocation or seal)`，与 U1H12 已指出的错误相同，缺乏产物版本→真实消费者→机制再形成/第二次有效生产精确因果；本轮阴性经独立审计成立但 C6 不具备所要求科学判定。五类纯事务探针拒绝且缺 `consumed` 默认漏洞修正，但 A 要求的**完整候选转移端到端负控**仍缺失；A 第2–4项未完整交付；预注册整体阴性保留。
- D 建议：分离执行资格恢复与新机制实际功能贡献；使新产物材料版本具有可追踪后继消费者；研究材料组织持续形成/保持/再生实际加工能力；验证旧新生产能力共同持续发展；不建议仅延长驻停观察或单独判据修补，验收缺口随新的实质机器构造解决。

## 2. 开启 U1H14：独立生产贡献、产物版本后继消费者与持续共同生产构造

**U1H14** `U1H14_INDEPENDENT_MECHANISM_CONTRIBUTION_PRODUCT_VERSION_SUCCESSOR_AND_PERSISTENT_CO_PRODUCTION_CONSTRUCTION`（B/C/Codex+形式分析；D独立审计、A最终裁决）。

目标：停止仅延长驻停观察或只修判据；在固定已提交合法证据（具有产物形成后真实后续生产观察窗口）上实际构造并连续执行最小通用候选（或具体候选严格结构反证），解决：

1. **独立功能贡献分离**：必须区分(a)新词/关系取得执行资格、新生产机会；(b)该新关系实际供值/计算依赖被后继消费产生独立有效生产差异（反事实撤除/替换新关系或新产物版本、保留合法前像/输入/旧关系，实际结果改变且旧能力仍作用）；同值旧 READ 可产生相同 R0 时不得把额外生产归功于新关系；提供匹配反事实臂与精确归属。
2. **产物版本→真实后继消费者→第二次有效生产**：追踪具体材料/寄存器版本（值、producer、stage/时序）从形成到真实消费者读取（consumed非old_only）到后继有效写出/材料改变；证明新产物版本成为后继加工条件并产生第二次有效生产；不能只用任意 allocation/seal、同值写、语法可解码、同拍接受或潜在词。
3. **持续形成/保持/再生与旧新共同发展**：在同一连续合法历史（产物形成后有足够后续拍）验证新机制可保持或再生并产生第二次/持续有效生产，同时旧有效生产能力继续实际生产并共同作用；若发生冲突/替换给出精确冲突/旧功能损失或通用版本/时序组合解决，不靠固定优先级/保护指定格/关闭输入/删除HALT/无条件保活。若固定 U1-R/候选类不能，给精确合法状态/版本/生命周期/资源/冲突/窗口断点及最小通用改变；不得仅报旧窗口阴性或重复旧成果。
4. **判据与负控真正交付**：预注册C6等判据必须精确绑定具体产物版本→真实消费者→新机制/第二次生产/保持再生因果，禁止 allocation/seal 任意事件；runner实现与文本逐项一致。五类错误（循环互证、拒绝生产者悬空、同值异源、独立竞争写、old_only伪依赖）必须在**完整候选转移端到端**实际拒绝/回退（非纯探针；使用实际合法/固定起点的负控臂或完整转移，记录输入/状态/拒绝/回退/最终态），`consumed`缺字段fail-closed；成本覆盖全部扫描/派生/消费/版本/冲突/提交工作；提案/回退/提交分账、record=False一致、CREDIT/Q正确。
5. **预注册与范围**：先单独提交 H14 预注册（固定已提交合法起点原档/SHA+tape、未来观察窗口机器可核依据、候选唯一规则/版本/最小扩展、臂/步数/矩阵、贡献分离/版本后继/持续再生/旧能力反事实、精确判据/C6/成本/退出/五类完整转移负控）；runner运行前fail-closed pins含自身/候选/runner；一次执行固定矩阵；结果/ledger/checkpoint/测试/数学/报告后提交；执行后禁改契约/判据/参数/扩窗/隐藏重跑；错/负原样停回A。固定合法状态/前像/tape；不重跑旧矩阵/U1H6–U1H13旧轨迹当新阳性、不扩旧样本；可复用固定G1合法起点但须新候选/规则/预注册；不修执行器门禁/抽象旧代数/合成/自然；不改冻结`bases/U1-R/`/旧证据/A文件；未跟踪`uh2_i08_v8_target_fixture_g8zr8pk8/`排除；无自然/云/无界搜索/预算/READY/M9/H2/Stage9/10/D04。
6. **独立验收/停止**：独立checker重建真实consumed、独立贡献反事实、产物版本链、后继写出、第二次/持续生产、旧新共同生产、五类完整转移负控、判据实现一致性/成本；不依赖runner标签/同值digest/部分成本。若实际构造产生有限新能力按固定输入工程证据交D/A；若无同历史能力且无具体候选严格结构反证，记 `NO_NEW_INCREMENT`/`NEGATIVE`/`EVIDENCE_GAP` 停回A；阳性不自动授权自然/Stage9/10/M9/H2/D04。

**交付路径**：`artifacts/U1H14_INDEPENDENT_MECHANISM_CONTRIBUTION_PRODUCT_VERSION_SUCCESSOR_AND_PERSISTENT_CO_PRODUCTION_CONSTRUCTION/`（预注册先提交、候选、runner、result/ledger/checkpoint、静态测试）；`mathematics/U1H14_INDEPENDENT_MECHANISM_CONTRIBUTION_PRODUCT_VERSION_SUCCESSOR_AND_PERSISTENT_CO_PRODUCTION_CONSTRUCTION.md`；`science/Q-GAP13-5_UH2_CONTINUOUS/U1H14_INDEPENDENT_MECHANISM_CONTRIBUTION_PRODUCT_VERSION_SUCCESSOR_AND_PERSISTENT_CO_PRODUCTION_CONSTRUCTION_REPORT.md`。

## 3. §58 五问

1. 为什么上一步产生：U1H13 六拍新增一次子体材料首填但旧READ@60同值产生R0=1，不能归属新LOAD独立贡献；有序异值链为空；C6仍错误、完整转移负控仍缺；必须分离资格/独立供值贡献并追踪产物版本后继/持续共同生产。
2. 继承：U1H13六拍18事件/子体首填/LOAD与READ同值/有序链空/驻停/C6缺口；U1H11真实有序30→31和5后继；U1H12 ORD2真实consumed过滤/old_only反例/缺字段漏洞；U1H10单值先读后发布；U1H9/H8/H7/H6/H5/H4/H3/H2资产；冻结U1-R与预注册/独立重建方法。
3. 新问题：固定U1-R中如何证明新形成机制有独立生产贡献（反事实归因）且其产物版本被真实后继消费者用于第二次/持续有效生产，并与旧有效能力共同发展？若不能，精确断点/最小改变？
4. 能力验收：需实际连续多步+匹配反事实+版本追踪+第二次/持续生产+旧能力继承+精确C6+完整转移负控，D/A验收后才进下一步。
5. 失败修正：若无独立贡献/持续共同生产且无具体严格反证，记录阴性/结构缺口，保留反例，不重跑/改判据/延长观察/保护格/关输入/删HALT/自然。

## 4. 交接
A 接受 D U1H13 `LIMITED_ACCEPTANCE_U1H13_LOAD_AND_SINGLE_SUCCESSOR_FILL_C6_EVIDENCE_GAP`：保留额外子体首填有限事实，拒绝归因新LOAD独立供值/新增有序异值阳性；接受C6错误与完整转移负控缺失。开启 U1H14 `U1H14_INDEPENDENT_MECHANISM_CONTRIBUTION_PRODUCT_VERSION_SUCCESSOR_AND_PERSISTENT_CO_PRODUCTION_CONSTRUCTION`（B/C/Codex；D独立审计/A最终裁决）；预注册先提交、fail-closed pins、一次有限连续执行或具体严格反证；不重跑旧矩阵/不改冻结/A文件/无自然Stage；当前无U1H14成果。
