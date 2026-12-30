# D · UH-2 origin200 v20 因果账本 v2 独立增量复审

2026-12-30（Asia/Shanghai）。裁决：**LIMITED_ACCEPTANCE_V2_REMOTE_METADATA_AND_GROUPS**。

受审 main `222a9cbf67555f07ce242375bd76aef27664e892`，父提交为上轮 D `09c15c4cb768608482876a467e1d8c4b1b8ecde2`。生产原件固定在 `430d3dad4ca6251c861843ed886789826e62d8ec`；run_id `uh2-origin200-20261228-03`。本轮零原生转移；继承上一轮独立 118 拍 / 5546 字段语义复算，不重跑实验、不修改物理、原始数据及 A 管理文件。A v2 程序、结果实际 SHA256 分别为 `efed1f3d27b966a5da76c462aef4df8a622447effd8694144cd1bbdfa9be12f6`、`ceea29cecdeb0d6882d3762ffcdd9cc938dddf7d090460978ad13fe43915ff67`，与裁决一致。

## 1. 独立的远端锚认证

全部 313 份 production manifest、313 份实际 CLOSE payload 已从指定远端版本取得或继承此前的同版本认证缓存。逐段解压、核对象 SHA、CLOSE canonical SHA、连续序号/区间/前锚/root/检查点锚；逐项交叉对齐 160,256 条事件/边界/attempt/verified 文件声明（每类 40,064），另有 CLOSE 和原始 root/identity，清单共 160,571 项。CLOSE 原始总字节 31,063,091；所声明四类 payload 字节合计 551,237,702。该部分是清单与 CLOSE 的真实原件核验，不是所有 551 MB payload 的独立回读。
- root raw SHA256 `e941beb38a11d2e982d01ee6ea7f766b7c52b25b011717a77772fbbd7309c75e`；
- root canonical image digest `4bd77a2f9d7c390e042c1ad381e029d1ff0a873d5390333efb0e012bec4d1ce4`；
- CLOSE313 head `88340703cfdc635b09f78e8ef423255d12d26f787bdce74e4eff863d411fee49`。
均与 A v2 对齐。CLOSE313 封存到 40064，分析截至 40001，二者不混淆。

## 2. v2 共同生产证据独立复核

基于前轮已经取得并认证的实际事件，重新从 209 个不同事件逐条重建 v2 的完整列出群组/候选及实际读者，而非只比较计数字段。对真实 pre_rel 使用冻结关系 derive；调用监控禁止原生转移入口，native=0。

| 项目 | 实测 |
|---|---:|
| 有效子格变化 / 完整 writer group | 163 / 163 |
| 参与实现的 WRITE 关系 | 273 |
| 多写者首填 | 26 / 60 |
| 首填供值群组核对 | 60 / 60 |
| 其中多供者首填 | 58 / 60 |
| 被引用供值步 / 多供者步 | 38 / 36 |
| 被引用供值关系 READ / LOAD | 107 / 55 |
| 孔访问事件候选和竞争字段 | 23 / 23 |

273 个子写关系均有真实 P0、R0 GET；共同实现不是关系不可替代性的证明。721 accepted 子写总量与全量无遗漏前提下，448 是未参与材料改值的关系（不是 558），不可解释为无功能贡献。A 的完整扫描计数（533 个有 offer 的 S2 拍、497 次门写复活、1571 活跃、38430 安静、721 accepted 等）保留为绑定的 A 全扫描事实，D 本轮未独立遍历全部 40001 event payload，不能升级为 D 全量动力学证明。

## 3. 本轮新发现：区分最近供值与材料产生

38 个被引用 R0 供值步中，25 个实际改变 R0，13 个未改变 R0；60 次首填中 **21 次** 的最近供值步属于未改变 R0 的组。故“最近接受的 R0 供值”不能等价于“R0 当前值的最近有效形成”，更不能等价于功能来源或必要原因。
162 条供值关系均重建真实 GET 和 old_only；一共 162 个 old_only 字段，不能作为真实 GET。38 组中仅 2 组的实际 GET footprint 数为 1，其余 36 组有多个不同实际 GET footprint（footprint 包含字段与值，不代表独立功能）。A v2 supply_step_groups 只记 kind/address/word/value；本 D sidecar 补了实际 GET、old_only、有效差异支持和 pre/post R0 值。实际读者与同值共供可以证明历史实现层，不证明去掉某条关系后未来不变，亦不得把同值写判为无效功能。
 
## 4. 完整性负控

在隔离临时副本用 39999..40001 真实三事件调用 v2 worker：原件接受；缺 event、压缩字节变动、raw SHA 不匹配、自洽重绑但错误 tick、重绑但 before/after 断链全部拒绝。v1 的缺失静默跳过已修复。

保留限制：在仅调用 worker 的不可信夹具中，改安静事件 image.cursor 并重新绑定该事件压缩/raw SHA 到本地 CLOSE，保留其声称的 event digest，worker 仍接受。该负控不是对真实 archive 的篡改，也不是整个 v2 扫描在锚不变时会通过。v2 完整扫描核本地 identity/CLOSE 链，却未内置外部可信 root/head，也未对每个 event image 重算语义 digest；因此整体归档必须从可信提交固定外部 root/head。此次已独立固定真实 313 段锚，所以不阻断对实际 A 账本的限定接受；不再为了理论上任意重锚反复改造长程通道。

## 5. 下一科学关口建议（不是运行准入）

A 方向正确：重点不是更多长程传输或简单放宽竞争，而是共同生产组织和持续性。B/C 以 D sidecar 的 actual GET、old_only、有效供值组和 23 个孔访问事件为实际输入，先在固定历史 pre_rel 上证明同拍候选集合的替代性/必要性（不改冻结物理、无原生转移）；把“固定接受集合的局部写覆盖”与“重新解析竞争后的可实现集合”和“未来因果必要性”分开。追踪 21 次同值供值首填向前的最近有效 R0 变化，并将 7 个上游竞争孔事件纳入控制时序。构造验收须关注能否保持 60 格生产、形成新有组织功能，不能把 92 格作为下一代硬约束。60/92 材料形成不等于出生、功能继承、递归积累或开放演化。Stage9/10 不升级；无新自然运行授权；旧 68488 单次预算已耗尽，不重新消耗。

## 6. 可复算交付

- `d_v20_40001_v2_strict_increment_verify.py` SHA256 `7798add97080b76619f35ae345c7baa01d049e83456af21ab9a1098db51bd2e3`。
- `d_v20_40001_v2_strict_increment_result.json.gz` SHA256 `38dbe04b60ec9cdb883e66d21c95cb0048f50cc23edfbd3ca756b09010ad25c1`；解压 JSON SHA256 `4c4201fae174c77b3bd389bd13b58caf2d801b8c394ca397d84974638289191e`。含 313 段锚、全部 163 子格变化读者、38 供值步/60 首填关联、7 个负控结果。
- 复算命令：`python -B d_v20_40001_v2_strict_increment_verify.py R P F > result.json`。R：受审 v2 repo-relative 程序与结果、data/segment_NNNNN/manifest.json 和 objects/<chunk-sha> 的 1..313 CLOSE；P：前轮 D 218 事件缓存同一 data 布局；F：此前独立 v20 审计缓存（冻结源码/observer、segment1 root/identity、segment313 真实事件与 CLOSE）。P/F 的恢复来源为前两轮 D 审计程序及固定 production commit，不需要新增机器拍。
