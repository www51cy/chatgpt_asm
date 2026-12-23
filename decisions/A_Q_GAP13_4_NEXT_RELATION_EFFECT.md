# A · Q-GAP13-3a 文档勘误与 Q-GAP13-4 固定归档下一关系效应

- 角色：A；基线 HEAD：`ff6819c7e34a3ad367595d2c229163a78df6e4c1`。
- 边界：固定归档重放+单步反事实；零新自然/机器运行，冻结 U1/L567/I08、公开入口、GRANT、旧证据不变。

## 前轮 AUD-29/30/32/33 收口

- 确认 2246 的 G1 与 formation 两个见证的局部效果/冲突/accepted 完全相同，属于同一局部冲突模式；三条损失见证应理解为两模式/三次归档出现，不是三个独立机制反例。
- 确认 2246 冲突键 `[2,6]` 是 slot2 的 PARENT 所有权字段，单臂合法、联合同快照不同父句柄冲突；这是资源/所有权竞争，不直接判基础组合律错误，不授权改冲突规则。
- 修正 `RESULT.md` 中“没有重做原计算”为“重跑修正后的固定归档脚本，原统计不变”；修正修正裁决中的残缺路径为完整 `artifacts/U1_R_UNIFIED/gap13_composition_l3/component_search_result.json`。

## Q-GAP13-4 执行与结果

按脚本 `artifacts/U1_R_UNIFIED/gap13_next_relation_effect/verify_next_relation_effect.py`，在固定 G1/formation 归档 120 窗口、800 个相邻事件对中，以“保留 history=pre_rel/资源/profile/tick/tape/cursor，仅将 base rows 恢复为 t 的 pre_rel 从而去掉上一拍关系合成写入”为对照，再执行同一归档下一 token：

- next offered 关系集合改变 176/800（G1 58/280，formation 118/520）；
- next activated 改变 161/800；accepted 149/800；relation_changes 126/800；firstfill 14/800；allocation 2/800；seal 3/800；
- outcome `PRIOR_COMPOSITION_RESULT_CHANGES_NEXT_RELATION_SETS`；176 个改变事件摘要已归档。

## 裁决

- 该结果是固定归档的**局部形成条件证据**：上一拍加工结果确实能改变下一拍关系派生/激活/接受集合，支持把研究方向从静态写入并集转向“加工结果→后继关系形成条件”。
- 仅限单步、同归档 token、同 law；不能升级为 C1 整体功能新增性、旧功能保持、持久组织、递归积累或自然演化。对照撤除全部上一拍关系写入，未分离单关系/资源预算完整贡献，不是整机因果证书。
- GAP-13 OPEN；结果待独立 D 复核。下一阶段需定义可行为核验的“哪个后继关系/消费改变”预注册，先 D 准入再执行；不重复扩大同类搜索，不改冲突规则/组织 ID/冻结基座，零新机器/自然运行。


## 2026-12-23 v2 witnesses

见 [A_Q_GAP13_4_WITNESS_COLLECTION.md](A_Q_GAP13_4_WITNESS_COLLECTION.md)：已补齐生产字段逐事件差异、显式零 control_error 与 14 条首填见证；仍为 A 固定归档实算待独立 D，不扩大解释。
