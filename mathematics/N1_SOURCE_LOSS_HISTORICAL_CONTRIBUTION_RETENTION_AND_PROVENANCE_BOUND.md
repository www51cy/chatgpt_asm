# N1 失源后历史聚合贡献保持、真实下游材料生产与来源/版本有界不足

- 任务：`N1_HISTORICAL_CONTRIBUTION_RETENTION_UNDER_SOURCE_LOSS_AND_SUCCESSOR_REUSE`
- 角色：B（数学研究）；输入基线 `1a4a48bb4738844c46a3c80039dc7e8cfc110492`
- 固定证据/工件：`artifacts/N1_HISTORICAL_CONTRIBUTION_RETENTION_UNDER_SOURCE_LOSS/`（`n1_retention_checker.py` SHA256 `feb4f0788337d02b4e8e936fe1e158be852bb756e0bb78be81d1a8251f0b090b`、`n1_result.json`、`test_n1_retention.py`）；47 pins 由 checker 核对。
- 证据等级：有限 FACT（合成合法夹具/冻结公式/有限枚举）；所有合成夹具非自然历史。

## 1. 问题与直接读者强基线

L1 审计（D-L1-01）证明：当两源当前产品 x,y 仍完整可读时，直接把 x,y 相加/加权即得与 9 格侧块相同的 q（54/54 材料一致、1,458/1,458 纯粹 `eval_rule` 输出一致）；侧块在源在场时无独立必要性。L1 另有来源/R/版本/第三通道/下游 product HOLE/成本/入口归档门禁反例（D-L1-02/03/04）。

N1 的新问题是：在形成时有序两源 `(x,y)` 曾经有效，随后原始生产者产品被**覆盖、替换或释放（或来源单位消失/通道不再携带 x,y）**时，机器能否在完整冻结状态内保留此前历史贡献，并由真实后继消费者实际写入材料、进入下游 production/feedback？不预设侧块/额外格/槽/标签/免费历史。

直接当前产品读者基线（N1 也实现为对照）：只扫描当前 recognized units 中完整 product 通道；恰 2 个时按 base 顺序取 x,y，计算 `q_direct=x+2y`；源消失或替换后即不可用/变为替代值，不能保留历史贡献。

## 2. 有序历史聚合关系 q=Z 的合成构造

### 2.1 实际 R 与有序源验证

为避免 L1 的外部 expected_R/事件 R/侧块 R 缺陷，N1 不保存 R 材料、不接受外部 R 参数。对每个合成合法冻结 `HistoryWorld` 状态对 `(state0, legacy_after)`，内部调用固定 M8 公式
\[
R=\mathrm{runtime\_operand}(\text{state0},\text{legacy\_after})
\]
计算实际 R；pair 由 token%3、历史/材料 trit 和与 after tick%3 命中目标 R。形成阶段要求：

1. 当前 material 恰有 2 个 signed recognized units（第三完整通道显式拒绝）；
2. 每个 source product 三格完整且等于实际 R 下该 source 的冻结规则输出 `eval_rule((1,a),R)`、`eval_rule((1,b),R)`（product 与规则在当前实际 R 的值绑定，非任意匹配）；
3. 按 unit base 顺序取有序 `x,y`，形成保留关系
\[
q = x + 2y \pmod 3
\]
写入一个现有空白对齐 span 的 signed successor unit `p=(TOKEN_READY,q)`、`f=(ACK_READY,0,sig_a(p),sig_b(p))`、`check=unit_check(p,f,base)`，重算并写入全部 6 个 org marker 格（6 次赋值，不以4个变值冒充全部赋值）。无侧块、无新增格/槽/标签。

`x+2y` 是有序的（交换两个源位置一般改变 q）；只有 x=y 时交换不可辨。54 夹具中每 R 有 26/27 交换改变 q，唯一相同是两源 product 完全相等的对称情形。

### 2.2 源消失模式与不依赖当前源的下游生产

形成 successor 后，源消失反事实：

- **release**：删除两 source unit 的 12 格 span（24 cells 清除），重算仅含 successor 的 markers；
- **hole**：保留 source units 但 source product 三格置 HOLE=3；
- **replace**：保留 source units 但 source product 三格置固定替代值 `(0,0,0)`（两源）。

三者 successor 的 signed p（q）与 check 均不变。随后为实际下游生产另构造合法合成状态对，内部计算下游实际 R（与形成 R 可不同：R200 形成 `(2,0,0)` → 下游 `(0,0,1)`；R100 形成 `(1,0,0)` → 下游 `(0,1,0)`），对剩余 recognized successor 执行 M8 式 production+feedback：

- production 将 `eval_rule((1,q),R_down)` 三格实际写入 successor product 材料（非 HOLE），token 置0；
- feedback 校验实际 product = expected 后接受，写回 token=1、ack=(f1+1)%3；
- 识别集保持 `[24]`（本夹具 successor base24），完整 `HistoryWorld` 合法且 checkpoint 严格往返。

该构造不读取当前 source product 或 R 侧块；源消失后历史 q 仍在 successor p 材料中并由实际下游 R 消费。

## 3. 有限结果（54 + 负控）

R=(2,0,0) 固定 b=(1,1,1) 遍历 a 27 种；R=(1,0,0) 固定 a=(1,1,1) 遍历 b 27 种。每 R 均：

- `distinct_q_historical=27`、`distinct_historical_downstream_product=27`、下游材料 product 三格 distinct27 且全部非 HOLE；
- `feedback_accepted=true` 27/27；formation/release/downstream 合法性/checkpoint roundtrip 全过；
- 源在场 direct reader q 与历史 q 相等 27/27；
- release/hole 后 direct reader 不可用 27/27；replace 后 direct reader 可用但输出仅 1 个常数 q（与历史变体无关）；
- 清除 successor 后识别集空、输出丢失；source units 在形成阶段局部 p/f/check/product 不变；
- 第三完整 product 通道 54/54 拒绝；篡改 source product 使其不等于实际 R 下 `eval_rule` 54/54 拒绝；对两个 R 样本共 52 个错误实际 R 状态对，形成阶段接受 0（无外部 expected_R，无 R 材料 API）。
- 成本（抽象材料赋值，非 D04）：形成 unit 9 + markers 全部6 + 下游 production 4 + feedback 2 = **21/夹具**；release 反事实清除24格另计；每次实际 R 需扫描184材料/H格（形成+下游各一次=368，M8 未独立计价/信用未闭合）。

结论（有限 FACT）：在合成合法夹具、现有92格内、无侧块、源消失（release/hole/replace）后，successor q=x+2y 仍保留历史有序源对当前单一/固定其他源系数变化的 27 个离散结果，实际下游 production/feedback 已写材料而非纯返回值；直接当前源读者则失效/常数化。该结果仅验证有限关系原型，非自然可达或整机能力验收。

## 4. 严格来源/版本/轨迹不足界（未完成完整认证）

原型的 provenance 仅限：形成时刻按 material base 顺序的有序源位置 + 该时刻实际 R 下 source product 与规则值的匹配 + successor p 中的聚合 q；没有保留源身份/规则系数/形成 R/形成时间/生产版本/接受事件轨迹的持久凭证。数学/容量界：

- 有序产品对共 `3^6=729` 状态；q=x+2y 仅 `3^3=27` 状态，映射每 q 纤维为 **27**（任意 x 唯一确定 y=2(q-x) 的逆元表述在 F3 上即 `y=2(q-x)`），等价类27，合并源对不可区分；
- 要在 q 之外唯一认证有序产品对，至少还需 `log_3 729 - log_3 27 = 3` trits（27 状态）凭证；当前 canonical 7-unit 布局仅剩 `[90,91]` 2格=9状态 <27；product 三格被下游 production 覆写；unit p/f/check/markers 均被 signed recognition/feedback 占用；冻结 `HistoryWorld.history` 是 legacy pre-rel 历史语义，非免费可写版本存储；完整状态无事件日志字段；
- 因此，在不改变状态/关系语义或加入显式版本化/凭证存储并证明旧功能/资源/仲裁/成本的前提下，当前固定 M8 字段不存在可持久认证任意有序源对/生产版本/形成轨迹的通道。加入系数对/上下文/形成时间/版本只增加所需状态数，不会降低该下界。
- 该不足界针对当前冻结字段与固定 canonical7 语义；不一般性排除改变关系/状态/布局后实现版本认证，也不推出必须扩92格/槽/标签作为唯一方案；需要精确新关系设计并另行计费/验证旧能力保持。

## 5. 边界与后续

- N1 只交付有界合成失源聚合保持原型 + 实际下游材料 production/feedback + 有限负控 + 来源/版本容量不足界；没有原生机器运行、自然历史、自然可达性或完整旧功能继承；合成长处/替换/释放不是实际自然演化。
- 若要把 successor/版本凭证升级为真实候选：必须改变/扩展来源与版本关系（显式版本化材料/状态或认证记录）、明确旧 accepted footprint/写入权限/释放生命周期/容量与成本/D04，并解决满7-unit容量与后继分配冲突；先在精确候选提交/合法完整前像/固定预算/停止条件获 A/用户单独授权，不能自行运行或 READY。
- 若不能实现真实有序来源/版本认证且不能用现有固定字段补足，则候选路线应停于本记录的有界资源/来源界，不自动扩格/标签/自然；固定域反证不外推一般开放演化不可能。
