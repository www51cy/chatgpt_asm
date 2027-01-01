# U1H18 执行报告：输出签名无后继差异，整体阴性

- 角色 B/C/Codex；输入基座 `b15b52f8`；预注册先提交 `7e4d74bb`；执行一次，状态 `U1H18_PREREGISTERED_MATRIX_NO_POSITIVE_CHAIN`；15调用、errors=[]、baseline匹配G1 125..127、positive=[]。
- 固定 G1 idx124 三步：C1/C2/C3/C4/C5=true；C6严格输出签名对比=false：tick41287有序发布 actual_new=1/qual_only_new=0，但无输出签名差异后继步（successor_step=null）、无更晚第二次生产；整体预注册阳性=false，未改判据/重跑。
- 交付 `u1h18_result.json` SHA `8722e049...`、`u1h18_events.jsonl.gz` SHA `f6dfe6c4...`、`test_u1h18.py`、数学说明。边界：固定1×5×3调用、G1 idx124；无自然/Stage/M9/H2/D04；冻结/旧证据/未跟踪目录未动。待D/A裁决。
