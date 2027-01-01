# U1H15 预注册（整体 ORD 独立贡献反事实与持续共同生产）

- 任务 `U1H15_INTEGRATED_ORD_INDEPENDENT_CONTRIBUTION_AND_PERSISTENT_MECHANISM_CONSTRUCTION`；角色 B/C/Codex；输入基座 `35fa490f`。
- 固定起点 G1 idx44（tick40965 unified image tick40966 cursor5 tape8 segment `000000696321-000000696592`），3步 ticks40966–40968；baseline G1 45..47。
- 候选 ORD-5 在 ORD-4 真实consumed有序读-发布、staged版本、全局来源、五探针负控与回退基础上增加匹配反事实 mode=`qual_only`：保留资格化/生命周期S=2与supersede HALT/S，但不提交新关系/新值，使同一后继拍比较仅资格恢复（旧P0=30）vs完整新机制（P0=31）vs baseline。
- 5臂×3步=15调用：baseline_current / candidate_ord_actual / candidate_ord_qual_only / candidate_ord_oldword_control / candidate_ord_actual_record_false。
- 判据：C1提案+已提交新词生产；C2跨输入后继生产；C3有序分阶段继承；C4闭包/五负控/recordFalse/分账/成本；C5控制=baseline；C6独立贡献反事实：对每个已提交步骤要求 actual committed new>0、qual_only committed new=0，且 actual vs qual_only 同拍或后续拍 rows/accepted有可复现差异（撤除新机制导致后继生产差异）；C6不再用allocation/seal。整体阳性=C1∧C2∧C3∧C4∧C5∧C6。执行一次；错/负原样停回A；无自然/Stage；未改冻结/旧证据；未跟踪目录排除。
