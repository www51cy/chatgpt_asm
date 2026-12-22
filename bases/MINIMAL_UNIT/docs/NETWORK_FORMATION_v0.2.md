# Network Formation v0.2 · Anchor 接口

**日期**：2026-10-05
**状态**：Formation v0.2（研究级）；**仅起草——不物化、不运行、不改 v1.1**。独立审计通过前不冻结。
**授权范围（委方限定）**：本版**只闭合一件事**——把相对记忆差异唯一放置为下游绝对 fork 所需的最小额外信息：

$$\text{fork}\leftrightarrow(\delta,\alpha),\qquad \delta,\alpha\in\mathbb Z_3$$

**本版不做**：event-window（OPEN）、timing（OPEN）、scheduler/runtime（OUT）、Ψ（OUT）、Composition Algebra（OPEN）。**不选择** ANCHORED 或 CARRY——二者是放置策略，非现有证据唯一可推；本版只定义放置所需的坐标，不固定其取值策略。

## 1. 问题的机械来源

⊗ 结合性探针（见 project 记录）确定：

- **内容层**：δ 传播结合，上游差异作为下游 seed 的核心机制未被击穿；
- **放置层**：单粒 δ 不唯一确定下游 fork。

9 个状态对 $H\times H$ 按相对差异分类。**符号沿用 v1.1 封板定义 $\delta=(h_A-h_B)\bmod 3$**（与 `diff_M`/runtime 字面一致，网络侧不再做取负）。

| δ | 该类状态对 | 数量 |
|---|---|---|
| 0 | (0,0),(1,1),(2,2)（退化对角，非分叉） | 3 |
| 1 | (0,2),(1,0),(2,1) | 3 |
| 2 | (0,1),(1,2),(2,0) | 3 |

真分叉取 δ∈{1,2}，共 6 个；每个 δ 等价类恰有 **3 个绝对放置**。故 δ 确定"差异是什么"，不确定"差异放在哪里"。

## 2. Anchor 的类型

$$\alpha\in\mathbb Z_3$$

anchor 提供当前缺失的 **3 值放置自由度**：它标定 fork 中一支的绝对位置，从而把相对差异锚定到具体状态。它是**放置坐标**，不是新的记忆内容、不携带额外历史。

注：δ 与 α 底层同为 $\mathbb Z_3$，但语义角色不同（差异值／放置坐标）；接口处应作名义类型区分，禁止互换。

## 3. Anchor 的来源（网络侧，不偷渡）

- α 由 **Network 侧接口**提供（由网络拓扑 / 装配上下文在放置时给定）；
- **不**从构件 $\mathcal C$ 内部产生，不改变 v1.1 的 `diff_M` 或 `⊗` 语义；
- $\mathcal C$ 仍只输出 δ；anchor 是消费 δ 的网络层在放置时补入的参数。

即：单元负责"差异"，网络负责"放置"，二者机械分层。

## 4. 唯一放置映射

$$P:\mathbb Z_3\times\mathbb Z_3\to H\times H,\qquad P(\delta,\alpha)=\bigl(\alpha,\,(\alpha-\delta)\bmod 3\bigr)$$

机械验证（穷举）：

1. **双射**：P 的 9 个像恰为 $H\times H$ 全部 9 个状态对，无重复；
2. **差异保持**：$\delta(P(\delta,\alpha))=\delta$，对全部 $(\delta,\alpha)$；
3. **覆盖真分叉**：限制 δ∈{1,2}，像恰为 6 个真分叉，每个唯一；
4. **可逆**：给定 fork $(h_A,h_B)$，唯一恢复 $(\delta,\alpha)=((h_A-h_B)\bmod 3,\ h_A)$。

故 $(\delta,\alpha)$ **当且仅当**唯一确定一个下游绝对 fork，放置在类型层闭合。

**此定义不等于选择 ANCHORED/CARRY**：anchor 是一个自由输入；ANCHORED（强制 α=0）、CARRY（α 取上游某支的绝对态）是对 α 的两种**取值策略**，本版只建立坐标空间，不固定策略。

## 5. 最小性结论

- 每个 δ 类有 3 个放置；要在类内唯一区分，标签基数必须 **≥3**；
- 二值标签至多区分 2 个放置，**不足**；
- 所需最小信息：一个三值符号携带 $\log_2 3\approx1.585$ bit（若以二值比特落地则需 $\lceil\log_2 3\rceil=2$ bit）；
- 三值 anchor **恰好达到该下界**，无更小接口可唯一确定 9 个状态对。

故 anchor 不是为继续研究而发明的便利对象，而是现有语义下放置问题的**最小必要自由度**。

## 6. 闭合后的状态与仍开放的面

放置坐标闭合后，下列仍**不**在本版闭合（保持各自边界）：

- **event-window**：两次播种之间下游处理多少事件——决定 α 随时间如何取值，未定；
- **timing**：seed 到达与 event 执行的先后（Network v0.1 §4 已登记接口约束）；
- **anchor 取值策略**：α 由何种网络机制实际给定（ANCHORED/CARRY 只是候选，非本版选择）；
- **Composition Algebra**：须等放置被实际驱动（window/timing 就位）后，在明确的网络等价关系下另案研究。

本版闭合的是"**内容→放置**"的**坐标接口**；放置的**动态赋值**属后继。

## 7. 验证与边界

- 全部分类与双射/最小性结论由纯 stdlib、无 RNG 穷举得出，关键计数可独立复算；
- 不触碰 `.claude/memory-experiment`；不主张 carrier、re-entry、自写回实现、自累积、自然选择、OEE、L4-complete/L5/L6、$F_M\to F_M'$、predictive sufficiency，亦不主张其 negative；
- 物化、运行、scheduler、Ψ 构造、event-window/timing 闭合、代数律证明均须另案授权。
