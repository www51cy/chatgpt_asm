# Q-GAP13-3a · 固定归档两 actor 组件的元素级组合搜索结果（A 实算，范围修正）

- 角色：A；基线 HEAD：`660c2bd64ec45540a96485637ade24101a93720f`。
- 规范：[A_GAP13_3_COMPOSITION_SPEC.md](../../decisions/A_GAP13_3_COMPOSITION_SPEC.md)；输入 gzip SHA256 强制匹配；零新机器/自然运行。
- 脚本：[verify_archive_component_search.py](verify_archive_component_search.py)（`__debug__` guard 已加）；结果：[component_search_result.json](component_search_result.json)。
- 有限口径：组件为固定归档事件中两个 actor 槽的实际 `activated` 关系集；组合关系为冻结 `_compose_derived`（formation 同 permit）；K 为字段变化 `(j,k,new_value)`，Y 为 `firstfill/allocation/seal/released`，D 为 status。**结果只测“联合 K/Y 集合是否出现单个组件集合之外的单个元素”**，不测 C1 的整体功能新增性。

## 实际结果

- 920 事件重放精确，120 窗口；92 个两 actor 事件（G1 26、formation 66）；无三 actor 事件。
- 92 对组件：联合独有 K 元素 0，联合独有 Y 元素 0；两单组件 K/Y 均包含于联合者 89；至少丢失一侧元素 3；status 同时异于两单侧 0。
- `outcome=NO_JOINT_ONLY_K_Y_ELEMENT_ELEMENTWISE_ONLY`，`functional_c1_tested=false`。
- 3 个损失事件完整见证已写入结果 JSON 的 `loss_witnesses`：
  - G1 tick 2246（actors 0,1）：两侧单臂均 COMMIT，联合 COMMIT，但冲突 `[[2,6]]` 使 allocation slot2 及若干父/状态/地址字段效果丢失；两单臂效果集合非联合子集。
  - formation tick 2246（actors 0,1）：同 tick 的相同冲突模式。
  - formation tick 2242（actors 0,1）：冲突 `[[0,4],[1,9],[2,6]]`，丢失 allocation slot2 及多组字段；联合接受项只剩 actor1 的 HALT/READ/NEXT0 等。
  这些损失不是新的增量机制，而是冲突/互斥导致已有单臂效果被筛除的固定归档局部对照；完整单臂/联合集合、冲突键、接受关系与缺失元素见 JSON。

## AUD-22—AUD-28 修正与边界

- AUD-22：元素级差集为空不等于整体功能新增性为空；`2^` 级组合功能可在无联合独有元素时成立。结果不得用于否定 C1 功能新增性。
- AUD-23：无持久 relation/组织 ID 是当前归档表示事实，不等于不存在由材料、状态与后继消费构成的隐含组织；不得据此要求先增加显式组织 ID。
- AUD-24：89 个“保持”仅为当拍元素集合包含，不是完整旧功能保持。
- AUD-25：单组件对照只做同一 `X` 上 `_compose_derived` 局部合成；未完整重算资源、信用、后继状态和消费，不是整机因果证书。
- AUD-26：脚本已加 `if not __debug__: raise RuntimeError(...)`，防止 `-O` 跳过断言；修正后固定归档脚本已重跑，原统计计数不变，新增了解决 false 的 guard 记录。
- AUD-27：3 个损失事件已补完整见证，供后续提取组合律约束。
- AUD-28：具体搜索未走独立预注册/独立 D 准入；结果仍为 A 实算待独立 D 复核，不升级为正式科研结论。

## 补充勘误（AUD-29/30/32/33）

2246 的 G1 与 formation 两条见证在局部效果、冲突和 accepted 上完全相同，属于同一局部冲突模式（共三条归档出现、两种模式），不能算三个独立机制反例。2246 的 `[2,6]` 是 slot2 PARENT 所有权字段的跨请求冲突；单臂合法/联合冲突属于资源/所有权竞争，不直接证明基础组合律错误。`RESULT.md` 的原“没有重做原计算”已更正为重跑后统计不变；修正裁决中的残缺路径已在当前文档/裁决中使用完整路径 `artifacts/U1_R_UNIFIED/gap13_composition_l3/component_search_result.json`。

## 边界与下一步

结果仅限固定归档、两个 actor 槽、当前 `_compose_derived` 和元素级 K/Y 口径；不证明其他组件划分、其他合成律或隐含组织不可能。暂停继续寻找联合独有字段、暂不增加显式组织 ID；下一步应研究“加工结果如何形成后继加工关系及其条件”，并先给出可行为核验的组织/组合表示和具体预注册，待独立 D 准入后再执行。GAP-13 OPEN，冻结 U1/L567/I08、公开入口、GRANT、旧证据不变，零新机器/自然运行。
