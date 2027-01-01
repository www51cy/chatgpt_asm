# U1H17 材料差异功能化与因果下一次生产：ORD-7 固定七拍执行

- 任务 `U1H17_MATERIAL_DIFFERENCE_FUNCTIONALIZATION_AND_CAUSAL_NEXT_PRODUCTION_CONSTRUCTION`；角色 B/C/Codex；输入基座 `33607bd6`；预注册 `2ef50e5a`；结果 SHA `ff8b63f5ffbf2103251904191a41cf2ba4c6189cf49302ff96a86a156b722c1f`，ledger SHA `da842aae2e2f456373eda4f65ec779863ed464c8a4623b1fb8e3b9f2bcf4e488`。
- 固定 G1 idx72（tick41057 unified image tick41058 cursor1 tape8）7步 ticks41058–41064，5臂×7=35调用，errors=[]，baseline匹配G1 73..79。ORD-7沿用真实consumed有序发布/staged/全局来源/回退/qual_only反事实；C6严格要求每个已提交有序发布步s后有真实后继t>s与更晚第二次有效生产u>t（读取successor写出字段且差异）。
- 实际：C1/C2/C3/C4/C5=true；C6=false（整体合取要求所有提交步骤通过）：step4 tick41062有序发布，successor step5 tick41063，second_production step6 tick41064 → ok=true（本轮首次观察到严格更晚的第二次有效生产/新产物被后继读取并产生差异）；step5 tick41063另有有序发布，successor step6 tick41064但无更晚u>6（horizon=7）→ ok=false。因此整体 `pre_registered_positive_chain=false`，未改判据/重跑。
- 科学含义：固定输入首次出现“有序发布→一次后继→严格更晚第二次有效生产”完整链（step4→5→6），但同输入末段第二次发布缺少更晚第二次生产，按预注册全提交合取整体阴性；这是有内容的局部上限/窗口边界，不是旧轨迹重复。无自然/Stage/M9/H2/D04；冻结/旧证据/A文件未改。
