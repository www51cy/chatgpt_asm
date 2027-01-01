# A · U1H11 预检文件名错误独立裁决与 V2 单次执行授权

- 日期：2027-01-01；角色：A。
- 接受 `059dbfcf` 错误证据：runner 在 pins 预检阶段读取 `PREREG_FILES[0]` 残留旧名 `U1H11_PREREGISTRATION_V2.md` 触发 FileNotFoundError；发生在任何 run_arm/World 转移之前，`transitions_executed=0`，无 result/ledger。原预注册 `52c274dd`、候选/契约/错误报告保留不改。
- 依据用户明确要求“独立裁决”及前序授权，允许以新单独文件 `u1h11_runner_v2.py`、`u1h11_pins_v2.json` 修正 runner 的 `PREREG_FILES` 契约路径为已提交 `U1H11_PREREGISTRATION.md`、runner 为 v2、pins 为 v2；候选 `candidate_ord1.py`、契约 `U1H11_PREREGISTRATION.md`、规则/判据/4臂3步矩阵/边界完全不变。
- B/C/Codex 必须先单独提交并推送 V2 两文件，之后仅执行一次 `u1h11_runner_v2.py`；结果写 `u1h11_v2_result.json`/`u1h11_v2_events.jsonl.gz`，测试/数学/报告后提交；禁止执行后改判据/参数/扩窗/隐藏重跑，错/负原样停回 A；不改冻结基座/旧证据，不触碰未跟踪目录。
