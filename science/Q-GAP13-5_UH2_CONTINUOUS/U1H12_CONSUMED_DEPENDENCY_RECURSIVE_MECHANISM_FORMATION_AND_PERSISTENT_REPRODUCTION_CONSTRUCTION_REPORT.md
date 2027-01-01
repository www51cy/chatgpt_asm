# U1H12 执行报告：真实消费依赖有序发布通过，机制再形成/第二次生产仍阴性

- 角色 B/C/Codex；输入基座 `34042a63c8a2becf604f97a65b347c3570dbee64`；预注册先提交 `dffc48e1cb41645ccee110a99a5dfbbf15ad7d21`；执行一次，状态 `U1H12_PREREGISTERED_MATRIX_NO_POSITIVE_CHAIN`；12调用、errors=[]、baseline匹配G1 45..47、positive=[]。
- 结果：ORD-2 仅用 `audit.consumed` 真实消费建立有序写边，旧 `old_only` 写前记录被排除；`old_only_pseudo_dependency` 事务探针与 cycle/dangling/same_value/independent_competition 共5类负控全部拒绝。固定输入上 C1提案+已提交新词生产=true、C2跨输入后继生产=true、C3有序分阶段旧新继承=true、C4=true、C5=true；C6机制再形成/第二次有效生产=false（旧P0=30→NEXT0@28提交31→下一拍5条关系消费31并写自身[1,40]=0/子体[0,40]首填0，但子体未出生、新词未保持、主体最终驻停，无第二次生产/机制再生）。整体预注册阳性=false，未改判据/重跑。
- 文件：`u1h12_result.json` SHA `4cd5f105...`、`u1h12_events.jsonl.gz` SHA `d3085621...`、`test_u1h12.py`、数学说明。边界：固定1×4×3调用、G1 idx44；无自然/Stage/M9/H2/D04；冻结基座/旧证据/未跟踪目录未动。待D/A裁决。
