# U1H12 真实消费依赖与机制再形成：ORD-2 固定矩阵实际执行

- 任务 `U1H12_CONSUMED_DEPENDENCY_RECURSIVE_MECHANISM_FORMATION_AND_PERSISTENT_REPRODUCTION_CONSTRUCTION`；角色 B/C/Codex；输入基座 `34042a63`；预注册 `dffc48e1`；结果 `u1h12_result.json` SHA256 `4cd5f105d4d2dd5cd7253dbd23cf096072cffb9570f1783e2b27bbfd7854ce31`，ledger SHA256 `d30856211142840f533b83199afa11eaedc244c5240a7e0a41f5d79f79f91cf5`。
- ORD-2 在 ORD-1 基础上将有序依赖边限定为冻结 derive `audit.consumed` 真实消费字段，`old_only` 写前记录不参与因果边；新增 `old_only_pseudo_dependency` 事务探针负控，与 cycle/dangling/same_value/independent_competing 共五类全部被 `commit_probe` 拒绝。
- 实际结果（固定 G1 idx44，4臂×3步=12调用，errors=[]，baseline匹配G1 45..47）：C1提案+已提交新词生产=true；C2跨输入后继生产=true；C3分阶段旧新有序发布继承=true；C4=true（含 old_only 伪依赖拒绝、record=False一致、提案提交分账、成本公式）；C5=true（控制rows/accepted=baseline；raw变化数实际[0,1,1]/控制[0,1,0]仅报告不误判）；C6机制再形成/第二次生产=false（本3步固定窗口内旧P0=30→新NEXT0@28提交31→下一拍5条关系真实消费31并使自身[1,40]0/子体[0,40]首填0，但子体未出生、新词未保持、主体最终驻停，未出现第二次有效生产或机制持续/再生）。整体 `pre_registered_positive_chain=false`，未改判据/重跑。
- 结论：在固定输入上首次同时验证真实 consumed 有序发布（排除 old_only 伪因果）与一次跨输入后继生产；机制再形成、持续再生和第二次生产仍未实现/未观测，属本轮明确阴性结构缺口，非一般不可能。边界：无自然/Stage/M9/H2/D04；未改冻结基座/旧证据/A文件；旧 V1/V2 与预注册保留。
