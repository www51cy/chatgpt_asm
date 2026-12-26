# A · Q-GAP13-5 AUD-877—882 COMB-1穷举局部组合律与BASE2八子集（零转移）

- 角色：A；基线 HEAD `185a97c4`（D审计；受审提交 `a4e4cd2f`）。
- 输入：[D BASE2因果审计](../science/Q-GAP13-5_UH2_CONTINUOUS/BASE2_CAUSAL_RETENTION_AUDIT.md)、[产品使能v43](../science/Q-GAP13-5_UH2_CONTINUOUS/existing_product_enabling_analysis.json)（SHA256 `e5c9ef02478a83f38713727578b236420c0481dc91835bdaa28c683157cb5ee7`）。
- 结论：**接受AUD-877—882。修正JPF：new_productive_formation需changed AND new_keys，joint需preserved AND new_keys AND changed，另列narrow_coexistence=preserved AND changed；raw zero-match flag强化验证changed pre≠value且table result=value；continuous检查不再用>=0 tautology而要求changed target多写者；恢复性未验证。BASE2八子集全枚举：mask bit1 new0→child15=2 iff bit1；bit4 old2→word0201 iff bit4；next parent15 changed iff bit4；bit1不影响next15、bit4不影响child15，独立bit控制；old2仅fixed context充分非普遍必要；属条件material/activation代数非完整native/Q-credit重放；按D881撤回“四assets有界obstruction”声明。按D881新建COMB-1显式局部组合律/严格scoped obstruction：whole-network 13 states(8归档初始+BASE1/BASE2/CONS1/COM3 step1/2)，11有offers，26 offers，57非空子集全COMMIT，35 changed/52 old retained/32 joint coexistence，9 states有joint witness，4 states局部obstruction（fixed8 latent_retain、continuous no_table_write、wide ABSENT、ASCII），1 table result异于全writer值；obstruction严格限于固定state/offer集/single-step组合，不是未来可达/普遍不可能。无PDC2/非另名BASE2/无新坐标变体/无native。零机器转移；无原生/新预算/冻结修改；MAP不例行修订；GAP13/U10/共同Φ OPEN，9b/10未通过。**

## 一、AUD-877—881修正/撤回

- **JPF（878）**：`new_productive_formation`改为changed且new_keys非空；`joint_preservation_productive_formation`=preserved且new_keys且changed；`narrow_coexistence`=preserved且changed独立matching writer；raw zero-match flag联合检查pre≠changed value且table result匹配changed；continuous check要求changed target有>1 writers而非>=0；fresh restorability仍未由代码验证。
- **BASE2八子集（880）**：8 subsets mask bits new0=1/old1=2/old2=4：
  - child15=2 changed iff bit1（mask1/3/5/7）；
  - word restored0201 iff bit4（mask4-7），否则0202；
  - next parent15=2 changed iff bit4；
  - bit1对next15无影响、bit4对child15无影响；独立bit控制，无joint interaction依赖。
  - old2 sufficient within固定初始state/context，非一般必要性；conditional material/activation代数，非八子集native/Q/credit重放；成本40712/40709/40709仅报告未独立重放。
- **撤回（881）**：四assets（BASE2/BASE1/CONS1/COM3）不证明obstruction；COM3 cycle/external seed排除不在所述property，redundancy也可能贡献；literal obstruction true删除，标`strict_new_to_further_obstruction_claim_retracted=true`。

## 二、AUD-881 COMB-1显式局部组合律/严格scoped obstruction

**局部组合律**：对state S的eligible derived offers任意非空子集C：
- 坐标union；单写者取value；material同key多值按pre-rel aligned table word `TABLE_INDEX[sorted(values)]`取result；nonmaterial/nonternary冲突block whole writer；history cleared=union Eff(participating)∩Delta；realized changed material取composition/Q后结果。
- `joint_productive_coexistence(C)`：participating offer的functional map key在successor state fresh derive unchanged（old retained）且存在committed realized changed material target；独立于matching writer，table result可异于所有writer。
- **Scoped obstruction theorem**：对固定state S与有限derived eligible offer set R(S)，穷举所有非空subsets C⊆R(S)若joint count=0，则在冻结组合律与compiled Q/resource checks下，该state单步无任何offer子集同时实现old-retained+changed material production；仅限该state/offer/single-step compiled域，不覆盖未来新offer/新输入/native可达性。

**实际穷举结果**：
- Domain13 whole-network states：8归档初始 + BASE1 + BASE2 + CONS1 + COM3 step1/2；11有eligible offers；26 offers；**57非空子集全部COMMIT**。
- 35 subsets有changed material；52有old retained；**32 subsets joint coexistence**；9 states存在joint witness（fixed8 rule/trigger、continuous cond、Ming、BASE1/BASE2/CONS1、COM3 step1/2）；4 states局部obstruction（fixed8 latent_retain无offers、continuous no_table_write无changed、wide ABSENT无offers、wide ASCII无changed材料）；1 target结果异于所有writer值。
- 每state记录minimal joint witness（offer indices/changed material/old retained keys/status/cost）与所有subsets；例：fixed8 rule mask1 single actor1 changed field9 pre2→0且old retained；BASE2 mask1 new0 child15=2 changed old retained；CONS1 minimal mask3(new0+old1) etc。

## 三、边界

- COMB-1为显式有限局部组合律与严格scoped single-step穷举obstruction；不是未来可达/自然/共同Φ/9b/10证明；无强制reader/loop/birth；92是研究对象非固定设计目标；不另造PDC2/不重命名BASE2/无新坐标变体搜索。
- 全部纯relation-stage计算，非native/Q/credit/ROM/SHA/physical重放；无新预算/冻结修改。
- 接受AUD-877—882；零机器转移；MAP保持v0.6 DRAFT不做例行修订；GAP-13/U10/共同Φ OPEN；9b/10未通过。
