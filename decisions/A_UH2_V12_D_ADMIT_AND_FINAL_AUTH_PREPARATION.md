# A · UH2 v12：独立 D 复审 ADMIT 与最终运行前状态

- 日期：2026-12-28
- 继承：`dc4988135dd5f1681d4515d2f1c5b7114df7bfa7`（v12）、独立 D 报告 `D_UH2_ORIGIN200_V12_FINAL_REVIEW.md`
- 角色：A（科研经理）；记录独立 D（另一上下文）对 v12 的复审结果，不代替正式 D admission JSON 或用户一次性授权。
- 当前状态：独立 D 报告裁决 **ADMIT**（精确 v12，范围限工程候选；无剩余 P0/P1）；尚无正式 D admission JSON，无用户 68488 一次性授权，仍 **BLOCKED_NOT_ADMITTED（等待两文件归档）**。

## 1. D v12 独立复审实际结果

独立 D 上下文对精确提交 `dc4988135dd5f1681d4515d2f1c5b7114df7bfa7` 完成复审并写出：

- `science/Q-GAP13-5_UH2_CONTINUOUS/D_UH2_ORIGIN200_V12_FINAL_REVIEW.md`（SHA256 `6a235c520c8467afd2b8eac3162a4bc742e8f7bb32a4f8297a01ab1bcfbfe4e6`）
- 独立测试脚本 `d_v12_independent_tests.py`（SHA256 `7aaddc47e596ea11a90996c5ff4cedb5a43e1a72e74f79e687a1c33bbe4edb34`）
- 独立测试结果 `d_v12_independent_tests_result.json`（SHA256 `8a5768619da51798fc4a208c5caecb0ac8380c4c7930c37268f1be629ac8f242`）

验证事实（详见该报告）：
- 六个 v12 对象/决策/集成结果 SHA256 一致；verifier 51 tests ×2（隔离目录一次与提交值一致仅路径长度字节差）；集成 10 拍/470 字段/45 文件/3 段/回执链；native_calls=0、guard 16/0、真实 claim 未建、无残留 tmpfs。
- v11 的两个推送前反例（STAGED 前未跟踪 probe；预检后旧段对象漂移）在 v12 均于 `git push` 前拒绝，远端 tip/提交数不变，无非法新提交；额外 staging 前/commit 前漂移、manifest/STATE 篡改窗口也均在 push 前拒绝。
- 正常 3 段发布成功、17 个旧段 blob 不变、回执链完整；把锁定 `ns['cas']` 替换为抛错函数后仍成功，证明未走旧先推送路径。
- P0-1（有界 tmpfs scratch、预留拒绝、filter 降级拒绝）与 P0-3（终局磁盘回执链/远端 tip）无回退；容量算术边界同前（最坏双副本 12,343,181,312 B > 9,546,563,584 B）。
- D 明确保留边界：未证明 68488 全程容量、未测真实 GitHub 端点容量/吞吐、push 使用 `HEAD:ref` 的并发边界、tmpfs 不自动卸载、未授予用户授权。D 报告未写正式 admission JSON，未修改 CURRENT/HANDOFF，未提交。

## 2. 当前未完成的最后两件文件归档

1. **正式 D admission JSON**：由独立 D 上下文基于其报告/本次复审，写入 repo 并随提交归档（`d_audit_commit` 指向含 D 报告的提交，随后 `d_admission_commit` 指向 admission 文件提交）；A 不代签 D。
2. **用户一次性 68488 授权 JSON**：需要用户对精确 `runner_sha256`、`root_sha256`、`d_admission_sha256`、宿主 `d282-run:9935e1ac4ec6c9c7`、`run_id`、六路径、budget 68488、one_shot/no_retry 的明确授权文本；A 可按用户授权原文归档，但不能伪造。

建议/待 D 写入的绑定参数（需 D admission 与用户文件完全一致）：
- `runner_sha256 = f59bfc4edadb5ad1011f2a3930986d000938708972cd44de83b0ab8ca30ce116`
- `root_sha256 = e941beb38a11d2e982d01ee6ea7f766b7c52b25b011717a77772fbbd7309c75e`
- `host_identity = d282-run:9935e1ac4ec6c9c7`
- `run_id = uh2-origin200-20261228-01`
- 六路径：
  - `archive_root = /root/uh2_origin200_run_20261228_01/archive`
  - `remote_archive_root = /root/uh2_origin200_run_20261228_01/cold_archive`
  - `claim_file = /root/uh2_origin200_run_20261228_01/claim_local.json`
  - `remote_claim_file = /root/uh2_origin200_run_20261228_01/claim_remote.json`
  - `result_file = /root/uh2_origin200_run_20261228_01/result.json`
  - `global_claim_file = /var/tmp/uh2_origin200_global_one_shot_claim.json`
- 生产字段：`SINGLE_HOST_COOPERATIVE_V1`、`https://github.com/www51cy/chatgpt_asm`、`run/uh2-origin200-uh2-origin200-20261228-01`、`SYNC_STAGED_COLD_READBACK_PUBLISHED`、`SAFE_STOP_AT_STORAGE_BOUND_NO_RETRY`。

在上述两个文件提交归档回读之前，不执行原生 68488、不创建真实 claim/生产 ref；容量边界（超限安全停止、真实端点全程未证）保持明示。GAP13/U10/共同 Φ OPEN，Stage 9b/10 未通过。
