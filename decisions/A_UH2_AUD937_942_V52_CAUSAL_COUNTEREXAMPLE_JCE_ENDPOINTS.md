# A · Q-GAP13-5 AUD-937—942 v52因果反例纠偏与JCE-1逐map端点（零转移）

- 角色：A；基线 HEAD `c38f5552`（D v52联合端点因果审计；受审提交 `4ee61605`）。
- 输入：[D v52因果审计](../science/Q-GAP13-5_UH2_CONTINUOUS/PRC1_V52_JOINT_ENDPOINT_CAUSAL_AUDIT.md)、[产品使能v53](../science/Q-GAP13-5_UH2_CONTINUOUS/existing_product_enabling_analysis.json)（SHA256 `6ebc50004a00f93485e93147e19bfbcde0a05b0aece37004bfba7ac466237e0b`）。
- 结论：**接受AUD-937—942并纠正旧因果解释。D反例确认actor1 stage0移除只差control clear (1,2)，rows/history与baseline全等；单stage0/1/2移除及stages0-3 sustained suppression（6 COMMIT）complete rows/history/cost/changed/delta全等→actor1在CPX有限轨迹冗余，非因果maintenance贡献；旧“actor1 removal changes next delta/R0”错误撤回。CPX新增逐单stage/sustained counterfactual与complete-state检查、non-vacuous continuation length3、精确availability+participant renewal；PRC joint状态改CPX非joint productive preservation。按D要求新建JCE-1逐map sustained suppression endpoints（5 trajectories固定horizon4，complete rows/history而非event count，consumer/renewal/final availability/delayed/resource）：fixed8 old两map、continuous old actor2、BASE2 old actor2有actual complete-state贡献+consumer+final exact renewal；new actual各轨迹；joint true=fixed8/continuous archived+BASE2 constructed；CPX old actor1冗余/actor2 actual但final exact unavailable→joint false；CONS1 old两map冗余→false；negative保留。资金/合法状态全COMMIT≤GRANT。零转移；无原生/新预算/冻结改/MAP不例行修订；GAP13/U10/共同Φ OPEN，9b/10未通过。**

## 一、D v52因果反例与CPX纠偏

- D独立复现5基/8移除/24 continuation；提供反例：actor1移除只清除control (1,2)而controls frozen H复制X，complete rows/history相同；单stage0/1/2及sustained all eligible stages0..5（实际suppress0-3）六阶段complete state/history/cost/changed/delta全等，actor1恢复参与是recovery非causal contribution。CPX不是joint productive preservation witness。
- 代码新增`actor1_suppression_counterfactuals_complete_state`：single0/1/2/sustained；checks验证all six complete rows/history/status/requested/changed equal baseline；actor1 redundant in finite trajectory (not general)；new LOAD delayed stage3 focal recovery/stage4 nonquiescence保留；old actor1 stage0 removal focal survives but no old causal contribution；all continuation length3 non-vacuous；renewal checks require exact availability+participant.
- CPX joint endpoint/PRC joint status修正：CPX仅focal control/output+redundancy counterexample，非旧功能productive preservation；external patch provenance/no endogenous full trajectory.

## 二、JCE-1 discriminating old/new endpoints

**方法**：5 trajectories fixed8/continuous archived call0、BASE2/CONS1/CPX constructed；horizon4；对每个old/new exact functional key单独在所有eligible阶段持续抑制；比较每阶段完整rows+history（非event membership/cooccurrence），记录diff coords、first diff/delayed、consumer（baseline next participant Eff∩diff coords）、final exact availability、Q/credit/GRANT。

**结果（per-map）**：
- **fixed8 archived**：old maps 2（121a…, f879…）均actual完整状态贡献+consumer+final exact available；new map57da… actual；joint **true**（2 old keys）。
- **continuous archived**：old map9c7f… actual+consumer+final available；new mapcb55… actual；joint **true**。
- **BASE2 constructed**：old actor2 map121a… actual+consumer+final available；old actor1 f879… **redundant negative**；new maps2 actual；joint **true**（old actor2）。
- **CONS1 constructed**：old two maps均冗余 negative；new map actual；joint **false**。
- **CPX constructed**：old actor1 f879…冗余；old actor2 121a…actual但final stage exact availability false（R0控制改变word输出映射）→joint **false**；new maps4 actual including delayed；negative保留。
- 全部old/new suppression trajectories all stages COMMIT/Q≤GRANT。

**结论**：JCE-1以完整未来有效状态区分actual old/new causal端点，避免event-count/any聚合；有限域内fixed8/continuous archived与BASE2 constructed满足旧actual+consumer+final exact renewal+新actual；CPX/CONS保留negative。非普遍必要充分/自然谱系/递归积累/新machine law；无forced reader/cycle/birth；92研究object。

## 三、边界

- D v52审计证据/旧v52快照保留git；本轮纠正分析器/claims并新增JCE，不改冻结物理/原始档案/预算。
- 接受AUD-937—942；零机器转移；无原生运行/新预算/冻结修改；MAP保持v0.6 DRAFT不做例行修订；GAP-13/U10/共同Φ OPEN；9b/10未通过。
