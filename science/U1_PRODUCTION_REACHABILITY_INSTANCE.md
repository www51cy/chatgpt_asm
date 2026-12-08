# U1既有真实历史切点生产证书实例化 — OPEN
角色 C；2026-12-08；实际开工 HEAD 2bb8fd455def823cf9d1eaced0a793f9d510e325。依据 CURRENT §34、artifacts/U1_FUTURE_STATE_CLOSURE/HANDOFF.md、README、CHARTER、AGENTS、decisions/U1_FUTURE_STATE_CLOSURE.md §34。B 数学 blob 806aa9582da089a3718ebeb44ae8b476f4ae2238；D 审计 blob feaf147a2fd1014707e6ce94df9418653b662edf；C v1.2 blob c9a4c7ad29771e165503d97969a4fd2aa6d8b6aa。冻结目标为 historical candidate BootstrapPool / historical-bootstrap-path-b / 510d1520f，非 widened，非 reference。零机器拍、零恢复续算、零重放、零反事实。

## 1. 实际查询及资格门禁
递归 Git tree 722 项，truncated=false，按 checkpoint/manifest/历史结果、工程证据和生成程序筛查。以下为实际读取文件及 Git blob；不把目录存在或报告哈希当原始状态认证。

|证据|blob 或身份|结论|
|---|---|---|
|bases/U1/G14J/source/asm_core/bootstrap.py|e2d04ef938c438e3a9f7cc3fb62a657cfd6f24a8|默认 historical/candidate，明确区分 widened；默认机制固定|
|bases/U1/G14J/run.py|e7b2e70a1830dca273f59b5234bdb6f03e4ea903|T3 为固定中文串重复至160000，实例 DriftProbe|
|bases/U1/G14J/prior.py|23a769c698d34ad1debe80bc61bcc9ff1e449033|DriftProbe 导入链|
|bases/U1/G14J/source/asm_core/experiments/nl13_content_contribution.py|b705ed2dfcae3e1cf21ce2bc34bee5275de9e595|导入实际 DriftProbe|
|bases/U1/G14J/source/asm_core/experiments/uid5_han_joint_program_drift.py|4edc75f5aeb8b01cd6c2a342e040ba7bb381ff92|DriftProbe(FollowProbe)，额外 _fetch_code|
|bases/U1/G14J/source/asm_core/experiments/uid7_han_early_seal_followthrough.py|ad4d60d5aa2158c8648bfc4675aaad7691f2f677|FollowProbe(Probe)|
|bases/U1/G14J/source/asm_core/experiments/uid1_joint_seal_successor.py|20b877ebad50a3c92262ebcbad2c068463612434|Probe(BootstrapPool) 实际构造 input_law="widened", ttl=40000, capacity=3；额外取指可能有租约副作用|
|bases/U1/G14J/REPORT.md|c536fcf1e6d258a4c32f56654342e5379f463c66|自然/诊断分账，不能替代 historical candidate|
|engineering/checkpoints/g14j/E3_E4_REPORT.md|fd4fd0b4f500ec611ed6e2c3fdadafa963e3d7bf|五切点明确 DriftProbe|
|artifacts/E3E4/RAW_ARTIFACTS.sha256|8ed14bedaec3c1d461a7c020eda79a145e936d77|input.csv、各 global_history.csv、manifest.json 标 local only；完整历史切点未认证|
|artifacts/E3E4/raw/results/checkpoint_24260/execution.csv|99e3343dca62d7982c75183f2730c31af8ca6792|父0/子1存在；配对 memory.csv 读取404，尽管 tree列出路径；保留不一致，不猜值|
|artifacts/E5/raw/README.md / gate_ttl/README.md|5929054803a7c7fe4b82f2224f1d7af80a39f7c5 / d62bc3a674dea11fe697973cdd72c69954bf0a16|T3原始观察CSV，非完整检查点|
|engineering/observation/test_g14j_phase_long.py|c4a85cc0aec2e8d6c3ec8fc2639a74661955c013|ObservedDriftProbe(PhaseObserverMixin, DriftProbe)|
|artifacts/E5S4/REPORT.md / E5S5/REPORT.md|6ab4802976302c8433f909a1bbad4dac061db0f3 / 75cb3515244db1cbec97d0b624690f143e1bb5af|DriftProbe，全检查点未镜像|
|artifacts/E5S6/REPORT.md / manifest.json|42a49aba5bcb8642a6f97e230ce450eebefa2093 / b9549823f0b787b7d39a538ad6fd94517d1655b4|65前缀记录不等于完整检查点；tools/e5s6_frontier.py blob a6f91931f87ce24120ab9c99622647893fa224e7 明确 DriftProbe|
|artifacts/E5S7/REPORT.md / E5S8/REPORT.md / E5S9/REPORT.md|18b8b75484bb4f0fa953a05240f4dfa419e19f59 / 49a89d59704bb518e8d9d379322ac040ae8b1c26 / 67054e2280f76c2e7b7db3344b807ca3dd66863c|同T3轨迹、干预分支和有限快照，不替代目标|
|artifacts/NL54R5B/uid41_function_evidence/RUN.md|3c53d4c0eb670f50bf5479b39545f22f510356c9|明确 widened，实际 asm_core.state:candidate_step|
|artifacts/NL54R6/successor_nl53/RUN.md|e0cb097defe1ac038882fc3c62d18b247f8e5acb|DriftProbe，异带重绑定，原历史身份OPEN|
|artifacts/U1_FUTURE_STATE_CLOSURE/bounded_real_machine.json|5731507413af9bfe725ddc02de2d76d38858dd20|工程测试摘要，未封存目标pending切点完整payload|
|artifacts/U1_FUTURE_STATE_CLOSURE/tests/bounded_real_machine.py|6703b313d49a4216396e66254ee9fef2de10daeb|原生 historical 构造及合成固定带，部分测试有注入；不能把整个工程测试一概当自然证据|
|artifacts/U1_FUTURE_STATE_CLOSURE/corrective_round_29/RESULT.md|3ec2aaa3c81bea1e80c14c74eabef14cadae2e96|P1(b/c)工程注入，P1(d)相位门禁非生产见证|
|artifacts/U1_FUTURE_STATE_CLOSURE/corrective_round_29/p1_ttl_after_restore.py|c1b3b7719ed9bde4fa392ea6c41d597c2db1b2c8|直接注入live UID1及初始父程序|
|engineering/adapters/test_u1_g14j.py / test_u1_checkpoint.py|a84380450041aa257bc886f3e3caebbc74ee0f07 / bfb2fe63d2957ab62c991e4fb91d8d5e5ff71099|固定短输入测试，临时输出/内存检查点，未发现封存合格pending|

## 2. 单一排除样本：静态算术与真实记录交叉检查（非目标实例）
只为检验数据提取与定理接口，选已知唯一相邻完整节点矩阵及BIRTH行的T3首出生前边界；事后可用性选择，不称预注册、不替代合法目标。实际读取 artifacts/E5/raw/phase_memory.csv blob 30aadd8d3f21c7aaad9b34c1a6dfbd5611df4c62、phase_execution.csv blob df562cae1a246bfa2bca14e6bfa070dca07ff077、phase_events.csv blob 986103b72c9d1d2321380494a92584db15a55edb。静态脚本按 tick=24269,phase=post_tick,uid=0/1 读取92列；均92合法三态，无孔。下一拍24270：

|量|实际提取或限定算术|
|---|---|
|父/子 UID|0/1，父child=1，子parent=0|
|live/halt/fault|父1/0/0，子0/0/0|
|born|均0|
|pc/ptr/reg|父6/12/0，子0/0/0|
|父92格|02212021100221200010111222220222000101022210100002001020001010011001002211020111021122021012|
|子92格|02100011201201200211211102022000102120012210000002001020001010011001002211020111021122021012|
|孔集|空，m=0|
|配置来源|Probe构造 ttl40000/capacity3；T3 tape长度及预算160000，widened|
|期限选择|仅既有下一拍 h=1，非预注册|
|A/L/S|min(24271,40000,40000)-24270=1；L=1；S=0|
|后续记录|24270 post_gate 父PC6原始字1102；post_ISA 子live=1、born=24270，父PC7；phase_events唯一 BIRTH(24270,0,1,gen1,program)|
|限制|未额外fetch；未认证完整原tape SHA/完整切点/真实门候选及实际取指全链；不同MRO/法则，故不宣称定理§4的自然实例成立|

该排除样本的算术没有与记录冲突，但不能作为本轮目标的证实或反证。未选任何合格目标pending，因而目标A/L/S及后继证书均 OPEN。不能把目标不存在的查询结论扩大为自然可达性不存在。

## 3. 缺口和最小后续证伪建议（未批准）
缺实际 historical candidate、默认机制、单创始者原生正常step历史的完整pending检查点与原tape身份、游标、预算、节点/关系/控制状态、来源记录及后续必要槽/出生账本。现有文件名已知的 E3E4 local-only results/input.csv、results/checkpoint_24260/global_history.csv、results/checkpoint_24260/manifest.json 即使补齐也属于排除的DriftProbe，不是目标必需补件；目标原始检查点文件名未知，不猜造。无合格切点时建议A批准一次独立有界、固定合法初态/固定输入的最小真实计算：优先继承已有短带historical工程配置而不搜索输入；预先冻结预算、TTL、tape hash及选择规则（首个合法pending，若父删除或剩余寿命不足L则优先负证），逐拍封存完整切点、原生事件与实际槽，观察至预定期限或节点删除。若无pending或未命中条件，报告OPEN；若证书禁止区内同UID BIRTH，保留反证并核查合法域/阶段顺序。不得注入程序/节点，不重跑T3或NL54，不自动延长预算。A决定具体预算与是否执行。

## 4. 交付
静态筛查与排除样本算术完成；目标自然实例 OPEN，非数学定理失败。未独立解包其他profile归档、未重新验证全部源SHA、未运行机器、未认证全域闭包。第8阶局部因果保持，第9阶未通过，第10阶未证。未修改冻结基座、工程、B/C权威件、CURRENT/HANDOFF；不合并Draft PR。交A裁决，不再扩展搜索。
