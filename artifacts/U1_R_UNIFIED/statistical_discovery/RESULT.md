# Q-GAP13-6 · 从冻结归档生成 CSV 统计数据集与关系规律摘要（A 实算）

- 角色：A；基线 HEAD：`3898033c9c70b12c40e540d6f6eee356f2a96d87`。
- 目的：让 CSV 回到“统计数据、寻找规律”的工具初衷；从冻结 G1/formation 归档的 920 个事件生成扁平分析表，用于发现关系类型、接受率、profile 差异及回访模式。不是运行时物理，不是因果证明，不是新机器/自然运行。
- 脚本：[build_csv_views.py](build_csv_views.py)
- 数据：
  - [event_features.csv](event_features.csv)（920 行事件特征）；
  - [relation_features.csv](relation_features.csv)（3,544 行事件-关系并集特征）；
  - [summary.json](summary.json)（统计汇总）；[SHA256SUMS](SHA256SUMS)。
- 输入 gzip SHA256 强制匹配：G1 `4b938e58…`，formation `8c4f34af…`；generation uses frozen archives only.

## 主要统计规律（描述性，非因果）

- 920 事件 = G1 320 + formation 300? 更正见 summary：G1 320、formation 600；120 窗口。
- 事件接受数：accepted>0 仅 219/920（23.8%；G1 71/320，formation 148/600）；accepted=0 为 701/920。事件接受数分布见 `summary.json`。
- 首填事件：58/920（G1 19、formation 39）；relation_changes>0：202/920。
- 关系类型 offered→activated→accepted（按事件-关系并集计数）：
  - READ：1022 → 746 → 345；
  - LOAD：513 → 392 → 121；
  - WRITE：517 → 344 → 280；
  - HALT：314 → 277 → 190；
  - NEXT0：172 → 103 → 25；
  - SET0：123 → 123 → 46；
  - ZERO0：93 → 53 → 11；
  - ALLOC：752 → 30 → 6；
  - SEAL：38 → 4 → 4。
- profile 差异：compat accepted 以 READ 268、WRITE 163、LOAD 95、HALT 60 为主；unified accepted 以 HALT 130、WRITE 117、READ 77、LOAD 26 为主，并出现 ALLOC 6、ZERO0 11 等；不能把两 profile 简单合并成同一统计分布。
- 同窗口后续 offered 关系对早先 accepted 写入字段键的重访（**只是 read-key 重叠，不是值血缘或功能消费**）：141/920 事件存在至少一条，合计 497 条事件级链接（G1 154，formation 343）。

## 边界与用途

- 这些是固定归档的**描述性统计**，服从窗口结构、profile、law 和复用关系；不能据此推断因果、一般化概率、新机制、组合新增性或自然演化。
- CSV 现作为可统计数据集输出；原始 JSONL/归档仍是权威事实入口；任何候选/因果命题仍须匹配对照、版本化和独立 D 准入。
- 规律提示后续构造研究可重点理解：为什么 ALLOC/SEAL 在 offered 中多而在 accepted 中极低；为何 accepted 主要集中在 READ/WRITE/HALT/LOAD；同窗口 read-key 重访的时间间隔和实际值血缘如何；这些均只是待验证假设，不是结论。
