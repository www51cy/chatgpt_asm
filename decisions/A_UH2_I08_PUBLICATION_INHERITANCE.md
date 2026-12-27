# A · UH-2 继承 I08 长程发布工程：原件实测与科研裁决

日期：2026-12-27；A 科研经理；继承 main `bf7e87b9e1a2bac4b10696a7bf620ef04b9e9168`、GAP13/U10/S01 当前坐标、§200 与 I08 的长程证据。非 D 正式准入。结果：**LIMITED_REUSE_CONFIRMED / BLOCKED_NOT_ADMITTED**。

## 1. 纠偏：继承而非重做

§200 的 68,488 拍与 I08 的 68,488 拍长程试验已经执行；I08 有 17 个已发布窗口及 EOF。它们属于各自冻结物理和原始开局历史。新 UH-2 的物理与证据结构不同，须独立从它自己的 §200 初始态验证完整自然历史；不能复制旧终态、拼接谱系、引用旧授权或把过去的出生/功能成绩算作 UH-2 成绩。新实验的目标是固定 UH-2 内生机制的形成、消费、保持/复用与递归积累，不是又证明一次 GitHub 可上传文件。

原始 I08 实际使用的工程：`artifacts/D09_I08_ORIGIN144/window_publish/publish.py`、`db_increment/publication.py`、`continuity/window.py` 的不可变内容分块（512 KiB，已有 gzip 保持原字节）、canonical manifest、hash 校验和唯一创建/回读；`cloud_execute/driver.py` 原则为预登记、运行、STAGED、精确冷读取恢复、PUBLISHED/EOF，旧数据分支非强推更新。旧工作流允许分窗跨 job，与路线B的单一真实执行宿主约束不同；本轮不复用旧工作流/授权/物理或假定已获得宿主连续性。

独立实际下载 I08 数据提交 `e2cab65423d04a4117e00ad10bc1eaac4f9bc80f` 的 EOF STATE 与完整 2,013,112 B manifest，manifest 实算 SHA256 `1423100edcc4d09fb661786d9353d8a4103e574f03952faff9025a4e79a383b8` 与外部状态一致；u=1,164,297，4281 gzip 段、8584 文件、9270 unique chunks、逻辑文件总计 1,888,408,308 B（gzip 段213,041,338 B，SQLite 1,673,093,120 B）；实际重新下载头段 50,683 B / 272 单元及末段23,061 B / 137 单元，均匹配 manifest SHA、范围与字节。不是重核全 9270 对象，不把 I08 体量等同于 UH-2 体量。

## 2. 实际继承验收（零 native）

从 `34e9f5e9091dec4b2076641c287c7457bf03e130` 重取 JCC1b 的 45 原件（逐件与已入库 readback receipt 的 Git blob、SHA256 及 SHA256SUMS 核对）。明确这是 JCC1b 的既有十拍真实事件，归档根 `fff0cbbebb4e21215834e157f62e832a5b72379dc982a340bea12fefa8b95681`，不是原始开局 UH-2 origin200 根 `e941beb38a11d2e982d01ee6ea7f766b7c52b25b011717a77772fbbd7309c75e`。

[有限复算程序](../science/Q-GAP13-5_UH2_CONTINUOUS/verify_i08_publication_inheritance.py) 直接消费 SHA256 锁定的 I08 源码：AST 仅取旧 pack 的实际分块循环、manifest/filebytes、J/H/save（不导入旧物理/授权入口）；把 I08 store/seals/lock 路径白名单替换为 UH2 封段路径白名单；UH2 原有 `uh2_segment_archive.ingest/audit` 担任语义验收。仅 fixture 程序，不是正式 runner 或通用新门禁。运行普通 Python，禁止 -O。原生入口 trace guard 启用。

- 真实已存 10 拍、3 封段、470 核验字段，45 封段归档文件 28,320 B，46 传输文件 31,892 B（45 对象和 1 manifest）。manifest SHA256=`3f75be528a3fe2e97dde5187968846d0abc12325618030ff4f24a52619acedd0`，close head=`ec18e4f1d32b938ec136cca769b1a18f031970e3c5f3446343a791d44dd6d81f`。
- 非生产分支 `test/uh2-i08-publication-inheritance-20261227-01`，普通非强推 ref 更新、expected base；[STAGED](https://github.com/www51cy/chatgpt_asm/commit/9e4bf35a5c793ed498aad5dcc7e0a22981aac050)。使用 GitHub Git object API，非 d282 宿主的原始 Git/raw HTTPS 通道。47 件（46 传输件+STATE）单独从精确 STAGED 提交取回，传输件 46/46 字节等于上传原件，Git blob 一致；隔离新目录直接由远端下载的内容对象复原，旧 I08 filebytes 检验各段原件 SHA/大小。
- 冷恢复的45个文件与输入归档逐件字节长度/SHA一致；41/41 真实原始 gzip/attempt/verified 进一步逐字节与过去 JCC1b 直接对照；UH2 段审计再次 10/10、470 字段、close head 和终点检查点一致。错误 manifest、错误 close head、损坏对象、缺少对象 4/4 拒绝。过时 lease 请求在同一测试分支无破坏地失败，连接器仅返回 UNKNOWN，不声称强一致远端权限证明。
- 冷核验后 [PUBLISHED_FIXTURE_ONLY](https://github.com/www51cy/chatgpt_asm/commit/0fbf6dfdfdaa6fe0a086c1b1b2c0172d4cca2d82) 提交仅修改 STATE；以 STAGED 为 expected head 普通非强推成功，重新按分支回读 STATE 完全一致。没有 production 状态、真实 claim、用户/D 凭证或物理转移。
- [原件](../science/Q-GAP13-5_UH2_CONTINUOUS/a_uh2_i08_publication_inheritance_result.json) SHA256 `68e3aa65be8f26b68b655d376214e8792f8b3ed52412fd76e5ac09e5d29f833b`；复算程序 SHA256 `14c5069a92f958a73909364ab2671bf41e314aadedaa3280a7a3dcc784078856`。复算：从本轮继承 main 精确恢复源文件/依赖和 JCC1b 原件；将旧三个源码按脚本 LOCKS 文件名放在隔离 lookup 目录，运行 `python verify_i08_publication_inheritance.py stage <lookup> <fresh-work>`；从 STAGED 提交下载该测试子目录的 manifest.json 与 objects/* 到 fresh remote 目录（STATE另存），运行 `python verify_i08_publication_inheritance.py cold <lookup> <fresh-cold-work> <remote-dir> <manifestSHA> <close-head>`，对比原件结果中的清单与证据。不能执行旧 I08 runner 或触发真实云计算。

## 3. 科研经理正式裁决及停止边界（§58五问）

1. 上一步真实 4MB 通道验证不代表长程容量；I08 已有真实长程工程，纠正从零造门禁/重复研究倾向。
2. 继承 I08 的已验证通用发布代码、实际旧 EOF manifest 与首末对象，以及 UH2 的原始 10 拍账本、现有封段检查函数。实际继承结果是 45 件可以无损发布、冷恢复、语义核验，并能拒绝错误内容/锚点。
3. 新科学命题仍是新物理 UH-2 在完整原始开局中内生形成有效加工机制、后代消费与递归积累；不以工程继承冒充自然机制形成。本轮只解除“没有可复用发布逻辑”这个工程疑点。
4. 路线B保持不变。下一行动停止通用分布式平台开发；在真实指定单宿主上，以 v7 已冻结状态/逐拍证据和现有段归档作为输入，仅做 I08 发布的最小接合。STAGED/冷读验证后才标 PUBLISHED；分配计账保留迁移残件及不确定性，保留原子 claim/不重试/完整本地原件；实际长程承载容量及失败恢复需目标端点验收。一次单宿主真实运行与分窗跨 job 不等价；未获批准不得换宿主或扩大范围。
5. 成功只证明有限工程复用，不能证明 68,488 拍远端完整容量、真实 d282-run 宿主稳定性或 v7 生产接合。本窗口是隔离20GiB工作区，未接管指定宿主；无真实端点最终绑定/持久原件可控权限，不以代表性 GitHub API 传输伪造目标宿主测试。未取得独立 D 和用户对最终精确版本、host、run_id、68488 步的新一次性授权；禁止启动。若后续承载不能达到证据完整性，停止并保留失败不重跑。无新增自然证据、无物理变化、无科学阶段升级。GAP13/U10/共同 Φ 仍 OPEN，Stage9b/10未通过。
