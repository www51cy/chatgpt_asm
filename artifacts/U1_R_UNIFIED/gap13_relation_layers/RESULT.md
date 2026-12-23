# Q-GAP13-4b · 固定归档下一拍关系变化的层次分解（A 实算）

- 角色：A；基线 HEAD：`5e51ad11395298d6ec7eaf6bc531bdb1d82d4566`。
- 脚本：[verify_relation_change_layers.py](verify_relation_change_layers.py)；结果：[relation_layers_result.json](relation_layers_result.json)；校验：[SHA256SUMS](SHA256SUMS)。
- 输入：G1 / formation 冻结归档，SHA256 强制匹配（`4b938e58…`、`8c4f34af…`）。
- 对照：与 Q-GAP13-4 相同：对每个相邻事件 t→t+1，在相同 profile/tick/tape/cursor/credit 与 history=pre_rel 下，仅将 base rows 恢复为 t 的物理 pre_rel（去掉 t 关系合成写入），再喂入同一归档下一 token 与原生 law；这是固定归档局部反事实，无新机器/自然运行。

## 关系差异层次定义

- `full_changed`：关系完整五字段及读/写值集合不同；
- `struct_changed`：忽略读/写值，只比较 `(actor,address,kind,word,read_keys,write_keys)` 集合；
- `slotword_changed`：更粗粒度 `(actor,address,kind,word)` 集合不同；
- `value_only_changed`：完整关系集合不同，但 `struct_changed=false`（仅读/写值变化）。

## 实际结果

| 集合 | 完整改变 | 结构/availability改变 | slotword改变 | 仅值改变 |
|---|---:|---:|---:|---:|
| offered | 176 | 113 | 68 | 63 |
| activated | 161 | 146 | 146 | 15 |
| accepted | 149 | 134 | 134 | 15 |

分 G1/formation：

- G1 offered 58 完整 / 38 结构 / 24 slotword / 20 仅值；
- G1 activated 53 / 46 / 46 / 7；accepted 53 / 46 / 46 / 7；
- formation offered 118 / 75 / 44 / 43；
- formation activated 108 / 100 / 100 / 8；accepted 96 / 88 / 88 / 8。

示例（完整见 JSON `examples` 与 `structural_examples`）：

- G1 unified tick 40882：offered 仅 actual 7 条 vs control 5 条，结构/key差异存在（具体见 JSON）；
- G1 compat tick 40885：activated/accepted 均出现 actual-only 2 条结构差异；
- G1 compat tick 40882/83/84：offered/activated/accepted 存在 2 对仅值差异；
- 全部示例与层次计数由脚本重算。

## 结论与边界

- 在固定归档单步反事实下，上一拍加工结果不仅改变关系的读/写值；多数 activated（146/161）和 accepted（134/149）改变、以及部分 offered（113/176）改变涉及关系集合的结构/availability 或 word/read-write key 集合变化。这比只看“数值变化”更强地支持“加工结果可以改变后继哪些关系被派生/激活/接受”。
- 但这仍来自固定归档、所有上一拍写入整体移除的局部反事实；没有区分具体单关系贡献，也没有证明新规则类型、新机制形成、C1 功能新增、旧功能保持或递归积累；`struct_changed` 的定义本身是工程关系结构键，不是 R5B 功能身份。
- 结果待独立 D 复核；GAP-13 OPEN，冻结 U1/L567/I08、公开入口、GRANT、旧证据不变；零新自然/机器运行。
