# A · UH2 外部执行窗口接续任务实测：最终准入仍阻断

- 日期：2026-12-27
- 任务：`A-UH2-ORIGIN200-EXTERNAL-HOST-ADMISSION-01`（继承 `042a5e2e` / `f564fd02`）
- 角色：A（外部执行窗口视角的实际环境实测与裁决；未授予原生运行）
- 结果原件：[uh2_external_host_admission_01_result.json](../science/Q-GAP13-5_UH2_CONTINUOUS/uh2_external_host_admission_01_result.json)
- 裁决：**BLOCKED_NOT_ADMITTED（维持）**；本窗口不能完成最终准入，不创建真实 claim，不签发/冒签凭证，不运行 68488 原生。

## 1. 本窗口实际环境事实（独立于 A 上一窗口的 /workspace 记录）

- 宿主：`d282-run:9935e1ac4ec6c9c7`，虚拟化类型 `lxc`；`/workspace` 不存在。
- 存储：`/` 与 `/var/tmp` 同在本地 `/dev/loop0` ext4（`st_dev=1792`），可用约 `923,003,645,952` 字节（约 923 GB）；`/tmp` 为独立 tmpfs（`st_dev=67`）约 67.5 GB。
- 远端挂载：`/proc/mounts` 中无 NFS/NFS4/CIFS/SMB/SSHFS；`/etc/fstab` 无远端挂载条目；未提供任何远端存储 endpoint、认证配置、配额或测试 namespace。
- 本地监听服务：仅 sshd(22)、postfix(25 localhost)、agentgateway(4000/15000/15020/15021)，未提供原子 claim/远端存储服务。
- 真实全局 claim `/var/tmp/uh2_origin200_global_one_shot_claim.json` 不存在；`/var/tmp` 是 LXC 容器本地根盘，不是跨宿主/重启/删除回滚可认证的一次性权威。
- 可信签发：`git config` 无 `user.signingkey`/`commit.gpgsign`/`gpg.format`；环境无 gpg 命令；最近 5 个提交 `%G?` 均为 `N`（unsigned），`git verify-commit HEAD` 退出 1；未发现受信任的 D/用户签发公钥锚或受保护签发服务。`~/.ssh/id_ed25519` 仅为传输凭据，未配置为提交/准入签名，未读取或归档其内容。

## 2. 固定 v6 对象核验（未重复 34 项夹具套件）

- runner v6 SHA256 `94513e126bde06364575a1c6924b5c3f52e411b75abe88fced2d6009a717e145`（与受审一致）。
- verifier SHA256 `f764064b7a0dca3a114700d5eb7837e0fdf39f55063ea4ca3d03acfc0c090596`；v6 预检结果 `60fe9013158364afde16948ff369298e3de12ae46d5b908f39534bb9189b6633`。
- 仅执行只读 `--preflight-only`（未运行 verifier 34 项套件、未调用机器入口）：退出 0，`native_calls=0`、`native_admitted=false`、`host_identity=d282-run:9935e1ac4ec6c9c7`、tick=cursor=0、tape_tokens=68488、root gzip SHA `fecfe43a...`、规范根 `e941beb3...`、segment_size=128、storage_bound=9546563584、15 冻结锁通过；blocker 为 `BLOCKED_NOT_ADMITTED: authenticated signers, cross-host claim and real remote storage not accepted`。无真实 claim 创建。

## 3. 逐项准入条件

| 条件 | 本窗口实测 | 裁决 |
|---|---|---|
| 稳定单一最终执行宿主 | 当前为 LXC 容器，根盘 `/dev/loop0`，未提供指定最终宿主、重启/迁移持久性证据或受信宿主身份 | 未满足 |
| 可信 D/用户签发来源 | 无签名配置、无 gpg、最近提交均 unsigned、无受保护签发服务公钥锚 | 未满足 |
| 跨宿主/回滚不可重领 claim 权威 | 仅本地 `/var/tmp` 文件，无服务端原子领取、并发拒绝或删除/回滚防护 | 未满足 |
| 真实独立远端存储 | 无远端挂载、无 endpoint/配额/命名空间；仅本地 ext4/tmpfs | 未满足 |
| 真实端点故障/恢复回读 | 无真实端点，无法验证远端 ENOSPC/失联/重连；未用同盘或模拟数字冒充 | 未满足 |
| D v6 新反例：目录改名/替换与 hardlink 残件预留 | 无真实服务端/宿主生命周期可部署验收；只在零原生夹具层面保留 | 未接受 |
| v6 原 34 项本机夹具 | 本轮按授权不重复；前序 A/D 已有记录，不能替代真实端点验收 | 不等同最终准入 |

## 4. 后续停止条件与裁决

1. 本窗口不能给 `READY_FOR_INDEPENDENT_D`；只提交 `BLOCKED` 实测结果。禁止以本地磁盘容量大、本地 `/var/tmp` 可写或 SSH 连通性推断最终准入。
2. 在获得**真实指定宿主与稳定生命周期证据、可信 D/用户签发公钥锚/受保护签发服务、跨宿主原子 claim 服务 endpoint 与测试 namespace、真实独立远端存储 endpoint/配额/故障恢复能力**之前，不得继续通用门禁开发或启动原生；不得创建真实 claim 或填写真实 D/用户凭证。
3. 以上外部条件提供后，方可在最终 runner 中做最小真实端点集成、针对真实端点的零原生验收，再交独立 D 复审；实际 68488 运行仍须用户本人明确的一次性运行授权。
4. 本轮原生转移 0、机器科学能力增量 0、68488 预算未消费；GAP13/U10/共同 Φ OPEN，Stage 9b/10 未通过。D5 根链撤回保持。
