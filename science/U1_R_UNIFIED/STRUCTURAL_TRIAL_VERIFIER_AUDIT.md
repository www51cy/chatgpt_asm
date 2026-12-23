# D 独立增量审计 · SR-01 验证器补强与 v3 结果

- 角色：D（独立审计，非 A）
- 绑定 HEAD：`0fd71195d52178abf4955baf02ef8d51dfe967ca`（不绑定 `5ee85233`）
- 范围：`5ee85233..0fd71195` 增量；`CURRENT.md`/`HANDOFF.md`、`decisions/A_SR01_REVIEW_AND_NEXT_QUESTION.md`、`verify_structural_trial.py` 新断言、JSON v3 与 `STRUCTURAL_TRIAL_RESULT.md`
- 工作树：审计前干净（detached HEAD `0fd71195`）；本次仅写入本文件，未改其他文件、未提交、未运行自然运行/抓取/恢复旧自然轨迹
- 结论：**PASS（限定）**——验证器补强断言真实覆盖归档逐拍一致、候选正逆完整状态与双向 restore，“805/920 窗口步”表述准确，未改候选 law/公开入口/GRANT/128/冻结源码/旧归档，门禁通过；本结论不签自然运行或任何升级

## 1. 增量边界与未变确认

- `git diff --name-status 5ee85233..0fd71195` 仅 7 个文件：`CURRENT.md`、`artifacts/U1_R_UNIFIED/HANDOFF.md`、`STRUCTURAL_TRIAL_RESULT.md`、`STRUCTURAL_TRIAL_SHA256SUMS`、`structural_trial_result.json`、`bases/U1-R/tests/verify_structural_trial.py`、新增 `decisions/A_SR01_REVIEW_AND_NEXT_QUESTION.md`。
- `git diff --stat 5ee85233..0fd71195 -- bases/U1-R/src bases/U1-R/tests/verify_unified.py bases/U1-R/tests/verify_single_engine.py artifacts/U1_R_G1 artifacts/U1_R_UNIFIED/formation_integration_world.jsonl.gz artifacts/U1_R_UNIFIED/formation_integration_result.json` 为空：候选 law、公开入口、冻结源码、旧归档均未改。
- SHA256 实测与 `STRUCTURAL_TRIAL_SHA256SUMS`、JSON `source_sha256`、`archive` 一致：`structural_trial.py=e0994146…`、`physics.py=2814b5ae…`、`transition.py=fde052e5…`、`relations.py=431f3f6e…`、`__init__.py=c359377a…`；`GRANT=53248`、`FORMATION_PER_OFFER=128` 未变；G1/formation gzip 与解压 raw 哈希均与 JSON 相符。`sha256sum -c STRUCTURAL_TRIAL_SHA256SUMS` 7/7 OK。
- 新旧 JSON 逐字段比较：仅 `schema` v2→v3 与 `checks` 新增 `baseline_archive_exact=920`、`candidate_reverse_state_equal=920`、`candidate_reverse_restore=920`；其余统计、去重、窗口、归档、源哈希无漂移。

## 2. 验证器重跑

- `python3 -B -I bases/U1-R/tests/verify_structural_trial.py /tmp/sr01_verify_v3.json`：exit 0。
- `/tmp/sr01_verify_v3.json` SHA256 `23ec56e268e9…99fa`，与入库 `artifacts/U1_R_UNIFIED/structural_trial_result.json` 字节一致（`cmp` exit 0）。
- `checks`：`baseline_ticks=920`、`baseline_archive_exact=920`、`candidate_ticks=920`、`candidate_reverse_equal=920`、`candidate_reverse_state_equal=920`、`candidate_restore=920`、`candidate_reverse_restore=920`；`status=REJECTED_OLD_CAPABILITY_LOSS`；`summary` default 19→3（lost18/kept1/gained2，差 285）、formation 39→14（lost27/kept12/gained2，差 520）；去重 all 24→11（kept10/lost14/gained1）；law 差异 113/256。

## 3. 新断言独立核验（不盲信 A 脚本）

- 独立脚本 `/tmp/sr01_independent_check.py`（exit 0）直接解析两份归档并重放 120 个窗口、920 个窗口步：
  - 基线事件等于归档记录：920/920（G1 320 + formation 600）。G1 归档记录相对事件仅多 5 个元数据键 `history_reset/original_admit/prior_write_interventions/segment/source_boundary`，所有事件字段均在断言集合内并逐值相等；formation 归档 `event` 无额外键。
  - 候选正逆完整 `World` 状态相等 920/920（dataclass 全字段，含 base 与 history）；正逆事件编码相等 920/920。
  - 候选正向、逆向 checkpoint restore 各 920/920。
- 旧版（`5ee85233`）确无归档事件逐步断言、无 `c_after==cr_after` 全状态比较、无逆向 restore；裁决第 5 条陈述属实。

## 4. “805/920”口径核验

- 920 为 40×8 + 40×8 + 40×7 的窗口步总数，不是单条连续 920 拍轨迹（全量去重仅 300 个 tick 编号、460 个 `(label,tick)`）。
- 差异窗口步 805/920（default 285 + formation 520）；差异步按 `(label,tick)` 去重 405，仅按 tick 编号去重 261。与 `STRUCTURAL_TRIAL_RESULT.md`、`CURRENT.md`、裁决文件表述完全一致。

## 5. 门禁与文本

- `python3 -B -I bases/U1-R/tests/verify_single_engine.py`：exit 0，`BOUNDED_SINGLE_ENGINE_PASS`，`prior_regression_result_byte_identical=true`。
- `python3 -B -I tools/check_repository.py`：11 项全 PASS；`python3 -B tools/test_root_contracts.py`：5 tests OK。
- `CURRENT.md`、`HANDOFF.md`、裁决文件与结果报告在本轮增量内自洽，未改动既有 `STRUCTURAL_TRIAL_AUDIT.md` / `STRUCTURAL_TRIAL_REAUDIT.md`。
- 非阻断观察：G1 归档 5 个元数据键不在断言比较范围内（独立核验确认仅为元数据，非事件字段）。裁决中“远端 5ee85233、PR #8 合并、6 提交/16 文件、开放 PR 经 API 核实”属外部报告；本次离线审计只确认本地 `5ee85233` 为祖先及增量 7 文件，未联网复核远端状态。裁决中“仅按 tick 编号去重”在 decision 中写为 “unique tick 编号 261”，与实测一致；其余事实与证据相符。

## 6. 裁决与未签事项

- **PASS（限定）**：绑定 `0fd71195`，确认增量只补强验证器断言与报告口径，未改候选 law、公开入口、GRANT/128、冻结源码或旧归档；归档逐拍一致、候选正逆完整状态与恢复断言真实成立，门禁通过。
- SR-01 维持拒绝（`REJECTED_OLD_CAPABILITY_LOSS`）；候选自身确定/可恢复不等于旧能力保持或自然演化证据。
- 不签：自然运行/自然谱系、公开 `u1r.step` 切换、92 格/GRANT/128-per-offer 调整、冻结物理或基座修改、D04 完整成本/Q/独立前像闭合、9b/10 或科学阶段升级。本限定 PASS 不导入任何新授权。
