# U1H10 执行报告：预检元数据错误，零转移按原样停回 A

- 任务：`U1H10_CONTINUOUS_INPUT_FUNCTION_PERSISTENCE_REGENERATION_AND_STAGED_OLD_NEW_PRODUCTION_INHERITANCE_CONSTRUCTION`
- 角色：B/C/Codex
- 输入基座：`4edd21c5b2fc5e5967e216f32bac41f20fd410c2`
- 预注册先提交：`31255a75ccbc2e6ebefcd3515f716d7565659ab1`
- 原始状态：`U1H10_PREFLIGHT_OPENING_METADATA_ERROR_NO_TRANSITION_EXECUTED_STOPPED_BACK_TO_A`
- 错误证据：`artifacts/U1H10_CONTINUOUS_INPUT_FUNCTION_PERSISTENCE_REGENERATION_AND_STAGED_OLD_NEW_PRODUCTION_INHERITANCE_CONSTRUCTION/u1h10_error_result.json`（SHA256 `5913eccb9a5de7161260dbbe94a7c4359dd0d9a9e2b81a55985b088767f8066e`）

## 实际发生

按预注册执行命令：

`U1H10_PREREG_COMMIT=31255a75ccbc2e6ebefcd3515f716d7565659ab1 python3 -I artifacts/U1H10_CONTINUOUS_INPUT_FUNCTION_PERSISTENCE_REGENERATION_AND_STAGED_OLD_NEW_PRODUCTION_INHERITANCE_CONSTRUCTION/u1h10_runner.py`

runner 完成 pins/预注册提交核验后，在正式矩阵 opening 元数据断言处失败：

- 预注册/runner 中 opening descriptor 写入 segment `store/writer/segments/000000694961-000000695232.jsonl.gz`；
- 固定 G1 记录 `idx=44` 实际元数据为 tick40965, profile unified, segment `store/writer/segments/000000696321-000000696592.jsonl.gz`；
- 断言 `opening mismatch` 发生在任何 `run_arm`/World 转移之前。

## 原样边界

- `transitions_executed=0`；未生成 `u1h10_result.json` 或 `u1h10_events.jsonl.gz`；没有任何候选/基线状态演化、无新 tape/历史、无自然/预算。
- 按 A U1H10 硬规则“实现错误或负结果按原样提交停回 A”，未修改预注册契约/候选/runner/pins，未做隐藏重跑或第二次执行，也未将预检错误伪装为科学阴性或阳性。
- 冻结基座、G1、旧证据、A 文件未改；未触碰 `uh2_i08_v8_target_fixture_g8zr8pk8/`。
- 本次仅提交错误证据与报告；任务原样停回 A，如需修正元数据并新预注册执行，由 A 另行裁决。
