# Q-GAP13-4 · 固定归档：上一拍加工结果对下一拍关系形成/激活的影响（A 实算）

- 角色：A；基线 HEAD：`ff6819c7e34a3ad367595d2c229163a78df6e4c1`。
- 脚本：[verify_next_relation_effect.py](verify_next_relation_effect.py)；结果：[next_relation_effect_result.json](next_relation_effect_result.json)；校验：[SHA256SUMS](SHA256SUMS)。
- 输入：冻结 G1 `world.jsonl.gz` 与 formation `formation_integration_world.jsonl.gz`，SHA256 强制匹配；G1/formation 各自使用原生加工律分开统计；零新机器/自然运行。

## 对照定义

对每个窗口内的相邻事件 \(t\to t+1\)：

- 实际臂：按归档逐拍重放，校验 event 字段和 `after` 摘要；取实际 \(t+1\) 原生事件。
- 对照臂：保持 \(t\) 后的 profile、tick、tape、cursor、credit、history=pre_rel 不变，只把 base rows 置回 \(t\) 的物理 pre_rel \(X_t\)（撤销 \(t\) 经关系合成产生的写入效果），再喂入同一个归档 \(t+1\) token 与同一原生加工律，观察 \(t+1\) 的 offered/activated/accepted 关系集合及生产字段。
- 该对照是单步固定归档局部反事实，不是新机器轨迹，不改变冻结源码/公开入口。

## 实际结果

| 项目 | G1 | formation | 合计 |
|---|---:|---:|---:|
| 窗口 | 40 | 80 | 120 |
| 相邻事件对 | 280 | 520 | 800 |
| next offered 关系集合改变 | 58 | 118 | 176 |
| next activated 关系集合改变 | 53 | 108 | 161 |
| next accepted 关系集合改变 | 53 | 96 | 149 |
| next relation_changes 改变 | 46 | 80 | 126 |
| next firstfill 改变 | 5 | 9 | 14 |
| next allocation 改变 | 2 | 0 | 2 |
| next seal 改变 | 2 | 1 | 3 |

- `outcome = PRIOR_COMPOSITION_RESULT_CHANGES_NEXT_RELATION_SETS`。
- 176 个改变事件完整摘要（窗口、tick、实际/对照关系集合差异计数与字段）见结果 JSON 的 `changed_events`。
- 结论：在固定归档的同一归档输入/同一原生律下，撤销上一拍关系合成写入会改变下一拍的 offered/activated/accepted 关系集合（176/800 offered 改变，161/800 activated 改变），说明上一拍加工结果确实是后继关系形成/激活的局部形成条件之一。

## 边界

- 该结果只证明固定归档单步“上一拍加工结果→下一拍关系集合”的局部条件依赖；不等同于持久组织形成、C1 组合新增、功能保持或自然演化证据。
- 对照同时撤除了所有上一拍关系写入并保持 history=pre_rel，没有分离单一关系或资源/Q 各臂的完整贡献；不是完整整机因果证书。
- 不将 176/800 数量解释为独立机制数或比例效应；存在窗口重叠/统一状态复用，只按归档事件对计。
- 不继续扩大同类窗口搜索；不改变冲突规则/显式组织 ID/冻结物理。GAP-13 OPEN，结果待独立 D 复核；下一方向须预先定义可行为核验的“关系形成条件/后继消费”命题并预注册。


## 2026-12-23 v2 修订：生产差异与首填见证

- 结果 JSON schema 升为 `gap13-next-relation-effect-v2`；`diffs` 现在保存 `firstfill/relation_changes/allocation/seal/released/status` 的实际与对照完整值，`control_error=0`、`control_errors=[]` 显式记录并在非零时失败。
- `firstfill_witnesses` 保存全部 14 条首填改变事件完整局部见证（G1 5、formation 9；actual-only 9、control-only 3、值不同 2），细节见 [FIRSTFILL_WITNESSES.md](FIRSTFILL_WITNESSES.md)。
- 原有 800 对、176 offered/161 activated/149 accepted/14 firstfill 等统计不变；仍为固定归档单步局部证据，非机制形成/旧功能保持/持久组织/自然证据。结果待独立 D 复核；冻结基座与公开入口不变。
