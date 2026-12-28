# A · UH2 v8 指定宿主真实 GitHub 端点验收结果

- 日期：2026-12-28
- 任务：`UH2-V8-TARGET-TRANSPORT-01`（继承 `56c8c1edba084122dcf68a37cf0cf7a71a9e5f85`、`A_UH2_V8_SINGLE_HOST_CLOSE_INTEGRATION.md`）
- 角色：A（科研经理；本窗口即 d282 候选指定宿主的实际执行窗口）；不是独立 D 最终准入，不是 68488 步用户授权。
- 目标分支：`test/uh2-i08-d282-v8-20261227-01`，只创建一次，保留供复核；不是 main 科学记录，不是真实 claim。
- 目标宿主实测身份：`d282-run:9935e1ac4ec6c9c7`（与指定 `--expected-host` 一致）。
- 实测原件：[a_uh2_v8_target_transport_result.json](../science/Q-GAP13-5_UH2_CONTINUOUS/a_uh2_v8_target_transport_result.json)（SHA256 `06e70cf40714628fe850fe7616df6cde3f9738b6950526ece52452bdcceec452`）、[a_uh2_v8_target_readback.json](../science/Q-GAP13-5_UH2_CONTINUOUS/a_uh2_v8_target_readback.json)（SHA256 `390f8729d89bf014a1ba73df1f89d35c3efbf80ac04fc2f53316d2d1bcd97272`）
- 裁决：**TARGET_TRANSPORT_LIMITED_PASS / BLOCKED_NOT_ADMITTED**。目标 GitHub 端点的 STAGED→冷回读→PUBLISHED 真实封段通道对 JCC1b 10 拍历史回放完成；未证明 68488 全程容量，未启动原生，未创建真实 claim/凭证，科学状态未变。

## 1. 固定对象与宿主预检

在 `56c8c1ed` 工作树（main 干净，额外仅本地未跟踪夹具目录 `uh2_i08_v8_target_fixture_g8zr8pk8/`）核验：
- runner v8 SHA256 `1c09ac82fd880625dd5261a2ba8cbc81882830cb487eed704971bd6e4b3b9626`；适配器 `9ed081073926773f561195fcba9de708a6b382e421da66e4f6d61f33b5b56755`；verifier `8f4f9f28435899131268ec4cab2e7e9f140498bb7000a10ebabbada269be6822`。
- 15 冻结锁与 5 新工程锁预检通过；`--preflight-only` 退出 0：`native_calls=0`、`native_admitted=false`、`tick=cursor=0`、`tape_tokens=68488`、`host_identity=d282-run:9935e1ac4ec6c9c7`；真实 `/var/tmp/uh2_origin200_global_one_shot_claim.json` 不存在。
- 因本环境 `remote.origin.url` 为 HTTPS 而推送需要 SSH，使用 `GIT_CONFIG_COUNT` 将 `https://github.com/` 重写到 `git@github.com:` 后运行授权目标命令；未修改仓库配置。

## 2. 实际目标端点执行

运行命令（目标模式仅一次、使用全新测试 ref、已存在即拒绝）：
`GIT_CONFIG_COUNT=1 GIT_CONFIG_KEY_0=url.git@github.com:.insteadOf GIT_CONFIG_VALUE_0=https://github.com/ python3 -B science/Q-GAP13-5_UH2_CONTINUOUS/verify_uh2_i08_segment_integration.py --target-test-branch test/uh2-i08-d282-v8-20261227-01 --expected-host d282-run:9935e1ac4ec6c9c7`

结果（`exit=0`，stderr 空）：
- 原始 fixture root 为既有 JCC1b 归档根 `fff0cbbebb4e21215834e157f62e832a5b72379dc982a340bea12fefa8b95681`，**不是** UH-2 origin200 根 `e941beb3...`；budget=10 仅为历史 10 拍回放，不是 68488 运行。
- fixture 回调仅表示既有事件回放，不调用 `u1r.step`/`advance`/`evolve`；guard 只读观察器阶段 `input_one/age_one/gate_one` 各 90 次，`native_calls=0`；真实全局 claim 未创建。
- 目标 GitHub ref 初始 `a19dd066...`（UNARMED），随后 6 次 fixture 提交：
  - 段 1：STAGED `b95099116ca22db71264ce34ffb672b4903e6be9`（manifest `3864a375...`，19 文件，end=4，anchor `39d02ad2...`）→ PUBLISHED `b2978f7dc40038ae2d833fe9e79bd3a12602877c`；
  - 段 2：STAGED `d1af111eceed43d1dee5ed89926b336149a42fcd`（manifest `193a897b...`，17 文件，end=8，anchor `a99033d4...`）→ PUBLISHED `4a621a12b1172f7cba640a1345e81e8ab0ea5fdb`；
  - 段 3：STAGED `4b07335c78920b6e55286e21fb3322b68019ae77`（manifest `386de0dc...`，9 文件，end=10，anchor `ff88d102...`）→ PUBLISHED `48b55b1f3b90a0d4fd53757a281a6d0d68ae84db`（最终 branch tip）。
- 最终远端 `data/STATE.json`：`phase=PUBLISHED`, `count=10`, `seq=3`, `head=ff88d102b6b8c29dad98903ae6cdff8972178d2daba85034ebb40966d3e0d8ec`, `staged_commit=4b07335...`；与 `result.json` 的 `close_head`、`local_audit`、`remote_audit` 一致（470 字段，本地/远端审计相等）。
- 运行器结果状态 `PASS_FIXTURE_REPLAY_ONLY_NOT_ADMITTED`、`executed=false`，10 次回放、3 段发布、每段 scratch 已清理；原件保留本地 archive/cold_archive 及 target branch。

## 3. 独立远端回读（本窗口另起临时仓库重新获取）

在 `d282` 宿主另起隔离临时 Git 仓库，仅绑定 `git@github.com:www51cy/chatgpt_asm.git` 浅层获取 `refs/heads/test/uh2-i08-d282-v8-20261227-01`：
- 远端 branch tip 实读 `48b55b1f3b90a0d4fd53757a281a6d0d68ae84db`；深度 10 历史共 7 提交：UNARMED 初始 + 3 段各自 STAGED/PUBLISHED，父子关系与 receipt 一致。
- 逐段读取 `data/segment_0000N/manifest.json` 及 `objects/*`，按锁定 I08 `filebytes` 规则（非 `.gz` 先 gzip 解压，`.gz` 保持原始）复原 45 个文件，逐件核对 chunk SHA256、文件大小/整体 SHA256、与本地 `cold_archive` 逐字节相同。结果：**45/45 文件、28,378 字节全部一致**，无错误；3 个 manifest SHA256 分别为 `3864a375...`、`193a897b...`、`386de0dc...`。
- 远端 `STATE.json` 与本次目标输出及最终 `result.json` 一致；本地 `archive` 与 `cold_archive` 45/45 一致；目标分支保留不作生产 ref。
- 独立回读原件见 [a_uh2_v8_target_readback.json](../science/Q-GAP13-5_UH2_CONTINUOUS/a_uh2_v8_target_readback.json)。

## 4. 证据边界与后续

1. 本轮**仅**证明目标 GitHub 端点上对 JCC1b 10 拍历史回放的 3 次 STAGED→冷回读→PUBLISHED 流程及 45 文件冷恢复可行；不证明 UH-2 origin200 的 68488 拍容量、Git 内部临时峰值/服务端配额、完整自然运行时间或长期持久性。慢速网络/容量问题仍按上一裁决保留为实际风险，不用本 10 拍样本外推。
2. 正式 `uh2_origin200_long_runner.py` 仍保留 `NATIVE_BLOCKER`、无生产 native default、无生产 ref 接入；草案仍 `DRAFT_NOT_AUTHORIZED_NO_RUN`。未删除阻断，未创建真实 claim/D/用户凭证。
3. 下一步按既定路线收敛：仅对最终精确生产候选（含真实端点发布/回读集成及 D v6/v7/v8 边界）进行独立 D 正式准入复审，再取得用户本人对精确版本、指定宿主、run_id 与 68488 拍的一次性明确授权后，才可在该单宿主执行唯一一次真实自然计算。独立 D 或用户授权任一缺失，继续禁止原生启动。
4. GAP13、U10、共同 Φ 仍 OPEN，Stage 9b/10 未通过；原生机器转移 0、自然帧 0、68488 预算未消费。D5 根链撤回保持。
