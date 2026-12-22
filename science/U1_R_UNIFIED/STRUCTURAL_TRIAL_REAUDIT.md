# D 独立增量复核 · SR-01 统计口径修正（PASS，限定）

- 角色：D（独立审计，非 A）
- 绑定 HEAD：`807bfa4c1f2e2e5af01f6251de6e4efee1710c7b`（提交标题：A record D SR-01 conditional audit; correct reference/dedup/law-diff stats）；不绑定 `3c9d5873`
- 范围：仅审计 `3c9d5873..807bfa4c` 增量，并复核前次 `STRUCTURAL_TRIAL_AUDIT.md` 三项条件
- 工作树：审计前干净；本次仅写入本文件，未改其他文件、未提交、未运行自然运行/恢复/抓取
- 结论：**PASS（限定）**——三项统计口径条件全部闭合，旧公共/冻结源码、候选行为与归档未变，门禁与回归通过；SR-01 仍拒绝，本结论不构成自然运行、科学阶段或授权升级

## 1. 增量边界与未变确认

- `git diff --name-status 3c9d5873..807bfa4c` 仅 7 个文件：`CURRENT.md`、`artifacts/U1_R_UNIFIED/HANDOFF.md`、`STRUCTURAL_TRIAL_RESULT.md`、`STRUCTURAL_TRIAL_SHA256SUMS`、`structural_trial_result.json`、`bases/U1-R/tests/verify_structural_trial.py`，以及新增 `science/U1_R_UNIFIED/STRUCTURAL_TRIAL_AUDIT.md`。
- `git diff --exit-code 3c9d5873..807bfa4c -- bases/U1-R/src/u1r/...` exit 0：`physics.py`、`transition.py`、`relations.py`、`state.py`、`observe.py`、`__init__.py`、`resources.py`、`structural_trial.py`（SHA256 `e0994146…94793`）等均未改；`GRANT=53248`、`FORMATION_PER_OFFER=128` 未改；`U1_R_G1` 与 formation 归档及 `formation_integration_result.json` 未改。
- v1（`3c9d5873`）与 v2（`807bfa4c`）JSON 的 `source_sha256`、归档哈希、`summary`、`checks` 及逐窗口 `baseline/candidate/kept/lost/gained/different_event_ticks` 去除新增 formation 普通基线字段后完全一致；`verify_structural_trial.py` 的差异只新增统计采集，未改候选/基线计算逻辑。候选行为未变。
- `sha256sum -c artifacts/U1_R_UNIFIED/STRUCTURAL_TRIAL_SHA256SUMS`：7 项全部 OK（exit 0）；JSON `source_sha256` 与源码实测一致，录制归档哈希一致。

## 2. 脚本重跑（输出到临时文件）

- `python3 -B -I bases/U1-R/tests/verify_structural_trial.py /tmp/sr01_verify_structural_result.json`：exit 0，schema `u1r-structural-trial-v2`，status `REJECTED_OLD_CAPABILITY_LOSS`。
- 重跑结果 `/tmp/sr01_verify_structural_result.json` SHA256 `f4669f6df18185c49aed9163fbcab163a2eae8e31ade9f03a58f0a12e17d255f`，与已提交 `artifacts/U1_R_UNIFIED/structural_trial_result.json` 字节一致（`cmp` exit 0）。

## 3. 三项条件独立复算（不依赖 A 脚本汇总）

独立脚本 `/tmp/sr01_independent_recompute.py`（exit 0）直接解析归档并重放全部 920 拍；归档事件与对应协议逐拍重放逐字节一致，候选正逆事件一致与完整 checkpoint restore 920/920。

1. **formation 39 与公布普通基线 37**：归档 600 条 formation 事件全部匹配 `formation_trial=True` 参考流重放，与公开普通 `u1r.step` 在 215/600 拍不同；参考流每窗口首填签名合计 screen 20 + holdout 19 = **39**（candidate 14，kept 12 / lost 27 / gained 2）。同一批根用公开普通 `u1r.step` 得 **37**（screen 19 + holdout 18，与公布 `formation_integration_result.json` 的 `base` 19/18 一致），对 candidate 14 为 **kept 11 / lost 26 / gained 3**（ordinary baseline_live 19）。报告与 JSON `formation_protocol` 已明确区分两种口径。
2. **窗口累计与 920 拍去重**：按窗口累计旧首填签名实例 **58**、kept 13 / lost 45 / gained 4（default 19→3，kept1/lost18/gained2；formation 39→14，kept12/lost27/gained2）。920 拍去重并集 **24 / 11 / kept 10 / lost 14 / gained 1**；分项 default 11→2（kept1/lost10/gained1）、formation 24→11（kept10/lost14/gained1）。JSON 含 `signature_counting` 说明，报告与 CURRENT 标注“按窗口累计实例”且说明可重复含同一物理签名。
3. **候选 law 差异 113/256**：按验证器同一种子 `random.Random(20261223)` 与同 256 次抽样独立复算，基线 law 与公开 `physics.widened` 256/256 一致，候选与基线不同 **113/256**；另独立 1000 例基线仍全等。报告/JSON 已由旧值 138 改为 113/256，未在 SR-01 文本中残留旧值（HANDOFF 仅保留“原 138 无保存来源”的说明）。

## 4. 门禁与回归（实际结果）

- `python3 -B tools/test_root_contracts.py`：5 tests OK，exit 0。
- `python3 -B -I tools/check_repository.py`：11 项检查全部 PASS，exit 0。
- `python3 -B -I bases/U1-R/tests/verify_single_engine.py`：exit 0，`BOUNDED_SINGLE_ENGINE_PASS`，`prior_regression_result_byte_identical=true`。
- `python3 -B -I bases/U1-R/tests/verify_formation_integration.py /tmp/u1r_source_pins`：exit 0，screen/holdout `LIMITED_ENGINEERING_PASS`，base 19/18、candidate 20/19，`credit_reject=0`，credit reserved 330240，matched 46。
- `python3 -B -I bases/U1-R/tests/verify_expression_holdout.py /tmp/u1r_source_pins`：exit 0，`LIMITED_HOLDOUT_PASS`，280 reverse/restore，5440 native records，gained 1 / lost 0。

## 5. 裁决与边界

- **PASS（限定）**：前次 `CONDITIONAL PASS` 的三项统计口径与 LIVE 窗口终态合计表述均已修正并经独立复算闭合；增量只修订报告/验证器/JSON，不改变候选物理与旧能力丢失反证。
- SR-01 维持拒绝（`REJECTED_OLD_CAPABILITY_LOSS`）：窗口累计丢失 45/58、920 拍去重丢失 14/24，LIVE 无改善（10→10、23→23）；候选自身确定性与可恢复性不等于新增能力或自然演化证据。
- 不签：自然运行/自然谱系、公开入口 `u1r.step` 切换、92 格/GRANT/128-per-offer 调整、冻结物理或基座修改、D04 完整成本/Q/独立前像闭合、9b/10 或科学阶段升级。本限定 PASS 不导入任何新授权。
