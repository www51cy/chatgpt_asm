# A · Q-GAP13-5 AUD-507—512处置、ECP-1拒绝/陈旧查表/边界反例修复（零转移）

- 角色：A；基线 HEAD `ed7b3a06`（D审计提交；受审提交 `c98fe871`）。
- 输入：[D审计AUD-507—512](../science/Q-GAP13-5_UH2_CONTINUOUS/ECP1_AUDIT.md)、[ECP-1 v2](../science/Q-GAP13-5_UH2_CONTINUOUS/executable_common_primitive.json)（SHA256 `48f1eed1…`）。
- 结论：**接受AUD-507—512 LIMITED ACCEPTANCE；修复ECP-1三个源反例与返回/校验缺陷：拒绝后陈旧查表改为对存活参与值重算（反例K值{0,1}索引0结果1而非陈旧2）；P对非三元offered值3回退目标窗不KeyError并由非三元冲突拒绝；base+612+276>budget抛envelope；CREDIT_REJECT返回rows不变并保留历史delta；返回rows_out/history_out、rejected_relations/blocked_keys、selector未计费与legality未检查边界；严格唯一关系ID/类型/offered基数/budget校验。归档7/7表与11/11调用仍吻合；P为固定奇偶选择器非内生律，合成输入非原生可达；不建候选/预算/运行。**

## 一、AUD-507—512更正

- **AUD-507/508**：接受GCR更正与ECP纯step-package；D独立复算C0/P激活/support/clear/write 11/11、表7/7、费用11/11；归档11次UH2无不同上下文窗，故P与C0同窗；表检查用committed participants作offered代理；base_cost取归档。
- **AUD-509**：合成判别预测经D直接求值确认；合成行S=0且offered外部提供，非原生可达；P为固定奇偶选择器，不是内生上下文选择。
- **AUD-510修复**：
  1. **拒绝后陈旧查表**：原实现先对全部eligible值算lookup，再拒绝写者，仍用旧lookup结果。现改为先检测非法表项/非材料/非三元冲突并拒绝，再对存活participating值重算material_conflicts与lookups。反例验证：K表字`[1,0,0,2]`，三写者0/1/2，第三写者兼写非材料J冲突被拒；存活K值{0,1}索引0结果1，提交`[0,10]=1`，非陈旧索引3结果2。
  2. **P非三元offered值3**：`context_window_for_key`仅在offered不同值全属{0,1,2}且集合在TABLE_INDEX时用奇偶窗，否则回退目标对齐窗；反例值{0,3}不再KeyError，进入非三元冲突拒绝`[0,10]`无提交。
  3. **envelope**：`base_cost+612+276>budget`时抛`ValueError("envelope")`，与原生一致；反例base53000/budget53248触发。
- **AUD-511修复**：
  - 返回`rows_out`与完整`history_out`；CREDIT_REJECT时rows不变且仍按`_latent_history`语义保留未清delta（反例base52360/budget53248：status CREDIT_REJECT、rows不变、history保留字段9、retained[[0,9]]）。
  - 返回`rejected_relations`/`blocked_keys`；明确status COMMIT仅表示存活写提交，不表示所有写者提交；`legality_checked=False`，Q_REJECT/完整state.legal/epoch/EOF/derive/AGE/GATE/宽字符不在受限原语内。
  - 记录`selector_work_units_uncharged`：上下文选择扫描offered未计费；归档费用吻合因选中窗重合，非完整资源闭合证明。
  - 严格校验：唯一(actor,address)关系ID、精确key/value类型、offered基数≤256、budget∈[0,GRANT]；缺失/重复/非法即失败。
- **AUD-512**：P固定奇偶选择器非内生律；七次继承匹配不构成优越性；合成判别输入非原生可达；下一步须在原生合法预览中展示判别或给出有界障碍，当前无新预注册/准入/预算。

## 二、修复后验证

- 归档表冲突：C0 7/7、P 7/7。
- 11次UH2归档调用：C0与P均11/11激活决策+键、11/11清除、11/11提交材料写、11/11费用吻合。
- 合成判别预测保持：C0无合格/无提交；P两写者合格、冲突结果2写`[0,18]=2`清`[0,9]`。
- 新增四反例/边界检查全部通过：陈旧查表修复、P值3无KeyError、envelope抛错、CREDIT_REJECT rows/history保留。

## 三、裁决与下一步

- 接受AUD-507—512；ECP-1 v2为受限可执行数学原语，不是原生候选/运行/共同Φ/native精化；不建UH-3/新候选源码、不申请或消耗预算、不重跑、不改冻结/旧入口/GRANT/旧证据；GAP-13/U10/共同Φ OPEN；MAP无节点边变化，9b/10未通过。
- 下一步（零转移）：若继续，须在原生合法预览/有界障碍层面给出P或其它原语的判别证据，或证明具体有界不可能；任何实际候选/实验须新预注册+独立D准入+用户明确授权。


## 更正（AUD-513—518，2026-12-25）

- ECP-1 v3：迭代最大移除拒绝闭包（256表字穷举192初有效/48存活无效/0 HOLE/最多2轮）；字段范围/材料写0..3/非材料范围/重复ID/重复读写/陈旧读/offered≤69/读写≤306/budget校验；C0=0/P实际扫描selector计数；早期envelope；512历史不变量；CREDIT_REJECT rows/history保留。
- 原生合法derive预览判别见证（仅prepare零转移）见 [AUD-513—518](A_UH2_AUD513_518_ECP1_CLOSURE_AND_NATIVE_PREVIEW_WITNESS.md)：C0无提交vs P写[1,18]=2清[1,9]；构造状态非归档可达/未step；P固定奇偶非内生。
