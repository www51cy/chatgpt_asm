# A · Q-GAP13-5 AUD-489—494处置、FCCL-1定义域/条件费用更正与有界归档精化核对（零转移）

- 角色：A；基线 HEAD `40bc1255`（D审计42a8bd26及方法资产40bc1255；受审提交 `87133bcc`）。
- 输入：[D审计AUD-489—494](../science/Q-GAP13-5_UH2_CONTINUOUS/FCCL1_AUDIT.md)、[FCCL-1 v2](../science/Q-GAP13-5_UH2_CONTINUOUS/common_content_combination_law.json)（SHA256 `e212d336…`）。
- 结论：**接受AUD-489—494 LIMITED ACCEPTANCE；更正FCCL-1为受限有限投影上的描述性规范而非共同本原/一般推导/native精化证明；修正字段专属范围、固定tape/有界tick有限域、HOLE≠ABSENT、state.legal/history epoch；修正COMMIT条件费用与CREDIT_REJECT排除compare/composition语义；修正patch保持假设、奇偶循环仅反例非普遍、上下文读取非普遍和未形式化widechar/历史合法性。新增有界归档精化核对：24条UH2 offered激活决策0失配、11调用清除集合0失配、40条offered解码0失配、11/11 COMMIT费用、7/7表提交、7/7 W1加强见证。仍非一般精化证明；不建候选/预算/运行。**

## 一、AUD-489—494更正

- **AUD-489/490**：FCCL-1仅为描述性有限形式化，包装坐标patch、对齐表、解码、激活与历史，不是从单一本原推导；无新可执行候选。11/11费用为D独立复算且base_cost取归档而非FCCL推导；7表/W1见证继承前审未重跑。
- **AUD-491域更正**：
  - 删除错误的`4^(2*C*102)`总状态界；该数只可能界材料投影。字段范围：E 0..2^32-1、S 0..3、P0/P1 0..91、R0/R1 0..3、PARENT/CHILD 0或<2^41句柄、FAULT0/1、材料9..100每格0..3、BORN0..tick、tick0..2^64-1、profile2种、tape长度跨World无界、cursor/credit；HOLE=3与ABSENT=0x110000不同。
  - 明确受限有限域：固定profile=unified、固定长度L的finite tape、固定tick上界T<2^64、cursor0..L、credit0..GRANT、合法行与合法历史且`base.E-history.E∈{0,1}`。任意tape/长度的完整World域非一致有限。
  - state.legal约束形状/范围/HOLE/状态/句柄引用；HistoryWorld另需legal(history,tick)与epoch差；FCCL-1未证所有状态合法/epoch闭合。
- **AUD-492条件费用**：源码`_evolve_uh2`在raw_total=base+612+compare+276>GRANT时CREDIT_REJECT，requested=raw_total、charged=base+612+276（排除compare，composition0）；否则计算prepare composition_cost，若raw_total+composition_cost>GRANT同样charged=base+612+276、compare_charged false、composition_charged0；只有不超过GRANT才进入compose，requested composition在非COMMIT/拒绝冲突时可能与committed冲突费用不同。base_cost非FCCL推导；11次COMMIT吻合不证一般费用律/合法性/全定义/EOF/拒绝边界。
- **AUD-493推导口径**：
  - 不同坐标patch由“保持各不同坐标贡献”假设，不由交换/幂等单独强制（常数空映射反例）；
  - 资格后上下文不普遍致循环，奇偶三写者只是非单调反例；单调/分层规则可全定义；
  - 当前UH2材料目标的上下文读取是此实现语义，不是所有可能律的普遍必要；依赖闭合以实际read语义为准；
  - 未形式化`physics.widened`宽字符输入律；历史更新只部分描述，未证合法/epoch；源哈希补齐`relations.py`、`physics.py`、`unified_history_v2.py`、`unified_basis_v1.py`。

## 二、新增有界归档精化核对（零转移，仍非一般证明）

脚本：`science/Q-GAP13-5_UH2_CONTINUOUS/common_content_combination_law.py`；仅读归档。

- 对11次UH2候选调用重算：
  - 24条offered关系激活决策（`Eff∩delta`且writes非空）与归档`activation`布尔**0失配**；
  - 11调用committed清除集合`Eff∩delta`与`latent_cleared`**0失配**；
  - 40条offered材料词解码kind与归档kind**0失配**（跨四归档候选）；
  - 11/11 COMMIT compare/composition/total（base取归档）吻合；
  - 7/7表提交C0表字与结果吻合；W1加强7/7项互等且异结果；坐标装配旧→新解码一致。
- 边界：这是**有限归档COMMIT调用的有界描述性对应核对**，不是一般native精化定理；UB1独立schema/费用/history、宽字符输入律、状态合法/epoch、EOF/CREDIT_REJECT/非COMMIT拒绝与base_cost推导均未覆盖。

## 三、裁决与下一步

- 接受AUD-489—494；FCCL-1降格为受限域描述性规范，撤销“共同内容组合律推导/native精化”含义；不建UH-3/新候选源码、不申请或消耗预算、不重跑、不改冻结/旧入口/GRANT/旧证据；GAP-13/U10/共同Φ OPEN；MAP无节点边变化，9b/10未通过。
- 下一步（零转移）：若继续，只能做可检查的native精化证明（覆盖完整合法域/费用分支/状态历史合法性/宽输入）或提出真正共同本原并给判别性构造；不得以描述模型/有限归档核对冒充一般定理。若需实际候选/实验须新预注册+独立D准入+用户明确授权。


## 更正（AUD-495—500，2026-12-25）

- 材料投影界笔误更正为 `4^(2*C*92)=4^552`（原4^(2*C*102)指数612错误）；固定tape/tick有限子集不保证T后继/EOF闭包。
- FCCL脚本加强独立delta重算、24激活精确support/唯一键/schema与11清除/40分归档解码检查；scope含UB1解码非仅UH2。
- 新值-only二元函数穷举不可能与GCR-1判别构造见 [AUD-495—500](A_UH2_AUD495_500_VALUE_ONLY_IMPOSSIBILITY_AND_CONTEXTUAL_PRIMITIVE.md)。
