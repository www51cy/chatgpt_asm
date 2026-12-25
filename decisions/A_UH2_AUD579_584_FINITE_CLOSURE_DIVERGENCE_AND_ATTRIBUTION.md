# A · Q-GAP13-5 AUD-579—584处置、谓词归属更正与有限闭包语义分歧/域边界（零转移）

- 角色：A；基线 HEAD `74dc1ff0`（D审计提交；受审提交 `3ad319c8`）。
- 输入：[D审计AUD-579—584](../science/Q-GAP13-5_UH2_CONTINUOUS/FINITE_CLOSURE_AUDIT.md)、[有界机制模型v3](../science/Q-GAP13-5_UH2_CONTINUOUS/bounded_mechanism_model.json)（SHA256 `a6a4b707…`）、[有界有限闭包v2](../science/Q-GAP13-5_UH2_CONTINUOUS/bounded_finite_closure.json)（SHA256 `82973da4…`）。
- 结论：**接受AUD-579—584 LIMITED ACCEPTANCE；修正productive_contribution归属：任意干预不归属change_key，须显式改变声称key/value，任意干预回归OPEN/UNATTRIBUTED，旧负fixture为人工OPEN非函数回归。闭包默认改为native_one_pass精确语义（单遍拒绝+次级非三元表结果抛ValueError），iterative_closure为独立变体；四写者fixture验证二者分歧（native抛错 vs iterative空union COMMIT 2轮）；不静默修复冻结律/不声称fixture原生可达。补World/HistoryWorld边界校验、profile/tape3/tick≤3域、tick/cursor/credit检查与13次后继评估边界；11归档调用全一致（含tick/cursor/credit），但非完整域闭包；配对干预只影响激活/提交/清除非新物质输出/非自然可达历史。GAP13/共同Φ OPEN。**

## 一、AUD-579—582更正

- **AUD-579 attribution**：`productive_contribution`现要求干预描述显式改变声称的change_key/change_value；任意干预返回`OPEN/UNATTRIBUTED`（新增回归测试）；旧假YES fixture明确为人工OPEN负例非函数回归；`DESCRIPTIVE_OBSERVABLE_DIFFERENCE_ONLY`仅描述非归因。
- **AUD-580域/边界**：
  - 初始状态用`World`/`HistoryWorld`/`state.legal`校验profile=unified、固定tape长度3、tick≤3、history epoch、cursor/credit；越界抛错。
  - 归档11调用检查新增tick_out/cursor_out/credit_out，与status/activation/committed/cleared/retained/charged/rows/history共11项全部一致（11×11）。
  - 闭包使用共享native纯函数（physics/relations/resources/state/combination_v1），非独立物理推导；固定tape/tick有限子集在tick上界或EOF下不保证不变；tick2干预输出tick3在界内；13次数学后继评估（11归档回归+2干预）非新自然运行/非u1r入口调用。
- **AUD-581配对干预**：baseline与history=base两侧material输出相同；差异仅在激活/提交/清除（合格1→0、提交/清除消失），不是新生产性material或可达激活；历史干预不是自然可达历史证明。
- **AUD-582语义分歧**：
  - 默认`native_one_pass`复现冻结`_prepare_composition`单遍阻塞写者拒绝与`_compose_ub1`在次级非三元表结果时抛`ValueError("non-ternary material table result")`；
  - `iterative_closure`为独立声明变体，迭代至稳定；
  - 四写者fixture：目标表`[3,0,0,2]`，A/B/C写0/1/2，C/D在非材料键冲突；native_one_pass初索引3=2有效→拒C/D→存活{0,1}索引0=3→抛ValueError；iterative_closure第二轮拒A/B→空union COMMIT（rounds2，阻塞J与K）；
  - 此fixture为抽象relation package，不声称原生可达；不静默修复冻结律；11次归档COMMIT测试不覆盖该分支。

## 二、裁决与下一步

- 接受AUD-579—584；修正归属/域边界/精确native拒绝语义与显式分歧；不建UH-3/新候选源码、不申请或消耗预算、不重跑、不改冻结/旧入口/GRANT/旧证据；GAP-13/U10/共同Φ OPEN；MAP无节点边变化，9b/10未通过。
- 下一步（零转移）：按AUD-583优先确证精确有界精化或显式分歧、状态域闭合与分支负例，再给实际判别性组合定理（形成/保持/复用），不重复端点；不自动运行/扩网格；任何实际候选/实验须新预注册+独立D准入+用户明确授权。


## 更正（AUD-585—590，2026-12-25）

- 归一化对象、prepare/commit分离信用顺序（raw/comp拒绝先于次级抛错）、分支测试；归属检查实际状态差异；旧假fixture改函数回归。
- 条件定理：256表字/192三有效/81全三元子集闭域/111存在无效pair/48 pair0；充分非原生必要。详见 [AUD-585—590](A_UH2_AUD585_590_CREDIT_ORDERING_AND_TABLE_DOMAIN_THEOREM.md)。
