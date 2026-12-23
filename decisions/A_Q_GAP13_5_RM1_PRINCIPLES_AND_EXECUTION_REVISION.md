# A · Q-GAP13-5 RM-1 准入纠偏、完整原则恢复与执行前冻结

- 角色：A（科研经理）；修订基线 HEAD：`ed4a6184fc395d98b5f101dfea0e32b93995b530`；输入：最新独立审计 AUD-140—146、用户完整版《U1 下次迭代必须保留的原则》、[RM-1 结果](../artifacts/U1_R_UNIFIED/u1r_relation_material_candidate/RESULT.md)、[预注册 JSON](../artifacts/U1_R_UNIFIED/u1r_relation_material_candidate/rm1_prereg.json)、[runner](../artifacts/U1_R_UNIFIED/u1r_relation_material_candidate/run_rm1_after_admission.py)、[完整原则](../design/U1_NEXT_ITERATION_PRINCIPLES.md)。
- 性质：**接受审计并修正预注册/执行器/文档；零 U1-R 转移、零自然运行、零冻结源码修改**。RM-1 是固定 U1-R 上的工程程序/关系材料验证夹具，不是新基础机器、不是新组合规律、不是自然谱系。

## 一、§58 五问（增量准入）

1. **为什么产生这一步**：上轮 RM-1 交付了实际 U1-R 种子/程序预注册，但独立审计 AUD-140 指出原则文件仍缺完整反向约束/关系注意力/版本门禁；AUD-141 指出 RM-1 不是新机器；AUD-142—146 指出 runner 无断言/失败即停、缺初始历史/首拍程序写/第二拍关系消费对照、缺完整源码 ROM/预注册身份与真实 D/用户授权绑定、旧回归仅被提及却未重跑。若不先修正，任何执行都不能作为可信证据。
2. **继承什么**：继承冻结 `bases/U1-R/src/u1r/` 原生 state/physics/relations/transition/resources/observe 与其 checkpoint/GRANT 规则；继承用户完整版原则作为后续候选前置；继承 RM-1 公开种子与零步合法状态，不改内核、不加字段/指令。
3. **解决什么新问题**：把 RM-1 从「仅描述预期」的预注册修成可独立审计的版本化准入包：精确预期、可失败即停的 runner、固定对照臂、观察非干扰配对、完整身份与授权制品绑定；同时把完整原则固定为约束文本，不制造任何新外围模型。
4. **成功增量**：预注册 v2 固定七文件源码 SHA/两固定 ROM SHA/种子 digest/预注册文件 SHA 与 runner 常量、14 次转移上限、三工程对照臂和精确断言；纠正旧 v1 第3拍遗漏（ZERO0 写目标旧值读入 delta，故自然 step3 接受 WRITE+ZERO0、仅 field9 实际变化）；原则文件恢复完整反向约束/关系注意力/版本门禁。成功仅使**独立 D 可审查该工程夹具**，不提供新功能、自然或整机构造证据。
5. **失败/停止**：独立 D 若不通过或任何执行断言不符/观察配对不等/成本或检查点不符，停用 RM-1 并保留反证；不修阈值/不重跑/不改 kernel；不把若通过的工程种子试验升格为新机器/新能力/自然。旧 `verify_single_engine.py` 本轮未跑，明确标 PENDING，不宣称旧回归通过。

## 二、AUD-140—146 处置

| 编号 | 处置 |
|---|---|
| AUD-140 | 接受。已恢复/扩充 [U1_NEXT_ITERATION_PRINCIPLES.md](../design/U1_NEXT_ITERATION_PRINCIPLES.md)：完整六原则（含有效代码/MRO/包装器/保护/调度/RNG/资源/观察绑定、保存→恢复→逐拍等价、真实消费者与关系消费）、§2 工程结构版本化、§3.1 六原则反向约束、§3.2 关系/注意力反向约束、§3.3 版本/迭代门禁反向约束，保留「科研成果必须向实际机器构造转化」条款。 |
| AUD-141 | 接受。RM-1 仅为冻结 U1-R 上的工程种子/程序夹具与准入验证工具；不标为新基础机器/组合律/新机制，不据此继续造 RM-2/外围模型；执行继续暂停。 |
| AUD-142 | 接受并修复。`run_rm1_after_admission.py` 改为逐步断言 status/offered/accepted/delta/activation/changes/writes/cost/credit/checkpoint/观测配对；失败即写 FAILED、`executed=false`、非零退出；无任何转移前核对全部身份。修正 v1 第3拍预期遗漏。 |
| AUD-143 | 接受并固定。预注册三个工程对照臂：无初始历史 delta、无首拍 window48 WRITE、自然 step1 后清除 step2 delta 的工程状态干预；明确非自然谱系。另固定观察非干扰配对 `u1r.step` vs `u1r.advance_state` 逐拍相等。 |
| AUD-144—146 | 接受。预注册/runner 绑定七核心源码 SHA、两固定 ROM SHA、种子 World/HistoryWorld digest、checkpoint restore、预注册文件 SHA（runner 硬编码 6bba…）、schema/状态、自然+shadow+3臂共14次固定转移上限；执行须同时提供精确绑定 prereg SHA 的 D 准入 JSON 与独立用户授权 JSON，CLI 标志单独不足。旧 `verify_single_engine.py` 未执行，标 PENDING，不宣称回归通过。 |

## 三、固定预注册摘要

- v2 预注册 SHA256：`6bba004feeeaa9c8d659510d493eb434e38694126633290201c81b48e388d2b0`；构造仍零转移，初始 digest 保持 `c90d8dbe…`/`90ad894e…`。
- 自然三拍预期（静态）：step1 WRITE+NEXT0、P0 63→64 / field72 0→2；step2 WRITE+ZERO0、仅 P0 64→0（field73 同值 no-op）；step3 WRITE+ZERO0，仅内容 field9 0→2（window60 P0 写为同值 no-op）。每拍 cost=17876（base 17248 + fixed 612 + compare 16）、credit=35372。
- 对照臂预期与 runner 断言全部写在 [rm1_prereg.json](../artifacts/U1_R_UNIFIED/u1r_relation_material_candidate/rm1_prereg.json)；runner 在任何准入/身份失败前不导入/不调用 `u1r.step`。本轮已做 `py_compile` 与无参数拒绝检查（exit=1），未执行转移路径。

## 四、下一步

1. 独立 D 审查 v2 预注册、runner、原则文档与身份绑定；D 准入制品必须包含精确 prereg SHA、提交与范围。用户明确授权前不执行任何 `u1r.step`/`u1r.advance_state`/对照臂/回归。
2. 若获 D 准入+用户授权，执行一次固定上限14次转移，按预注册 PASS/FAIL 断言与 checkpoint/资源/观察验证；若通过只确认该工程夹具，不宣称自然/新基础机器能力；失败则停用保留证据。
3. 停止外围数学模型/桥接规范与 RM 系列扩展；下一实质路线须在原则文档约束下形成真实 U1-R 基础组合构造的版本化候选并独立 D 准入，不再以预注册/审计文本替代机器构造。
