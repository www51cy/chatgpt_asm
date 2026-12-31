# M5 数学约束：实际接受写足迹所有权、版本化来源与状态派生组织

- 日期：2026-12-31
- 角色：B 数学整理（输入 D M4 反证、M5 候选合同）
- 输入提交：`ddbd36dc9bff8613e496807b47f23823327b107e`
- 类型边界：以下为固定 M5 候选律的有限数学判据与有限实测，非自然物理定理、非全能域证明、不授权自然运行。

## 1. 实际接受写足迹与预提交仲裁

对完整状态 `s`，令冻结 `u1r.step` 返回旧提案 `L(s)` 与实际 accepted 关系写入集合
`W_acc(s) = { (j,col,val,actor,address,word,kind) : 来自 legacy_observation.accepted[*].writes }`，含同值写。定义旧自写/变化保护集
`P(s) = { off : (1,M+off,val)∈W_acc(s) } ∪ { off : m0(s)[off] ≠ m(L(s))[off] }`。

**命题 M5-1（旧实际写足迹保持，PROVED for candidate law）**：任何候选写提案组 `G` 若任一字段格属于 `P(s)`，则在提交前整组拒绝；否则仅写不在 `P(s)` 的格。最终提交后对每个 `off∈P(s)` 有 `m_final[off] = m(L(s))[off]`；对每个旧 accepted 写字段 `(j,col,val)`，最终行值 `rows_final[j][col] == val`（包括同值写，因为同值旧写字段也进入 protected 并由旧提交保持）。旧 provenance 版本对每个旧 accepted 写材料格无条件更新为 `(tick_new,seq,'OLD_ACCEPTED_WRITE',source,val)`，即使 `val==m0[off]`，故同值写产生新版本事件而非因差值为零消失。∎

**有限实测（FACT）**：
- D M4 同值9控制（目标60..62、初值=旧写值0/1/2）：旧 accepted 9/9；最终值保持9/9；旧 footprint 全保持9/9；新版本事件9/9；生产组预提交拒绝9/9；候选写目标9/9为零；修复 M4 的 6/9 覆盖。
- D 首填9控制（目标80..82、源52产品60..62）：旧 accepted/首填/值保持9/9，候选同拍生产+形成9/9。
- 混合来源控制：旧写格60=2 属 P(s)，生产组整组拒绝，旧值最终2保持；可选候选未写；无当拍 M5_PRODUCE。

**边界**：预提交仲裁是分组拒绝（冲突组不部分提交）；旧状态改变格也并入 protected 是保守超集；非触发旧档案不收费。

## 2. 版本化来源与有效生产条件

完整状态扩展为 `(HistoryWorld, prov[92])`，每格条目 `e=(tick,seq,kind,source,value)`。定义某单元 `b` 当前拍的产品三格 `C_b={b+8,b+9,b+10}` 是**有效生产贡献**当且仅当：
1. 本拍生产提案组被接受并对三格写入输出 `Y=(Y0,Y1,Y2)`；
2. 对每个 `c∈C_b`：`prov[c] = (t_new, seq_c, 'M5_PRODUCE', tag_b, Y_j)` 且 `material[c]=Y_j`，其中 `tag_b` 为该单元当前内容源标签；
3. 反馈要求相同 `tick_new` 与源标签及实际材料等于 `eval_rule(P_b,R)`。

**命题 M5-2（库存/旧版本不被归因为当前生产，PROVED for candidate law）**：若某单元生产提案被拒绝、未执行或状态来自旧拍，则其产品三格 provenance 不满足条件2（kind 为旧写/INIT/旧 tick M5_PRODUCE），故不进入 `effective_products`；形成只从 `effective_products` 取材料，反馈对 provenance 不满足者记录 `M5_FEEDBACK_SOURCE_INVALID` 且 `attributed_to_current_producer=false`，不恢复 token。∎

**有限实测（FACT）**：混合通道 `(2,1,2)` 三态完整但无有效生产，形成不发生并记 raw inventory；第2拍阻断 A 生产时 A 产品值完整但 prov tick=1，`effective_products` 仅 base12；正常形成 P `[1,0,0,0]` vs 阻断后 `[1,1,1,2]`；反馈读旧 tick prov 时 token 不恢复，单键恢复后重新生产并反馈恢复。

**版本函数**：旧同值写/候选写/形成/反馈写均产生严格新 `(tick,seq)`；provenance 参与 `complete_digest` 与 checkpoint，篡改拒绝。

## 3. 状态/历史派生组织的有限模型

对齐位置集合 `B={0,4,...,80}`；非重叠 span 长度11（8格 P/F + 3格产品）。单元在 `b` 有效当且仅当 P/F 完整、F 内容签名匹配、核心六格 provenance 属于 `{M5_GENESIS_UNIT,M5_FORM,SINGLE_KEY}`。产品目标 `b+8..b+10` 由位置而非固定地址表决定；空位形成位置为首个与现有单元 span 不重叠且 11 格全 HOLE 的 `b`。

统一规则解码与形成：
- `eval_rule(P,R)` 三元多项式（模3）：
  `Y0 = a R0 + b R1 + c R2 + R0 + 1`
  `Y1 = b R0 + c R1 + a R2 + R1 + 2`
  `Y2 = c R0 + a R1 + b R2 + R2 + 1`
  其中 `P=(p0,a,b,c)`，`R` 由外部 token、材料三态和+provenance历史项和、tick 派生。
- 形成新 P：对全部有效产品按 base 排序，`ysum_j=Σ(i+1)Y_i[j] mod3`，`coeff_sum_j=Σ p_i[j]`，`P_new=(1, ysum0+coeff0+R0+1, ysum1+coeff1+2R1+2, ysum2+coeff2+R2+1)`，空位 span 写入 P_new 与签名 F_new。

**有限实测（FACT）**：
- 状态不同：源 base0 与 base52 两个合法初态产生不同组织位置/产品目标/规则/形成 P（base0→形成12，base52→形成0）；无固定角色顺序。
- 单材料扰动：空白格12置0使形成位置12→16。
- 输入/历史扰动：token0/1/2 产生3种 `R`、3种生产输出、3种形成 P。
- 新组织后继消费：三拍 base0→+12→+24→+36，每形成单元下一拍实际 accepted 生产/反馈。
- 因果阻断：第2拍阻断 base0 或 base12 生产，有效集合与形成 P 分别改变（`[1,1,1,2]` 与 `[1,2,1,0]` vs 正常 `[1,0,0,0]`）。

**边界（明确不宣称）**：
- 固定对齐网格4/span11/product offset8、统一解码/形成公式仍为研究者固定元法则，非任意可学习/可重写元律；去除了 M3/M4 固定角色 bases/通道/专用 `proc/propagate/combine` 名称，但不是无固定结构的自组织证明。
- 初始种子单元需要完整状态 provenance `M5_GENESIS_UNIT`；旧档案全 `INIT` 所以触发0/320（有限实测）。“无预置种子自发出现”未证明。
- 27源回归只作有限约束：27/27三拍生产形成反馈计数通过，但形成 P 仅26/27不同于源 P（1例相等）；不宣称普遍非复制/代数不可约；独立 D 可作代数化简反证。
- 旧真实 accepted 同值冲突采用整组预提交拒绝，故旧写保持但候选不在同格/同组贡献；旧+新同时贡献限于不冲突组（首填9控制等）。

## 4. 旧档案、观察、检查点与成本

- 旧档案 320 前像：触发0/320；内部 digest/旧观察/H/credit 320/320 精确；旧 provenance 更新在306/320状态发生；record True/False 完整状态相等；旧 inner 保持、complete state因 provenance扩展变化。
- 成本项显式；普通步1/2/3成本50/64/78，credit 差额等于成本总和；默认 archive credit余量>成本，默认拒绝不可达以合成压力对称测试；非触发档案成本0。
- checkpoint绑定候选源码/冻结pins/结构/成本/inner+provenance，篡改拒绝；单键只改1材料格+1 prov条目，H/credit不变。
- 无自然运行/READY/D04/Stage9/10；反证触发时按 NEGATIVE/边界记，不扩容调参。
