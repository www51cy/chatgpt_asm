# D · UH2 原始开局长程运行器 v6：独立零原生增量复审

- 角色：D，独立审查角色（和 A 共享本地执行环境，并非独立物理宿主、独立签名者）。
- 授权：`D-UH2-V6-ZERO-NATIVE-REVIEW-01`；只读固定原件和隔离零原生夹具；不签运行准入，不消耗预算，不创建真实 claim，不改 CURRENT/HANDOFF 或冻结文件。
- 精确受审提交：`e55e3d730c9cdb23bbb0e33e1b0e342953d0f844`（开始时远端 main 实际 HEAD）。继承 D v5 独立审计 `a12307e5407f4213d58159b0a36af9f8e24e85fd` 和回读 `a5a50c4a63a86853db9db10dd32fd826d4628b74`。
- 裁决：**BLOCKED_NOT_ADMITTED（维持）**。v5 固定目录短写/坏回执错误在 v6 实测纠正；v6 原有验收的 34 项可复算，另有两个具体宿主边界反例（§4、§5）。D1/D2/D4 真实外部准入仍缺；D3 的固定名字空间内纠偏接受、可变名字空间及预留失败不能无条件宣称闭合。零新增原生机器转移、零机器能力增量，无正式 D 准入和用户一次性运行许可。
- 实验原始记录：[d_v6_independent_review_raw.json](d_v6_independent_review_raw.json)（SHA256 `0026de32908e7d9603e74de2c995ef7c3d96c14aef96d67f57d4b3c13325893e`）；新增探针：[d_v6_independent_probe.py](d_v6_independent_probe.py)（SHA256 `363a4935723dc4ac82d796d5d4df7da3d4192e2a3a0095e3c20249c545848929`）。不使用 A 提交的预检数字代替本轮实测；原始记录包含独立两次 JSON、stdout/stderr、守卫日志、锁与远端验证 API 回读、探针全部数据。

## 1. 输入继承及身份

从 GitHub connector 读 main ref、提交与 compare API。开工时 main 指向 e55e3d73；相对 a5a50c4a 为 ahead 1/behind 0，恰六文件：CURRENT.md、artifacts/U1_R_UNIFIED/HANDOFF.md、A v6 裁决、runner、verifier、v6 preflight JSON。未变冻结机器代码、微程序、原始根、归档器、观察器。开放 Draft PR #9 属 `review/project-map-purpose-20261223`，不是本受审机。审计过程中 main 后续前进到 `f564fd026be54fe062cbcd651b53a8ebc9c6f61f`，独立 compare 显示只改 CURRENT、HANDOFF 并新增 A 外部承载委派裁决三文件；不改受审 runner/verifier，不把此文档更新当新的代码版本。

读取固定 e55e3d73 的 README/CHARTER/AGENTS/GOVERNANCE/PROJECT_MAP 和 CURRENT/HANDOFF 相关有效主线、A v6 裁决、D v5 独立报告和回读、D5 已提交纠正。源对象和 Git blob ID 记录于 raw JSON。北极星为固定元法则、持续开放原料条件下机制内生形成、保持、复用、重组及递归累积；宿主工程事务改善并非机器内生能力。S01/GAP13/U10/共同 Φ OPEN，阶段9b/10未过。下一科学实验仍应为固定原始开局连续完整 68488 次真实调用；本次不是该科学实验。

独立目录从已有候选文件复制，不是完整 git clone。逐个调用 GitHub fetch_file 锁定 e55e3d73 下 19 个实际所需对象的 Git blob SHA-1；本地以 `SHA1("blob "+bytes_len+"\\0"+bytes)` 和 SHA256 复算，19/19 Git blob 匹配、15/15 runner FROZEN 锁匹配，复核测试后未变。受审对象身份：

| 对象 | SHA256 |
|---|---|
| runner v6 | `94513e126bde06364575a1c6924b5c3f52e411b75abe88fced2d6009a717e145` |
| verifier | `f764064b7a0dca3a114700d5eb7837e0fdf39f55063ea4ca3d03acfc0c090596` |
| 提交的 v6 preflight | `60fe9013158364afde16948ff369298e3de12ae46d5b908f39534bb9189b6633` |
| 原根 gzip | `fecfe43a156bd41a37630eea64c791fb15fcaf2c9a334ff90fb0e7f60a179a5f` |
| 原根解压规范字节 | `e941beb38a11d2e982d01ee6ea7f766b7c52b25b011717a77772fbbd7309c75e` |
| 分段归档器 | `ee683b473fe8a5aea755364754f250daaee0272818c95a41e6f66e51b1b48a4e` |
| 生命周期观察器 | `4c5647f68bdf06acdac658c46fe32d6e919dd43b255083dd9c607b58bd506f9e` |

## 2. 实际独立运行 34 项验收

分别以 PYTHONHASHSEED=1/2 执行精确 verifier，在独立重建目录写其输出；两次退出 0，stderr 空，stdout 各为：

```text
runner 94513e126bde06364575a1c6924b5c3f52e411b75abe88fced2d6009a717e145 tests 34 guard_armed 16 native_calls=0
```

两次结果逐字节相同，恰与提交的 preflight JSON 一致，SHA256 均为 `60fe9013158364afde16948ff369298e3de12ae46d5b908f39534bb9189b6633`。原始根复原 tick=cursor=0、tape_tokens=68488、无 ABSENT；段长128，15锁通过。宿主标识均为 `74cd865b846f:90f7ad191093bd0b`，故不能用同结果推论跨宿主重复性。

守卫：verifier 内含独立于 runner 的 sys.setprofile 的 sys.settrace（源 SHA256 `e9d22e6ce99583ba4c8c394cfdc29085d05615d3bd093d7e5b565d5d990c8a3d`），父进程及子进程共16次 ARMED/0 FORBIDDEN 每轮。D 额外 sitecustomize 在每轮 verifier 启动进程记录 1 ARMED，但 verifier 安装其自己的 tracing 并显式变更子进程 PYTHONPATH，故不声称有 D 独立外部 trace 对这16个进程全程叠加。另行 D probe 的独立 trace 启动1次、始终 active、0 FORBIDDEN（守卫代码见末节）。二者均为命名入口保护，不是任意隐藏计算的一般数学证明。源检查确认 CLI 的 `run_authorized(args)` 未提供 callback 时必拒绝，测试仅 fake callback、原根 restore/read。真实 `/var/tmp/uh2_origin200_global_one_shot_claim.json` 在本轮运行前后均不存在；所有其他测试 claim/回执在临时夹具内创建，无原生。

## 3. D1—D3 v5 反例的有限纠偏实证

| 条件 | 本轮实测 |
|---|---|
| 合成 Git 正向链 | 结构 valid=true、native_admitted=false；完整 execute 硬拒 `BLOCKED_NOT_ADMITTED`，六绑定名均未创建 |
| D1 schema/伪 commit/载体顺序/变 blob/缺 blob/错报告hash/仓库外路径 | 预期分支逐个拒绝；原 v5 缺 blob 未受控异常改为 `REFUSED: authority Git blob unavailable` |
| v5 36→5 字节短写 | v6 循环追加至36B并返回完整 SHA256 `74e7e5bb9d22d6db26bf76946d40fff3ea9f0346b884fd0694920fccfad15e33` |
| 短写最终主/备用 | 短且持续进展最终 JSON 正确；主5B残件→备用有效；主/备用均5B→第三临时回执有效 |
| 零进展/文件 fsync EIO/重复创建/回读不符 | 零进展拒、0B保留；EIO保留36B；重复创建拒；回读不符拒 |
| 全局 claim fsync EIO | global=ATTEMPTED_UNCERTAIN_NO_RETRY, local/remote=NOT_ATTEMPTED；fake_calls=0 |
| 远程 surrogate claim ENOSPC | global/local=DURABLE_VERIFIED, remote=ATTEMPTED_UNCERTAIN_NO_RETRY，无 callback |
| fake 失败及全回执失败 | fake=1、attempt先落盘、completed=0无 event；另一夹具三 claim 保留、三回执失败显式fatal |

新增独立探针补充固定目录内正证：首次 syscall EINTR 后，每次只写最多5字节，9次 write 调用得到精确36B；仅目录 fsync 注入 EIO（文件 fsync 真成功），完整36B留存，重复同路径创建真实 FileExistsError。故 v6 对 v5 截断误成功及固定目录 fsync 不确定无重试给出实证。不能据此签发运行准入。

## 4. 新增 D3 反例：dirfd 回读与绑定绝对路径不同

`create_claim` 以 O_NOFOLLOW 打开父目录得到 dfd，随后创建、fsync、回读都相对于该 dfd。D 的真实本地文件操作夹具在文件 fsync 成功后重命名该临时父目录并重建原名字；非伪造 inode/字节、不改 runner 文件、不使用真实 claim。

实际得到：旧 dfd 后续目录 fsync、同 inode/字节回读均正常，`RunStorage.claim` 返回完整36B SHA `74e7e5b…`，但**原绑定绝对路径不存在**，移位目录中保有36B原件，4096B实际块；路径账只记录新空父目录4096B，logical=0（tracked_paths=2）。随后在同一原绑定绝对路径再次调用 `create_claim` 成功、返回同完整 SHA，两个文件 inode 实际不同。探针没有执行长程循环或真实 claim；测试只用隔离临时名字。

这是确定发生的、受控并发名字空间变更反例：旧 dirfd 对象确实完整写入，但不能无条件等价于合同的绑定路径持久化或不可重领权威。**它不是普通静止受信目录下短写修复失败，也不证明真实部署一定遭遇重命名。** A v6 已明确路径竞争是外部边界，因此不另开通用门禁循环。下一承载方必须把受控固定名字空间/不可回滚外部 claim 权威列为部署前提，取得可验的目录/挂载身份与生命周期，至少验这种父目录迁移/替换不产生成功的绑定路径回执；若不能保证，则任何不确定由可信服务侧记为耗用、不得本地重领。稳定父祖先、对绑定路径重新确认对象及服务端唯一权威需共同成立，不能只靠末次 path exists 检查修竞态。

## 5. D4 计账的正证与新边界

34 项中，根双份 metadata 总12126逻辑B、36864分配B（含所跟踪目录）；隔离 fixture 10152逻辑B，隔离后57344分配B；claim/回执均被逐路径计账。本地逐件镜像写前预算不足拒绝，未建目标段；第二镜像写 ENOSPC 注入留1B .partial（4096B块），镜像第一文件仍在；增量账与本机重扫一致；1B逻辑在分配预测不足时拒于写前。上述是 ext4 本地受控夹具，不能当真实远端配额保证。

新增探针实际执行被冻结 archive 的 `persist`，在 2MiB quarantine chunk 的真实 hardlink 建立后仅注入目录 fsync EIO，保持 final 与 .partial 两个名（同 inode、nlink=2、完整2097152B）。配置局部缩小限额以命中接近满账的边界：

| 数量 | 实测字节 |
|---|---:|
| 单件分配增长预测 | 2,105,344 |
| 总账 cap（含1MiB预留） | 3,158,016 |
| 唯一文件 inode 加父目录实际分配 | 2,101,248 |
| 失败后路径保守账 logical | 4,194,304 |
| 失败后路径保守账 allocated | 4,198,400 |
| 本机实余空间 | 19,287,650,304 |

账因两路径保守重复计数超 cap，三条失败回执（均临时替身）全部在写前以 `storage bound would be exceeded before write` 拒绝；无一回执创建，残片不删除。该反例**不是物理容量超额**，实际唯一 inode+目录在总 cap 内；它将 A 声明的 conservative hardlink 重复计费与显式 fatal 边界具体化：1MiB 内预留不是所有归档异常下必可写回执的证明。未来真实宿主应验真实 link/目录fsync 失败、残片和账身份，服务侧持久记失败且不可重领。若合同要求必有回执，应对这类同 inode 不确定残件保守估算/预留有界，或使用受信同一事务失败记录；不得靠删除残片、提高授权总额、擅自重试解决。本轮不修改 v6。

D4 外部真实身份边界：独立测得两个 local/remote surrogate `st_dev=65040` 同设备，`check_resources` 在真实空闲容量下返回成功；不是认证远端。真实远端存储身份、独立配额、实际块分配、失联、重连/回读、服务 ENOSPC 及不确定耐久性均没有可执行配置，未将注入本机错误当成真实远端失联结果。

## 6. 真实外部阻断和科研裁决

独立只读 API 检查 168e4407、a12307e5、a5a50c4a、e55e3d73 四个 Git commit，均 verification.verified=false、reason=unsigned、signature=null。author/committer 并不是可信签发者。宿主实际 mounts：`/var/tmp -> /tmp`，tmpfs 5,225,697,280 B；`/workspace` ext4 /dev/vdb，可用约19.29GB。同 session hostname 与 A 预检一致。当前 `/var/tmp` 不提供跨重启动持久化，且未提供跨宿主共享、不可回滚的认证原子 claim ledger。真正受信签发者、跨宿主预算权威及真实 remote 配置均缺；本 D 无权伪造或创建这些真实服务/凭证。

| 项 | D 裁决 |
|---|---|
| D1 | PARTIAL：结构链与拒绝可实测；未认证实际 D/用户签发源，仍 BLOCKED。 |
| D2 | BLOCKED：本机 tmpfs + O_EXCL 不能保证跨机唯一、不可删除回滚、或绑定路径稳定；真实服务必需。 |
| D3 | 有限接受 v6 固定名字空间中 v5 短写/回执纠偏；新目录变更边界及紧预算残件后全回执拒绝已实测。不可宣称生产部署全部闭合。 |
| D4 | 有限接受本机逐写计账；保守路径重复计账会耗尽失败回执余量；真实远端身份/额度/故障未实测。BLOCKED。 |
| D5 | 维持已提交撤回：原开局 digest 4bd77a2f…（68488词带）≠ JCC1b first event.before 397143ba…（10词带）。仅保留旧有限短样本压缩测量6760 vs 14093B；不声称自然历史连续。 |

**最终 BLOCKED_NOT_ADMITTED。** 禁止 68488 真实原生调用。此次是有限工程增量复审，新增机器能力、自然帧、正式授权皆为0，GAP13/U10/Φ OPEN、9b/10未过。下一承载方仅需依实际已指定信任、claim、remote 端点进行最小专项修复/接入与零原生实证，并含上述两个实测边界；无法配置则停止。独立 D 在绑定完整最终 runner 与真实端点证据后另行裁决，运行还需新用户一次性授权；当前不可凭报告或合成链开始。此轮未写远端，A 统一归档本独立证据。

## 7. 复算

在精确 e55e3d73 的隔离 checkout 或 19 锁对象重建目录运行以下命令。注意 verifier 会写它自己的 v6 result JSON；不得在冻结/主工作树运行。probe 依赖独立 sitecustomize：

```bash
PYTHONHASHSEED=1 python -B <checkout>/science/Q-GAP13-5_UH2_CONTINUOUS/verify_uh2_origin200_long_runner.py
PYTHONHASHSEED=2 python -B <checkout>/science/Q-GAP13-5_UH2_CONTINUOUS/verify_uh2_origin200_long_runner.py
PYTHONPATH=<guarddir> D_UH2_TRACE_LOG=<temporary-log> PYTHONDONTWRITEBYTECODE=1 \
  python -B d_v6_independent_probe.py <checkout>
```

D guard/sitecustomize.py（独立源 SHA256 `4ce2a886f793bd7938b3547d9c02c4d492afdadb02f5022b54dc2cada886cce6`）：

```python
import os, sys
log = os.environ['D_UH2_TRACE_LOG']
def rec(s):
    with open(log, 'a', encoding='utf-8') as f: f.write(s+'\n')
def trace(frame, event, arg):
    if event=='call' and '/u1r/' in frame.f_code.co_filename.replace('\\','/'):
        n=frame.f_code.co_name
        if n.startswith(('step','advance','evolve','_evolve','prepare','_prepare')) or n in ('_successor','physical','_physical','step_law','_input_one','input_one','age_one','gate_one','widened','_decoded_expression','_formation_permit','shared_prepare'):
            rec('FORBIDDEN '+str(os.getpid())+' '+n)
            os._exit(97)
    return None
rec('ARMED '+str(os.getpid()))
sys.settrace(trace)
```
