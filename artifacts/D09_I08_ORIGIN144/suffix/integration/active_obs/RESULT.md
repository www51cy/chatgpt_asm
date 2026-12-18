# A I08 活动尾观察缺口的重复历史验证：实际原件有限构造（WAIT_D / LIVE_INTEGRATION_OPEN）

2026-12-18，输入 HEAD 9fea91e19ab797aac361552d198ac6c27c2a1e02，Draft PR #1。继承 M7-T-G 原实际2244→2448、I08 batch_read、suffix 与外部 integration 交付；原 D05 双确认、D09 I-08 接续与资源义务不变。没有新物理、新自然计算、反事实、参考或权威事务。本轮不是 D 审计。

## 真实新交付的经理核验
远端自00ecb63d新增8文件，实际取得外部integration七清单文件并SHA256 7/7相等。执行者报告真实读入口2244冷/热7.085s/5.03ms、2448冷/热8.321s/4.59ms；既有真实12拍内部3376.161s，写路径未测；分离协调器冷8.642s、终库打开0.230s、12拍证书重放1.156s。承认其有限离线工程能力，尚未本机全量重跑其分离试验。源码open_suffix要求2448/v5040全终库、固定g8及实际发布记录，process_tick读取已产生的终库请求、既有plain/obs/段及继承证书。此候选是历史验证器，不是输入仅2244且尚无未来事件时的实际权威写入协调器；不得直接启动204单元或把其时间当整机速度。D原2448后审和新真实候选READY均缺。

## 真正的活动尾成本路径及可计算约束
原M5 CORE（用户原附件，SHA e8a13146…）、真实2244/2448 DB gzip、650操作账本gzip、原M6 catalog重建8个组全部原包SHA，2176份真实观察的原字节/DB obs/units绑定逐项核验，合计228699533B。两个DB integrity_check=ok及原水位精确。直接继承九项固定输入SHA及M5 controller源码。
固定真实204个confirmUnit/observe对：原次序、OBSERVATION_INCOMPLETE→READY/BUDGET_END、连续事务rev、前缀全部旧观察rev及真正缺尾部确认逐项绑定。原controller.act在confirmUnit成功后及observe提交前各调用inspect；M3 inspect→Tail._obs_complete，缺尾使完整覆盖快捷分支不成立，此方法每次重读每一个已封存的旧观察；Mixed.read对每个对象前后执行全租约guard，内容hash与权威hash通过两次SHA检查。由已提交源码及真实历史推导至少408次缺观察检查、887808个旧包观察读取/93309409464B原内容（不是实测磁盘IO计数）。按真实窗口84初始租约、每完整拍加19、当前拍已有观察加1的条件计数，旧全局检查348908544，候选20524032（仅该路径预测，非总墙钟；实际实时运行计数仍待）。这为3376s未分解开销提供具体可反证路径，不声称已经确定全部根因。

## 实际构造及验证
live_obs_batch.py继承原Mixed.read/Sealed/原Tail._obs_complete和I08已有批量读取方法：旧观察依其顺序最多17个一批，仍逐件读取并验证原包索引hash与权威obs hash；每批首尾进行真实Sealed全域guard；不提供未认证字节。原正常完整覆盖快捷分支、未封存/缺观察路径、实际DB/observer/worker/confirm/pack/reclaim均不修改。build_for_resident用原base方法和实际Tail方法的字节码/常量等一致性检查构造（不自动安装）。最小候选而非新平台。
实际2177确认单元收据rev4481及已审2176观察真实SQL as-of投影，原库只读；八组原包重建、SHA全等。原与新有效方法（精确原源码摘取/适配）实际都判观察未完整，真实完整2176快捷支路均真；候选快照无改。实际8租约34816→2048 metadata checks；另用76件M5真实旧原件增至84租约只是压力夹具，不冒充2244实时现场，365568→21504。两次完整复算result.json逐字节相同，SHA 27168ffb56c316b527314c4edf9ec3a29f5817213470d98dcfe635df326ade36。原方法8租约0.618/0.643s，新0.330–0.360s；84租约原1.169/1.212s，新0.374–0.389s。每次仍认证228699533B，无削减内容读取；计时为本机有限夹具，不是外部真运行加速。错误权威hash、错误缓存hash、批内无关组真实路径替换、错误有效方法四拒绝通过；所有原输入和8组原包前后SHA保持。初次取文本catalog时附加换行导致pin拒绝，删除传输添加的换行恢复原字节；首版复算脚本未成功执行至构造，修正后两次完整结果一致。0 advance/权威事务/参考。
限制：批首尾检查削减重复守卫次数但扩大单次检查间隔，需D审查原租约信任边界、故障停机及非分离实际活动尾适用性；本轮只读投影与租约压力验证，不是live接入、并发写/掉电/独立持久域验收，真实204回归尚未允许。不宣称消除93GB重哈希或O(1)。

## 复算
从固定HEAD取得原件，按result.json的SHA置INPUT_DIR：engineering/d09/m3/{m3,store}.py；artifacts/D09_M7_DYNAMIC_PUBLICATION/m7integration/integrate.py；artifacts/D09_M7_TAIL_ADMISSION_PREREG/m7tail/tail.py；同任务m7tg/continue2244.py（命名original_continue2244.py）；D09_I08_ORIGIN144/suffix/integration/coordinator.py；D09_M6_PACK16/catalog.json（无尾换行）。原DB为live132_tf2/delta/integrated/authority/ledger.db.gz与m7tg_2448/delta/integrated/authority/ledger.db.gz，分别原样解压为db2244.db、db2448.db；原m7tg_2448/delta/tg-operations.jsonl.gz保持gzip。M5 CORE原附件ASM_M5_ORIGIN128_complete_CORE.zip。无新增物理原件，旧原件按固定HEAD引用不重复入库。
执行：python -B verify_live_obs_batch.py INPUT_DIR M5_CORE --output /tmp/new_result.json --timings /tmp/new_timing.json；cmp /tmp/new_result.json result.json。两个实测计时文件仅记录实际时间，不要求复算时间相同。

## 裁决
M5唯一正式权威。限定接受外部测量和分离验证器、本轮实际原件投影与批量内容核验；不接受为真实整机接续、速度或I1/I2通过，9a有界、9b/10未过。真实D与下一外部科研主机零推进接入义务见[HANDOFF](../../../HANDOFF.md)。只有独立D终点和具体真实接入冻结候选READY且旧授权全部条件成立，才可能激活原唯一工程回归，不能让分离候选自动触发。冻结不改，禁止145拍、反事实、CI/部署或长程自然运行。
