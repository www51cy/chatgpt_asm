# Temporal Cell Datasheet v0.1 · BR-W 时序单元行为规格

**日期**：2026-10-05
**状态**：Datasheet v0.1（研究级）；**仅把已封板事实转写为规格——不新增机制、不修改 v1.0/v1.1/Network v0.1–v0.3/Workload Probe，不定义 Composition Algebra，不扩展 Network**。
**授权问题（唯一）**：手里关于 Cell 的全部事实，能否被一个**不增加新机制**的"时序单元数据手册"**完整、无损**地描述？
**方法纪律**：先机械验证覆盖性，再给模板；**不**据此断言 Cell＝flip-flop/register；**不**给 7 个 phenotype 命名。

## 0. 结论先行

**裁决＝Cell abstraction 成立：单一 datasheet 结构完整描述 36 个强 Cell 的全部已测行为，无字段外行为、无新自由度。** 三项机械检验（§3）：

1. 每个字段由封板定义或已测事实**唯一确定**；
2. **信息无损**：结构字段恢复 **11** 个共轭轨道，行为字段恢复 **7** 个 phenotype（12/6/6/6/3/2/1）；
3. **完备**：可分辨性、reset、retention、collision 全部可从 datasheet 重算。

**精确的工程定位（有证据、仍留边界）**：BR-W Cell 具有一个时序状态单元最核心的**行为骨架**；但本件不断言其等于传统 flip-flop/register——clock、setup/hold、enable、output timing 等具体协议**未在本件出现，亦不声称存在**。

## 1. Datasheet 结构（字段、类型、事实来源）

| 字段 | 内容 | 类型 | 事实来源（封板件） |
|---|---|---|---|
| **Identity** | Cell 规则编号 | 索引 | 36 强集合（CELL_SPEC） |
| **State** | 状态空间 | $H=\mathbb Z_3$ | v1.0 |
| **Event** | 事件通道 | $O=\{0,1\}$ | v1.0 |
| **Transition** | 转移映射 | $\Phi=(\Phi_0,\Phi_1)\in S_3^2$ | v1.0；双置换＝强 |
| **Retention** | 词效应可达集大小／偶元构成／定向保持率 | $(w, n_{even}, r)$ | Workload Probe |
| **Readout** | 各起点长度-3 碰撞纤维 | 三元组 | Workload Probe |
| **Reset** | 复位语义 | 绝对纪元、与历史无关 | v1.0 R_rst；36×8 零偏差 |
| **Timing** | 接口顺序 | 先播种、后驱动 | NETWORK_FORMATION_v0.1 §4／v0.3 §1（非 clock，无 setup/hold） |
| **Behavior** | workload 下 phenotype | $P_k$＋workload 标签 | Workload Probe |
| **Equivalence** | 结构轨道／行为型 | 共轭轨道 $O_j$／phenotype $P_k$ | CELL＋Probe |

字段分三层，读 datasheet 时不得跨层引用：**Transition（结构身份） → Retention/Readout（对某 workload 的行为） → Equivalence（相对关系）**。

**纤维规范化约定（本版钉死）**：单起点纤维内部按碰撞类规模**升序**；跨三个起点的三个纤维再按字典序排列后记录。此约定仅用于消重命名歧义，独立枚举证实任一种合理约定下 phenotype 分区不变。

## 2. 规范模板（每个 Cell 一份）

```text
Datasheet · Cell #i
─────────────────────────────
Identity      : #i
State         : H = Z3
Event         : O = {0,1}
Transition    : Φ0 = (..), Φ1 = (..)      [event-blind: yes/no]
Retention     : word-effect set = w ; even elements = n ; orientation-keep = r
Readout       : length-3 fibers per start = (.., .., ..)
Reset         : absolute epoch ; history-independent
Timing        : seed-before-drive ordering (no clock, no setup/hold)
Behavior      : phenotype Pk under workload W0
Equivalence  : structural orbit Oj ; behavioral phenotype Pk
```

## 3. 覆盖性的机械验证

**V1 字段确定性**：36 个 Cell 的全部字段均由 `(Φ0,Φ1)` 与 pre-registered workload 直接算出，无自由参数、无外部输入（0 个需新增的量）。

**V2 信息无损**：
- 仅用结构字段（Transition 经共轭）重算，恰为 **11** 个结构轨道，规模 6/6/6/3/3/3/2/2/2/2/1；
- 仅用行为字段（word-effect 集、偶元数、定向率、纤维）重算，恰为 **7** 个 phenotype，计数 12/6/6/6/3/2/1。
即 datasheet 同时无损承载"设计空间（36）→ 结构空间（11）→ 行为空间（7）"三级。

**V3 完备性**：可分辨性（δ≠0，36×6×词≤2）从 Transition 重算全真；reset 由"绝对纪元"字段刻画（0 偏差）；retention/readout 即字段本身。**没有任何 W1–W6 已测项落在字段外。**

## 4. 结构—行为对应（登记，不命名）

| 行为型 | 数量 | 词效应集 | 偶元 | 定向率 | 纤维（三起点） | 结构轨道 |
|---|---|---|---|---|---|---|
| P1 | 12 | 6 | 3 | .571 | (2,2,4)/(2,3,3)/(2,3,3) | 2 |
| P2 | 6 | 2 | 1 | .571 | (4,4)/(4,4)/(8,) | 2 |
| P3 | 6 | 3 | 3 | 1.0 | (2,3,3)×3 | 3 |
| P4 | 6 | 6 | 3 | .714 | (2,3,3)×3 | 1 |
| P5 | 3 | 2 | 1 | .714 | (8,)×3 | 1 |
| P6 | 2 | 3 | 3 | 1.0 | (8,)×3 | 1 |
| P7 | 1 | 1 | 1 | 1.0 | (8,)×3 | 1 |

（结构轨道列＝该 phenotype 内的共轭轨道数，和 2+2+3+1+1+1+1＝11。）这是**器件行为地图的当前切片**，机制名称留空。

## 5. Workload 作为参数（下一阶 characterization 的接口）

phenotype 不是 Cell 的内建标签，而是 **Cell × workload** 的读数。datasheet 显式记录 workload 标签（本版＝$W_0$：长度3、单状态读出、全起点）。未来对同一 Cell 换 workload 时，可机械观察

$$P_k(W_1)\to P_k(W_2):\quad \text{保持／分裂／合并},$$

无需改动 datasheet 结构。是否真的做新 workload characterization 须另案授权。

## 6. 边界与后继

- **本件只证明** datasheet 足以描述现有行为；**不**推出 Cell 是自然系统的 memory、能自发回到动力学，亦不主张其 negative。
- **不含** clock/setup-hold/enable/output-timing；Timing 字段仅有接口先后。
- 后继（登记非授权）：若要走向总线/级联协议/系统动力学，**先**在本 datasheet 框架内补其需要的字段并证明现有字段不足，再另案授权；顺序＝先固定 Cell 规格，再谈上层。
- 不触碰 `.claude/memory-experiment`；不物化、不运行除枚举外的机制。
