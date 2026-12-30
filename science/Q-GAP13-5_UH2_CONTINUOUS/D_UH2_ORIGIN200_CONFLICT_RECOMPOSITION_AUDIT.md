# D · UH-2 origin200 冻结 pre_rel 冲突重解析独立审计

2026-12-30（Asia/Shanghai）。裁决：**LIMITED_ACCEPTANCE_WITH_HISTORY_AND_COST_SCOPE_CORRECTIONS**。
受审 main ef5a704d7bf4539cb3c303c75ea77c58b7fbacb8，含主提交4997283370266383d750b030b5ea090101571f1b，继承D审计27658c329c703e83c8b9756bbea28d4d7b968544。远端比较仅8项分析/构造输入/管理文件变化，无冻结物理、生产原件改动。生产原件固定430d3dad4ca6251c861843ed886789826e62d8ec。
5件 A 文件 SHA256 与裁决全部一致（详见机器可读结果 inputs_sha256）。旧v3源码到新v3仅正确过滤 same_value_firstfill_trace 一行；旧结果除该表过滤为精确21条外完全相同。R3 的10非零+1 root、60条跨29个来源步正确；R1/R4/R5已修正固定夹具边界。

## 1. 独立实际计算
从前轮真实生产缓存复用全部270事件，逐条校验生产manifest对象/压缩和raw SHA及已认证CLOSE锚。根据 v2 精确集合独立选出270，使用冻结 relations.derive、UH2 _effective_reads、_prepare_composition、_compose_ub1 和 _latent_history（不调用原生入口），将原件 offered、activation、activated、accepted/rejected、conflict、rows、history_after、latent_retained/cleared、compare/charged/credit 逐项核对。270/270通过，native=0。本轮不重做已完成的40001原件扫描或前物理阶段；固定 pre_rel 及 history_before 来自原件。
- 3999 offered，3171 eligible，2152 accepted，1019 rejected conflict；原件合法COMMIT，composition cost=0。
- 对3999个单关系移除：828 inactive，1880 accepted移除后行矩阵不变，272矩阵改变；178 rejected移除后恢复接受，其中152矩阵改变，26矩阵不变；841仍阻塞。所有固定快照局部组合合法COMMIT，不是实际自然拍。接受集增加361、删除2152。
- 191 conflict 事件（P0 73，R0 69，两者49），570种值组合；296个最小移除选择，259行矩阵变化、198 P0变化、118 R0变化、0子体材料变化；逐个对齐 A 的296条 outcome（包括选择、被移除关系、接受集计数、行字段、比较成本口径）完全一致。7孔竞争事件均覆盖。
- 数学域：这里每个冲突写者仅写单个P0或R0字段，分别令V_f为冲突字段可选值，n_f(v)为该值写者数，则每事件最小移除数为 sum_f(sum_v n_f(v) - max_v n_f(v))，所有最大组并列组合均为最小选择。全部191事件与枚举相同；这不是一般多字段关联写者的公式。样本范围之外不作推断。子体同拍不变源于被移除和新接受的候选只写控制/供值，已有子写是同一个pre_rel派生，不需要把“不变”解释为未来功能保持。

## 2. 新反证：行矩阵相同不等于完整未来状态相同
A 代码 state_changed 只比较 rows2 != orig，单关系移除所称“完整状态不变”过强。UH2 history_after 是真实未来有效状态，accepted effective reads 清除潜在差异，故关系可在写值覆盖的同时承担独有历史消费。
本轮对完全相同夹具，按冻结历史保留规则复算：
| 项目 | 行矩阵不变但 H 改变 | 矩阵及 H 均不变 |
|---|---:|---:|
| 1880 个 accepted 移除矩阵相同 | 88 | 1792 |
| 26 个冲突缓解且矩阵不变 | 3 | 23 |
| 37 个最小仲裁矩阵相同 | 5 | 32 |

2152个accepted单移除共151个改变 H；1019个rejected单移除共16个改变 H；296最小仲裁中27个改变 H。例 step1 移除 WRITE@0，原行矩阵逐字不变，但 history_after 的 (0,11) 0→1、(0,12) 1→2，是真实历史消费差异（未执行后继拍，不声称功能必要性）。同样 step1 移除 SET0@12，矩阵相同而 H 的(0,54)1→0、(0,55)0→2。
因此 **1880 不得作为完整状态可替代证书**；即便1792个矩阵/H相同，还需核对真正发生的资源、代价、未来状态以及候选控制条件。R7及下一候选夹具须同时比较 X、H、清除/保留集合与资源字段。无必要人为增设外部历史标签。

## 3. 成本与选择口径
A 的639和5950准确是296个互斥备选的移除关系数、被移除关系的 compare 权重之和；不是191个事件各选择一个仲裁后的总数，更非实际运行节省。
按每个冲突事件只选择一个最小解，移除数总计383；83事件存在并列最小解。若假定移除关系在比较前被免费排除，191事件的 compare 权重差值范围3404..3706（每事件分别取最低/最高）；不含仲裁代价。冻结 UH2 对全部 offered 关系先计算 compare，之后才激活、判断冲突和组合。若在比较之后实施抽象过滤，原compare仍全额已付；本夹具 composition cost 原来为0，过滤后为0，故未实现compare节省，资源变化仅为独立假设。真实候选必须计算形成、筛选、优先/仲裁、数据读取、历史消费等全成本并比较预算，不得以5950声称工程节省。

## 4. R7 冻结规则与构造方向边界
“字段上多值冲突全部拒绝”仅适用于本次191个非材料P0/R0冲突，不能推广为 UH2 整体法则。冻结 unified_basis_v1._prepare_composition 明确允许合法三态材料冲突使用普通材料表组合，不是全拒。R7 statement/conclusions 的泛化应缩到非材料及其他不可组合冲突；候选不得破坏已存在材料表组合能力。最小移除数学给可选解集合，不证明最大组/仲裁/放宽冲突为普遍最优，尤其不得由研究者使用已知未来孔或目标格预选胜者、把选择算法外生植入后称内生组织。候选可保留全拒或其他可验证对照，检验相对当前组织反证的真实改善。下一研究应使用固定输入、成本与失败条件，比较局部完整未来状态和后继功能对应；若只是选赢家、状态变化或按孔修补，不构成科学能力增量。
 
R1–R6的本轮修正接受。R7可作为有限构造证据，但须补入上述H/成本/冻结规则范围纠偏。validation_protocol中固定快照来源仍写209旧缓存，下一候选应以本轮认证270精确列表、191冲突事件与83并列事件为输入（不是全部270均有冲突）。D提供全部296个最小解的 H 差异、清除差异与两种成本口径，作为B/C直接消费的sidecar。不建议为了这些纠偏重跑原自然轨迹或再重复账本分析。

## 5. 交付与边界
d_uh2_conflict_recomposition_verify.py SHA256 bc350497f7bef6cd3d14dc620ced7778c4cef26ae3a1709bb44601c38c1398b9
d_uh2_conflict_recomposition_result.json.gz SHA256 1c7f01ac90535d9cf89020dd239066e24657509fdc5b5564703ee1dbc20be86a（解压 ae42e81b4bb804cacecb0f0558f5191285fb25dad36860a2c059369ac9b4d146）。
复算 python -B d_uh2_conflict_recomposition_verify.py WORKSPACE > result.json。WORKSPACE 中 audit_recomp 放精确五件受审A文件；audit_v3、audit_v2、audit_increment、audit_v20 是前轮D精确文件/冻结源码/生产缓存，按上轮D报告恢复。270步由固定v2账本字段导出，事件和CLOSE均从固定production commit manifest恢复，不依赖A自报本地路径。原始数据已在生产分支不重复提交。未独立重取所有40001事件；未进行候选后继功能实验和新自然运行、不修改冻结物理、原件、CURRENT/HANDOFF。Stage9/10仍未通过，旧68488预算已耗尽。下一步B/C零原生候选构造与固定夹具后继验证，经独立D与A复核，任何新自然运行需另行授权。
