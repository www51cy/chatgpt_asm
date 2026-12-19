# §163 生产关系因果实验独立准入审查

**D · READY_TO_RUN · 执行前审查。** 受审提交为 `340462a3520cc4f1680a0d6472eb0e9a8439c790`，工作分支为 `engineering/e1-e2-u1-matrix-contract`。通过 GitHub 读取 Draft PR #1，确认同一 HEAD、开放、未合并。裁决绑定 `run163.py` Git blob `c2b92d6ada9d24a95e63ddbfd1798da15130662b`、`protocol163.json` blob `d9c8d6084a2fa5698dc566fb94d967d623af60b5`、`INPUT_SHA256SUMS` blob `4bdd39361c21dd78f55ea0ac981454242b99977b` 及该提交内的依赖。A 须在版本一致时另行显式授权一次固定运行。本文新增整机拍数为零。两份真实切点检查点尚待事实复算，两个反事实结果均未执行。[Draft PR #1](https://github.com/www51cy/chatgpt_asm/pull/1) · [交接](../../artifacts/U1_FUTURE_STATE_CLOSURE/production_relation_causality/HANDOFF.md) · [runner](../../artifacts/U1_FUTURE_STATE_CLOSURE/production_relation_causality/run163.py) · [协议](../../artifacts/U1_FUTURE_STATE_CLOSURE/production_relation_causality/protocol163.json)

## FACT · 输入和原始证据

- 在 Python 3.13.5 下，以 `PYTHONDONTWRITEBYTECODE=1 PYTHONPATH="$PWD:$PWD/engineering/interfaces:$PWD/bases/U1/G14J/source"` 执行 `python3 artifacts/U1_FUTURE_STATE_CLOSURE/production_relation_causality/run163.py --preflight`。固定清单的 126 项及 §161 原始清单 7 项均通过，介入子类检查点结构可恢复。另以 `sha256sum -c …/production_relation_causality/INPUT_SHA256SUMS --status` 核对固定清单。§161 原始七个文件逐个与该 HEAD 的 Git blob 对比，磁盘字节一致，再按文件名约定复算清单。冻结 U1 基座和工程实现相对原始归档提交 `0f3879d30be067dee1513ff526dd518e48fd781c` 无差异。[输入清单](../../artifacts/U1_FUTURE_STATE_CLOSURE/production_relation_causality/INPUT_SHA256SUMS) · [§161 原始清单](../../artifacts/U1_FUTURE_STATE_CLOSURE/integrated_opening/run161/SHA256SUMS) · [冻结基座](../../bases/U1/README.md)
- 独立解压读取原始 JSONL，26,246 个状态行的拍号逐行等于 `0..26245`，52,492 行与逐拍 `attempt, done` 顺序精确一致。恢复原始开局和终点，按 UID 读出 4 个 92 格矩阵（开局 1 个、终点 3 个），再捕获的规范序列化字节与各自解压原件逐字节一致。终点节点行等于封存最后一行。枚举开局中所有 list 字段，恰为原始事件文件的 41 类账本。按各列表开局长度取终点后缀，全量 36,236 条与封存账本逐项相等。开局 SHA256 为 `0813e455fcf700c2e0cb416516f7db642164fe711e5b7a089eb7689e80e9378a`，终点为 `70757bf01cd1073eeeb44666e5501daf618238bdd643d9bb54aaaee391f805fa`。[§161 原始目录](../../artifacts/U1_FUTURE_STATE_CLOSURE/integrated_opening/run161/) · [检查点接口](../../engineering/interfaces/checkpoint.py)
- 真实开局还原的类为 `WitnessedWriterHandoffPool`，完整 MRO 40 项及 profile 由原始检查点绑定并逐项校验。实查 `_step` 从 `CompletionWriterContinuityPool` 进入，`_instr_loop` 来自 `DeliveryCursorScopePool`，`_scope` 与 `_after_slot` 先进入 `WitnessedWriterHandoffPool`，`_update_relation_builder` 来自 `EffectiveSourceInheritancePool`，`_grant_birth_relation` 来自 `RecursiveDeliveryPool`，取指与调度入口分别由 `DataflowLeasePool`、`RelationOrderPool` 提供。状态函数为 `candidate_step`，容量 3、TTL 40000、widened、完整单带 SHA256 `12d8a9194bc40351f4f2e504613622b84c18d55c6af76be77887d4de21b59b93`。记录的完整检查点保存 RNG、输入及拍游标、节点、关系、历史和账本，矩阵用于核对材料。[原始开局预检](../../artifacts/U1_FUTURE_STATE_CLOSURE/integrated_opening/run161/preflight.json) · [实际检查点实现](../../engineering/interfaces/checkpoint.py)

## 准入理由

1. **事实门槛及预算。** `factual()` 从原始开局恢复，以一次 26,246 拍重放逐拍检查节点字段，按开局偏移比较全部原始 list 账本，比较完整终点检查点，且恢复重捕获。两个切点在 `step` 返回后即刻保存完整检查点并回读，时间分别为 25793 和 25804。任何事实断言失败会在进入两臂前停止。两臂各自恢复其原始切点，使用同一输入带、拍游标和历史。上限分别为 452、441 拍，合计至多 27,139 拍，固定终点 26245。用标准断言启用的 Python 3.13.5、模块名 `run163`、固定输出目录，仅执行一次。完整切点回读和两臂起终点在正式执行时仍须实证。[runner 124–186 行](../../artifacts/U1_FUTURE_STATE_CLOSURE/production_relation_causality/run163.py#L124)
2. **两层干预。** 25793 切点的 51 步长是 UID8→UID9 原生出生授予，原生后续分配发生在 25801。步长臂一次删去 UID9 的单个 token，检查点差异约束其他所有状态字段。25804 切点已经记录 UID9→UID10 的首次实际交付及写端契约。写端臂保留契约、游标和累计交付，只在匹配 pair 且真实 `_scope` 守卫生效时跳过整个专用地址选择。继承 `_after_slot`、生产关系编译、资源及调度均继续按实际执行。合成槽源自 25804 拍末材料、25805 原生 slot 与供值收据，原路径地址 61，抑制地址 51。无效供值、无步长及非目标对照通过。该夹具是条件槽证据。剥离步长同时取消依赖它的交付及写端形成机会，写端臂同时抑制保留字优先和后备空格搜索，因果解释对应这两条路径的总贡献。[干预代码](../../artifacts/U1_FUTURE_STATE_CLOSURE/production_relation_causality/run163.py#L34) · [游标作用域](../../engineering/candidates/u1_delivery_cursor_scope.py#L14) · [写端继承](../../engineering/candidates/u1_witnessed_writer_handoff.py#L32)
3. **真实命中判据。** 写端臂只有在两个候选地址有效且不同、分支记录的绝对 trace 偏移确有同拍同 UID／PC 的规范化子 WRITE、子 UID 和实际写址均相符、相同 pair 又有实际 delivery advance 时才计命中。该 advance 由原生写入 trace、寄存值、实际受体格和有效供值共同守卫。作用域访问、地址投影、无子 WRITE 或同址写端绕过各不足以证明命中。步长臂由切点确认 token 确实撤销，并用后缀真实目标写入与 advance 对齐解释实际作用。无命中时据实保留该边界。[命中汇总](../../artifacts/U1_FUTURE_STATE_CLOSURE/production_relation_causality/run163.py#L158) · [advance 语义](../../engineering/candidates/u1_recursive_delivery.py#L128)
4. **形成和实际消费可读。** 独立将 §162 的 92 行供值逐项对齐原生 WRITE、实际前一 READ／LOAD 收据、游标事件和受体逐拍矩阵。事实 25793 授予 stride51；92 次实际交付后，原生出生 26182，授予 6→53、stride47。UID10 的 5 个后续子 WRITE 表达都无子代，后继 `advance` 为 0。对同一供值逐项只替换目的地址，按程序地址取末写并以 `gcd((destination-source) mod 92, 92)==1` 筛选，独立得到原生指针投影 8 格、无授予，步长与联合投影各 92 格、各 21 个合格末写，分别条件产出 6→83／77 和 6→53／47。动态验收从各臂原件按 `BIRTH` 关联 `grant`，分别认定无出生、出生无授予、相同或不同授予，再以相应 UID 的后续真实有子 WRITE、同一 token 的 `advance` 和原生生产事件判读消费及生产。runner 留存完整账本，分臂状态中的总计仅作索引。77 是固定供值投影值，实际机器结果可另有授予、无授予或无出生。[§162 原始对齐 CSV](../../artifacts/U1_FUTURE_STATE_CLOSURE/production_relation_factorization/relation162.csv) · [实际编译入口](../../engineering/candidates/u1_recursive_delivery.py#L74) · [投影结果](../../artifacts/U1_FUTURE_STATE_CLOSURE/production_relation_causality/successor_relation163.json)

## 边界与运行后核验

正式执行后须核对实际拍数、完整切点与起终点、三臂逐拍及逐槽原件，并按仓规汇总顶层 `run163/SHA256SUMS`。runner 已生成单文件 gzip 和分臂清单，顶层清单可根据已落盘原件零拍汇总。第一次独立合成测试用尚未求过 profile 的新对象做比较，发现首次捕获会物化已有 `input_tape_sha256` 缓存。正式路径先恢复并校验 profile，两个真实原始检查点的完整矩阵非干扰比较已通过。

此准入只覆盖固定候选方程、单输入历史及两个事件边界。§148 的祖代贡献因果证书和一般生产必要性超出本实验；9b／10 仍未通过。独立动力学裁决待实际完成后的原始账本。[既有边界](../../artifacts/U1_FUTURE_STATE_CLOSURE/production_relation_causality/RESULT163_INTEGRATED_CONTRIBUTION.md) · [raw 格式](../../decisions/U1_RAW_ARCHIVE_FORMAT.md)

## 执行后独立核验

**D · 有限结果通过。** 授权提交 `3f97dab5566c3a0d5287920bcb717329af78e883` 沿用上述 runner。事实臂的状态、尝试、事件、完整起终检查点这五个 gzip 解压后与 §161 原件逐字节相同。三臂 54,278 条顺序尝试与完成记录对应 26,246＋452＋441＝27,139 拍。22 项分臂哈希及 10 份检查点恢复重捕获通过，两份分臂未干预前像分别与事实切点逐字节相同。两臂起点变更仅含审定的介入字段及介入类身份，各臂账本与完整终态中的日志后缀一致。D 新增 0 拍。[三臂原件](../../artifacts/U1_FUTURE_STATE_CLOSURE/production_relation_causality/run163/)

受审原始归档提交为 `2eae0307a6936d2fa5e8bef8a2228a5a89ae702c`，三臂顶层清单所列 24 项逻辑原件对应的本地存储文件与该提交中的 Git blob 24/24 一致。

| 实际运行 | UID9→10 写入 | UID10 原生出生与关系授予 | UID10 后继证据 |
|---|---|---|---|
| 事实 | 92 次 WRITE，92 次交付推进 | 26182，6→53／47 | 5 次无子 WRITE 表达，0 次后继分配或交付消费 |
| 撤销步长 | 25801 仍分配，60 次 WRITE，0 次交付推进，终点 19 内容格、0 程序格 | 无出生、无授予 | 无 |
| 抑制写端选址 | 首写已在切点，之后 91 次 WRITE 与推进，31 次真实抑制命中，首例 25805 写址 61→51 | 26182，6→83／77 | 0 次子 WRITE 表达、后继分配或交付消费 |

事实与写端抑制臂的后 91 条动态供值时序和原生源收据逐项相等。两者各有 44 条有效来源的程序末写，按实际账本重算关系分别来自 26177 和 26151。两个出生均满 92 格，程序 27/44 格改变，出生时 PC3 由 `[0,2,0,0]` 变为 `[2,2,0,0]`，抑制臂出生程序没有子 WRITE。固定窗口内，撤销已有步长使这一生产未完成，抑制写端选址改变了实际后继关系和表达，保留了原生产出生。下一周期关系消费未观察到，9b／10 维持未通过。[实际反事实原件](../../artifacts/U1_FUTURE_STATE_CLOSURE/production_relation_causality/run163/writer_use_off/) · [先前条件投影的适用范围](../../artifacts/U1_FUTURE_STATE_CLOSURE/production_relation_causality/RESULT163_SUCCESSOR_PROJECTION.md)
