# U1H11 有序读-发布与跨输入后继消费：ORD-1 实际执行说明

- 任务 ID：`U1H11_CAUSAL_ORDERED_READ_PUBLISH_AND_CROSS_INPUT_SUCCESSOR_USE_CONSTRUCTION`；角色 B/C/Codex。
- 输入基座 `448ff79a`；V1 错误 `059dbfcf` 零转移；独立纠偏 `431caacc`；V2 runner/pins 预注册 `3874e671`；结果 `u1h11_v2_result.json` SHA256 `93517b964cb578ecc8715df91b68dcb6e9060ba7d0367cc29b5a2d5b5ba6de56`，ledger SHA256 `c97d2415e895ac226f35aae1c97fa34a0d4239ec14fd35f8061b55577771868f`。
- 规则：同字段多值写仅当全部写者形成单一读→写因果路径（后写在该字段的 stage1 读取来源为前写且值匹配、路径唯一终写者）时允许有序发布，只提交终写者唯一终值；独立竞争写/生命周期冲突仍 unresolved 回退。候选 `candidate_ord1.py` SHA `47acfa4a...`。零新增存储格/永久版本层。
- 实际：40967 tick 旧 `NEXT0@0` 写 P0=30 被新词关系 `NEXT0@28` 真实读取并提议31；ordered chain `[S1:1:0:30, S2:1:28:31]`，终值 P0=31 实际提交，旧非HALT关系保留，旧30作为被读中间版本/staged记录；HALT S=3 被资格生命周期 supersede；独立竞争写负控 unresolved 拒绝，另循环/悬空/同值异源负控 commit_probe 拒绝；C4=true、C5=true、record_false 一致。tick40968 输入改词后候选后继 accepted 关系真实读 P0=31 并写新材料 `[1,40]=0`，C1=true、C2=true。C3=false 因 C3 选择步骤包含 step2 未 applied 的 raw change 而要求所有入选步骤 staged 条件；按原样保留，未改判据。整体 `pre_registered_positive_chain=false`，`positive_chain_count=0`，未改判据/重跑；有限工程发现：单值字段有序读-发布及跨输入后继消费在本固定输入上实际发生，C3 判据选择缺陷需 D/A 审计。
- 边界：固定1×4×3调用、固定 G1 idx44、无自然/Stage/M9/H2/D04；未改冻结基座/旧证据/A文件；旧 V1 错误与预注册保留。
