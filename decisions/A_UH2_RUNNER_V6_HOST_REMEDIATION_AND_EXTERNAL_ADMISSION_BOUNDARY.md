# A · UH-2 长程原始开局准入：v6 宿主纠偏与真实外部阻断

- 日期：2026-12-27
- A 输入 HEAD：`a5a50c4a63a86853db9db10dd32fd826d4628b74`
- 受审旧runner：`168e44079c7ce222e77ec4c2b85edf683583f40d`
- 独立 D 原件：[a12307e5 独立复审报告](../science/Q-GAP13-5_UH2_CONTINUOUS/D_UH2_ORIGIN200_RUNNER_V5_INDEPENDENT_REVIEW.md)、[D 回读与新增反例](../science/Q-GAP13-5_UH2_CONTINUOUS/D_UH2_ORIGIN200_RUNNER_V5_REVIEW_READBACK.md)；前两份归档保持原样。
- 本轮角色：A，工程纠偏与零原生验证，不是独立 D 签批。**BLOCKED_NOT_ADMITTED**；D3宿主缺陷已形成可审 v6 正证，D1/D2/D4外部条件未接受，不签运行凭证，不消费68488授权，不执行机器转移。

## 1. 科研继承与裁决

当前 S01 / GAP13 / U10 / 共同 Φ。北极星是固定元法则、持续开放原料下机制的内生形成、保持、复用、重组及递归积累；工程改动不是机器自身能力。上一步D以真实36→5字节短写、失败结果截断误报成功、初始元数据和块计账缺口否定v5实际准入，故本轮不再构造额外静态机器或做历史配方试验。直接继承U1-R-UH2冻结源码、两份生效微程序、原开局gzip、观察器和既有raw archive；不改物理、调用接口语义、词带、预算、段长、原件及D5撤回。

本轮约束是宿主事务，而非新的自然动力学：设固定待写字节串 P，成功必须有 write-all 已接受 |P|、文件及目录 fsync 返回成功、同一 inode 的最终路径回读 R=P；缺任一条件禁止把局部状态当完整持久化。唯一运行 claim 的任一创建尝试若未返回完整验证，状态是 ATTEMPTED_UNCERTAIN_NO_RETRY，不推断额度可用。设 L/A 为已跟踪常规文件逻辑长度及分配字节（A含所跟踪目录、残片；硬链接多路径允许保守重复计数），正常写前分别检查 L+|P| 和 A+块预测 ≤ STORAGE_BOUND−1MiB；失败回执使用同一总额内预留，不增预算。块预测是本宿主的保守估计而不是对任意远端FS的上界。失败后保留已有字节，任何不确定不得擅自重试。若最终真实执行失败，即安全停止、保留原件，接受部分/反证，不补拍、不改物理。阳性必须是原开局连续68488次真实调用及独立完整谱系与因果验收，不能把本轮工程修复视为阶段9b/10增量。

## 2. v6 实际实现

- D3：create-only O_EXCL/无跟随父目录/dirfd，循环处理有进展的短写；零进展、失配及fsync失败显式失败。文件和目录fsync后再独立打开最终路径，核验同一inode、精确长度及全部字节，返回预期SHA而非截断文件SHA。失败不删除、不覆盖。
- D3：每个全局/本地/远端claim明确 NOT_ATTEMPTED、ATTEMPTED_UNCERTAIN_NO_RETRY 或 DURABLE_VERIFIED；成功只在完整回读后。主回执、同目录备用、宿主备用均沿用严格创建；短写不能绕过备用；三者全部失败显式致命异常，已领claim保留。候选结果/隔离/备用残留在启动前一律拒绝。父目录必须已存在。宿主备用重定向夹具只在临时目录，不以此代替实际远端。
- D4：同一冻结archive的persist/mkdir在宿主运行范围内包装，不改归档源码；逐文件写前块预测和逻辑检查，写后读回，增量跟踪文件、涉及目录、.partial、根元数据、claim、隔离、回执，镜像逐文件写前检查。保留1MiB回执预留于9,546,563,584总上限内；每个回执限64KiB，返回前按caps预估下一单元。storage_before_receipt记录回执写前计账，回执自身仍走相同检查。任意FS额外分配、路径竞争、真实远端配额、持久化语义、失联与突发超cap证据保存上界仍需实证；绝不声称通用硬上界。
- D1：保留v5四提交链，受审提交逐个比对15个冻结blob（之前13项+已存在的2份实际微程序JSON，不修改其内容）。缺blob受控拒绝、双模式拒绝、路径祖先重叠拒绝。合成Git链仅结构校验。所有公开原生execute路径即使合成权威结构有效也显式BLOCKED；内部仅供夹具传入fake回调。本版本并非可原生执行的最终runner，外部端点及身份确定后须集成并交D审查，不能仅删掉硬阻断。
- D2：固定宿主路径保持，祖先真实解析，不再把路径或本地O_EXCL视为跨宿主唯一性。无新增通用门禁平台。D5撤回保持。

## 3. 实测记录（非独立D）

源：[runner](../science/Q-GAP13-5_UH2_CONTINUOUS/uh2_origin200_long_runner.py)、[verifier](../science/Q-GAP13-5_UH2_CONTINUOUS/verify_uh2_origin200_long_runner.py)、[原始结构化预检结果](../science/Q-GAP13-5_UH2_CONTINUOUS/uh2_origin200_long_runner_v6_preflight_result.json)。

| 对象 | SHA256 |
|---|---|
| runner v6 | `94513e126bde06364575a1c6924b5c3f52e411b75abe88fced2d6009a717e145` |
| verifier | `f764064b7a0dca3a114700d5eb7837e0fdf39f55063ea4ca3d03acfc0c090596` |
| v6 preflight JSON | `60fe9013158364afde16948ff369298e3de12ae46d5b908f39534bb9189b6633` |
| 原开局规范SHA256 | `e941beb38a11d2e982d01ee6ea7f766b7c52b25b011717a77772fbbd7309c75e` |

在从固定远端原件重建的隔离目录（不是全repo clone）运行两次最终 verifier：每次34项、16 ARMED、FORBIDDEN=0、native_calls=0，结果逐字节一致；15/15冻结SHA一致。最初夹具测试失败于D global路径字面量不等于真实解析路径，实查本环境 /var/tmp -> /tmp，修正绑定为规范路径、重跑最终版本；没有把失败版当完成版。测试自己生成disposable Git链；绝非实际D准入/授权；测试所有真claim名始终不存在；不允许使用其合成凭证执行真机器。独立settrace guard在子进程与父进程中激活，与runner内部setprofile不同；仅按已知函数名防护，不是对任意隐藏转移的数学证明。首次及最终测试均无实际原生入口调用。

直接结果：
- 36字节在单次write最多5字节注入下完整保存，最终SHA `74e7e5bb9d22d6db26bf76946d40fff3ea9f0346b884fd0694920fccfad15e33`。
- 零进展拒绝、0B残件保留；fsync EIO保留36B残件；同一路径二次创建拒绝；最终回读失配拒绝。
- 主回执截断5B，备用有效JSON；主与备用各截断5B，第三宿主替身回执有效；持续有进展短写能写全有效JSON。
- 全局claim fsync失败：ATTEMPTED_UNCERTAIN_NO_RETRY，其余未尝试，fake=0；远端claim ENOSPC：global/local已完整、remote不确定、fake=0；fake-step失败：一次fake、attempt=1/completed=0，三claim确认；三回执全失败夹具：已领三claim仍在，1 fake，3回执路径失败，显式致命。不是原生计算。
- 根双份元数据12126逻辑字节、计账36864分配字节（含所跟踪目录）；隔离10152逻辑字节，隔离后计账57344分配字节；镜像前限额拒绝不创建目标段；ENOSPC注入后保留1B .partial（实测4096分配字节），增量计账与重新扫描一致；1B逻辑在不足分配预测预算时写前拒绝。数字仅本机、夹具特定。
- D1 正向合成提交链 valid=true、native_admitted=false；完整execute拒绝且六真实绑定名均未创建。路径、schema、commit、blob、缺blob、审计摘要错误分别命中预期拒绝，冻结检查不靠假commit替代。

复算：在精确候选提交的完整隔离checkout执行 `python -B science/Q-GAP13-5_UH2_CONTINUOUS/verify_uh2_origin200_long_runner.py`，可从本轮raw JSON逐项比较。结果JSON含本机host_identity与FS测量；异宿主允许有已解释差异，测试分支和结论必须一致。测试会在checkout卷临时建独立目录并清理，不覆盖原v5预检。所有物理锁取原件SHA，不执行新机器拍。

## 4. 经实际检查确认的外部阻断（不可用合成凭证替代）

GitHub Git commit verification API 对A v5 `168e4407`、D 独立 `a12307e5`、D 回读 `a5a50c4a` 返回 verified=false、reason=unsigned、signature=null；A/D原提交author/committer均root，D回读显示Cywin。不能凭 Git author 字串、账户或祖先关系认证独立者。须由委方确定 D 和用户的独立可信签发身份（签名公钥指纹或可核验受保护签发服务），由D验绑定真实证据；不交私钥、不伪签。

本机 mount 实查：workspace ext4 /dev/vdb，/var/tmp -> /tmp，后者为tmpfs。在该环境，真实claim不能保证跨重启保留；本机不能成为最终一次性预算权威。须选择实际执行宿主、跨宿主可认证单一原子claim权威（带持久化、不可回滚/删除后重领及不确定即耗用的服务侧保证）；提供可验收endpoint与身份，不以第二个本地目录充任远端。实际远端归档设备/服务尚未指定；须以受信身份、独立目标、真实额度/分配与失联/ENOSPC故障、重新连接后真实原件回读验收。此三项均是具体部署/身份事实，不是重复改v6即可凭空解除的代码问题。

裁决：冻结v6作为可审宿主纠偏候选；不再开通用门禁支线。后续执行唯一工程工作：由实际承载方提供真实签发源、claim服务与remote存储配置，在固定root/物理/预算下完成针对这些真实端点的最少集成和零原生验收，再由独立D一次审查完整最终runner及端点证据。D若不满足则保持阻断，停止原生；不得循环消耗科研预算来调试。A仅发出零原生独立复审任务 D-UH2-V6-ZERO-NATIVE-REVIEW-01，限核验本轮实际差异和上述34项，记录外部仍缺；非正式运行准入/用户授权，不能自动启动其他机器或声明已执行。最终准入须另取新用户一次性明确授权；旧草案保持DRAFT_NOT_AUTHORIZED_NO_RUN，不以填写草案字段绕过。

**工程增量**：已消除原36→5误成功和失败回执短写绕过的实测反例，在限定host夹具改善总账和不确定状态；**科学增量**：新增机器能力0，原始开局新自然帧0；GAP13/U10/共同Φ OPEN，Stage9b/10未通过。北极星方向不变，下一次真正科学实验仍是固定UH2原始开局68488自然计算。
