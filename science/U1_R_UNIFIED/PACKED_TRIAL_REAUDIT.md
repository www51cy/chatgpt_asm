# D 增量复核 · U1-R 私有统一 packed trial 条件闭合

- 角色：D（独立复核，非 A）
- 复核 HEAD：`858ed2b5bdbcf7b6839c7309a690dcb126445a0d`
- 前次审计：`science/U1_R_UNIFIED/PACKED_TRIAL_AUDIT.md`（绑定 `72e40c3e8dd0cf71ecda378f410692fd1dfb1bb4`，结论 CONDITIONAL PASS；唯一条件为修正 `CURRENT.md` 残留的 70/62/2356 旧口径）
- 复核范围：`git diff 72e40c3e..858ed2b5`（仅 `CURRENT.md` 与新增 `science/U1_R_UNIFIED/PACKED_TRIAL_AUDIT.md`，无源码/物理/证据文件变化）
- 工作树：干净；本次仅写入本文件，未改其他文件、未提交。

## 结论

**PASS（限定）——前次唯一条件已闭合，升级为限定 PASS。**

限定仍仅覆盖：私有统一 packed trial 在 920 归档事件上的工程等价性、28×64 位表与 shared ALLOC/逐关系合成语义、单步访问计数、固定 `GRANT` 下合法 69-offer 边界仍 `CREDIT_REJECT`、以及“等价但无新能力、停止单点优化路线”的反证。**不签**自然运行/自然谱系、D09/B2、冻结基座或物理修改、公开入口 `u1r.step` 切换、92 格结构调整、`GRANT`/`128/offer` 预留变更、D04 完整成本/Q/scratch 上界/独立前像闭合、9b/10 或科学阶段升级。

## 核验结果（FACT）

1. **条件修正与一致性**
   - `git diff --name-only 72e40c3e..858ed2b5` 仅：`CURRENT.md`、`science/U1_R_UNIFIED/PACKED_TRIAL_AUDIT.md`；`git diff --stat` 为 2 files changed，未触及任何 `bases/U1-R/src`、测试或 `artifacts/U1_R_UNIFIED` 证据。
   - `CURRENT.md` 第 17 行已改为“单步峰值35 offer/31关系/1178字加载”，与 `artifacts/U1_R_UNIFIED/PACKED_TRIAL_RESULT.md` 及 `packed_trial_result.json` 的 `maxima` 一致：`prepare_offers=35`、`compose_relations=31`、`compose_word_loads=1178`（其余同段 920 事件、69-offer `CREDIT_REJECT` cost 46532、余 6716、128/offer 未改、等价无新能力均与既有证据一致）。
   - 前次审计要求的旧口径 70/62/2356 已消除；未发现新的源码、物理或过度能力宣称变化。

2. **旧回归实际重跑（使用 `/tmp/u1r_source_pins`）**
   - `python3 -B -I bases/U1-R/tests/verify_formation_integration.py /tmp/u1r_source_pins`：exit 0；`actual_trial_ticks=600`、`credit_reject=0`、`formation_credit_reserved=330240`、`matched_interventions=46`、`positive_effect_interventions=24`、`positive_firstfill_interventions=1`、`conditional_grant_rejected=1`、`screen_semantics_exact=600`；`summary.screen` 与 `summary.holdout` 均 `LIMITED_ENGINEERING_PASS`；保持旧基线。
   - `python3 -B -I bases/U1-R/tests/verify_expression_holdout.py /tmp/u1r_source_pins`：exit 0；`status=LIMITED_HOLDOUT_PASS`、`candidate_reverse_restore_exact=280`、`native_records_authenticated=5440`、`old_root_identity_exact=40`；`total`：`gained=1/lost=0/new=19/new_live=11/old=18/old_live=9/unified_new_live=2/unified_old_live=0`；保持旧基线。
   - 前次审计标为“缺输入未能整跑”的两项旧回归，本轮以给定 source pins 实际重跑通过，残余缺口关闭。

3. **仓库门禁**
   - `python3 -B tools/test_root_contracts.py`：5 tests OK，exit 0。
   - `python3 -B -I tools/check_repository.py`：全项 PASS（含 `root_object_contracts`、`package_manifest`、`raw_gzip_manifest`、`entry_and_links`、`map_provenance` 等），exit 0。

## 边界保留

本复核不改变前次审计列出的所有未签事项；仅确认条件闭合及旧回归缺口关闭。`packed_trial.py` 仍为私有工程对照/反证，不并入公开入口或冻结物理，不构成后续自然运行或结构变更授权。
