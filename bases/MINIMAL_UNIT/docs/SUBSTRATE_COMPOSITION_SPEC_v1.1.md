# BR-W 记忆衬底与组合代数 · Formation v1.1

**日期**：2026-10-05
**状态**：Formation v1.1（研究级）；**仅 Formation 授权——不物化、不运行**。独立审计通过前不冻结。
**定位**：在 v1.0 三谓词内核（定义什么是合法 Φ）之上，回答一个具体问题：**最小构件能否作为确定可判定的并联 / 串联原语**。不是大一统理论；Ψ 仅形式化（§5），不属本版实现 scope。
**对呈案草案的四处返工**：(1) ⊕ 状态基数 n_A·n_B 与资源开销 n_A+n_B 分写，消除量纲混淆；(2) ⊗ 定义为两相位状态播种协议，显式给出转移 Φ_{A→B}，删除不自洽的 H_A×H_B 串联五元组；(3) R_rst 复合类型修正（⊕ 用笛卡尔积、⊗ 为独立纪元对，删除不可型的 ∘）；(4) Certify 逐映射表述。

## 1. 最小构件五元组

$$\mathcal{C}=(H,\Phi,M,k,\mathcal{R}_{\text{rst}})$$

- $H$：有限状态集，$|H|=n$。$n=3$ 为最小**非退化**保留代数（$n=2$ 可存单一分叉但读出退化，见 CELL_SPEC §2.4）。
- $\Phi=(\Phi_0,\Phi_1)\in S_n^2$：二元事件 $O=\{0,1\}$ 驱动的更新对。强合法集＝$S_n^2$；$n=3$ 时恰 36 个（定理 2.1，穷举验证）。
- $M$：汇合读出，$\text{diff}_M:H\times H\to\Delta$，$n=3$ 时 $\Delta=\mathbb{Z}_3$，$\delta=(h_A-h_B)\bmod 3$，$\operatorname{Im}(\delta)=\mathbb{Z}_3$。
- $k$：强单元 $k=\infty$；$k=2$ 是认证测试窗，非容量。
- $\mathcal{R}_{\text{rst}}:H\to\{h_0\}$：非可逆塌缩，正交纪元控制线（§4）。

**保留契约 $\mathcal{R}(\mathcal C)$**：强单元下由置换性免费给出——双射保不等，$\delta\neq0\iff$ 真分歧且从未汇合；防伪性（差异不被末位事件假冒）同由双射保证。

合规集：$\mathcal{M}_{\text{valid}}=\{\mathcal C\mid\Phi\in S_n^2\}$。

## 2. 组合代数

### 2.1 并联 $\oplus$（自由封闭）

$$\mathcal C_A\oplus\mathcal C_B=\bigl(H_A\times H_B,\ \Phi_A\times\Phi_B,\ M_A\times M_B,\ k_{\text{eff}},\ \mathcal R_{\text{rst},A}\times\mathcal R_{\text{rst},B}\bigr)$$

$$(\Phi_A\times\Phi_B)_\varepsilon(h_A,h_B)=\bigl(\Phi_{A,\varepsilon}(h_A),\,\Phi_{B,\varepsilon}(h_B)\bigr),\quad\varepsilon\in\{0,1\}$$

复位积定义为 $(\mathcal R_{\text{rst},A}\times\mathcal R_{\text{rst},B})(h_A,h_B)=(h_{0,A},h_{0,B})$，类型健全。

**定理 1（自由封闭）**：若 $\Phi_A,\Phi_B$ 各映射为置换，则乘积映射在 $H_A\times H_B$ 上为置换 ⟹ 组合件仍属 $\mathcal M_{\text{valid}}$；$k_{\text{eff}}=\max(k_A,k_B)$，强单元下为 $\infty$。

**两个量必须分写（返工点 1）**：

| 量 | 公式 | n_A=n_B=3 取值 |
|---|---|---|
| 组合状态空间基数 | $\lvert H_A\times H_B\rvert=n_A n_B$ | 9 |
| 物理资源（局域状态槽） | $N=n_A+n_B$ | 6 |

"$n=n_A+n_B$"只许指资源槽，禁止写成组合后状态数。机械验证：36×36 全部强规则对在 9 态乘积上仍通过 P（1296/1296）。

### 2.2 串联 $\otimes$（两相位状态播种协议）

δ∈Z3 与事件通道 O={0,1} **字母表失配**，禁止事件注入；改为在播种时刻把 δ 作为 B 的初态。

**相位定义（返工点 2，显式给出转移）**：

- **相位 1（上游演化）**：A 在 $\Phi_A$ 下演化；在播种时刻 $t^*$，控制方读出 $s=\delta_A=(h_A-h_A')\bmod 3\in\mathbb Z_3$。
- **相位 2（下游启动）**：B 以 $h_B(0):=s$ 初始化，随后只在自身事件下按 $\Phi_B$ 演化。

串联不是同步乘积，故组合对象**下游呈案**为 $\mathcal C_A\otimes\mathcal C_B=\bigl(H_B,\Phi_B,M_B,k_B,\mathcal R_{\text{rst},B}\bigr)$，另附**播种接口** $(\Delta_A,\tau)$，其中传递映射 $\tau:\Delta_A\to H_B,\ \tau(s)=s$（n=3 恒等嵌入）。组合的完整转移按时相位分段：

$$\Phi_{A\to B}:\quad \text{相位 1 用 }\Phi_A;\qquad \text{相位 2 用 }\Phi_B,\ \text{初态由 }\tau\text{ 注入}$$

A 的状态在播种后不由 B 持有（如需留存由 A 自身纪元线负责），因此状态空间不是 $H_A\times H_B$。

**定理 2（播种许可）**：三粒不同种子经任意长度 $\le2$ 的相同续程词后仍两两不同，当且仅当 $\Phi_B$ 两映射为置换。机械验证：36 个强 B 规则 × 全部词全通过；非置换 B（如常量吸收）把 3 粒种子塌缩为 1，禁止。

**窗口**：强单元 $k_A=k_B=\infty$，端到端无界；非强单元的端到端保留**依赖播种时刻同步**（时序语义见 §3 开放项），不存在"$k_A+k_B$ 免费垫高"——组合不改变局域置换性。

### 2.3 Certify（组合边许可，逐映射表述）

$$\operatorname{Certify}_{\otimes}(\mathcal C_A,\mathcal C_B)\triangleq\operatorname{Im}(\delta_A)\subseteq H_B\ \land\ \forall\,\psi\in\Phi_B:\ \psi\big|_{\operatorname{Im}(\tau)}\text{ 为单射}$$

n=3 等尺寸时 $\operatorname{Im}(\tau)=H_B=\mathbb Z_3$，$\psi$ 为置换 ⟹ 自动单射，许可机械成立。拓扑 $G=(V,E)$ 合规：

$$\forall v\in V:\Phi_v\in S_n^2\quad\land\quad\forall(u,v)\in E:\operatorname{Certify}_{\otimes}(\mathcal C_u,\mathcal C_v)=\text{True}$$

## 3. 时序同步（开放问题，不在本版闭合）

$\otimes$ 只定义了**许可条件**与**相位分段**，下列时序语义未定，控制方属外部机制：播种时刻 $t^*$ 如何产生、播种与 B 首个事件的先后、多边并发播种的仲裁。本 Formation 不构造时钟；未闭合前，$\otimes$ 是**可机械判定许可的组合关系**，尚非自定时算子。

**嵌套组合注记（登记，非本版 scope）**：$\oplus$ 件的读出域为 $\mathbb Z_3\times\mathbb Z_3$（9 个有序对），不是 $\mathbb Z_9$；与后续 $\otimes$ 件的播种接口（要求 $\Delta=\mathbb Z_3$）不直接相容。未来多级嵌套须另立读出聚合映射，v1.1 不声称链式封闭。

## 4. 纪元复位隔离

$S_3$ 内无吸收/回缩元 ⟹ 纯 $\Phi$ 演化永不归零；$\mathcal R_{\text{rst}}$ 必须与事件通道解耦，禁止以第三事件值或局域吸收态伪造复位（破坏置换性即滑出强合法集）。复合规则（返工点 3）：

- $\oplus$：复位为笛卡尔积（§2.1），一次纪元操作同时塌缩两支；
- $\otimes$：两纪元线**相互独立**，复位族为 $(\mathcal R_{\text{rst},A},\mathcal R_{\text{rst},B})$，分别作用于各自 $H$；二者不可函数复合（删除草案的 $\circ$）。

## 5. 写回闭环 $\Psi$（仅形式化，不物化）

$$\Psi:\Delta\times\mathcal V\to\mathcal V,\qquad\mathcal V=S_n^2\text{（合法规则空间）}$$

**值域不变式**：$\Psi(\delta,\Phi)\in S_n^2$，只要 $\Phi\in S_n^2$。否则写回会把被调制单元亲手推出强合法集。n=3 下即 $\Psi:\mathbb Z_3\times\mathcal V_{36}\to\mathcal V_{36}$，36 态有限空间上的受控确定改写。

注意不变式本身不蕴含非平凡动力学——常值/恒等映射即平凡满足。**scope 标注**：本节只给出类型与不变式；$\Psi$ 的具体构造、36 态可达图/吸引子、低带宽（δ 仅 3 值）是否足以支撑自适应，**全部开放**。本版不实现 Ψ、不承诺自累积或预测完备；"记住"与"据记住改变规则"保持分层。

## 6. 机械验证底稿

| 断言 | 结果 |
|---|---|
| ⊕：36² 强规则对在 9 态乘积上全部保 P | PASS（1296/1296） |
| ⊗：3 粒种子经全部词（≤2）在 36 个 B 上两两不同 | PASS（0 反例） |
| Certify n=3 自动单射 | PASS |
| 非置换 B 塌缩种子、必须拒入 | PASS |
| 36/252/216、子群分布 {1:1,2:9,3:8,6:18} | 沿用 v1.0 冻结穷举，无改动 |

纯 stdlib、无 RNG；验证脚本不落盘。

## 7. 边界

本 Formation 只闭合"构件自身语义 + 两构件组合许可的机械判定"。不主张 carrier、re-entry、自写回闭环实现、自累积、自然选择、OEE、L4-complete/L5/L6、$F_M{\to}F_M'$、predictive sufficiency，亦不主张其 negative。不触碰 `.claude/memory-experiment`。物化与运行须另案授权。
