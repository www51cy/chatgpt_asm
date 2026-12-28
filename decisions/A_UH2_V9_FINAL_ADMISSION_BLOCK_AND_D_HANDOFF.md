# A · UH2 v9 最终准入复核：接受独立 D 阻断，限定修复范围

- 日期：2026-12-28；受审精确提交 `d7ebc47efb2503d8c979348fc9aa0030b7c894e7`；前序 `6499ef7713a9944c276b989c1bbd59109f4ad910`。
- 裁决：**BLOCKED_NOT_ADMITTED**。本窗口参与过 v8 接合，故本轮只作 A 技术核验并接收单独 D 审计执行窗口的否决，不能冒充独立 D 准入。D 是单独逻辑审计窗口、共享当前执行环境，不是指定 d282 物理宿主。未签发真实准入或用户授权。
- 证据：[A 零原生反例脚本](../science/Q-GAP13-5_UH2_CONTINUOUS/verify_v9_long_receipt_and_storage_counterexamples.py)、[A 实测](../science/Q-GAP13-5_UH2_CONTINUOUS/a_uh2_v9_production_blockers_result.json)、[A 预检独立复算](../science/Q-GAP13-5_UH2_CONTINUOUS/a_uh2_v9_independent_preflight.json)、[D 独立审核](../science/Q-GAP13-5_UH2_CONTINUOUS/D_UH2_ORIGIN200_V9_INDEPENDENT_FINAL_REVIEW.md)。

## 有效继承及本轮实际核验

1. 远端 `main` 在受审点一致；相对6499ef77 ahead=1、behind=0、7路径，仅裁决、CURRENT/HANDOFF、runner/adapter/verifier/preflight，受审CI push run 52203832963 completed/success。远端四件 SHA256 分别为 runner `8690d8eccff3224e7f186d941465408eb4e356eca71abaedb9f68504ea0d33a5`、adapter `471585e214fdfc0b814915451c34ae5636744bccfa638bd4fbfba0c116dd06d2`、verifier `8617c9cd8a290d54ecfc0af3cd28f90408ca01cfba6c7fe31ea3718ede707c97`、preflight `e38ef75fa84e16cf116677a656fbd9df2a892655e82daccf380ccbe52685a28f`。
2. 15冻结物理/证据锁 + 5工程锁的本地SHA256、远端 Git blob SHA1 20/20 匹配。原根 SHA `e941beb38a11d2e982d01ee6ea7f766b7c52b25b011717a77772fbbd7309c75e`，tick/cursor=0、68488 tokens，原草案仍 DRAFT_NOT_AUTHORIZED_NO_RUN。
3. 隔离复算 verifier，GIT_ALLOW_PROTOCOL=file、PYTHONHASHSEED=1/2，均退出0，41 tests、16 guard、0 forbidden、0 native、真实 claim 未创建；两次字节一致 SHA256 `d80929d09f4a8491169cb2cb3f5d1e52600391ec1ae60f4a0b4594a4c2d89f62`。与原远端报告仅 host_identity（本窗口 d0ccf5373076:90f7ad191093bd0b）和本地 Git 初始化 snapshot 60515 对 58497 两字段不同，其余一致。并未重复真实目标端点10拍测试，也未访问生产运行ref。
4. 接受 v9 生产接合、假回调不冒充真 PASS 及保留科学冻结的有限工程增量；但既有预检没有覆盖以下长规模/故障反例，CI不能代替 D 审计。

## 三项阻断（P0）

**P0-1：终点与失败回执都存在确定性不可写。** 68488/128 向上取整为536段。每次发布回执至少含 head 与 manifest_sha256 两个64字符哈希、staged/published 两个40字符 SHA，光哈希值536×208=111488 B，超过 runner RECEIPT_CAP=65536 B。A 调用真实 persist_failure_receipt，最小化四字段列表产生143692 B，245段已65704 B（244段65436 B、还没计实际的其他字段）；三路径全部拒绝，实测无一最终写入。D 采用既有真实夹具回执形状，536段539603 B，66段即超限，三路径0写尝试。即使存储/网络全程正常，v9 总成功回执也不可能写成；异常也可能丧失最终状态回执。禁止以增加小样本代替规模验证。

**P0-2：Git 发布违反写前容量约束。** A 只用隔离 file:// bare Git，人工容量131072 B、回执保留1024 B；初始化前实际分配8192 B，真实 init/config/commit/push/cold fetch 后458752 B，随后才抛 publication storage cap after operation，已创建隔离 UNARMED ref。量化值仅属于小预算夹具，不能声称指定 d282 9.5GB 已实测超限；但证明 v9 不是写前全边界约束，且应急预算可被 Git 临时写入吞没。仍有最坏双副本12343181312 B > 9546563584 B（差2796617728 B，未计根、元数据、Git空间）；接受有界失败而非强求全程保证，但必须能真实安全停止、保存前缀并给出回执。

**P0-3：最终 PUBLISHED 原始对象未必等于 STAGED 冷回读对象。** D 使用既有 JCC1b 单拍历史记录（非 §200 新计算），隔离本地 Git 测试 ref，在 STAGED 验证完成、PUBLISHED CAS 之前对 writer 的191B对象翻转一个字节；最终 ref 仍 PUBLISHED、回执与 tip 匹配、local/cold 47字段相同、scratch 已退休，但 manifest 所需 SHA `02da818d6878abd16b74525a89f7006e8e68ecf0cca5dd54756ea2d19f5e3cc8` 变为 `b46abfff0806aac51b6348c417e502b348a20dd06e1413426afa05376d0db01b`。此为实际受控损坏的完整性反例，不是外部恶意管理员威胁模型；最终只冷读 STATE 不够。D 原件及脚本随本轮归档。

次要：authority-only 的 production_fields_ready 仅判断 D，未综合 user；执行入口仍拒绝缺用户必须字段。A v9 的明文合同要求用户直接绑定三字段并通过 D SHA 间接绑定 URL/mode，故缺这两个直接字段本身不是绕过；若明确提交冲突值却被忽略，应拒绝，并与只读查验输出合同统一。

## 限定下一步（零原生，非运行授权）

用户已允许不能独立复审时另一个窗口复审，本轮已实际调用独立逻辑 D 窗口并取得 BLOCKED；不需要再召集其他审查者重复同一失败。仅允许下一工程窗口修复上述三个实测反例：
- 回执分账：逐段持久化有界 receipt/manifest 哈希链，最终成功/失败回执只保留固定上界的摘要、已证前缀、链头与失败位置；536段规模测试与晚期失败三路径写入验证；不得丢失逐段证据。
- 将 Git 临时写/残件纳入真实隔离额度或可证明写前界限，回执有独立不可被 Git 消耗的余量；用真实小预算 Git 重跑负控，计入初始化/clone/fetch/pack/失联残件，不只在事后测量。真实9.5GB方案和目标容量吞吐仍未证明，不因此重开通用分布式平台。
- PUBLISHED 事务校验父链、仅 STATE diff 白名单，冷读精确 PUBLISHED commit 的 manifest/对象逐字节哈希，确认与已经核验的 STAGED 对象相等后才退休 scratch；复现单字节损坏必须拒绝。
- 同步修正只读 production_fields_ready/明确冲突字段；冻结物理、原根和输入不动，保持路线B及同步冷回读策略；不追加原生拍，不创建真实 claim/生产 ref 或凭证；在修复后提交、回读，并由独立 D 仅针对差异及整条最终界限复审。

科研意义：上述是原始科学证据采集与安全终止的真实反例，不是机器动力学的阴性实验，也不是新科学能力。旧 I08 长程证据与 v8 真实端点10拍验收已结项、不重复；固定最新版 UH-2 从 §200 原根自然计算尚未发生，不能用历史异物理或夹具代替。用户本人仍须对最终精确版本、指定单宿主、run_id、原根、68488预算另行一次性明示授权；D 正式准入和用户授权未同时存在前不得执行。真实目标宿主未在本轮进入；本窗口与独立逻辑 D 的 native_calls=0、真实 claim/生产ref/用户凭证均未创建。68488 预算未消费（本轮）；GAP13/U10/共同Φ OPEN，Stage9b/10未过。
