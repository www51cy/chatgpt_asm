# U1H15 执行报告：匹配 qual_only 反事实验证 ORD 新机制独立贡献，固定矩阵阳性

- 角色 B/C/Codex；输入基座 `35fa490f`；V1预注册先提交 `83886192`；V1 runner 在完成15转移后的评价阶段因 qual_only 分支漏 `events.append` 触发 IndexError、未生成 result/ledger（如实披露）；按用户过程授权保留旧 runner，单独提交 V2 runner/pins 预注册 `68b01e3f` 后执行一次并生成结果。
- V2结果：`U1H15_PREREGISTERED_FUNCTION_INHERITANCE_POSITIVE`；15调用、errors=[]、baseline匹配G1 45..47、positive=[44]。
- 关键：tick40967 actual 提交新词 NEXT0@28 写 P0=31（旧 P0=30 被真实 consumed 读取），qual_only 臂同资格化/S=2 但无新关系，保持旧 P0=30；tick40968 actual 5条后继关系消费31并产生自身材料 `[1,40]=0` 与子体 `[0,40]` 首填0，baseline/qual_only 无此差异；C6独立贡献反事实 actual_new=1, qual_only_new=0, same/later diff=true。C1/C2/C3/C4/C5/C6全部 true，预注册阳性。
- 交付：`u1h15_v2_result.json` SHA `daccb49a...`、`u1h15_v2_events.jsonl.gz` SHA `13652c3a...`、`test_u1h15.py`、数学说明。边界：固定 G1 idx44 3步/5臂；C6精确绑定新机制发布与反事实后继差异，不再用 allocation/seal；有限证据不证长期/递归/自然；未改冻结/旧证据/未跟踪目录。待D独立审计/A裁决。
