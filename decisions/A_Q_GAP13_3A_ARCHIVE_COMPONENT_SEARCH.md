# A · Q-GAP13-3a 固定归档组件组合搜索及结构缺口

- 角色：A；基线 HEAD：`660c2bd64ec45540a96485637ade24101a93720f`。
- 对象：按 Q-GAP13-3 规范，在现有 U1-R 固定 G1/formation 归档中直接搜索两 actor-slot 组件组合；零新机器/自然运行。
- 实际结果：脚本 `artifacts/U1_R_UNIFIED/gap13_composition_l3/verify_archive_component_search.py`，920 事件精确重放；92 个两 actor 事件/组件对；K/Y 联合独有元素均 0；两单组件效果均保留 89，至少丢失一侧 3；status 同时异于两单侧 0；结果 `NO_JOINT_ONLY_K_Y_IN_ARCHIVED_TWO_ACTOR_EVENTS`。
- 结构事实：事件关系字典只有 `actor,address,kind,reads,word,writes`，无持久 relation/组件 ID；状态 `image` 仅 `base,history,schema`；关系为每拍临时推导，无持久关系网络。L2/L3“新组织 C 由机器历史形成并再入”在现有归档对象模型中无直接对象可核。
- 裁决：Q-GAP13-3a 作为固定归档有限阴性边界保留，不扩大同一搜索、不改效果定义追阳性、不将阴性外推其他组织定义/合成律。GAP-13 保持 OPEN；下一候选须先明确可持久的组织/组合表示与匹配对照（版本化候选）并预注册，经独立 D 准入前不执行新阶段计算。冻结 U1/L567/I08、公开入口、GRANT/旧证据不变；无新机器/自然运行；本结果为 A 实算，待独立 D 复核。


## 2026-12-23 AUD-22—AUD-28 修正

见 [A_Q_GAP13_3A_CORRECTION_AND_NEXT_GATE.md](A_Q_GAP13_3A_CORRECTION_AND_NEXT_GATE.md)：元素级 K/Y 并集检验不等于 C1 功能新增性；无持久组织 ID 不等于无隐含组织；3 个损失事件完整见证已归档；`-O` guard 已加；结果状态为 A 实算待独立 D，不继续扩同类搜索。
