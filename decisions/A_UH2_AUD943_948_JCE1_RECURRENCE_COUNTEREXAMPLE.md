# A · Q-GAP13-5 AUD-943—948 JCE-1独立因果审计与后续区间/集合反例（零转移）

- 角色：A；基线 HEAD `fc58f1a0`（D独立审计受审 `40709cbe`）。
- 输入：[D JCE-1独立督导审计](../science/Q-GAP13-5_UH2_CONTINUOUS/JCE1_V53_INDEPENDENT_CAUSAL_AUDIT.md)、[JCE独立结果](../science/Q-GAP13-5_UH2_CONTINUOUS/jce1_v53_independent_result.json)、[产品使能v54](../science/Q-GAP13-5_UH2_CONTINUOUS/existing_product_enabling_analysis.json)（SHA256 `1abce0ddef249a4a8b04e523e94b9cc7442dfb7e2656c0e4932050ca51631156`）。
- 结论：**LIMITED ACCEPTANCE：接受v52 CPX纠偏及v53 19逐map端点/3弱初始化联合端点；撤回 productive renewal/accumulation 强解释。完成三类纠偏：(1) set遍历列表排序→两次重跑JSON字节确定性恢复；(2) subsequent interval独立抑制（start1）与最小集合抑制：5轨迹4 JCE初始化阳性键后续区间全部零差异，全部old-maps从stage1持续抑制rows/history全等，recurrent_productive_renewal_established_states=[]；weak joint仅fixed8/continuous/BASE2且属initial contribution+availability+Eff overlap非再次生产性贡献；(3) set-level CONS1双旧map同时抑制 from0/from1完整rows相等、H(0,10) baseline0 vs干预2 stages1-3，min suppression size2 from0/from1，history-only无输出/无declared consumer，复现D集合层反例；CPX/CONS negative保留。Consumer分解declared reads vs window/epoch Eff overlap明确非实际因果消费证书。零转移；无原生/新预算/冻结改/MAP不例行修订；GAP13/U10/Φ OPEN，9b/10未通过。**

## 一、AUD-943—945 确定性/复算

- D确认v53源码/JSON及19 map endpoints；发现从set遍历的`old_renewal_keys`列表顺序导致重跑JSON SHA差异（a3e8... vs remote6ebc...）。本轮JCE全量sorted keys/subsets（old_keys/new_keys/old_renewal/initial/subsequent/consumer/summary/lists），两次连续运行生成JSON SHA均为`1abce0ddef249a4a8b04e523e94b9cc7442dfb7e2656c0e4932050ca51631156`，确定性恢复；不修改冻结。
- CPX actor1冗余有限反例再次保持：single0/1/2/sustained0-3 complete rows/history/cost/changed/delta全等；不当一般冗余。
- archived起点=档案call0后续relation-only，不称真实连续原生转移。

## 二、AUD-946 后续区间与弱联合端点纠偏

- 每个old exact key独立抑制：`old_initial_actual_contribution_keys`（stage0起）与`old_subsequent_interval_actual_contribution_keys`（stage1起）分开；后者全5轨迹均为`[]`。
- 4个JCE weak-positive old keys（fixed8 121a/f879、continuous 9c7f、BASE2 121a）均只在stage0初始化差异；stage1/2/后续单键抑制 rows/history/cost equal；从stage1起同时持续抑制所有old maps全四阶段rows/history相等。CPX/CONS同理。
- 输出`recurrent_productive_renewal_established=false`全部；weak joint positives=3（fixed8/continuous/BASE2）仅label为availability+initial contribution+new actual+Eff overlap weak endpoint，不是productive renewal；`recurrent_productive_renewal_established_states=[]`。
- Consumer细分：
  - `consumer_declared_read_overlap_coords`（baseline next relation实际声明reads∩diff coords）
  - `consumer_window_epoch_overlap_coords`（Eff额外target window/alignment/epoch overlap）
  - `consumer_eff_overlap`仍保留但scope flag `not_actual_causal_consumption_certificate=true`；valid initial contributions多有declared read overlap；CONS history-only pair无declared overlap/rows diff。
  - 后继输出反事实未由Eff overlap单独证明；后续interval零差异进一步排除该限定轨迹上重复旧贡献。

## 三、AUD-947 集合层反例

- CONS1 individual suppression 121a/f879 each: complete state equal baseline (per-map negative保持)。
- Simultaneous pair subset from stage0 与 from stage1: rows equal every stage，history差异H(0,10)：stage0 baseline2/int2；stages1-3 baseline0/int2；`history_only_diff_no_rows_diff=true`；minimal suppression set size2 for start0/start1；declared consumer overlap false。
- 证明单个无边际作用不推出集合无作用；为可替代历史消耗反例；不证明输出改变/递归积累。输出set_level_simultaneous_suppression全非空子集（1/2键）与minimal sets。
- 所有19 per-map suppression段与set-level抑制均COMMIT、Q合法、requested≤GRANT。

## 四、边界

- 接受AUD-943—948有限结论；旧v53/独立证据保留git；未改冻结物理/原始数据/预算；无原生运行。
- JCE-1有限5轨迹horizon4，不推广全局无维护/无更新/无集合效应；历史H(0,10)差异不证明实际输出；无强制reader/cycle/birth；92研究object。
- MAP保持v0.6 DRAFT不例行修订；GAP-13/U10/共同Φ OPEN；9b/10未通过。
