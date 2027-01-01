# U1H17 预注册（材料差异功能化与因果下一次生产）

- 任务 `U1H17_MATERIAL_DIFFERENCE_FUNCTIONALIZATION_AND_CAUSAL_NEXT_PRODUCTION_CONSTRUCTION`；角色 B/C/Codex；输入基座 `33607bd6`。
- 固定起点 G1 idx72（record tick41057 unified image tick41058 cursor1 tape8 segment `000000697953-000000698224`），7步 ticks41058–41064（观察窗至段尾，包含tick41062词改变后有41063/41064后续拍）；baseline G1 73..79。
- 候选 ORD-7 沿用 ORD-6 真实consumed有序发布/staged/全局来源/回退/五探针负控/qual_only；C6严格按U1H16定义：已提交有序发布步s后须有真实后继生产t>s且更晚u>t实际读取successor写出字段并产生nonempty writes与qual_only差异；不得用allocation/seal。5臂×7=35调用；判据C1-C5同前，整体阳性C1∧...∧C6。预注册先提交/fail-closed pins/一次执行/错负原样停回A；无自然/Stage/旧矩阵重跑；不改冻结/旧证据；未跟踪目录排除。
