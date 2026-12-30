# D 独立科学审计｜UH2-MCL1 R9 严格接口、工作量及功能反证
- 日期：2026-12-30；受审 `6425d02696ab0de35a52a5252bfe6fa2663df8b4`，tree `438222d25d290d5f020da6f4fb192af6a226ccb4`；A 裁决 `02e35c46d4245a7210f6d4aef7bfa01a0fcffb70`；继承 D `e8ed4e94647f43bd5a6562de93f87854a9750ec7`。
- **LIMITED_ACCEPTANCE_R9_WITH_ACTIVATION_ORIGIN_AND_COST_CORRECTIONS**：接受合法域修复、有限算法精化、固定窗反证；不接受来源认证闭合、完整资源闭合、新功能积累或 READY_TO_RUN。无新增原生运行（guard native=[]），旧 68,488 授权不得重用，Stage9/10 未过。
- A→B/C 共两笔，11 个变动文件，冻结 bases、原始证据没有变化；B/C 未改 CURRENT/HANDOFF。D 不替代 A 裁决。

## 1. 独立原件核验与实跑复现
从生产提交 `430d3dad4ca6251c861843ed886789826e62d8ec` 新取 28 原始对象块，连同既有 D 缓存重建稀疏 archive，按 SHA、manifest、CLOSE 锚及 gzip/raw 身份认证 318 事件／163 段（依赖此前认证 root/head，不是全部 40,001 事件重取）。
受审 SHA256：
- core `5a3d5124d8aec030f51e4e53f751b0809e22e0b51ee820a51228245073ab9e29`；
- interface script `1238c4aff35396e965c632398208a3f75e76e46bc8f56d9e737e5af9b98d9ba5`，result `99e47106f1ec419275ea6ce3965997515abdb5d3ca58ad45917cbbdc00f2b014`；
- functional script `c1de98ff32362b8b9ff3d0b37e1aa84f60505db6d96e1b68538fbd741514754b`，result `189e607a84f3ba487e0f0b59ffaff737d3ca277ab176905ce620aecadb26c553`；
- math `42c7a6ea0d6a52b546825ef484a855eea93b84829e2d3b0f3d58135e1151f5f0`。
在隔离目录使用精确受审脚本、冻结基座、D sidecars 实际复跑两程序：接口成本 JSON 逐字节一致；功能 JSON 除本地 archive 路径外全部字段相同（13 targets、26/26 合法干预完成、9 个目标所属夹具×6=54 个冻结后继完整前后状态核对）。15 是原 R8 夹具池，R9 功能实际覆盖 9 个，不应记为 15×6。
D 另外实际执行针对性独立检查（基于同一冻结助手与候选函数，不是重新实现整部物理）：191/191 候选接受 ID、选择、行、清除及成本与旧 MCL1 一致；60/60 历史首填格同一认证 pre_rel 上保持原值（局部生产回归，非连续候选轨迹）；既有低层 synthetic material 与 material+control 2/2 复测，合法表结果 2、组合成本分别 8/20，不能据此认定自然可达。

## 2. 接口修复与残余来源缺口
13/13 受审负控、30 起点合法、4/4 预算边界复现。D 特别新增真实 step98→99 完整模型预算拒绝（grant 30148）：CREDIT_REJECT、无清除、保留 pre_rel、slot0 HALT→LIVE 历史与 X 整行相等，补齐原报告仅调用 helper 的边界。接受 World/HistoryWorld 的输入/输出合法域修复；EOF 合法存储与可执行域区分正确。
但合法域不等于生产来源。R9 load_event 只校验本地 CLOSE canonical/schema/segment 与自带 event hash，不校验远端可信 manifest/CLOSE 锚。D 在临时目录复制 step1，改完整 tape 最后一个合法 token 并重新生成 gzip/raw SHA 与 CLOSE；原 CLOSE sha `d2c3a5fe32579d7dffb9b91381df66099b34b9627b9dbcba04606575c896cf9a`，伪造 CLOSE `516141d0e023b8d136e340513b7b659b03c592e95d2bd144b719a415a3bda41f`。C.load_event + state_from_event_post 仍接受。原件未改，D 此轮独立认证 archive 因此没有污染；但受审接口本身尚未证明认证前像/输入身份，不能作为生产入口。generic World 允许 compat，若冻结候选定义限定 unified 则必须单独绑定运行 profile；合法反事实与认证自然起点不可混淆。test_mode 是测试参数不是独立运行权限。

## 3. 成本精化的有效和不足
独立重算 191 个 fixture：offered 3013、eligible 2397、effective read 集基数 30464、mask bit sets 8770；接受 ID 等价 191/191，接受/取掩码路径重写有效。对照旧 8822/88864，只能在明确测量范围中比较。191× pre_rel 计数不等于真实 model_step 的全部工作。
- 在实现中，rel_masks 实际为**所有 offered**分配，不仅 eligible；N·D=912 是 eligible 槽宽模型。step30577 O=20,N=16,D=49，所有 offered 掩码槽宽界 O·D=980；实际整数 bit_length 总峰 454，非内存字节。一般存储界应计 O·D、group/base/temporary masks、eff_cache（保留所有 eff 集合，实际未再使用）、关系、GET/audit 对象及容器开销。
- D 插桩真实 model_step(692→693) 的冻结 valid_token 调用 136,976（2×68,488：输入与输出 World constructor），受审“全路径”公式遗漏 tape 验证、复制、完整状态扫描；原生 World 内部 successor 不重复校验已经验证的 immutable tape，但这里该助手被禁用。不得把验证开销藏入常数或把 helper 输入条数直接当其完整工作界。最坏界须明确 tape 长度 L、位宽、helper 内部、重复数据构造、排序/观察路径；可考虑认证不可变 tape 后复用合法性证据，而非跳过认证。
- core 的预算拒绝在 raw/组合工作已经计算后决定，抽象信用语义与实测相符，不是机器真实执行资源上限证明。D04 仍阻断，不得签发 READY_TO_RUN。

## 4. 功能证据与独立科学纠偏
R9 分类 1/3/1/8 可逐项重现，但类别精义需修订（8 指无窗内“先前 accepted 写之后的 actual GET/效果”，不是完全无 GET）。13 个目标都只是固定合法干预，非自然历史。第一次分歧干预不必等于 t+3 终点值，例如 5448 f11: 0→1、36592 f38:1→0、36592 f9:1→2；不能称对最终值的全部功能证明。
### 4.1 真供值/有效版本
40 次目标 accepted WRITE relation occurrences 中，全部读取 actor R0 为实际写入供值（冻结 relations.py: op=2 使用 get(j,R0)）。报告的 161 条“相同值实际 GET”候选、每次多于一条，是值相同的读集合而非供值因果来源；R0 版本仍要按实际有效变化追溯。9 条被标记 post_prior_write GET 中，独立查 writer pre/post：
- 4 条对应真实变化：候选 5448 f11 有 1、36592 f38 有 2，冻结 36592 f9 有 1；
- 5 条对应同值写，不能把 latest accepted write 当形成来源：5448 f10 两条（5449 同值0→0，5450 读取0再写2，**没有读到该窗新形成的2**）；24402 f9 三条（24403 同值2→2，24404 读取2，1 accepted、2 非 accepted）。
因此 5448 f10 应改为“同值写后读取旧值，未观察后续读取该窗有效替换值”；24402 f9 的冻值2在起点已存在，不能归因新形成。保持 3 个细节变化观察，但两个新增格后继 GET 是 WRITE 读取目标旧值随后覆盖，不构成把新材料当执行规则或供值的机制复用。
### 4.2 决定性四态反证：24402 f9
从真实冻结 24403 后像，固定其他所有字段，只在目标 X 与 H 上组合 1/2，运行一个固定后继（24404），实际得到：

| X | H | accepted | 新增 ID | f9 终值 |
|---:|---:|---:|---|---:|
|2|2|5|无|2|
|1|1|5|无|2|
|2|1|7|[0,60],[0,80]|2|
|1|2|7|[0,60],[0,80]|2|

X≠H 两种方向才开启额外两关系；在保持 X=2 的 H-only 干预也复现新增接受，X=1/H=1 则消失。额外关系是实际读差异导致的历史激活，写入相同值2；不产生非目标材料变化，四组 f9/f10 均为2。故“执行/生产效应”必须限定为目标历史差异激活之敏感性，而非值 1 具有有效加工优势，也非 MCL1 功能损失。这里 D 额外测试是零原生合法固定反事实，非自然可达性。
核心结论：这 13 个目标没有证明新的有效加工机制、保持/传译、后继出生或递归积累。负结果是固定窗反证，不是全未来不可能。不要把库存材料、同值重写、旧值 GET、激活条件变化、规则执行混为一谈。

## 5. 建议 A 裁决
接受 R9 的接口合法域修复和工作量优化、明确有限阴性，保留 60 格局部生产回归和材料表机制；不再重复全账本或只优化选择数量。MCL1 若继续，应以真正的可执行材料形成→有效版本→后继真实规则/供值读→改变加工及再生产的配对反证为门槛，而非提升填孔或 accepted 数。若该机制在给定固定证据中无支撑，A 应允许修改组合律或淘汰该候选，不默认延长窗口或新自然运行。剩余来源/资源缺口仅在选定下一候选后精准闭合，避免管理性循环。无 READY_TO_RUN、无自然授权，stage9/10 未过。

## 6. 复算入口
`materialize_r9_audit.py`：按前序 D 认证 cache 和本轮原始对象清单恢复 318 事件；`verify_r9_increment.py`：独立补测；`d_r9_increment_result.json`：可机读反例。工作区根使用 audit_r9 子目录，前序缓存 audit_v20/v2/increment/v3/recomp/mcl/r8v，受审源码保存在 audit_r9/replay_repo/science/Q-GAP13-5_UH2_CONTINUOUS，bases 链接冻结副本。新对象清单三元组 segment/chunk/step，按固定生产提交取得。两受审程序用认证 archive 及绑定旧 D/MCL sidecar 重放；本轮未从空环境或全量历史冷启动，边界如上。
