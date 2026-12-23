# A · Q-GAP13-4 AUD-34—AUD-37 修正与 14 首填见证归档

- 角色：A；基线 HEAD：`e5a1583137baf67ade020aad47905529fcf2cad8`。
- 边界：固定 G1/formation 归档，零新自然/机器运行；不改冻结基座/公开入口/GRANT/旧证据。

## 修正

- AUD-34：关系变化仍只是关系记录集合差异，不区分值、出现/消失、依赖结构和新机制；结果保留原始差异，不扩大解释。
- AUD-35：脚本已改为对所有 `status/firstfill/relation_changes/allocation/seal/released` 保存实际/对照完整值及差异字段；`changed_events` 不再只保存关系差异。
- AUD-36：新增显式 `control_error=0`、`control_errors=[]` 与非零即失败；重跑无对照错误。
- AUD-37：本轮仍为 A 探索性固定归档实算，具体预注册和独立 D 审批链未闭合，结果待独立 D 复核。

## 14 首填见证

结果 `next_relation_effect_result.json` 的 `firstfill_witnesses` 保存 14 条首填改变的完整局部见证（上一拍 accepted/relation_changes、下一拍 actual/control 全生产差异、关系集合差异及摘要；distribution G1 5、formation 9；actual-only 9、control-only 3、值不同 2）。见 `artifacts/U1_R_UNIFIED/gap13_next_relation_effect/FIRSTFILL_WITNESSES.md`。

## 裁决

- 保留 Q-GAP13-4 原有有限结论：上一拍加工结果可改变下一拍关系集合；不升级为新机制形成、旧功能保持、持久组织或递归积累。
- 下一步只围绕这 14 条固定见证选择因果链，不扩大搜索、不改合成律、不增加组织 ID；任何新因果链/干预研究须重新预注册并经独立 D 准入。GAP-13 OPEN；冻结基座不变，零新自然运行。
