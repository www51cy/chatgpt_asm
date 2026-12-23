# A · GAP-12 BR-W 组合历史原件恢复与闭包计数复核

- **角色**：A（科研经理）；**基线 HEAD**：`36146ebcf75fc7104b2f7519b9849fd72832ecba`。
- **来源**：`/root/instructkr-claude-code`，源提交 `3d164d4012b81926f199d0e70aad725da3316936`；只复制工作树与源 HEAD 逐字节一致的文件，不改 `bases/MINIMAL_UNIT` 现有快照。
- **边界**：GAP-12 的必需原件恢复与有限复核；零机器/自然运行、零冻结基座或公开物理修改。

## 恢复文件（必需）

| 类型 | 文件 | 源路径 | SHA256 | Git blob |
|---|---|---|---|---|
| docs | `TASK_CAPABILITY_FORMATION_v0.1.md` | `urd_lab/brw/docs/TASK_CAPABILITY_FORMATION_v0.1.md` | `2c7fad53fb9715f2…` | `27ca7f251237…` |
| docs | `TASK_CAPABILITY_AUDIT_v0.1.md` | `urd_lab/brw/docs/TASK_CAPABILITY_AUDIT_v0.1.md` | `f0b8f87fbb9c2d82…` | `bac8b8804580…` |
| docs | `TASK_INDUCED_MINIMAL_COMPOSITION_v0.1.md` | `urd_lab/brw/docs/TASK_INDUCED_MINIMAL_COMPOSITION_v0.1.md` | `434d07052bc938cf…` | `979c35287002…` |
| docs | `COMPUTATIONAL_UNIT_CLOSURE_PROBE_v0.1.md` | `urd_lab/brw/docs/COMPUTATIONAL_UNIT_CLOSURE_PROBE_v0.1.md` | `dcce61b847f01cc9…` | `6c9abcd2880a…` |
| docs | `PROGRAM_COMPOSITION_FORMATION_v0.1.md` | `urd_lab/brw/docs/PROGRAM_COMPOSITION_FORMATION_v0.1.md` | `745e0c0a1871a488…` | `baea93c30293…` |
| docs | `PROGRAM_COMPOSITION_AUDIT_v0.1.md` | `urd_lab/brw/docs/PROGRAM_COMPOSITION_AUDIT_v0.1.md` | `22d9011df8c257e5…` | `7d384c5d69f5…` |
| scripts | `brw_regen_merge.py` | `urd_lab/brw/tmp/brw_regen_merge.py` | `a5dcd3be1387de19…` | `46ab4873177e…` |
| scripts | `brw_regen_terminal.py` | `urd_lab/brw/tmp/brw_regen_terminal.py` | `19f5e4cd591716ac…` | `b53b1f50058a…` |
| scripts | `brw_regen_staged.py` | `urd_lab/brw/tmp/brw_regen_staged.py` | `8f9587db25b69e56…` | `4c4a074602af…` |
| scripts | `brw_transition_structure_audit.py` | `urd_lab/brw/tmp/brw_transition_structure_audit.py` | `454540041629deba…` | `a14f4c24aab7…` |

完整 SHA256 列表见 [SHA256SUMS](SHA256SUMS)，来源/缺失清单见 [SOURCE_PINS.json](SOURCE_PINS.json)。

## 历史探针中明确缺失、未伪造的脚本

以下路径由恢复文档记录，但源工作区/当前仓库均无文件；保持缺失记录，不猜造：

- `urd_lab/brw/tmp/brw_task_run.py`
- `urd_lab/brw/tmp/brw_task_structure_witness.py`
- `urd_lab/brw/tmp/brw_task_results.json`
- `urd_lab/brw/tmp/brw_function_universe_probe.py`
- `urd_lab/brw/tmp/brw_leap_probe.py`

可选历史原件（未在本轮必需范围恢复）：`PROGRAM_TRANSITION_STRUCTURE_FORMATION_v0.1.md`、`PROGRAM_TRANSITION_STRUCTURE_AUDIT_v0.1.md`、`tmp/brw_transition_structure.py`、`tmp/brw_regen_staged_results.json`。

## 独立闭包计数复核（本轮实际运行）

脚本：[verify_closure_counts.py](verify_closure_counts.py)；结果：[closure_verification_result.json](closure_verification_result.json)。
- L=3：全部 256，单 Cell 可解 50，2-node 可解 256，不可解 0，B1（至少两个联合独占任务）配对 672。
- L=4：全部 65536，单 Cell 可解 52，2-node 可解 5390，不可解 60146，B1（至少两个联合独占任务）配对 672。

与 `COMPUTATIONAL_UNIT_CLOSURE_PROBE_v0.1.md` 和 MANIFEST 的登记逐项相符：L3 50/256/0、L4 52/5390/60146、B1 配对 672。该复核只覆盖 36 强规则、初始 0、共享词 2-node、二元答案函数 L=3/4；不证明 3-node、自写回、内生形成或自然演化。

## 证据边界与结论

- 已恢复 Task Capability Formation/Audit、Task-Induced Minimal Composition、Computational Unit Closure Probe、Program Composition Formation/Audit 六份原件；并恢复源中仍存在的四个 regen/审计脚本。
- 这关闭了 GAP-12 的核心文档缺口，但 GAP-12 仍须保留为“历史探针脚本部分缺失、其他历史数值未全部独立重放”的残余断点；不能把恢复文本当作全部历史审计已通过。
- 本轮未修改 `bases/MINIMAL_UNIT` 快照，也未改变 `u1r.step`、GRANT=53248、128/offer、冻结 U1/L567/I08 或旧归档。



## 扩展复核（2026-12-23 执行）

### 1. B1 配对身份稳定性与 B3 双向见证

`verify_closure_counts.py` 已扩展并重跑，结果升为 `brw-closure-recompute-v3`：

- L=3、L=4 的 672 个 B1 有序配对身份集合完全相同（`b1_pair_sets_equal_L3_L4=true`；配对列表 SHA256 均为 `73461942f9cf6b780ceea2b3c8b5c913866ee98d090adccf1457fe88e4c58cfb`）；
- 两层 B3 双向见证（同一词对上至少两个 pair-only 任务答案不同，且 A 混淆/B 分辨与 B 混淆/A 分辨两个方向均存在）均为 672/672；进一步要求两个方向使用同一对 pair-only 任务的严格 B3 验证也为 672/672。

结果见 [closure_verification_result.json](closure_verification_result.json)。该检查仍是有限 BR-W Formation 参考复算，不是机器内生机制或自然演化证明。

### 2. 程序转换结构审计脚本实际运行

新增包装运行器 [run_transition_structure_audit.py](run_transition_structure_audit.py)，把恢复的原脚本与冻结输入 `bases/MINIMAL_UNIT/tmp/brw_behavior_merge_results.json` 复制到临时目录运行并归档输出：

- 返回码 0，`all_checks_pass=true`；
- 输出末行 `TRANSITION STRUCTURE AUDIT: ALL CHECKS PASS`；
- 记录脚本/输入/输出 SHA256 于 [transition_structure_audit_result.json](transition_structure_audit_result.json)，完整输出见 [transition_structure_audit_output.txt](transition_structure_audit_output.txt)；
- 复现断言包括 26 类中的 20 核心/6 受限、总边数 538/676、核心出度 26、受限出度 3（目标 {1,3,4}）、3339 个 staged signatures、268596 witness pairs、26/26 per-target counts 及对抗注射通过；终态 26/26 与严格贯穿 20/26 不在这份过渡结构脚本的覆盖内，未据此宣称已独立重放。

此运行是 A 的复算存档记录，不是独立 D 审计；不构成新机器能力或 GAP-13 桥接完成。原恢复文件/源提交身份未改。
