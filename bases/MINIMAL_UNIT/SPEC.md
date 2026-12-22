# BR-W 最小记忆构件 · 工程规格 v0.1

**类型**：engineering-only（独立可复用构件）
**日期**：2026-10-05
**容器**：`urd_lab/brw/`（原 `BR-W/` 已改名，使包可 import）

## 1. 目的

把 D282 L4-B 线的 **BR-W（Branching-Witness live-divergence）结构谓词**实现为一个独立、零依赖、逐位可复现的记忆构件。

**只做工程**：本件是设计层结构对象的代码化，不携带、不主张任何科学结论。

### 来源与 provenance

- 结构来源：`.claude/agent-memory/project_d282_l4_frontier_formation.md` §145–149（D282 设计/枚举层记录）
- 主见证参数：W_ms* — n=3、r(2)={0,1}、r(0)=r(1)={2}、Φ=0010（h∧¬o）、h0=1、k=2

### 禁止主张（scope 红线）

本件的任何输出不得读作：

- carrier 存在 / identity-bearing memory 的证据
- G→H re-entry / actual re-entry
- 反复写回闭环（R-C / RF-C）成立
- cumulative improvement / 自然选择 / OEE
- L4-complete / L5 / L6 / F_M→F_M′
- predictive sufficiency
- 对上述任一项的 negative（"未实现/未检出"均限于本构件范围）

## 2. 形式定义

### 2.1 基底（branching substrate）

有限状态集 S 与后继映射 r: S → 2^S。正概率转移 = r 中的成员。

- **Q_W（读出位点）**：{x ∈ S : |r_W(x)| ≥ 2}，即有两个活后继的分叉点。
- **活路径**：路径上每一步的状态均非终止（后继集非空）。

### 2.2 BR-W 谓词

存在两条正概率路径 P^A、P^B，满足：

1. 自同一起点出发，前位在**真实分支点**（状态 ∈ Q_W）处分歧；
2. 末位 outcome 相同；
3. 分歧后两路径均未终止；
4. 两路径在 k 步内再次到达同一读出位点（汇合）；
5. 两路径诱导的历史终态 h 在汇合点可分辨（不同）。

此谓词机械排除"只记最后事件"的伪多步记忆。

### 2.3 历史更新规则 Φ

h_{t+1} = Φ(h_t, o_t)，h ∈ H、o ∈ {0,1}。

v0.1 实现四种可换模式：

| 模式 | 规则 | 语义 |
|---|---|---|
| and_latch（主） | h′ = h ∧ ¬o | 锁存：见过 o=1 即清零保持 |
| latch | h′ = h ∨ o | 标记：是否发生过 |
| counter | h′ = h + o（带上界） | 计数 |
| toggle | h′ = h ⊕ o | 奇偶/相位 |

### 2.4 主见证（canonical）

- S = {0,1,2}；r(2)={0,1}、r(0)={2}、r(1)={2}
- 路径对：2→0→2 与 2→1→2，outcome 串 (0,0) / (1,0)
- 末位相同（0）、首位真实分歧、k=2 汇合于 Q_W={2}
- Φ = h∧¬o、h0=1 ⇒ h 终态 1 / 0，可分辨

## 3. 边界事实（机械测试已演示）

- **B-box 下 n=2 = 0 见证**：11 个 n=2 基底通过 A1（密度≤.5）＋N1'（无孤立点），但全部无 BR-W；最小成本为 **n=3 状态、k=2 步窗口**。
- **该结论是 B-box 相对的，不是纯图论不可能**：放宽密度约束（s_bar=1.0、保留无孤立点）后，n=2 出现 **40 个**见证对。工程含义：稀疏（边密度≤.5）基底在 3 状态以下存不住多步历史；更密的图可以。
- 构件只保证"存住并可分辨读出一次"；不提供自循环写回、自累积、预测完备。

## 4. 工程约束

- 纯 Python 标准库；**无 RNG**（枚举/确定性路径），逐位可复现
- 不 import 被研究世界或任何项目模块
- 资产全部在本容器内；不写 `/tmp`
- 独立复核器零导入，证据脚本与报告同容器（`audit_evidence/`）

## 5. 验收（v0.1）

1. 主见证的 BR-W 谓词五项全部机械判定为真
2. 两种 Φ 终态可在汇合点分辨
3. B-box 下 n=2 = 0 见证；放宽密度后 n=2 可正（40 对），见 §3
4. n=3 穷举与 D282 记录一致：61 legal 基底、610 叉积、374 见证
5. 独立零导入复核器全部 MATCH
6. MANIFEST 登记各产物 sha256

## 6. 目录

```
brw/                       项目根（独立包，不挂 urd_lab 命名空间）
├── SPEC.md                本件
├── MANIFEST.md            产物 sha 与结论
├── brw/                   可导入 Python 包
│   ├── __init__.py        公共 API 面
│   ├── substrate.py       图宇宙与路径枚举
│   ├── history.py         Φ 更新规则
│   └── witness.py         BR-W 谓词判定（原 brw.py 改名，避包名撞车）
├── tests/
│   └── test_brw.py        机械测试
├── docs/                  （预留文档位）
└── audit_evidence/
    └── independent_check.py / _output.txt
```

**调用方式**：把项目根加入路径后直接 import：

```python
import sys
sys.path.insert(0, "<...>/urd_lab/brw")
import brw
brw.primary_witness()
brw.campaign()
```

命令行枚举：`python -m brw.witness`（相对导入，须以模块方式运行）。
