# Q-GAP13-5a 固定 64 条三拍链的单关系 / 单字段干预核验（v2）

- 角色：A；v1 基线 HEAD：`ff6bd16b369e5f173929496e65e3e54d4014bc95`（v2 审计修订基于此）；原始 v1 保留在 Git 历史。
- 输入：已提交的 64 条 Q-GAP13-5a 见证 [chain_witness_result.json](../gap13_5a_chain_witnesses/chain_witness_result.json)（JSON/CSV SHA256 强制匹配）以及冻结 G1 / formation 归档（SHA256 强制匹配）。只重放这 64 条记录点名的窗口，不做全归档重扫。
- 脚本：[verify_chain_causal_check.py](verify_chain_causal_check.py)；结果：[causal_check_result.json](causal_check_result.json)；摘要表：[causal_check.csv](causal_check.csv)；校验：[SHA256SUMS](SHA256SUMS)。
- 性质：固定归档反事实分析；零新机器、零新自然运行；待独立 D 复核。v2 采纳/复核 AUD-67—72，收紧 R4 与严格阳性判据，并补充未展开的边界。

## 干预定义（v2 修正）

从每个见证的 t+1 实际前态 `X1` 与 t+1 后态出发，保持 `offered/activated/cost/credit/history/tick/tape/cursor` 固定，只改变合成后的状态，再用同一归档 t+2 token 执行原生 `evolve_history`：

| 臂 | 操作 |
|---|---|
| R0 actual | 实际归档三拍 |
| R1 `remove_d` | 从 t+1 已淘汰冲突后的 accepted 集合仅移除见证关系 d，重算 t+1 合成 |
| R2 `revert_p` | 只把见证写入字段 p 改回 t+1 合成前值，其余 t+1 后态保持实际 |
| R3 `restore_p` | 在 R1 基础上只把 p 恢复为实际写入值 |
| R4 `full_recompose` | 用 `_compose_derived(X1, 全部实际 accepted)` 真正重算 t+1 rows/status，再步进 t+2；不是直接复用实际后态 |

R4 在 64/64 上重算 rows 与实际一致，并由重算态在 t+2 逐字节复现实际 event 与 after digest（修正旧 v1 只从实际后态步进的验收缺口，AUD-69）。R0 回放 64/64 精确；上一轮全写入撤销对照条件 64/64 复现。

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
- 47 条见证字段存在多个 accepted 写入者，17 条只有一个 accepted 写入者；其中实际 `pre != v` 且唯一写入者为 11 条。
- 全部 64 条在 t+2 物理阶段都没有把 p 覆写为其他值（0/64）；t+2 `delta` 包含 p 的恰为实际发生数值改变的 29 条。
- 单独移除 d 后 t+1 rows 改变的有 11 条；这 11 条中 t+2 offered 配对读取消失的也是 11 条。其余 53 条移除 d 后 rows 不变、配对读取保持。
- 严格判据（值改变 + 唯一 accepted 写入者 + 无 t+2 物理覆写 + delta 含 p + 移除 d 改变 rows 且杀配对读取 + 单独回置 p 也杀配对读取 + R3 恢复 p 角色计数与实际一致 + R4 重算和事件精确）与旧最小判据在 64 条上完全一致：均为 11 条，无新增/丢失，`strict_vs_minimal_mismatch=0`（AUD-71 已进入程序门）。
- R2 字段回置在 29/64 上杀掉配对读取，但只有 35/64 的事件与实际完全相同；29 个差异记录包含 11 条单关系可归因记录和 18 条多 accepted 写入者共同供值记录。
- R3 在 64/64 上恢复配对读取角色计数，但完整 t+2 事件只在 62/64 上等于实际；两条差异都是 SEAL（G1/formation 2244）：移除 d 同时改回 S 与 BORN，只恢复 S 不能恢复 BORN 带来的其余事件差异（AUD-68）。
- 后读配对消失不等于见证关系本身消失：11 条单关系记录中，移除 d 后同一 `(actor,address,kind,word)` 关系仍有 10 条出现在 offered 中（其中 4 条仍在 accepted 中），只是读取的字段值变成旧值（AUD-70）。

## 关系特异性的 11 条记录

11 条均满足严格判据：`pre != v`、唯一 accepted 写入者、移除 d 改变 rows、t+2 物理不覆写 p、t+2 `delta` 含 p、移除 d 后 t+2 配对读取消失、单独回置 p 后配对读取消失、R3 恢复 p 后角色计数与原实际一致；实际 t+2 `offered` 配对读取在该 11 条上都还有 accepted 读者。

分布：

- 归档来源：G1 3 条、formation 8 条；归一化去重后 8 种签名、5 个归一化窗口。
- 操作：WRITE 4、NEXT0 4、SEAL 2、HALT 1。
- 字段类别：content 4 条（2 种归一化签名）、control P0 4 条（同一 holdout 窗口的 4 个相邻 t）、control S 3 条（2 种归一化签名：SEAL `1:1` 与 HALT `1:1`）。
- 实际 t+2 的配对 accepted 读者数为 1、2、4、8 不一；10/11 条有读配对 accepted 关系写出实际后态变化，但其中 3 条存在多个 accepted 读者共同写入同一变化字段（两条 SEAL 的 `1:4`，formation holdout 362 的 `0:4`），不能把输出变化唯一归因给单个读者；唯一实际无写出变化的单关系记录是 formation unified 2241 HALT（实际 t+2 `relation_changes=0`）（AUD-72）。
- 两条 content 签名均为后继 accepted 读者把同一字段反向写回：G1/formation compat 6001 t357 字段 `1:9` 在 t+1 1→2、t+2 2→1；G1/formation compat 75633 t4451 字段 `1:56` 在 t+1 2→1、t+2 1→2（AUD-67）。这只是局部两拍反向改写，不是周期、积累或新机制，也不能据此认为 content 比指针控制更接近北极星。
- 实际输出并非全是空操作：content 357 有 1 个 relation change，content 4451 有 3 个，SEAL 2244 有 3 个；holdout 361/362/364/365 各有 1 个 firstfill 与 2--3 个 relation changes；HALT 2241 为 0。所有输出均是固定分支上的局部状态/事件结果，不是功能组织或生产贡献验收。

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

- 上一轮 64 条固定见证中，只有 11 条（8 种归一化模式、5 个窗口）通过严格单关系/单字段判据；53 条分别被写入前同值 no-op（35）或同字段多 accepted 写入者同值冗余（18）排除。关系被接受、发生写入、后继读取相同值三者同时成立，不足以证明该关系具有独立历史贡献。
- 这 11 条是固定归档中较窄的**状态值—历史 delta—后继关系读取/接受**链：中间关系唯一改变字段 p 的值；下一拍物理不覆写 p；t+2 history delta 含 p；t+2 offered 关系读取 `(p,v)` 且其中存在 accepted 读者；移除 d 或只回置 p 都使配对读取消失；恢复 p 则角色出现。它证明了局部值变化与后继关系形成/接受的必要条件关系（固定分支内），但仍不是功能消费、独立消费者、生产贡献、旧 F 能力保持、新 F 组合新增、持久组织、递归或自然演化。
- 配对读取消失不表示关系消失：中间见证关系 d 自身 `(actor,address,kind,word)` 仍在 10/11 offered、4/11 accepted；这是 d 的身份持续性，不是所有后继配对读取者的身份持续性（AUD-77；实际后继配对读者在单 d 移除分支中同字身份仍 offered 的计数见 [集合级组合核验](../gap13_5a_combination_sets/RESULT.md)：11 条中 45/63，同结构键 25/63）。恢复字段不表示完整事件恢复（64/64 角色计数恢复但仅 62/64 事件一致）；accepted 读者写出变化也不能唯一归因（3/11 共享变化字段）。这些边界与未来有效状态闭包/R5B 的 S+Cert_h 要求一致。
- 下一步禁止扩大为四拍/五拍或默认重新扫描。只能从这 11 条（8 归一化签名；2 种 content、P0 控制、S 生命周期）为固定边界，提出具体预注册功能/组合命题或版本化候选，并先经独立 D 准入；在此之前 GAP-13 保持 OPEN，U10 坐标、冻结 U1/L567/I08、公开入口、GRANT、旧证据不变，零新机器/自然运行。
