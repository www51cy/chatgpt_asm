# A · UH2 v16：独立 D 复审 ADMIT 与最终运行前状态

- 日期：2026-12-28
- 继承：`acaf897858ca97b9e10deaf4b86285fa2992f4bd`（v16 提交）；独立 D 报告 `D_UH2_ORIGIN200_V16_FINAL_REVIEW.md`
- 角色：A；记录独立 D（另一上下文）对 v16 的复审结果。
- 当前状态：独立 D 裁决 **ADMIT**（精确 v16，工程候选范围）。尚无正式 v16 D admission JSON，也无用户针对 v16 的新一次性授权；仍 **BLOCKED_NOT_ADMITTED**。

## 1. 独立 D v16 复审结果

独立 D 上下文审查精确提交 `acaf897858ca97b9e10deaf4b86285fa2992f4bd`，报告 SHA256 `063a5c03019dbbed052f830eed7cd0ebe8f0d84d9d5c8285910da653d60e5b4c`：
- 独立 v16 verifier：55 tests、exit 0、native_calls=0；集成 verifier exit 0；观测一致。
- 复现 D v15 coherent fake history 及扩展 payload/tree 攻击：dirs 错、sha/chunks 全零、无 payload/少/多/错对象、size/sha/chunks 错配均被拒绝且无 calls/无 local/cold 改动/无 quarantine/journal/远端不变；正确 payload 正控续传成功。
- 并发 2 worker、串行/并发归档字节一致、故障无残留线程/挂载；旧 v12 证据 3967 文件 changed=0/missing=0；旧 global claim 保留；v13–v16 claim 未创建；容量边界保留。
- 保留边界：未证明 68488 全程容量/真实 GitHub 端点吞吐/留存；未运行原生；未写正式 admission JSON；未提交。

## 2. 最后一步：正式 D admission 与用户 v16 授权

v16 执行绑定建议（正式 D admission 与用户文件必须完全一致）：
- reviewed_commit = `acaf897858ca97b9e10deaf4b86285fa2992f4bd`
- runner_sha256 = `552693b1289a24f2d2d5a32013902e302cfbac67c14eb3d2057df4415f213eae`
- new run_id = `uh2-origin200-20261228-02`
- paths:
  - `/root/uh2_origin200_run_20261228_02/archive`
  - `/root/uh2_origin200_run_20261228_02/cold_archive`
  - `/root/uh2_origin200_run_20261228_02/claim_local.json`
  - `/root/uh2_origin200_run_20261228_02/claim_remote.json`
  - `/root/uh2_origin200_run_20261228_02/result.json`
  - global claim `/var/tmp/uh2_origin200_global_one_shot_claim_v13.json`（runner v16 固定常量；当前不存在）
- host `d282-run:9935e1ac4ec6c9c7`; budget 68488; one_shot/no_retry; production_scope `SINGLE_HOST_COOPERATIVE_V1`; publication_url `https://github.com/www51cy/chatgpt_asm`; publication_branch `run/uh2-origin200-uh2-origin200-20261228-02`; publication_mode `SYNC_STAGED_COLD_READBACK_PUBLISHED`; capacity_policy `SAFE_STOP_AT_STORAGE_BOUND_NO_RETRY`; resume_policy `LAST_PUBLISHED_SEGMENT_BOUNDARY_V1`.

到独立 D 写入正式 v16 admission JSON 并提交后，仍需用户明确确认上述 v16 精确绑定的一次性授权；旧 v12 授权已消耗、v13 授权绑定旧版本，均不可用于 v16。未运行原生，旧 v12 证据/claims 保留不动。
