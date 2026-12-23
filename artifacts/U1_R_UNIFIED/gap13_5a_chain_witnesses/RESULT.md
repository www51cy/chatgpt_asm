# Q-GAP13-5a · 固定归档三拍链见证：上一拍加工结果→下一拍接受关系结构→再下一拍读取其写入值

- 角色：A；基线 HEAD：`7f8d8790c1650dc651a915225cb4670b19e426a1`。
- 脚本：[verify_chain_witnesses.py](verify_chain_witnesses.py)；结果：[chain_witness_result.json](chain_witness_result.json)；表：[chain_witnesses.csv](chain_witnesses.csv)；校验：[SHA256SUMS](SHA256SUMS)。
- 输入：冻结 G1/formation 归档，SHA256 强制匹配；零新机器/自然运行。
- 脚本对 actual 臂逐拍校验 `after` 摘要及完整原生 event；control 臂保留同一 `history=X`/profile/tick/tape/cursor/credit，仅将 t 后 base rows 恢复为 t 的物理 `pre_rel`，再用同一归档 token 执行 t+1、t+2。

## 条件

在连续三拍 t→t+1→t+2 中寻找：

1. actual 与 control 在 t+1 的 accepted 关系结构键集合不同（结构键=`actor,address,kind,word,read_keys,write_keys`）；
2. actual t+1 有一条单侧仅 actual 接受的关系 r，写字段值 p；
3. actual t+2 的 offered 关系读取该 p，而 control t+2 的 offered 没有读取该 p；
4. 另记录该 p 是否仅 actual 的 activated/accepted 关系读取（而非 control 相应角色）。

## 实际结果

- 检查 680 个固定归档连续三拍组（G1 240、formation 440）；
- `accepted_struct_diff_events`：115（G1 38、formation 77）；
- `offered_only_witnesses`：64（G1 17、formation 47）；
- `activated_only_witnesses`：52（G1 13、formation 39）；
- `accepted_only_witnesses`：47（G1 13、formation 34）；
- 全部 64 条事件级链见证写入 CSV/JSON。

示例（完整见 CSV/JSON）：

| label | 窗口 | t | 下一拍 | 后续拍 | 关系 | 写入 |
|---|---|---:|---:|---:|---|---|
| G1 | compat/694977 | 40884 | 40885 | 40886 | actor1 addr52 READ 0110 | `1:4=0` |
| G1 | compat/6001 | 355 | 356 | 357 | actor0 addr48 READ 0100 | `0:4=1` |
| G1 | compat/6001 | 356 | 357 | 358 | actor0 addr56 WRITE 0200 | `1:9=1` |

CSV 每行记录 label、窗口、t、next_tick、later_tick、actor、address、kind、word、write_field、write_value、later_roles。

## 结论与边界

- 在固定归档和上述全写入撤销对照下，存在前缀加工结果改变下一拍**结构不同的 accepted 关系**，并由该接受关系写入的值在再下一拍只被 actual（非 control）关系读取的局部三拍链；在 64/680 个三拍组中至少有一个这样的 offered 读取链，其中 47 个链的该值还被 actual-only accepted 关系读取。
- 这是 Q-GAP13-5 的一个有限预备线索：历史加工结果可进入后继 accepted 关系结构→后继读取值，而非只改变字段数值或并列统计。
- 但它仍不是完整因果证书或新机制证据：对照同时撤除 t 全部 accepted 写入，未隔离单关系贡献；读取值不等于功能消费，未证明旧 F 能力保持、组合新增性、持久组织、递归积累或自然演化；`accepted_only` 也只是 read 集合差异，不是生产贡献。
- 结果仍为 A 探索性固定归档实算，待独立 D 复核；不改冻结 U1/L567/I08、公开入口、GRANT、旧证据；不启动新机器/自然运行；不继续默认扩大同类链扫描，下一步须把它用作具体版本化/数学命题的输入并先预注册、D 准入。
