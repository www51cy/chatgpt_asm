# D 独立复审：UH-2 origin200 长程 runner v10

- 日期：2026-12-28（委方会话日期）
- 受审远端精确提交：`dfdae2fefff199d0c9edbaff424853b58e792a4c`
- 继承 D v9 否决：`e3a046f5620f11544dc3ef0dc3f5883f5c0f9c2c`
- 角色：D 独立逻辑审计执行者；未参与 v10 工程构造。与 A 共享物理工作环境，但各自独立 scratch、独立复核；不是独立物理宿主、外部签名身份或对候选宿主 d282 的认证。
- 正式裁决：**BLOCKED_NOT_ADMITTED**；不得签发该精确版本准入，不得执行真实原生转移、真实 claim 或生产 ref。

## 一、版本与范围核验

GitHub 确定 v10 提交是 v9 审计档案提交的直接后续；独立 D 以精确提交获取文件，比较原始 Git blob 与本地 hash-object 并计算 SHA256。

| 对象 | Git blob | SHA256 |
|---|---|---|
| runner | 92de23f49553663f4ffbedd74eb8f3b4d8686731 | 3a0f88728029f586e3c227aa625ab45b9b2f2b6c6ef3f3fa9d9019b7bcef7aa3 |
| I08 适配器 | ba70a69108ead233852b691d222f37ef5c1ae77b | ac94deb9da71a847e7ad779411eb7a526e0e466ad3f616a2a72187b3afe21652 |
| verifier | 8f8262416a9099a6f7eeabc72121377faf9a2949 | 49ec97d08ac1eca5911f89e170dca0b9f18cb1f1ffa52fa8e7cf2938af8afa82 |
| v10 集成 verifier | 4604e64e597fb5487064d1b803e714874a586a1a | 2830ada9786b3b79171551889bb0b71b61a604b9e61f8ff206b32d10f28b1318 |
| v10 预检原件 | 5126c7720b5cb0a3e919c74cc3e8d0da2e13612c | a4d90b6112d3e79fd9899e6e74de9b02e22c5af2c88b4ed5ef9ee24fbb905b45 |
| v10 集成原件 | 3e00f5ebd279ce43ce580e2e172ce246baaf53a5 | 8ad72837fefdacedcda8fc8bcbea714a33f9312d73c473420301f3405afbc7f2 |

限定单宿主合作式科研范围、固定双副本与安全停止策略不变。审计不是通用分布式存储、身份签发、抗恶意管理员或共享基础设施压力测试。

## 二、v9 问题的有限修复认可

v10 已将逐段回执分离为有界文件、规范字节 SHA 链、固定摘要；代码避免 v9 的确定性 536 段回执列表超 cap。v10 已加入初始化与分段 Git 写前软件预留及失败残件重扫；可排除 v9 的小限额初始化先写后拒绝反例，但未证明 Git 临时空间有硬上界。v10 的 PUBLISHED 在旧段内重新复核当前段 writer、最终冷树与 STAGED 数据，检查 PUBLISHED 的父链和 STATE-only diff；有效覆盖 v9 的当段、PUBLISHED 前单字节损坏反例。D/用户五项生产字段及 readiness 一致性在源代码中已修正。

v10 仓库记录的 45 项与 10 拍 fixture 是有效有限工程证据，不足以证明本次独立 D 找到的跨段、终局及异常容量缺陷不存在。下列测试不是重复旧网络小样本，也没有新增原始科研转移。

## 三、P0-1：跨段 STAGED 可腐蚀过去已确认的证据

**实证：实际隔离 Git 双段发布仍返回 fixture PASS，但最终 PUBLISHED 的已确认旧段对象不再符合其 manifest。**

具体源码：
- adapter 267–274 行从上次期望 SHA 初始化 writer，只检查旧 STATE 的阶段、seq、count 和 head，随后新 STAGED 调用锁定 I08 CAS。
- adapter 231–241 行没有验证从上次 PUBLISHED 到本次 STAGED 的预期新路径白名单或既往树不变。锁定 `cloud_execute/driver.py` 32–46 行将整个 DATA `git add -- DATA`，未约束 STAGED 的 diff。
- adapter 296–304 行 PUBLISHED 父链与 STATE-only diff 校验，只对本次 STAGED 之后的变化有效；最终冷读只核验本段数据，不能捕捉新 STAGED 已经引入的旧段损坏。
- runner 723–740 行终局比较本地档案及先前冷还原档案，不能独立证实最终外部 Git ref 的全前缀完整性。

D 使用冻结的 JCC1b 旧两拍原件，回放夹具的每段仅有一拍。实际 Git bare 端点仅 `file://` 测试分支，强制 `GIT_ALLOW_PROTOCOL=file`；采用既有 runner fixture 入口与历史事件读取，不调用任何自然 step。第一次 PUBLISHED 正常提交。第二次 STAGED 前模拟一次本地 sparse 配置漂移（令旧段物化），并将旧段一个 201 B 已跟踪对象翻转首字节。后续调用原始 v10 transition、cas、冷读与 runner 终局判断，没有直接修改远端 bare 的对象或 ref。

结果：
- fixture 输出 `PASS_FIXTURE_REPLAY_ONLY_NOT_ADMITTED`，真实 `executed=false`；local 与 cold audit 完全一致（94 字段），PUBLISHED tip 与 summary 一致；scratch 已退休，publisher_failed=false。
- 旧段 manifest 要求且首次 PUBLISHED 的真实对象 SHA256 为 `0a552e383cd9f02c2740d145e23bab997189bd367ce8267b5d3ed1bd1a9bd8e1`。
- 第二段实际 STAGED 与最终 PUBLISHED 的旧段对象 SHA256 均变为 `c6530442aa6cb2da7f0ae739a042b2fbf447d0b536494f7c64efbb3f36f1188c`。
- 真实 Git diff 证明第二段 STAGED 包含旧段对象修改；其后的 PUBLISHED diff **仍仅 STATE**。因而原有当段校验没有发现整条科学证据发布树已不一致。

不是声称 GitHub 已实际损坏，不是模拟恶意管理员攻击；这是单宿主合作式环境中旧内容意外变更的接受性反例。此问题足以阻断正式准入。

最小修复：对每次 STAGED 提交实施明确 diff/树白名单：仅可新增本段 manifest 与预期对象路径、更新精确 STATE，旧段路径及 blob 必须与上次确认的 PUBLISHED 不变。此约束应在推送前核验实际 index/commit，并在独立冷回读验证该精确父链及 diff，PUBLISHED 仍保持 STATE-only 和当前段逐字节核验。保持既往段提交与链头，终局复核全前缀 Git 增量不破坏历史；不要求每段重复下载整个旧档案。

## 四、P0-2：分段回执链在终局没有独立回读

**实证：删除一份曾正常持久化的前缀回执后，runner 仍输出成功，并声称两份回执均存在。**

adapter 34–43 行 append 创建有界回执时有可靠单文件 fsync/回读；106–115 行 summary 仅读取内存 `self.receipts` 与链头；319–327 行只更新内存链状态，并未验证之前的回执仍完整存在、字节不变。runner 最终 723–740 行只审核本地和冷档案，使用 publisher.summary()，没有从磁盘独立读取并校验整条回执链，也没有在终局实施独立目标 ref/父链/段数一致性证明。已有集成 verifier 的正常链校验不是实际生产 runner 终局门禁。

D 用同一两拍、双段真实本地 Git 发布夹具。第一段 PUBLISHED 后写入回执；第二段 STAGED 前模拟旧回执文件意外丢失（只删 scratch fixture 的 `segment_00001.json`）。后续程序仍返回 `PASS_FIXTURE_REPLAY_ONLY_NOT_ADMITTED`，两个档案 audit 完全一致（94字段），summary 报告两段两回执、publisher_failed=false、最终链头与第二份回执 SHA 相符。但磁盘回执目录实际仅有 `segment_00002.json`，其中 previous_receipt_sha256 恰是丢失的文件 SHA，链前驱已无法从现有文件恢复。

最小修复：终局必须回读准确 536 份（按实际 budget/segment_size 计算）、规范字节、顺序号、count、前驱 SHA、链头；回执与实际 close manifest、最后 root/head/count、各次 Git 父链/manifest/PUBLISHED commit 关联；目标 ref 最终实际等于确认的 tip。失败路径区分已独立核验前缀与回执不确定，不得把内存计数冒充可复核的磁盘记录。回执目录缺失、任何一字节改变、延迟写入/失败及丢失前驱的负控应拒绝成功。

补充条件性风险：runner 730–739 行仍在终局内嵌 `local_audit` 与 `remote_audit` 两份对象；冻结 archive.audit 的 Lifecycle.result 含不固定长度的 lineages、productive、halts、revivals 等详情。不能证明实际 68488 生成的终局 JSON 必低于 64KiB。若超 cap，异常处理仍保留这两份字段再走三路同 cap 失败回退。无法在零原生条件下断言真实数据必超限，但应将长详情独立固化为带 SHA 的附件并重建固定大小失败回执，不复刻 v9 的同类失败。

## 五、P0-3：Git 预留仍不是硬边界，失败回执可被挤占

D 独立静态核验：adapter 245 行固定按段长预留，128 步对应 110362624 B；216–226 行实际执行浅 fetch、checkout，再测量；Git 端点不支持 blob filter 时可以回退，累积历史树或 pack 占用不受本段上界约束。runner 360–377 行 reserve 是账本预留，并没有设置独立物理配额。adapter 204–215 行重扫后若实际占用超上限拒绝；runner 449–495 行即使 emergency 仍使用总 storage bound，若 Git 已越界则连三个紧急回执也可能写不出。A 的 v10 决策已诚实声明未证明 Git 临时峰值，但保留了“超限安全停止形成失败回执”的必要科研要求。

A 窗口在本轮独立复现且向 D 报告如下实际有限反例（A 原件另行归档；D 不将其冒充为自己重复实测）：
- 固定 segment_size=128，隔离 `file://` bare 端点 `uploadpack.allowFilter=false`，16 段 × 16 × 512KiB 合成历史对象（128MiB），人工限额 120MiB，回执预留 1MiB。
- 110362624 B 的软件预留成功，实际 fetch 回退 full pack 134280417 B，已分配 134549504 B，之后才拒绝；残件重扫、accounting_uncertain=true。
- 实占越过总 bound，三条应急回执均被额度拒绝。

这不表示目标 GitHub 当前关闭过滤支持，而证明现有安全停止不能依靠客户端的可降级过滤请求与固定限额预留。单宿主范围内最小修复是约束 Git scratch 使用真正有界的可执行容量（例如候选宿主隔离配额/限额卷并经实际故障验收，或可证明的等价机制）、禁止无法满足容量界的传输降级、将失败回执空间与可能超占的 Git scratch 区隔，实测满历史/拒绝过滤/ENOSPC/中断时明确停止、残件保留、至少一份有界失败回执真实可写。不扩大为跨主机或分布式门禁的要求。

## 六、D 证据边界与裁决

原件：`d_v10_targeted_counterexamples.py`、`d_v10_targeted_counterexamples_result.json`。D 脚本可以在受审 science 目录运行，也支持本轮独立 scratch 布局；强制 `GIT_ALLOW_PROTOCOL=file`，只使用隔离 fixture 的 Git test ref、真实归档的只读事件回放、stub 基础 authority 与受隔离路径保护的 fixture claim 文件，不创设真实 D/用户凭证、全局 claim 或生产 ref。临时 Git 端点已清理。记录 `native_calls=0`、`guard_u1r_calls=62693`（只读 observer 等路径，不计自然转移）、`auth_issued=false`、`real_global_claim_created=false`、`production_ref_created=false`。上述确切 blob SHA 与受审版本一致。

v10 的先前 v9 反例局部修复可以保留，但三项具体 P0 任一足以否决。**精确 v10 仍 BLOCKED_NOT_ADMITTED。** 只接受面向这三项的有限修复与有意义的零原生独立负控复审；不重复既有网络小样本，不重启通用门禁建设。真实候选宿主、长程配额/吞吐、最终原始证据承载仍未经本窗口验证，不得承诺 68488 次必完成。

未取得独立 D 正式准入及用户本人一次性授权前禁止真实原生计算。预算未消费，GAP13、U10、共同 Φ 仍 OPEN，Stage 9b/10 不通过。
