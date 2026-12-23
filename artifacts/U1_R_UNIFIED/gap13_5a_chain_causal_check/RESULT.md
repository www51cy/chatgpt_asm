# Q-GAP13-5a 固定 64 条三拍链的单关系 / 单字段干预核验

- 角色：A；基线 HEAD：`ad50cd61494a5a7b43b070d67788f1d2891fec36`。
- 输入：已提交的 64 条 Q-GAP13-5a 见证 [chain_witness_result.json](../gap13_5a_chain_witnesses/chain_witness_result.json)（JSON/CSV SHA256 强制匹配）以及冻结 G1 / formation 归档（SHA256 强制匹配）。只重放这 64 条记录点名的窗口，不做全归档重扫。
- 脚本：[verify_chain_causal_check.py](verify_chain_causal_check.py)；结果：[causal_check_result.json](causal_check_result.json)；摘要表：[causal_check.csv](causal_check.csv)；校验：[SHA256SUMS](SHA256SUMS)。
- 性质：固定归档反事实分析；零新机器、零新自然运行；待独立 D 复核。

## 同一固定见证上的干预

从每个见证的 t+1 实际前态 `X1` 与 t+1 后态出发，保持 `offered/activated/cost/credit/history/tick/tape/cursor` 固定，只改变合成后的状态，再用同一归档 t+2 token 执行原生 `evolve_history`：

| 臂 | 操作 |
|---|---|
| R0 actual | 实际归档三拍 |
| R1 `remove_d` | 从 t+1 已淘汰冲突后的 accepted 集合仅移除见证关系 d，重算 t+1 合成 |
| R2 `revert_p` | 只把见证写入字段 p 改回 t+1 合成前值，其余 t+1 后态保持实际 |
| R3 `restore_p` | 在 R1 基础上只把 p 恢复为实际写入值 |
| R4 `full_restore` | 全部实际 accepted 关系，逐步重放 |

R4 在 64/64 上逐字节复现实际 t+2 event 与 after digest；R0 回放 64/64 精确；上一轮全写入撤销对照条件 64/64 复现。

## 实际结果

固定 64 条原始记录归一化后为 47 种签名（归一化仅按窗口/t/actor/address/kind/word/字段/值合并，不代表完整事件字节相同或独立样本）。

未通过单关系隔离的 53 条：

| 类型 | 条数 | 含义 |
|---|---:|---|
| `write_noop_with_other_same_key_writer` | 29 | 写入前值已等于 v，且同字段另有 accepted 写入者 |
| `write_noop_unique_writer` | 6 | 唯一 accepted 写入者，但写入前值已等于 v，关系合成不改变状态 |
| `value_supplied_by_other_accepted_writer` | 18 | 写入前值不等于 v，但同字段至少一个其他 accepted 关系也写 v，移除 d 后状态和 t+2 配对读取都不变 |

合计：

- 29 条见证字段在实际 t+1 合成中发生 `pre → v` 数值改变；35 条实际没有数值改变。
- 47 条见证字段存在多个 accepted 写入者，17 条只有一个 accepted 写入者。
- 字段值改变且唯一写入者的组合中，仍有 6 条为写入前已等于 v 的 no-op；实际 `pre != v` 且唯一写入者为 11 条。
- 全部 64 条在 t+2 物理阶段都没有把 p 覆写为其他值（0/64）；t+2 `delta` 包含 p 的恰为实际发生数值改变的 29 条。
- 单独移除 d 后 t+1 rows 改变的只有 11 条；这 11 条正是 t+2 offered 配对读取消失的 11 条。其余 53 条移除 d 后 rows 不变、配对读取保持。
- 只做字段回置（R2）会杀掉 29/64 的配对读取。这 29 包含 11 条单关系可归因记录和 18 条多 accepted 写入者共同供值的记录；后者不能把值归因于见证关系 d 单独。
- 在 R1 基础上只恢复 p（R3）在 64/64 上恢复配对 offered（以及原有 activated/accepted）读取角色。

## 关系特异性的 11 条记录

11 条均满足：`pre != v`、唯一 accepted 写入者、移除 d 改变 rows、t+2 物理不覆写 p、t+2 `delta` 含 p、移除 d 后 t+2 配对读取消失、字段回置后配对读取消失、恢复 p 后配对读取角色恢复；实际 t+2 `offered` 配对读取在该 11 条上都还有 accepted 读者。

分布：

- 归档来源：G1 3 条、formation 8 条；归一化去重后 8 种签名、5 个归一化窗口。
- 操作：WRITE 4、NEXT0 4、SEAL 2、HALT 1。
- 字段类别：content 4 条（2 种归一化签名）、control P0 4 条（同一 holdout 窗口的 4 个连续/相邻 t）、control S 3 条（2 种归一化签名：SEAL 1:1 与 HALT 1:1）。
- 实际 t+2 的配对 accepted 读者数为 1、2、4、8 不一；10/11 条有读配对 accepted 关系写出实际后态变化，唯一例外是 formation unified 2241 HALT（实际 t+2 `relation_changes=0`）。
- 实际输出并非全是空操作：如 content 357 有 1 个 relation change，content 4451 有 3 个，SEAL 2244 有 3 个；holdout 361/362/364/365 各有 1 个 firstfill 与 2--3 个 relation changes；但 HALT 2241 与 53 条非单关系记录的输出性质须分别对待。

8 种去重签名（完整字段/读者/输出见 JSON/CSV）：

| 归一化窗口 | t | 中间关系 | 字段 | pre→post | 原始记录 |
|---|---:|---|---|---|---|
| `...5985...|compat|6001` | 357 | actor0 addr56 WRITE 0200 | content `1:9` | 1→2 | G1 + formation screen |
| `...75633...|compat|75633` | 4451 | actor1 addr56 WRITE 0212 | content `1:56` | 2→1 | G1 + formation screen |
| `...38081...|compat|38097` | 2244 | actor0 addr88 SEAL 1100 | control S `1:1` | 1→2 | G1 + formation screen |
| `...38081...|unified|38097` | 2241 | actor1 addr28 HALT 1210 | control S `1:1` | 2→3 | formation screen |
| `...5985...|compat|6137` | 361 | actor0 addr60 NEXT0 1000 | control P0 `0:2` | 1→2 | formation holdout |
| `...5985...|compat|6137` | 362 | actor0 addr60 NEXT0 1000 | control P0 `0:2` | 2→3 | formation holdout |
| `...5985...|compat|6137` | 364 | actor0 addr60 NEXT0 1000 | control P0 `0:2` | 4→5 | formation holdout |
| `...5985...|compat|6137` | 365 | actor0 addr60 NEXT0 1000 | control P0 `0:2` | 5→6 | formation holdout |

## 结论与边界

- 上一轮 64 条固定见证中，只有 11 条（8 种归一化模式、5 个窗口）在“只移除该中间 accepted 关系、保持 offered/激活/费用/history/tape 固定”的单关系干预下改变 t+1 状态并使 t+2 配对读取消失；另 53 条分别是写入前同值 no-op（35）或多 accepted 写入者同值共同提供（18），不能把剩余读取归因于见证关系 d 的写入。
- 这 11 条是固定归档中较窄的**状态值—历史 delta—后继关系读取/接受**链：中间关系唯一改变字段 p 的值；下一拍物理不覆写 p；t+2 history delta 含 p；t+2 offered 关系读取 `(p,v)` 且其中存在 accepted 读者；移除 d 或只回置 p 都使该配对读取消失；恢复 p 则角色出现。它证明了值变化与后继关系形成/接受的局部必要条件关系（固定分支内）。
- 但“关系读取”仍只是 derive 的读足迹/激活输入，不是功能消费、独立消费者或生产贡献；t+2 accepted 读者写出变化只证明局部写出结果，不证明旧 F 能力保持、新 F 组合新增、持久组织、递归或自然演化。11 条也不是 11 个独立机制：content 只有 2 种签名，P0 4 条同窗口，S 3 条跨 2 种签名且归一化后含跨归档重复。
- 结果仅覆盖固定 64 条见证的预置单步反事实，不外推为对全部三拍组、接触器/单关系物理律、未观察路径或任何自然谱系的陈述；费用/信用等其余状态按实际后态固定，移除 d 不是“d 从未 offered”的完整重算。
- 下一步禁止扩大为四拍/五拍或默认重新扫描。只能从这 11 条（优先 2 种 content 签名与 HALT/SEAL 控制对照分开）提出具体预注册功能/组合命题或版本化候选，并先经独立 D 准入；在此之前 GAP-13 保持 OPEN，U10 坐标、冻结 U1/L567/I08、公开入口、GRANT、旧证据不变，零新机器/自然运行。
