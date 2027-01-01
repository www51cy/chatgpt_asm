# U1H13 未来观察窗口下产物版本追踪与机制再形成：ORD-3 实际执行

- 任务 `U1H13_FUTURE_HORIZON_PRODUCT_VERSION_TRACKED_MECHANISM_REFORMATION_AND_PERSISTENT_REPRODUCTION_CONSTRUCTION`；角色 B/C/Codex；输入基座 `09b8b179`；预注册先提交 `aa5dec20c9c7e82508a4ffe70f1c728b23eb09c0`；结果 `u1h13_result.json` SHA256 `7135cd2a9834ad6e2c474714b2edf0b8b8cbf399141c0030a7ee3e40f988b7a5`，ledger SHA256 `d3564f1dc70b8d2fe24d53226ff5544190dde5912b00d9db1f4cf067eae1b84c`。
- 固定 G1 idx232（record tick42017 unified image tick42018 cursor1 tape8 segment 714273-714544），6步 ticks42018–42023（产物形成 tick42019 后仍有42020–42023未来观察拍），4臂×6=24调用；baseline 匹配 G1 idx233–238；`errors=[]`。
- ORD-3 沿用真实 `consumed` 有序读-发布、staged 版本、全局来源与完整事务回退/五类探针负控，并修正缺 `consumed` 字段默认 fail-closed（False）。实际：C1 提案+已提交新词生产=true；C3有序分阶段=true；C4=true（5类负控拒绝、record=False一致、成本公式）；C5=true（控制rows/accepted=baseline，raw变化数 actual[0,1,0,0,0,0]/control[0,1,0,0,0,0]）；C2跨拍功能持续后继生产=false；C6机制再形成/第二次生产=false。整体 `pre_registered_positive_chain=false`，未改判据/重跑。
- 结论：在具有未来观察窗口的固定合法输入上复现了真实消费有序发布，但产物形成后的后续拍无 accepted 持续生产；无可验证第二次有效生产或机制保持/再生。本轮为实际执行阴性，不是静态扫描；有限边界：该固定起点/6拍/ORD-3类；不证明其他证据/扩展不可能；无自然/Stage/M9/H2/D04；冻结基座/旧证据/A文件未改，旧矩阵未重跑。
