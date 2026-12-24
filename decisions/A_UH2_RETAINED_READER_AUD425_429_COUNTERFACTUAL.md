# A · Q-GAP13-5 保留历史读取者审计处置（AUD-425—429）与同快照历史归一化反事实

- 角色：A；基线 HEAD `6b7e1ec2`（D审计提交；受审分析提交 `0144b458b63960e2f557133790540d0744d118fd`）。
- 输入：AUD-425—429 LIMITED ACCEPTANCE；[D审计原件](../science/Q-GAP13-5_UH2_CONTINUOUS/WIDECHAR_RETAINED_READERS_AUDIT.md)、[原静态读取者分析](../science/Q-GAP13-5_UH2_CONTINUOUS/widechar_retained_readers_analysis.json)、[历史归一化反事实脚本](../science/Q-GAP13-5_UH2_CONTINUOUS/widechar_history_normalization_counterfactual.py)、[反事实结果](../science/Q-GAP13-5_UH2_CONTINUOUS/widechar_history_normalization_counterfactual.json)（SHA256 `da2e051ea2104a2d8f3f84014a4e1f51e02c7a40d762efd5a0f6133f7a473bc2`）。
- 结论：**接受AUD-425—429；实际零位移同快照历史归一化确认，在现有实际端点/固定tape/同一UH2律下，保留坐标重叠读取不等于激活必要性：`明`中actor0/addr12 WRITE经历史归一化后仍有其他delta触发、eligible决策与所有材料/组合/成本输出不变，仅latent bookkeeping差异。本局部快照无可判别未来有效见证，保留有界阴性，不花新调用确认冗余激活，返回统一基础组合综合。**

## 一、审计接受与修正

- AUD-425/426事实：实际保留29坐标及delta列表与事件一致；下一静态offered 0/3/4，A 0/16保留坐标被读取，明2/13被WRITE actor0 addr12读取并拟写`(1,10)=2`；非实际后继。
- AUD-427接受关键因果限制：原分析只发现读取重叠，未证明历史必要。固定prepared快照下，把保留历史项替换为当前值后，`WRITE`仍由`(0,7),(1,0),(1,1),(1,6)`等delta触发，`bool(writes and keys)`仍真；历史值不决定输出（输出由X派生）。故不能把native read/trigger overlap/clearing/production混同；其他效应OPEN。
- AUD-428接受：prepare-only offered/decision不是accepted/committed；未评估HALT/竞争写入/资源/组合/生命周期前不宣称后继结果；A无reader仅此snapshot，不是一般不可达；legacy不保留这些latent不等于无所有历史差异。
- AUD-429落实：不申请或消耗新机器预算；只用实际端点与同快照历史归一化作分析反事实。

## 二、实际零转移历史归一化反事实结果

脚本读取实际结果中候选最终base/history/prepare快照，仅对`latent_retained`坐标把history条目归一化为当前base精确值，比较：
- `S_wide_ascii_A`：16保留坐标归一化；eligible数2→2，全部offered activation decision相同；即时处理投影（offered/committed_count/relation_changes/composed/charged_cost/credit/status）相同；完整归档静态预测摘要不同（`latent_retained` 16→0；其余历史书签`latent_cleared` 1→1）；归档无完整输出矩阵，不声称全状态/未来有效等价（AUD-432更正）。
- `S_wide_unicode_ming`：13保留坐标归一化；eligible数3→3，全部offer decision相同（actor0 addr12 WRITE仍激活，因其他delta保留；其余HALT/ALLOC/WRITE决策同）；即时处理投影相同；完整归档静态预测摘要不同（`latent_retained` 11→0、`latent_cleared` 7→5）；不声称全状态/未来有效等价（AUD-432更正）。
- 结论：在本实际单步端点和固定tape下，保留历史差异不是该激活/资格/材料预览结果的可判别必要条件；该分析为同快照解析反事实，不是完整机器干预，也不外推其他输入/状态/未来序列；不强迫阳性、不再花调用追冗余激活。

## 三、下一步

- 保留有界阴性（此局部snapshot无判别性未来有效reader）；不建UH3/不延长链/不重跑宽字符6次或任何旧预算。
- 返回统一基础组合规律综合：将实际宽字符输入兼容、有界历史保持/清除、连续内生条件激活（UH2先前有限实测）与最小单元格内容数学综合；若需新实验必须另行预注册、独立D准入+用户授权，不将独立单拍拼成自然谱系。
- 不改冻结U1-R/旧入口/GRANT/旧证据；MAP保持v0.5 DRAFT无节点/边变化，S01 IN_PROGRESS、GAP-13/U10 OPEN，9b/10未通过。

## 更正（AUD-432，2026-12-24）

先前表述"静态下一预测仅 latent_retained/latent_cleared 书签不同，无关系变化/成本/组合/输出差异"须精确化：即时处理投影（`offered, committed_count, relation_changes, composed_committed, charged_cost, credit_after, status`）相同，但归档 `static_next_prediction_equal=false`——完整归档静态预测摘要不相同（A：`latent_retained` 16→0；明：`latent_retained` 11→0、`latent_cleared` 7→5）。归档无完整输出矩阵，故不得声称完整状态或未来有效等价。详见 [AUD-430—434处置与统一综合](A_UH2_AUD430_434_CORRECTION_AND_UNIFIED_SYNTHESIS.md)。原JSON保持为受审归档不改字节。
