# U1H13 执行报告：未来观察窗口固定输入上 ORD-3 有序发布保留、持续/第二次生产仍阴性

- 角色 B/C/Codex；输入基座 `09b8b179`；预注册先提交 `aa5dec20`；执行一次，状态 `U1H13_PREREGISTERED_MATRIX_NO_POSITIVE_CHAIN`；24调用、errors=[]、baseline匹配G1 233..238、positive=[]。
- 结果（G1 idx232，6拍未来窗口）：C1提案+已提交新词生产=true、C3有序分阶段旧新继承=true、C4=true（五类负控拒绝/record_False一致/提案提交分账/成本）、C5=true（控制=baseline，raw数量actual/control均[0,1,0,0,0,0]）；C2跨拍持续生产=false、C6机制再形成/第二次有效生产=false；整体预注册阳性=false。
- 实际机器：产物形成后保留后续拍但无 accepted 持续生产，未验证第二次有效生产/机制保持再生；本轮是未来观察窗口下的实际执行阴性，不重复旧3拍窗口；未改判据/重跑。
- 交付：`u1h13_result.json` SHA `7135cd2a...`、`u1h13_events.jsonl.gz` SHA `d3564f1d...`、`test_u1h13.py`、数学说明。边界：固定1×4×6调用、G1 idx232；无自然/Stage/M9/H2/D04；冻结/旧证据/未跟踪目录未动。待D/A裁决。
