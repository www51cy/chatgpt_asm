# A · 结束完整状态观察分区路线，转向既有功能身份数学综合

- 角色：A（科研经理）；基线 HEAD：`ce3ea6f5d25fe2cb95893f5566c5831ec711dc61`。
- 依据：Q-GAP13-2a v1/v2 对照、外部审计 AUD-12/13 及 credit 数学推导、[NL54-R5B](../mathematics/NL54_R5B_HISTORICAL_CONTRIBUTION.md)、[U1 未来有效状态闭包](../mathematics/U1_FUTURE_STATE_CLOSURE_REACHABILITY.md)、[§159 结果](../artifacts/U1_FUTURE_STATE_CLOSURE/witnessed_writer_handoff/RESULT159.md)、[§178 结果](../artifacts/U1_FUTURE_STATE_CLOSURE/productive_contribution_carry/RESULT178.md)、[§180 结果](../artifacts/U1_FUTURE_STATE_CLOSURE/product_feedback_consumer/RESULT180.md)、BR-W 恢复包与 SR-01 反证。
- 边界：零新机器/自然运行、零公开入口/GRANT/冻结基座修改；本裁决不将任何 A 实算冒充独立 D 验收。

## 事实确认与边界

1. v1/v2 的 1,028 个类、24 个非单点成员身份及 12 对只差 credit 的结论已由 v2 原始观测字节复核；`rows_signature_different_classes=0` 与 `material_cells_different_classes=0`，但观察包含 history/tick/pre_rel/offered/after/image 身份成分，不是有效功能等价。原功能阴性解释已经撤销，完整状态观察分区路线结束，不扩张探针或步数。
2. AUD-12：v2 对非单点类计算 `raw_ok` 但当前只是记录、未将 false 强制拒绝；当前 12 对全为 true，不影响已报结果。该验证器仅作固定边界记录，不再修补或作为通用阳性验收工具。
3. AUD-13：独立 D 准入/验收缺口保持；结果状态为 `A_EXECUTED_PENDING_INDEPENDENT_D`，不追认事前授权或正式科学结论。
4. **旧 credit 消除性（条件性源码推论）**：在冻结 `u1r` 中 `evolve_history` 的成本由 `prepare`/`work_cost`/关系比较成本计算，后继为 `w._successor(rows, GRANT - cost)`；未读取 `w.base.credit` 作为预算或成本输入（`credit` 只受 0≤c≤GRANT 合法性约束）。因此当两个合法完整状态除旧 credit 外其余字段与输入/加工律相同，且本步可以执行时，后继 `rows/history/tick/tape/cursor/credit` 相同，event 除前态身份 `before` 外相同；旧 credit 不决定下一步转移。该结论由源码条件和 12 个 credit-only 状态对支持；不代表可删除 credit 字段、资源审计身份、GRANT、成本或 Q 约束，也不表示当前状态相等或历史身份相等。

## 功能身份综合框架（继承既有数学，不另造体系）

1. **完整物理状态 X**：保留所有当前/未来相关字段、历史、资源、输入游标与身份；不能由观察删字段获得功能等价。
2. **实际加工效果 E**：原生新事件、真实读写、关系激活/合成、消费和后继生产输出；累计历史账本不计作新输出。
3. **有效功能 F**：以 [NL54-R5B](../mathematics/NL54_R5B_HISTORICAL_CONTRIBUTION.md) 的固定背景/探针域/输出契约签名为基础：
   \[
   S_h(b,w,I)=(K_{\rm nat},K_I,Y_{\rm nat},Y_I)
   \]
   其中 K 是指定功能端口上的加工关系/控制或数据效果，Y 是后继生产及其后续功能端口；比较共同背景、合法探针域和端口映射下的新输出。功能身份是这些签名的等价类，历史贡献须经实际内生中介抵达 K 并产生预定义生产/功能收益；材料差异或单次写入不等于功能。
4. **未来闭包约束**：采用 [未来有效状态闭包](../mathematics/U1_FUTURE_STATE_CLOSURE_REACHABILITY.md) 的定义 3.2/3.3/3.4：行为等价只计新发生的输出，不比较累计历史；未来充分投影须满足交换关系/允许输入域上的归纳条件；纯历史外置须满足定义 4.1 条件，不能因字段名或 Q-GAP13-2a 的单步等价直接删状态。旧 credit 的下一步可消去性仅是上述条件下一个具体特例。
5. **与 BR-W 组合分区统一**：BR-W 的 672 B1/B3 配对与 538/676 转换结构只作为有限任务/结构证据；在 U1-R 中必须把它们提升为操作性的 F 等价类和后继生产签名上的组合关系，检验组件单独与联合的 F 差。须继承 §159 WRITE 功能交付、§178/§180 实际材料消费阳性/新增生产阴性、SR-01 旧能力损失反证与 U10 固定资源/Q 约束，不得用完整状态标签或函数覆盖率替代功能身份。

## 下一步裁决

1. 正式结束“完整状态一步观察分区”实验路线；保持 Q-GAP13-2a 结果和全部边界，不再扩大探针/步数、不再修补已关闭验证器。
2. 下一阶段为**既有功能身份数学综合与命题预注册**：把 R5B 签名、未来闭包、BR-W 分区、§159/§178/§180 生产消费和 SR-01/ U10 约束统一成一个具体可计算/可反驳问题。必须明示背景 b、允许探针/输入域 w/I、输出契约 Y、观察函数、期限、端口映射与旧能力保持条件；禁止任意删字段、选特定地址/UID 或事后挑阳性。
3. 在具体命题预注册且经独立 D 准入前，不执行新计算、不构造新机器、不改公开入口/GRANT/冻结 U1/L567/I08。GAP-13 保持 OPEN，GAP-12 残余、U10 必要约束、9a 有界、9b/10 未过保持；无新决策增量则 `NO_NEW_INCREMENT`。
