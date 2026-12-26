# D · AUD-961—966 | JCE-1 v56 支持差异账本独立因果审计

受审 HEAD `cbaf10c8b4d9021d2d33152796116d5a90b62403`，A 基于 D `3a551e96`。
**LIMITED ACCEPTANCE / EXACT RELATION-STAGE SUPPORT BALANCE / COMPARATOR LABEL DEFECT**。接受 v56 两方向历史窗口消融、延迟释放和读取口径修订；支持三条件尚不是生产、消费、保持的严谨账本。独立复算新增逐坐标支持差异平衡式及反例；发现新消融结果一处比较参照错误（9中5处实值不同）及全差异消融的模式命名问题。固定窗口支援和时间窗口的核心结果仍成立。

## AUD-961 原件及确定性
- 相对 D 基线仅6文件改动（分析源码/结果/manifest、CURRENT、HANDOFF、A裁决）；冻结物理及原始档案未改。
- 源码 SHA256 `026ebd109a531737616d3860ba8ce046592fbcff4b4182fd401eac060aa6489c` Git blob `9e8e8fdc962be8685ec103842a51c5fe7d6efccf`；结果 SHA256 `69727d4d66c658a2736f70e021a2c0445e38727c3bc62a16bcea913b89e4f56c` Git blob `2b82a0d0829d6b5f03171f6e1bd3c23f2b161707` 匹配远端。PYTHONHASHSEED=17/314 两次完整复跑均原样匹配；16/16 已绑定输入/实现哈希一致。
- 完整分析与独立程序均禁止原生整机转移入口，独立程序另禁止 INPUT/AGE/GATE。未观察到原生转移或预算消耗。

## AUD-962 104干预案例独立复算
- 不调用 A 分析器，采用冻结 derive/effective reads/composition/latent-history 重建20基线阶段。
- 初始19逐映射×4=76及后续9旧映射×4=36阶段记录完整匹配，包括新的 get current/history-only、old-only、delta计数、derived digest 等字段；26集合×4=104阶段及汇总匹配；9单释放+5全旧释放×4=56阶段及汇总匹配。
- 新增每旧键 delayed release、stage1-only、H消融和等值 sham 共36案例×4=144阶段，汇总和编辑元数据均按受审实现精确复现（包括下述命名缺陷）；总104案例/416阶段，包含交叉重复单键核验，不主张104独异实验。所有独立阶段 COMMIT/Q/GRANT。
- fixed8 双向消融及延迟释放、5轨迹每旧键stage1-only负控、CPX两案例 history-only同值get、CONS1集合例外、current recurrent全负均复现。once-only recovery字段语义改善正确。

## AUD-963 比较参照及范围缺陷（需修）
- `ablation_stage1_vs_release_stage1_rows_history_diff_counts` 实际直接拷贝 rr_abl 的 **vs baseline** 计数，而不是比较 rr_abl 和 rr_rel。独立从完整实际状态直接计算两者差异，9条中5条实值不同：
| 轨迹/目标 | v56标为vs release | 实际vs release |
|---|---|---|
| fixed8 121a | 2,1 | 1,0 |
| fixed8 f879 | 2,1 | 1,0 |
| continuous 9c7f | 2,1 | 0,0 |
| BASE2 121a | 2,2 | 0,0 |
| CPX 121a | 3,1 | 1,0 |
- 应更名为 vs_baseline 或真实计算与 release 的差；建议保留两份比较。此字段不改变 fixed8 stage3 2×2 证据、H消融唯一性或各主结论，但不能将完整 JSON 复现等同全部字段语义正确。
- `ablate_unique_history_diff` 实际清空全部差异；9旧键中 continuous9c7f pre-delta为空、BASE2 f879 与 CPX f879 各有2个差异。只有固定8两个主见证具有唯一跨差异；其他必须称全差异或空消融。A 裁决 f879 消融终点(0,9)的文字数值方向写反：实际 intervention=2/baseline=0；(0,15)才是干预0/基线2。fixed8 全旧仅stage0缺失终点是3 rows/3 history 差异。建议修订。
- 这些是明确可定位修订项，不推翻主要有限反例。

## AUD-964 支持差异的精确关系阶段平衡式（新增数学及实证）
v56 将 Eff(O)∩delta 非空称“有效支持生产”，实质仅为**支持存在/可用性**，不证明本阶段产出差异；参与/clear marker 亦不等于实际清除或生产。定义在同一冻结关系阶段：
- D={c:H(c)≠X(c)}，Y=实际提交后材料/控制；H'=_latent_history(H,X,D,C)，C=实际提交映射 Eff∩D 的并集即清除标记。
- H^0=_latent_history(H,X,D,空集)，N={c:H^0(c)≠X(c)}，R={c:H'(c)≠X(c)}。按冻结 helper，R=N\C，N⊆D。A_auto=D\N 为自动归一化差异；C_eff=N\R 为清除标记真正改变 H 的材料差异。C\C_eff 为无额外历史效果的标记。由于控制/epoch/status/free slot 的更新，A_auto 可包括从未被任何 participant clear 的差异。
- W={c:Y(c)≠X(c)}；D_next={c:H'(c)≠Y(c)}，在不附加物理相位的关系阶段之间：
  D_next = (R\W) ∪ (W\R) ∪ {c∈R∩W : Y(c)≠H'(c)}。
  三项两两不交，分别是不变保留差异、实际写入产生/刷新差异、被写入修改但仍不等的保留差异；R∩W中 Y=H' 的坐标是写入抵消。W\R 不是必然被读者使用的“有效支持”，还必须验证下阶段真实派生与 Eff 交叠。等式是逐坐标逻辑分解，不是全局演化定理。
- 以5原起点构造24条既有基线/旧单缺失/全旧缺失/全旧stage1后持续抑制关系阶段轨迹，纯模型延伸至8阶段，共192阶段，精确验证上述集合等式、C_eff、下一差异及资源合法性：
  - 11阶段存在未被提交清除标记的自动归一化；26阶段有无边际历史效果清除标记；52阶段有实际材料历史清除；40阶段有写入产生/刷新差异；28阶段有不变保留。修改保留与写消抵本域0次（公式允许，不推断普遍不存在）。
  - 107个输入delta空的阶段均无参与、后继delta仍空。数学上在单纯关系阶段 Δ=∅ 时，无 eligible/participant/真实写入，H'=X=Y，因此为空差异吸收边界；不推广到含 INPUT/AGE/GATE/外部资源等全机。

## AUD-965 支持生产/保留/消耗的三个直接反例或正例
1. fixed8 全旧映射 stage0缺失：输入差异(1,2),(2,2)，无参与、无 clear、无写；两个控制差异却自动归一化，stage1 delta空。不是机制主动消耗，也不是材料丢失造成所有失活。
2. fixed8 单缺失释放：stage0 的初始 P0 控制差异虽有一个清除标记，实际 C_eff=∅，二者自动归一化；真正新差异来自另一映射对(0,9)或(0,12)写入。随后逐级 D=(0,9)→(0,12)→(0,15)→空（反向同理），每一材料差异确被清除，同时产生下一差异；终点追平，stage4起无delta。有限的支持接力/耗尽 **不是** 循环再生。fixed8 正常基线 2→2→1→0，单缺失补偿 2→1→1→1→0。
3. BASE2 原基线产生(2,15)差异 H=0/X=2，从stage3—7尚存，无 eligible、无 participant、无任何新写入；是历史保留却没有对应实际支持/生产的反例。CONS1 从stage1全旧持续抑制则(0,10) H=2/X=0保留到stage7，两个 old maps eligible但均被抑制、无参与/写入。清楚区分“差异存在但无潜在读者”、“有潜在读者但未参与”及“有效清除且实际写入下一差异”。
- 这三类账本比单纯 Eff∩D 和参与次数更能指导组合规律。下一步从真实产物对已知读者的连续激活链提取**可再生条件**，而不是把保留的未消费差异、空差异或已有触发标记当作自身生产。不新增强制构造或修改固定法则。

## AUD-966 裁决与归档
- v56主要有限端点接受；对比较参照/模式名称/文案提出修订。新增精确平衡式及192阶段实证只适用于关系阶段模型；未执行原生机器转移，不签发新预算，未修改冻结物理、原始证据、CURRENT或HANDOFF。Stage9b/10未通过，GAP13/U10/共同Φ OPEN，92格研究对象。
- 独立程序 `verify_jce1_v56_independent.py` SHA256 `b186fd2f4980a877da7a20c4fc6c2a211dd33ddb1a26e939d7211dd8ac30c423`。
- 回归与比较审计原始输出（默认运行）`jce1_v56_independent_result.json` SHA256 `d9ab702a22dce87328cd7872324ef18d11741054ee92b5cf71a68df71391b21e`。
- 新支持差异账本（运行同一程序 --ledger）`jce1_v56_support_ledger.json` SHA256 `cac4053ac2c68f6364336db6882226309f21e63e3fc426e3a4a8a3d3f97302ca`。
