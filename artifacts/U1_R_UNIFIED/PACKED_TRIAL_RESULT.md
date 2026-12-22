# A · 统一私有候选实算：等价但无新能力，优化路线停止

- **状态**：`EQUIVALENCE_ONLY_NO_NEW_CAPABILITY / OPTIMIZATION_ROUTE_STOPPED`
- **日期**：2026-12-22
- **实现**：[packed_trial.py](../../bases/U1-R/src/u1r/packed_trial.py)（SHA256 `0118c133…a9551`）；[验证脚本](../../bases/U1-R/tests/verify_packed_trial.py)（`dee44f12…75127`）
- **实际结果**：`artifacts/U1_R_UNIFIED/packed_trial_result.json`（SHA256 `5a8bb258…eca2`）
- **边界**：仅在唯一 `u1r` 私有模块中运行；未改公开 `u1r.step`、冻结基座、旧证据、GRANT=53248 或自然授权；零自然运行。

## 五问（§58）

1. **为什么产生这一步？** U10 已经有两类已审反证：128/offer 抽象成本在合法 69-offer 边界触发 `CREDIT_REJECT`；T/rule 与跨角色窗口都是承重结构。PR #8 的 packed/word-table/shared-ALLOC 只是局部有限等价和访问计数，D 已限定 PASS，但未解决完整整机费用/能力。不能继续做无止境单点优化，必须把共享有效作用与真实派生、控制、许可、冲突、Q 和恢复合成一个完整私有候选，检验它是否产生真实能力增量。
2. **继承什么？** 继承 main@6b134e22 的已 D 审计证据：G1 40×8 归档 320 事件、formation 600 事件、69-offer 信用边界反例、4096/128 等预算参数、冻结 U1/L567/I08、D04 固定 ROM 和当前 `u1r` 物理。继承共享 ALLOC 写作用、固定 64 位字表、legacy `transition` 语义与旧证据身份。
3. **新的可验证问题？** 把共享 ALLOC 作用、固定 28×64 位字竞争表、逐关系派生/读检查/激活、permit、冲突排序、原子合成、完整 `legal` Q 守卫、检查点/恢复和观察非干扰真正组合进唯一 `u1r` 私有候选后，是否能：保持旧 920 事件与旧能力、在固定 GRANT 下闭合所有合法最坏成本，并产生任何真实整机能力增量？
4. **成功会增加什么？** 若候选既保持旧能力又给出可在固定 GRANT 内成立的完整逐项控制/资源成本上界，并产生新可复算能力，才可作为下一工程候选送独立 D，进而考虑更完整的 Q/消费/谱系前序；公开默认和自然授权仍不变。实际结果：只有事件等价和局部访问计数，没有新能力，成本最坏例仍拒绝，因此不成立。
5. **失败如何改变认识？** 候选在 320 默认 + 600 formation 事件逐字段精确、920 逆序/恢复保持，但所有事件与旧物理完全相同；私有 28×64 位表只改变临时表示和访问计数，不产生新组织/生产。合法 69-offer 边界仍 `CREDIT_REJECT`（未改 GRANT 或 128 预留）。因此**停止这条单点/表示优化路线并保留反例**，不得用等价重演冒充能力增量；若继续必须转向结构反演候选。

## 实际计算

- 运行 `python3 -B -I bases/U1-R/tests/verify_packed_trial.py artifacts/U1_R_UNIFIED/packed_trial_result.json`：exit 0。
- `checks`：`default_exact=320`、`formation_exact=600`、`reverse_restore=920`、`fixed_grant_69_credit_reject=1`、`default_public_unchanged=1`。
- 单步最大值（私有前向统计，正逆两向逐项相同）：`prepare_offers=35`、`prepare_derive_calls=46`、`prepare_alloc_reused=9`、`prepare_logical_writes=542`；`compose_relations=31`、`compose_logical_requests=541`、`compose_requests=318`、`compose_request_read_checks=753`、`compose_accepted_requests=115`、`compose_conflict_fields=4`、`compose_word_loads=1178`、`compose_word_stores=429`、`compose_cross_word_field_loads=6`、`compose_cross_word_field_stores=12`、`compose_word_clear_stores=28`、`compose_word_cleanup_stores=28`。这些是私有访问计数，不是 D04 完整费用/scratch 上界。
- 固定 GRANT 69-offer 边界：`offered=69`、`status=CREDIT_REJECT`、`cost=46532`、剩余信用 6716；128/offer 预留和 GRANT 均未改变。
- 旧回归：`verify_formation_integration.py` → `LIMITED_HOLDOUT_PASS`（screen/holdout 与 600 拍 checks 保持）；`verify_expression_holdout.py` → `LIMITED_HOLDOUT_PASS`（旧 18 首填、live 增量保持）；`verify_single_engine.py` → `BOUNDED_SINGLE_ENGINE_PASS`（默认 320 拍）。

## 裁决与停止条件

1. **候选只达到等价，未产生真实整机能力增量**；旧 920 事件与现有 `u1r` 物理完全相同，不能将其称为开放进化、9b/10、新功能或科学阶段进展。
2. **成本上界反证仍存在**：固定 `GRANT=53248` 下合法最坏 69-offer 边界仍被 `CREDIT_REJECT`；局部共享/字表减少部分访问并不消除 128/offer 与固定预算的不相容。未证明完整派生、排序、permit、Q 守卫、发布和 scratch 的全项上界。
3. 按本轮目标，**停止该优化路线**，保留 `packed_trial.py` 作为私有工程反证/对照，不并入公开入口、不调 GRANT、不删 128 预留、不改冻结物理。下一步如继续只能是独立版本化结构反演候选；不得把本次等价验证当作结构成功证据。
