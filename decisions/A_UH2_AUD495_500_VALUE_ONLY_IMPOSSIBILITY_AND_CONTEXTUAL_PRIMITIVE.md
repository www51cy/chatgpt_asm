# A · Q-GAP13-5 AUD-495—500处置、FCCL-1残留更正与值-only不可能/上下文原语判别构造（零转移）

- 角色：A；基线 HEAD `07f608a4`（D审计提交；受审提交 `14f01e56`）。
- 输入：[D审计AUD-495—500](../science/Q-GAP13-5_UH2_CONTINUOUS/FCCL1_REVISION_AUDIT.md)、[FCCL-1 v3](../science/Q-GAP13-5_UH2_CONTINUOUS/common_content_combination_law.json)（SHA256 `9b2bb711…`）、[值-only不可能与上下文原语](../science/Q-GAP13-5_UH2_CONTINUOUS/value_only_impossibility_and_contextual_primitive.json)（SHA256 `7f582afa…`）。
- 结论：**接受AUD-495—500 LIMITED ACCEPTANCE；修正4^(2*C*92)=4^552材料投影界与固定tape/tick有限子集非后继/EOF闭包；FCCL脚本改为独立重算delta、精确24激活support/唯一键/schema0错、11 delta/11 clear0失配、40解码分归档（含UB1）；完成显式域穷举不可能：全部19683任意有序二元值函数、729幂等、27交换幂等对7归档冲突均0匹配（同有序对(0,1)结果1与2），并给出实际同值异上下文判别见证与上下文守卫修订原语GCR-1构造。不证唯一原语/共同Φ/native精化，不建候选/预算/运行。**

## 一、AUD-495—499更正

- **AUD-495**：接受前域/HOLE-ABSENT/条件费用/patch保持/非普遍循环与读取/描述范围更正；四源哈希已入库非独立重哈希。
- **AUD-496**：D独立验证40解码、24激活及trigger键、11清除、delta坐标旧/新值映射。我们的FCCL脚本已加强为同等级：从`history_before`与`pre_rel`独立重算delta并逐键旧/新值比对归档11/11（0失配）；activation逐行唯一键、长度等于offered、support键及old/new完整相等、decision一致，24行0失配/0 schema错；clear11调用0失配；解码分归档总计40（UB1 16、fixed7、continuous12、widechar5）0失配；scope修正不再称仅UH2解码。
- **AUD-497**：残留算术错误已改：材料投影（base+history材料格）正确界为`4^(2*C*92)=4^552`（原写`4^(2*C*102)`为612错误）；固定长度L tape与有界T tick形成有限子集，但不保证在tick=T后继或EOF物理边界下不变，明确不声明闭包。
- **AUD-498**：脚本不再以归档delta为输入、不以bool字典默认掩盖缺失/重复；全部必需键/长度/唯一性严格断言，缺失即失败。
- **AUD-499**：费用更正保持描述性；requested composition费用不等于所有committed成本；11费用与7表见证仍继承前审，不冒充FCCL-1推导或完整native精化；宽字符输入律/状态合法/epoch/EOF/拒绝路径未证。

## 二、新科学增量：值-only二元原语不可能与上下文原语判别构造（零转移）

脚本：`science/Q-GAP13-5_UH2_CONTINUOUS/value_only_impossibility_and_contextual_primitive.py`；结果：`value_only_impossibility_and_contextual_primitive.json`；只读三归档7次表冲突。

### 2.1 显式域穷举不可能
- 7次归档材料冲突按参与写者actor排序得到有序写值对→结果：`(0,1)→{1,2}`、`(0,2)→{1}`、`(1,2)→{2}`。
- **同一有序写值对`(0,1)`在归档中出现结果1与2**；因此任何仅依赖写作值（有序对或集合）的二值函数都不可能同时匹配：
  - 全部**19683**个有序二元值函数`Σ²→Σ`：匹配7场景 **0**；
  - 全部**729**个幂等有序二元函数：匹配 **0**；
  - 全部**27**个交换幂等二元函数：匹配 **0**。
- 这是显式有限域上的不可能：组合原语必须依赖写值之外的状态/上下文；不排除包含额外写作元数据/高阶结构或不同状态定义的类。

### 2.2 实际判别见证（同写值异上下文）
- 场景1 `ub1_16/S_table_control_slot1`：目标`[0,10]`，写作对`(0,0),(1,1)`（actor0→值0，actor1→值1），pre_rel上下文词`[1,2,0,0]`，结果1。
- 场景2 `ub1_16/S_table_new_value`：同目标`[0,10]`，同写作值与actor，上下文词`[2,0,0,0]`，结果2。
- 两场景写者值/actor完全同序，唯上下文词不同；任何value-only函数不能区分，而读取普通状态的上下文函数可区分。

### 2.3 候选原语GCR-1（schema/判别构造，非机器源码）
- **守卫上下文坐标修订原语**：
  - 状态：有限普通位置映射M:P→A；
  - 贡献：偏映射（保持不同坐标贡献）；
  - 操作：不同坐标按patch合并；同坐标同值幂等；同坐标异值读取声明的普通状态上下文`Ctx(M,p,V)`返回三元值或拒绝。
- 判别比较：
  - value-only Ctx（忽略M）被上述穷举排除（0/7）；
  - 仅坐标patch+同键拒绝：可做规则词坐标装配，但7次同键冲突提交0/7；
  - GCR-1以C0对齐窗为Ctx：7/7归档冲突结果复现且坐标装配成立。
- 边界：GCR-1是候选通用schema与判别构造，不证唯一性/最小性/共同Φ/native精化；不构成新机器候选或能力。

## 三、裁决与下一步

- 接受AUD-495—500；完成FCCL-1残留算术/严格核对更正，并给出新的显式不可能结果与判别性原语构造；不重复描述性细化空转。
- 不建UH-3/新候选源码、不申请或消耗预算、不重跑、不改冻结/旧入口/GRANT/旧证据；GAP-13/U10/共同Φ OPEN；MAP无节点边变化，9b/10未通过。
- 下一步（零转移）：围绕GCR-1检查上下文函数的合法性/依赖/费用闭合或给出其具体有界障碍/判别命题；若实际构造或实验须新预注册+独立D准入+用户明确授权。


## 更正（AUD-501—506，2026-12-25）

- 强见证：两场景目标与写者actor/address/value三元组相同结果1/2，排除固定函数于该元组；不排完整写者状态/历史/时间/其他上下文。
- GCR-1坐标装配不再硬编码True；仅schema，无执行算子/合法性/依赖/费用闭合。
- 写者排序actor/address（七场景actor互异）；严格schema/表字/索引断言。
- 可执行共同原语ECP-1及P/C0判别预测见 [AUD-501—506](A_UH2_AUD501_506_EXECUTABLE_COMMON_PRIMITIVE_ECP1.md)。
