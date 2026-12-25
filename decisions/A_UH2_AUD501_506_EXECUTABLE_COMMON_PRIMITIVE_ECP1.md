# A · Q-GAP13-5 AUD-501—506处置、GCR-1更正与可执行共同原语ECP-1及判别预测（零转移）

- 角色：A；基线 HEAD `41dcfdb4`（D审计提交；受审提交 `175114c6`）。
- 输入：[D审计AUD-501—506](../science/Q-GAP13-5_UH2_CONTINUOUS/GCR1_AUDIT.md)、[值-only/GCR-1 v2](../science/Q-GAP13-5_UH2_CONTINUOUS/value_only_impossibility_and_contextual_primitive.json)（SHA256 `2f54ea88…`）、[可执行共同原语ECP-1](../science/Q-GAP13-5_UH2_CONTINUOUS/executable_common_primitive.json)（SHA256 `c82f7b69…`）。
- 结论：**接受AUD-501—506 LIMITED ACCEPTANCE；修正GCR-1硬编码/强见证/排序与schema；按AUD-506定义并实际执行受限step-package域可执行共同原语ECP-1，含显式输入域、上下文形成/消费、依赖/激活/清除/历史/有限资源语义；C0与P两策略均复现7/7归档表冲突与11/11 UH2调用（激活决策+键、清除、提交材料写、费用）；P（资格前offered值奇偶选窗）与C0不同并给出合成判别预测：C0无合格/无提交，P两写者合格、冲突结果2写[0,18]=2并清[0,9]。P为纯原语预测非机器运行/可达/完整合法证明；不建候选/预算/运行。**

## 一、AUD-501—505更正

- **AUD-501/502**：接受FCCL残留与独立枚举；值-only穷举19683/729/27全0匹配保持。
- **AUD-503强见证**：`S_table_control_slot1`与`S_table_new_value`目标同`[0,10]`、写者actor/address/value三元组同为`(0,48,0),(1,48,1)`，结果1与2；故任何固定确定性函数（即使输入目标+写者actor/address/value元组）在两快照失败。不排除完整写者状态/历史/时间/其他上下文；一比特上下文仅足够区分此对，非一般机器结论。
- **AUD-504**：GCR-1仅schema；坐标装配复现不再硬编码True，改为注明由独立归档端点脚本验证；GCR-1无执行算子/全定义/合法性/依赖/费用/宽字符闭合；上下文必要不证普通材料唯一必要。
- **AUD-505**：写者排序明确为actor/address；归档七场景actor互异故actor/value排序同序，已断言；严格schema/实际表索引/表字与pre_rel上下文一致已断言。

## 二、可执行共同原语ECP-1（零转移，纯数学执行）

脚本：`science/Q-GAP13-5_UH2_CONTINUOUS/executable_common_primitive.py`；结果：`executable_common_primitive.json`；不导入u1r、不执行step/prepare/derive。

### 2.1 显式受限输入域与语义
- 输入：`rows/history` 3×102整数映射（材料值0..3）、`offered`关系（actor0..2、address∈range(0,92,4)、reads/writes合法键）、策略、base_cost、budget；明确非完整World（无tape/输入/AGE/GATE/derive/跨槽句柄合法/epoch/EOF/拒绝路径）。
- 上下文形成：对每个材料写键，按策略选择对齐4格窗：
  - **C0**：目标字段对齐窗（现行律）；
  - **P**：若offered对该键的不同提议值≥2，则窗索引=`TABLE_INDEX[V_offered]%2`；否则目标对齐窗。选择只依赖资格前offered贡献，无资格循环；查表项索引用合格值集`V_elig`。
- 依赖/激活/清除：`Eff(r)=native reads∪{(actor,E)}∪其材料写目标选中窗`；同一Eff用于激活、compare费用、committed清除；delta由history与rows独立计算。
- 组合：不同键patch；同键单值；材料冲突用选中窗上下文词按合格值集索引查表；非材料/非三元/非法结果拒绝该键写者。
- 历史：清除`Eff∩delta`；材料未清键保留（简化槽合法检查）。
- 资源：`raw=base+612+compare+276`；`raw>budget`→CREDIT_REJECT charged=base+612+276；否则`composition=Σ(4+2|V|)`；`raw+comp>budget`→CREDIT_REJECT同charged；否则COMMIT charged=raw+comp。

### 2.2 继承见证与判别预测
- 归档表冲突：C0 **7/7**、P **7/7**。
- 11次UH2归档调用：C0与P均 **11/11** 激活决策+键、**11/11** 清除集合、**11/11** 提交材料写、**11/11** compare/composition/charged费用吻合。
- **P与C0一般不同**：合成受限输入（纯原语执行，非机器运行）：
  - rows窗0字段9..12=`[2,1,0,0]`，窗2字段17..20=`[1,0,0,0]`；history仅在字段9有delta；两offered写者向目标`[0,18]`（窗2）提议值0/1。
  - **C0预测**：读目标窗2，delta字段9不在有效读取→0合格、无提交、无清除。
  - **P预测**：offered值{0,1}索引0→奇偶窗0；有效读取含字段9 delta→两写者合格；冲突值{0,1}索引0读窗0表字`[2,1,0,0]`项0=2→提交`[0,18]=2`并清`[0,9]`。
- 判别预测仅为原语在合成受限输入上的数学输出；未在原生机器执行，不声称原生可达/合法/更优；若未来测试须新预注册+独立D准入+用户明确授权。

## 三、裁决与下一步

- 接受AUD-501—506；完成GCR-1更正与可执行共同原语ECP-1及判别预测；C0仍为既有已测律，P为不同可执行策略，非共同Φ/native精化/新机能力。
- 不建UH-3/新候选源码、不申请或消耗预算、不重跑、不改冻结/旧入口/GRANT/旧证据；GAP-13/U10/共同Φ OPEN；MAP无节点边变化，9b/10未通过。
- 下一步（零转移）：可分析P的完整合法/epoch/拒绝/宽字符闭合或给出具体有界障碍/判别命题；任何实际候选/实验须新预注册+独立D准入+用户明确授权。


## 更正（AUD-507—512，2026-12-25）

- ECP-1修复拒绝后陈旧查表（存活值重算）、P非三元值3回退不KeyError、envelope抛错、CREDIT_REJECT rows/history保留、返回rows_out/history_out/rejected/blocked、selector未计费/legality未检查边界、严格ID/类型/基数/budget校验。
- P为固定奇偶选择器非内生律；合成判别输入非原生可达；七次继承匹配非优越性。
- 详见 [AUD-507—512 ECP-1反例修复](A_UH2_AUD507_512_ECP1_COUNTEREXAMPLE_FIXES.md)。
