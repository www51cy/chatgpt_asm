# U1H17 执行报告：首次观测到严格更晚第二次生产，但末段发布缺少后续窗口致整体预注册阴性

- 角色 B/C/Codex；输入基座 `33607bd6`；预注册先提交 `2ef50e5a`；执行一次，状态 `U1H17_PREREGISTERED_MATRIX_NO_POSITIVE_CHAIN`；35调用、errors=[]、baseline匹配G1 73..79、positive=[]。
- C1/C2/C3/C4/C5均true。严格C6=false：step4 tick41062有序发布→successor step5 tick41063→second_production step6 tick41064（读取successor写出字段、与qual_only差异）通过；step5 tick41063另一次有序发布→successor step6 tick41064，但因horizon_steps=7无更晚u>6而失败；runner要求所有提交步骤都通过，整体预注册阳性false。
- 本轮真实观察到固定证据上的“有序发布→后继→严格更晚第二次生产”链局部通过；整体失败来自末段第二次发布没有更晚窗口，而非无第二次生产。未改判据/重跑；不将局部通过伪称整体预注册阳性。交付 `u1h17_result.json`、`u1h17_events.jsonl.gz`、`test_u1h17.py`、数学说明；无自然/Stage/M9/H2/D04；冻结/旧证据/未跟踪目录未动。待D/A裁决。
