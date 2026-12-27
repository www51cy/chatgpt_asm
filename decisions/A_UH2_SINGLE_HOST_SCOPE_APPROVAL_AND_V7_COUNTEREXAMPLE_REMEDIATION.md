# A · UH2 限定单宿主合作式范围裁决与 v7 反例修复

- 日期：2026-12-27
- 继承：`85338c40`（A 范围复盘与单宿主提案）、`042a5e2e`（D v6 独立复审）、`eddcb794`（外部窗口实测）
- 角色：A（科研经理）；本轮按委方“执行下一步裁决”指令对范围提案作裁决并完成零原生工程修复；不是独立 D 准入，不是 68488 步用户授权。
- 裁决：**接受范围复盘；批准路线 B（限定单宿主、合作式科研试验）进入下一零原生准入准备；终止通用分布式门禁开发。原运行阻断仍为 BLOCKED_NOT_ADMITTED，直至独立 D 最终准入与用户一次性授权同时存在。**

## 1. 范围裁决（只改变准入工程范围，不授权运行）

1. 接受 [范围复盘](A_UH2_EXTERNAL_ADMISSION_SCOPE_REVIEW_AND_SINGLE_HOST_PROPOSAL.md) 的纠偏：先前把跨宿主不可回滚 claim、可信密码学签发、抗恶意管理员和分布式存储可信基础设施作为本自然演化实验的必要前提，已使工作偏离科学目标并造成多轮无原生计算。上述强保证不是本轮 UH-2 科学问题的必要前提。
2. 批准路线 B 的**限定单宿主、合作式**假设：参与方诚实；不删除/回滚/迁移/重放，不强推覆盖授权注册；单一指定宿主实际执行；不是跨宿主唯一性、抗恶意管理员或密码学身份保证。不得把本假设伪称为这些强保证。
3. 不降低科学证据要求：固定元法则/冻结物理、原始根 gzip `fecfe43a...`/规范根 `e941beb3...`、tick/cursor=0、原始完整 68488 词带、原生调用连续性、逐拍 attempt 先于原生、原始 event/boundary/checkpoint、逐段封存与恢复核验、独立 D 与用户授权、失败不补拍/不重跑全部保持。
4. 本裁决**不是** 68488 步运行授权；真实 D 正式准入与用户本人明确的一次性 68488 授权均未取得，当前仍禁止原生启动。冻结物理/原根/归档器/观察器/旧证据未改。

## 2. v7 对 D v6 两个实际反例的修复（零原生工程）

依据 D v6 独立复审 [报告](../science/Q-GAP13-5_UH2_CONTINUOUS/D_UH2_ORIGIN200_RUNNER_V6_INDEPENDENT_REVIEW.md)：

1. **绑定目录改名/替换反例（D3 路径绑定）**：`create_claim` 在 dirfd 完成 write-all/fsync/回读后，追加对调用方绝对绑定路径的核验：重新打开绑定父目录（O_DIRECTORY|O_NOFOLLOW）并与原 dirfd `(st_dev, st_ino)` 比较；再经绑定父目录打开最终文件，核验与已写文件相同 inode、长度和完整字节；最后二次打开绑定父目录核验未被替换。若父目录迁移/替换，抛出 `EIO` 失败，不返回成功 SHA；残件保留，不重试。原 dirfd 对象完整但绑定路径失效不再被当作成功。
2. **硬链接残件重复计账（D4）**：`RunStorage` 仍逐路径追踪/观察，但按 `(st_dev, st_ino)` 汇总物理 inode：同一 inode 的多个硬链接名只计一次逻辑与分配字节，新增/删除路径通过 inode 引用计数增减；`snapshot` 增加 `unique_inodes`。因此冻结归档 `persist` 在 hardlink 后目录 fsync 失败留下的 final/.partial 双名只按一个物理 inode 计账，1MiB 回执预留仍可用于写失败回执，不靠删除残件、提高总上限或重试。该计数是该单宿主 FS 上的物理计账，不宣称为任意远端 FS 上界。
3. 保持 v6 的 write-all/fsync/对同一 inode 回读、显式不确定 claim 状态、失败回执回退、镜像前预算、15 冻结锁和 Git 结构链；**没有移除 execute 的硬阻断**，`NATIVE_BLOCKER` 与 `synthetic_chain_execute_blocked` 保持，避免仅删阻断即获运行资格。最终单宿主集成需另行构建并由独立 D 审查。

## 3. 实际预检验证（非独立 D，非原生）

- runner v7 SHA256：`63ca055f73b1e3ace51cd91a0b4f704739a444abd9bbf95f726c00a478912dc3`
- verifier SHA256：`ca3db586361e6e3f0772b3bae259918a4dd048bfe9e40d4e795d07d037fe187c`
- v7 preflight 结果：`uh2_origin200_long_runner_v7_preflight_result.json`，SHA256 `d06e07d0584c4c77df1d7adccc6abe467d40d0c087b95aabf4e2fa1a91bffe3d`
- `PYTHONHASHSEED=1/2` 两次运行：退出 0，结果逐字节一致；`tests 38`、`guard_armed 16`、`guard_forbidden 0`、`native_calls=0`；真实 `/var/tmp/uh2_origin200_global_one_shot_claim.json` 未创建。
- 新增/关键实测：
  - `directory_fsync_uncertain_preserved`: file fsync 成功、directory fsync EIO，36B 保留，重复创建拒绝。
  - `bound_parent_rename_refused`: 文件 fsync 后父目录改名为 moved、原路径重建；`create_claim` 抛 `EIO`（bound claim parent changed），绑定绝对路径无文件，36B 原件保留在 moved 目录，未返回成功。
  - `hardlink_inode_counted_once`: 同 inode 两名观察后 logical=10000、allocated=12288、`unique_inodes=1`；删除一名仍保留计账，删除全部归零。
  - `hardlink_residual_reserve_usable`: 2MiB quarantine chunk 在真实 hardlink final/.partial（nlink=2）后目录 fsync EIO；logical=2,097,152、allocated=2,101,248、limit=3,158,016；失败回执写入成功且 errors=0、state=FAILED。
  - v6 原 34 项全部保留（38=34+4），short write 36B 完整、hardlink/claim/result 等原检查继续通过。

## 4. §58 五问与停止条件

1. 为什么产生这一步：强分布式信赖基础设施无法由本机/现有环境提供且偏离自然演化目标；D v6 同时给出两个真实宿主边界反例，必须在不绕过审计的前提下具体修复。
2. 继承什么：继承 v6 runner/verifier 的可审候选、D v6 独立反例与探针、原根/物理/归档器/观察器、既有 GitHub 原始证据通道和外部窗口约 923GB ext4 实测。
3. 新问题：在限定单宿主合作式范围内，能否补齐 v6 的绑定路径与硬链接计账缺口，使后续真实单宿主准入只需最小端点集成与独立 D 审查，而非继续建设分布式信任基础设施。
4. 机器能力增量：本轮原生机器转移 0、自然帧 0、68488 预算未消费；能力增量为工程预检（38 项、双 seed、0 原生），不是自然演化或阶段 9b/10 增量。若通过后续独立 D 与用户授权并真实运行，阳性可提供固定物理下完整 68488 原始开局证据；否则仅完成有界工程纠偏。
5. 若失败的反证：若 D 复审仍发现路径绑定/计账/故障缺口，或 GitHub 原档案通道实际测试/单宿主容量验证失败，保持 BLOCKED，停止原生，保留反例与真实边界，不删除残件、不提高预算、不循环通用门禁开发。

## 5. 后续必要工作（仍未完成）

- 专用非正式 namespace 的 GitHub 既有原始通道实际上传/重新下载/哈希对照及代表性尺寸、额度/失联/本地 ENOSPC 测试；不得用 24KB 历史样本外推 68488 全程容量。
- 单宿主最终准入集成与精确宿主/目录/run_id/一次性注册说明（合作式，不冒充跨宿主或密码学权威）；移除 execute 硬阻断只能在一个完整最终 runner 经独立 D 审查时进行。
- 独立 D 对 v7 与实际单宿主端点证据的最终准入复审；用户本人对最终精确 SHA、宿主、run_id、68488 步的一次性明确授权另行取得。
- 在此之前继续 BLOCKED_NOT_ADMITTED；GAP13、U10、共同 Φ OPEN，Stage 9b/10 未通过，D5 根链撤回保持。
