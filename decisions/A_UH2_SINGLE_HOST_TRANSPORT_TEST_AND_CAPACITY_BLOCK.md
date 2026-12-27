# A · UH2 单宿主真实 GitHub 传输测试与容量阻断

- 日期：2026-12-27
- 继承：`254475cc`（v7 限定复核）、`54613827`（单宿主范围与 v7 修复）、`85338c40`（单宿主提案）
- 角色：A（科研经理/外部执行窗口实际测试）；不是独立 D 最终准入，不是 68488 步用户授权
- 实测原件：[uh2_single_host_transport_test_result.json](../science/Q-GAP13-5_UH2_CONTINUOUS/uh2_single_host_transport_test_result.json)（SHA256 `5093321319fa8bf383fd460f4e5aa3529f0e1f96c1519e1b3ad3e61c3e3b77ba`）
- 裁决：**BLOCKED_NOT_ADMITTED（真实端点容量未满足即停）**；未启动原生，未建真实 claim，未签发凭证。

## 1. 实际执行宿主候选与本地状态

- 本次候选执行窗口/宿主：`d282-run:9935e1ac4ec6c9c7`（LXC），根盘 `/dev/loop0` ext4，可用约 923GB；`/var/tmp` 位于同一本地根盘（非远端）；`/workspace` 不存在。
- 未创建真实 `/var/tmp/uh2_origin200_global_one_shot_claim.json`；未创建真实 D/用户凭证；未进行原生转移。
- 真实全局 claim 名在测试前后不存在；本地 tight-budget、零可用空间模拟、失败回执回退测试均在 disposable 路径，host fallback 测试文件已清理；native/trap 调用 0。

## 2. 专用非正式 GitHub 通道实际上传与重下载

在非生产测试 branch `test/uh2-origin200-transport-20261227-01`（不进入 main，不作为科学证据/真实 claim/68488 运行）：
- 初始测试提交：`25c8e98fa8887d3a98f9a860163916394f4ee8e7`；随后增加 512KiB 定时上传探针提交：`9b3d5401d38625d5bae44f1f090054014f91af6b`（远端 `ls-remote` 已回读一致）。
- 夹具：代表性 4,181,298 B 不可压缩 gzip `payload_cap_4mib.bin.gz`（低于 archive 文件 CAP 4,194,304 B），另 5 个小文件（attempt/verified/event/boundary/MANIFEST），初始总 4,182,792 B；另加 524,466 B 的 `upload_probe_512kib.bin.gz`。所有文件 SHA256 记录于实测 JSON。
- **上传**：初始 branch push 实际成功（GitHub 接受 4.18MB 文件）；定时 512KiB push 实测 `elapsed=5.98s`（约 87.7 KB/s，含 Git 开销，非纯链路率）。
- **重新下载**：
  - 新仓库 shallow partial fetch 后，小文件经 `git show` 逐字节与夹具一致；
  - 大 4.18MB 文件经 GitHub raw HTTPS 实际重下载：直连在 50.005s 仅收到 196,608/4,181,298 B 后超时；经代理首段 30s 收到 1,216,046 B 后超时；Range HTTP 206 续传 2,965,252 B 用时 193.900s 后完成，最终 SHA256 `6af176674e905e79ed52f416ba0a2d4517574ad98394385613fb6a9b0cea8884` 与夹具逐字节一致；
  - 512KiB 上传探针经 GitHub 下载 SHA256 `3641cce58ae5eb76fa808f7cf3435eefe28f63623455c13af9257c6c152f6da7` 与上传一致。
- 结论：**代表性 4.18MB 端点传输在分片超时与 Range 续传后可完成并保持字节一致**；不是 68488 全程容量或远端失联验收。

## 3. 实际容量/吞吐与故障边界

- 实测传输受网络/代理限制：下载约 18 KB/s（4,181,298 B / 223.9s），512KiB 上传约 87.7 KB/s（含 Git 开销）。按此线性外推：9,546,563,584 B 仅上传约 30.2 小时、仅下载约 5.9 天；这是网络/代理相关估计，不是 GitHub 服务端容量或拒绝限制证明。
- 未探测 GitHub 服务端配额/拒绝上限，避免故意耗尽共享存储；单文件 4,181,298 B 被接受。
- 故障：真实观测 direct raw HTTPS 超时留下部分文件，续传后完成（客户端传输层，不是 runner 原生重试）；本地模拟连接不可达 endpoint 返回 exit 7/HTTP 0；本地 tight-budget 与零 free 均写前拒绝，失败回执回退/清理通过。未把模拟 DNS/连接故障冒充真实 GitHub 服务中断。
- **未证**：9.5GB 级别长程归档容量、完整 68488 原始输出实际大小、GitHub 端存储配额、全流程连续打包/分段提交/回读时间与失败恢复能力。按单宿主提案“实际端点或容量未满足即停”，此处必须停止，不声称已满足最终准入。

## 4. 当前裁决与停止点

1. 接受 v7 既有冻结候选（runner SHA `63ca055f...`）和上轮范围裁决；不将本轮 4MB 传输测试当作最终 runner 集成完成，不启动原生 68488。
2. 单宿主最终集成仍缺：实际长程容量/吞吐方案、最终 runner 对 GitHub 原始通道的受支持发布/失败语义、移动目录残件计账不确定字段化处理、独立 D 逐项准入、用户一次性 68488 明确授权；本轮不删除 v7 `NATIVE_BLOCKER`，不生成真实 D/用户文件，不创建真实 claim。
3. 非正式远端测试 branch 保留供独立复核（`test/uh2-origin200-transport-20261227-01` @ `9b3d5401...`），不属于 main 科学记录；其文件不是科研证据、不代表实际运行输出。
4. 若委方继续限定单宿主路线，必须明确如何承载长程原始证据（例如更高带宽/离线本地归档后再以受控方式发布）并由独立 D 审查，不得用当前慢速传输样本外推已通过；否则保持阻断停止。GAP13/U10/共同 Φ OPEN，Stage 9b/10 未通过，68488 预算未消费，机器科学增量 0。
