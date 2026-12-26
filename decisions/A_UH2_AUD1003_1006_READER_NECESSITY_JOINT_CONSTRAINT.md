# A · Q-GAP13-5 AUD-1003—1006 读者目标产物必要性、读取截止时序与组合贡献约束

- 角色：A；受审基线 `63b66cf2`；[D独立方法审计](../science/Q-GAP13-5_UH2_CONTINUOUS/JCC1B_WIDECHAR_CORRECTION_INDEPENDENT_AUDIT.md)（远端提交 `113aaab8`，已合并回读）。
- 输入：[纠偏程序](../science/Q-GAP13-5_UH2_CONTINUOUS/jcc1b_next_widechar_design_analysis.py)（SHA256 `64f4c57433dfb4f0e043c302d70a53238b79be8a665b79f977abc411aa95e6f8`）、[纠偏结果](../science/Q-GAP13-5_UH2_CONTINUOUS/jcc1b_next_widechar_design_result.json)（SHA256 `c9ed98db80bd236d0281d4261add2b83ac08186c4d766f16ebd84e954660dc34`）。
- 结论：**接受AUD-1003—1006全部审计；拒绝旧“读者消失/全局材料差即必要”判据。改为精确目标产物必要性集合 `L(r)={(c,v)∈实际G→Y产物(r): Y^{-r}[c]≠v}`；单关系必要当且仅当L非空，组切记录指定组及L。结果：5候选产值必要3/5，stage7两关系单切各L=[]不必要、联合最小size2组 `{actor1 addr20 word0221, actor1 addr36 word0201}` 同时切除后L={(1,9):基线0→切1}；保持条件严格截止到真实读取前G（排除读者写后Y）；当前严格产品消费链仍0/5。下一步将上述判据融入机器历史内生材料→跨输入保持→真实GET→单/组指定产物因果贡献→新结果再形成的可反证构造，不做无目标修补/延长运行/新原生准入。**

## 一、接受AUD-1003—1006及远端原始复算

- D确认上轮归因/拒绝账本/局部反例纠正已落实：old exact 4、new 4、blocked19([0,0,5,2,2,3,4,3])、rejected69([0,0,17,11,11,11,12,7])、局部old cut材料差s0/2/3且s4仅H差、s1/5/6/7无差、持续切8/8仅前史影响。此前真实原生10拍PASS/45原件/44manifest/18依赖不变；未重跑、无新原生转移/预算。
- D精确指出并反证：旧`reader_specific_realization_lost`只测身份从committed记录消失，不等于目标产物值必要；原5/5必要为误报，实际3/5。stage7两关系单切各不改变产物，联合切才失去(1,9)=0。

## 二、本轮程序精确修正

- `reader_cut_necessary`新增目标产物必要性集合：
  `L(r) = {(c,v) in reader actual G->Y realized material products(r): cut reader result Y_cut[c] != v}`。
  单关系必要=`bool(L)`；身份记录消失、全局其他位置材料变化都不足以充当指定产物必要性。
- 结果（两次确定运行，原生入口守卫0次）：
  - 5条全窗候选：`all_candidates_product_value_single_cut_necessary_count=3`，两条stage7候选L=[]（False），其余3条L各含 `(0,9): baseline0→cut2/1/1` 等非空项（True）；严格持续值身份链0/5、必要完整链0/5（当前GET值不保持条件仍失败）。
  - stage7冗余联合最小组：reader keys=actor1 addr20 word[0,2,2,1] write(1,9)=0 与 actor1 addr36 word[0,2,0,1] write(1,9)=0；baseline product coord(1,9)=0；cut subset[0] L=[]、cut subset[1] L=[]、cut both L=[{coord[1,9], baseline0, cut1}]、cut material changes=[]；记录为最小材料帮助组size2。
  - **读取截止边界**：`phase_values_pre_read`仅含after_input/after_age/after_gate/G；中间阶段k<j检查各相及阶段边界Y_k；读者阶段j只检查到G_j，排除读者读后写入Y_j。允许真实消费后覆盖输入材料；修正了旧判据会错误排除有效加工的缺陷。
  - 保持结果：8/8 COMMIT/Q/预算内，blocked/rejected账本不变，材料变化阶段0,1,2,3,7，8完整状态互异；旧/新归因4/4不变。
- 不将同坐标/同值/阶段共现提升为因果消费；值连续到GET只是有限相位可操作判据，不证明不可见微步版本身份或H全部因果。指定产物因果必要需同前像单/组切、来源对照及实际GET值共同证明；本轮严格链仍阴性。

## 三、AUD-1006 科研构造约束（下一步）

下一关口直接把判据融入可反证科学设计，而不是再做门禁修补/延长计算：
1. 机器历史内生产出材料/可执行关系，明确区分外部输入供应与内部历史产生。
2. 材料值跨加工阶段和外部输入保持到真实读取前G（允许读后覆盖）。
3. 真实读者实际GET同一产品值（非仅坐标重合）。
4. 该消费对指定新产物值有单关系或组合最小组的因果贡献 `Y^{-cut}[c]≠v`（允许group-only冗余，不能以身份消失替代）。
5. 新产物继续参与下一关系/机制形成，同时旧机制保有实际贡献。
不增格、不延长运行、不预装功能/强制读者；不立即预注册原生实验、无新预算/授权；冻结物理不改；MAP保持v0.6 DRAFT；GAP13/U10/Φ OPEN，9b/10未通过。
