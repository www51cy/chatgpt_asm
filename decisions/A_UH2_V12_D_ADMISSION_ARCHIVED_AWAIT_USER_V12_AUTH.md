# A · UH2 v12 正式 D admission 已归档；等待与 v12 匹配的用户一次性授权

- 日期：2026-12-28
- 继承：`3705c17e`（D v12 报告归档）、`dc498813`（v12 候选）
- 正式 D admission：`science/Q-GAP13-5_UH2_CONTINUOUS/UH2_ORIGIN200_V12_D_ADMISSION.json`，SHA256 `d78a8e55b1031457017f172cc1ff01a6b23ee1346c4d9cea6779b1b3e7ca612c`
- 独立 D 报告：`science/Q-GAP13-5_UH2_CONTINUOUS/D_UH2_ORIGIN200_V12_FINAL_REVIEW.md`，SHA256 `6a235c520c8467afd2b8eac3162a4bc742e8f7bb32a4f8297a01ab1bcfbfe4e6`
- 受审/准入 runner：v12 `f59bfc4edadb5ad1011f2a3930986d000938708972cd44de83b0ab8ca30ce116`，受审提交 `dc4988135dd5f1681d4515d2f1c5b7114df7bfa7`
- 状态：D admission 已由独立 D 写入并归档；**尚无与 v12 匹配的用户一次性授权文件**，仍不得执行原生。

## 授权文本核对

用户本轮贴出的授权模板绑定的是 v11 提交 `f630cb86…` / runner `4e5054b9…`。该 v11 已被独立 D 否决（`D_UH2_ORIGIN200_V11_FINAL_REVIEW.md`，剩余 P0 为推送前白名单缺陷），因此不能用作 v12 执行授权；A 不能擅自改写用户授权文本为 v12。

v12 实际绑定参数：
- reviewed_commit：`dc4988135dd5f1681d4515d2f1c5b7114df7bfa7`
- runner_sha256：`f59bfc4edadb5ad1011f2a3930986d000938708972cd44de83b0ab8ca30ce116`
- d_admission_sha256：`d78a8e55b1031457017f172cc1ff01a6b23ee1346c4d9cea6779b1b3e7ca612c`
- host_identity：`d282-run:9935e1ac4ec6c9c7`
- run_id：`uh2-origin200-20261228-01`
- root canonical：`e941beb38a11d2e982d01ee6ea7f766b7c52b25b011717a77772fbbd7309c75e`
- budget：68488；one_shot/no_retry
- 路径同 D admission：`/root/uh2_origin200_run_20261228_01/{archive,cold_archive,claim_local.json,claim_remote.json,result.json}` 与 `/var/tmp/uh2_origin200_global_one_shot_claim.json`
- publication_branch：`run/uh2-origin200-uh2-origin200-20261228-01`

等待用户明确确认修正到 v12 的一次性授权文本；确认并归档 user authorization commit 后才执行唯一一次原生计算。未运行原生，未创建真实 claim/生产 ref，68488 预算未消费。GAP13/U10/共同 Φ OPEN，Stage 9b/10 未通过；容量边界（最坏双副本超限、真实端点容量未证）保持。
