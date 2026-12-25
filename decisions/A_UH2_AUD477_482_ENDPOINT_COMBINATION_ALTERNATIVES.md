# A · Q-GAP13-5 AUD-477—482处置、链索引更正与端点组合备选/有界障碍（零转移）

- 角色：A；基线 HEAD `e8372eab`（D审计提交；受审提交 `33a9a0fb`）。
- 输入：[D审计AUD-477—482](../science/Q-GAP13-5_UH2_CONTINUOUS/ACTUAL_CAUSAL_CHAIN_AUDIT.md)、[因果链v2](../science/Q-GAP13-5_UH2_CONTINUOUS/actual_causal_chain_trace.json)（SHA256 `2f36d6b1…`）、[端点组合备选](../science/Q-GAP13-5_UH2_CONTINUOUS/endpoint_combination_alternatives.json)（SHA256 `228d05f7…`）。
- 结论：**接受AUD-477—482 LIMITED ACCEPTANCE；修正`table_window`索引为`tw[1]`并校验槽/对齐，增完整关系签名与选中表项字段、严格schema/阶段断言；基于实际归档端点构造并比较组合备选：写者规则词上下文W1(min/max)对7次归档冲突结果均0/7，C0目标窗7/7，构成W1的实际有界障碍；fixed链给出坐标式规则词装配具体备选（旧词[2,2,0,0]不支持→两格共同改后[0,2,0,1] WRITE arg1→新关系写[0,15]）；实际UH2正链依赖/清除/费用闭合核对；不证单格必要/共同Φ/递归/自然，不新建候选/预算/运行。**

## 一、AUD-478—481更正

- **AUD-478**：四条两拍链均核验：`call0.after == call1.before`，8个token均1114112(ABSENT)，`age_releases`/`gate`/`input_changes`均空；空input_changes本身不排除AGE/GATE，已联合阶段快照核验。
- **AUD-479**：fixed链词窗字段9..12由`[2,2,0,0]`变`[0,2,0,1]`；call1新offered `(0,0)` WRITE读字段9、12并写`[0,15] 0→2`。属构造种子下原生关系形成，非自然/新opcode；两改变格未单独证明必要：静态解码 field9-only→WRITE arg0、field12-only→UNSUPPORTED、both→WRITE arg1；静态数学非机器干预。
- **AUD-480**：continuous正链字段11为唯一下一delta、三关系激活；表索引2选中表项正是字段11，结果2写字段12；UB1链索引0表项字段9，结果2写字段10；同值负控字段11→空delta/零激活，均独立核验；无第三拍消费。UB1与UH2独立律/轨迹，不拼接。
- **AUD-481修复**：
  - `table_window`原用`tw[0]`（槽号）误为相对起点；已改用`tw[1]`并断言`tw[0]==冲突槽`、start为4对齐；归档所见均`[0,0]`故旧数值未受影响，通用索引已修正。
  - offered身份由仅(actor,address)改为完整关系签名(kind,reads值,writes值)：同地址签名变化现记录——UB1 update三actor addr48均变；fixed actors1/2 addr48变并新增(0,0)；continuous actor2 addr48变；no_table无。
  - 显式记录选中表项字段：UB1字段9、continuous字段11均为call0改变字段；不以“改格与窗相交”替代选中项因果确认。
  - 严格schema：必需调用键不得缺失/默认空；UH2要求latent/cost键；offered数由归档计算=40；断言after/before、ABSENT、空age/gate；防缺字段/硬编码计数。

## 二、实际端点组合备选与有界障碍（零转移）

脚本：`science/Q-GAP13-5_UH2_CONTINUOUS/endpoint_combination_alternatives.py`；只读归档`pre_rel`/participating/offered。

### 2.1 备选W1：写者规则词上下文（固定宿主选择）
- 定义：对材料冲突`(a,f)`值集索引idx，不用目标对齐窗，而取写该键的committed participating关系中按(actor,address)最小或最大的写者，其自身4-trit关系规则词的第idx项作结果。
- 在7次归档表组合上：**W1_min结果命中0/7、W1_max结果命中0/7，表字命中均0/7；C0目标窗结果与表字均7/7**。
- 有界障碍：写者规则词是程序/控制词，并非这些归档场景的目标材料上下文表；W1被继承实际见证排除。范围仅7次归档表提交与固定选择规则，不排除其他需预注册的内容选择律。

### 2.2 具体备选：规则词坐标装配（fixed实际链）
- 旧词`[2,2,0,0]`：op8 UNSUPPORTED。
- 实际call0提交两个不同坐标写：字段9→0、字段12→1（普通坐标补丁，无同键冲突表）。
- 仅字段9改（静态解码）`[0,2,0,0]`：op2 WRITE arg0（arg偶→child分支/语义不同）；仅字段12改`[2,2,0,1]`：op8 UNSUPPORTED；两格共同改实际词`[0,2,0,1]`：op2 WRITE arg1，与call1实际offered `(0,0)` WRITE、writes `[0,15]=2`一致。
- 这是与同键材料表组合不同的普通内容组合模式：不同坐标贡献按坐标装配成规则词，再由原生derive形成关系；实际归档证两格共同发生，不是单格干预必要性证明。

### 2.3 实际正链的依赖/清除/费用闭合
- UH2 fixed `S_uh2_rule_chain`：改变字段{9,12}均在call1激活真键、offered reads、`latent_cleared`；compare_cost 45、composition_cost0。
- UH2 continuous `S_endogenous_cond_chain`：改变字段11在激活真键、offered reads、`latent_cleared`；选中冲突表项正是字段11；compare_cost45、composition_cost8。
- UB1 update链：改变字段9、10在激活真键/offered reads，选中表项字段9；UB1使用独立history schema，不能用UH2 `latent_cleared`口径；单独记录。
- 同值no_table负控无改变字段、无激活；仅即时两拍。

## 三、裁决与下一步

- 接受AUD-477—482；修正链脚本与文档；构造端点组合备选W1有界障碍与坐标装配备选并核对实际正链闭合；不将两拍链/备选当共同Φ、递归积累或自然形成；不建UH-3/新候选源码/不申请或消耗预算/不重跑/不改冻结、旧入口、GRANT、旧证据。
- 下一步（零转移）：可将坐标装配与同键表组合形式化为有限普通内容组合约束/具体判别命题或障碍；任何实际候选构造或判别实验须新预注册+独立D准入+用户明确授权。GAP-13/U10/共同Φ OPEN；MAP无节点边变化，9b/10未通过。


## 更正（AUD-483—488，2026-12-25）

- 加强W1障碍：7/7场景参与写者同索引项互等且≠结果，任何单参与写者同索引项选择全失败；不排除联合上下文或资格变化。
- min/max是(actor,address)序非词序；回顾committed_participating不假定替代律同集合；依赖/激活/清除/资源闭合仍OPEN；使用pre_rel快照非未来端点转移；静态解码非干预/功能必要证据。
- 空age_releases不证无AGE状态变化；局部记账非全局Q闭合；UB1独立schema。
- 按AUD488停止串行选择器排除，推导有限共同内容组合律FCCL-1，见 [AUD-483—488与FCCL-1](A_UH2_AUD483_488_COMMON_CONTENT_COMBINATION_LAW.md)。
