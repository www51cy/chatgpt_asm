# A · GAP-12 原件恢复、闭包计数复核与最小单元连接边界

- 角色：A（科研经理）；基线 HEAD：`36146ebcf75fc7104b2f7519b9849fd72832ecba`。
- 依据：[MAP 修订裁决](A_MAP_BRW_COMPOSITION_REVISION.md)、GAP-12/13、`bases/MINIMAL_UNIT/PROVENANCE.md`、`MANIFEST.md`。

## 执行结果

1. 从源仓库 `/root/instructkr-claude-code` 提交 `3d164d4012b81926f199d0e70aad725da3316936` 逐字节恢复必要原件与脚本：
   - Task Capability Formation/Audit；
   - Task-Induced Minimal Composition；
   - Computational Unit Closure Probe；
   - Program Composition Formation/Audit；
   - 源中仍存在的 `brw_regen_merge.py`、`brw_regen_terminal.py`、`brw_regen_staged.py`、`brw_transition_structure_audit.py`。
2. 恢复包位于 `artifacts/MINIMAL_UNIT_COMPOSITION_RESTORE/`，带 `SOURCE_PINS.json`、`SHA256SUMS`、`RESTORE.md`；未修改 `bases/MINIMAL_UNIT` 快照。
3. 用独立纯 stdlib 脚本 `verify_closure_counts.py` 从冻结 BR-W 快照重算闭包计数：
   - L=3：全部 256，单 Cell 50，2-node 256，不可解 0；
   - L=4：全部 65536，单 Cell 52，2-node 5390，不可解 60146；
   - B1（至少两个联合独占任务）配对在 L=3、L=4 均为 672。
   这些值与恢复的 `COMPUTATIONAL_UNIT_CLOSURE_PROBE_v0.1.md` 和 MANIFEST 登记一致。
4. 文档提到的 `/tmp/brw_task_run.py`、`/tmp/brw_task_structure_witness.py`、`/tmp/brw_task_results.json`、`/tmp/brw_function_universe_probe.py`、`/tmp/brw_leap_probe.py` 在当前源工作区/仓库缺失，已列名保留，不伪造；Program composition 历史计数和 Task capability 全量数值本轮未逐一独立重放。

## 裁定

- **GAP-12 收窄但未完全闭合**：核心文档与原存脚本已入恢复包并校验 SHA；剩余缺失探针脚本与未复核历史数值保持报告边界。
- **GAP-13 仍 OPEN**：本轮只取得 BR-W Formation/组合边界的独立计数证据，未建立其与 U1-R 内生形成、消费、重组之间的机器桥梁。
- 下一实际科研动作是把 GAP-13 写成具体、可反驳的问题并按 §58 登记；在此之前不启动新机器/自然计算，不改冻结基座、公开入口、GRANT/128 或旧证据。


## 追加执行（同一轮后续，2026-12-23）

1. 已将 B1 配对身份稳定性（L3/L4 同一 672 配对集合，配对列表 SHA `73461942…cfb`）和 B3 双向见证（两层各 672/672）写入 `verify_closure_counts.py` 并生成 v3 结果；严格同一任务对双向 B3 亦为两层 672/672。
2. 已实际执行恢复的 `brw_transition_structure_audit.py`（临时目录，冻结输入 `bases/MINIMAL_UNIT/tmp/brw_behavior_merge_results.json`）：退出 0、`ALL CHECKS PASS`，验证 538/676 边、20 core/6 restricted、3339 staged signatures、268596 witness pairs、26/26 per-target counts 等；终态 26/26 与严格贯穿 20/26 不在该脚本覆盖范围内，仍保留未重放。归档结果与输出哈希；这只是 A 复算记录，不是独立 D。
3. 下一命题已在 [U1_R_UNIFIED/HANDOFF](../../artifacts/U1_R_UNIFIED/HANDOFF.md) 中预注册为 GAP-13 固定归档联合生产问题；预注册本身不授权执行新自然/机器运行。
