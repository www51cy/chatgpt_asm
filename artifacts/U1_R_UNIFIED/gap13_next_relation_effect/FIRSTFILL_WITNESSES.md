# Q-GAP13-4 · 14 个首填改变事件的完整见证摘要

- 角色：A；基线 HEAD：`e5a1583137baf67ade020aad47905529fcf2cad8`。
- 脚本与结果：`verify_next_relation_effect.py`、`next_relation_effect_result.json`（schema v2）。
- 14 条 `firstfill_witnesses` 均由固定归档相邻事件对产生：`previous_accepted`、`previous_relation_changes`、`next_actual_firstfill`、`next_control_firstfill`、下一拍 offered/activated/accepted/status/relation_changes/allocation/seal/released 的实际/对照差异均逐项保存。
- 分布：G1 5 条、formation 9 条；其中 actual-only 9 条、control-only 3 条、两臂首填值不同 2 条。包含两类典型值变化：
  - 槽 0 地址 29 值 0 只在 actual（或只在 control）出现；
  - 槽 1 地址 0 值 2 与值 0 的 actual/control 差异（tick 354→355）。
- 这些是固定归档的单步局部见证，存在窗口/归档复用，不是 14 个独立自然机制；每条的完整 accepted/relation_changes 长度、精确前后态摘要与差异键见结果 JSON。
- 下一步若研究因果链，必须从这 14 条固定集合选完整见证并另行预注册；不得把这 14 条直接称为新机制形成、旧功能保持或持久组织，也不扩大搜索范围。结果待独立 D 复核。
