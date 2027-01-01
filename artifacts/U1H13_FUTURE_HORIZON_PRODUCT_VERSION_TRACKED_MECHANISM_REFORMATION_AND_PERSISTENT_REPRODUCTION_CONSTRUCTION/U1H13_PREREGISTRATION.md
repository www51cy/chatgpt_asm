# U1H13 预注册（有未来观察窗口的产物版本追踪与机制再形成）

- 任务 `U1H13_FUTURE_HORIZON_PRODUCT_VERSION_TRACKED_MECHANISM_REFORMATION_AND_PERSISTENT_REPRODUCTION_CONSTRUCTION`；角色 B/C/Codex；输入基座 `09b8b17903dd99debbbc1c4e27bdbf1aebc506b2`。
- 固定起点 G1 idx232（record tick42017 unified, image base tick42018, cursor1, tape8，segment `store/writer/segments/000000714273-000000714544.jsonl.gz`）；执行 STEPS=6 步 ticks42018–42023（产物形成后仍有后续观察拍）；baseline 对照 G1 idx233–238。
- 候选 ORD-3：沿用 ORD-2 的真实 `consumed` 有序读-发布、staged版本、全局来源验证、五类 commit_probe 负控与完整事务回退；修正缺 `consumed` 字段 fail-closed（默认False，不再默认True）；无新增存储、无固定优先级、无保护窗口/关闭输入。
- 4臂：baseline_current / candidate_ord_actual / candidate_ord_oldword_control / candidate_ord_actual_record_false；1×4×6=24 调用；所有判据、提案提交分账、record=False一致、成本公式、负控五类拒绝照 U1H12 预注册；新增未来观察窗口与产物版本追踪报告。runner 运行前 fail-closed pins；只执行一次；结果 `u1h13_result.json`/`u1h13_events.jsonl.gz`，测试/数学/报告后提交；禁执行后改判据/扩窗/隐藏重跑，错/负原样停回A。无自然/Stage/旧矩阵重跑；冻结基座/旧证据/A文件不改；未跟踪目录排除。
