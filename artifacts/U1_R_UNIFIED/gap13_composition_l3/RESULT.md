# Q-GAP13-3a · 固定归档两 actor 组件组合搜索（A 实算）

- 角色：A（科研经理）；运行基线 HEAD：`660c2bd64ec45540a96485637ade24101a93720f`。
- 规范：[A_GAP13_3_COMPOSITION_SPEC.md](../../decisions/A_GAP13_3_COMPOSITION_SPEC.md)；输入 gzip SHA256 强制匹配；零新机器/自然运行。
- 脚本：[verify_archive_component_search.py](verify_archive_component_search.py)；结果：[component_search_result.json](component_search_result.json)。
- 有限搜索定义（不冒充全称定义）：
  - 组件 \(m_A,m_B\)：固定归档某事件 `activated` 关系中两个不同 actor 槽的实际关系集；
  - 组合关系 \(r\)：冻结同一 snapshot 的 `_compose_derived`（formation 沿用 `_formation_permit`）；
  - K：对象字段改变集合 `(j,k,new_value)`；Y：首填、allocation、seal、released 事件集合；D：status。
  - C1 严格联合新增性：存在属于联合 K/Y 而不属于任一组件单独 K/Y 的元素；C2 旧能力保持：两组件单独 K/Y 均包含于联合 K/Y。

## 实际结果

- 120 窗口、920 事件重放逐条校验 `before/after`；
- `activated` 含两个 actor 的事件：92（G1 26、formation 66）；没有三 actor 事件；
- 92 个 actor-component 对检查：
  - 联合独有 K 元素：0；
  - 联合独有 Y 元素：0；
  - 两单组件 K/Y 均被联合保留：89；
  - 至少丢失一侧单组件效果：3（G1 1、formation 2）；
  - status 同时不同于两侧单组件的事件：0。
- 结论：`NO_JOINT_ONLY_K_Y_IN_ARCHIVED_TWO_ACTOR_EVENTS`。在该固定归档/actor-component 定义下没有 C1 候选，因此 C3 再入性/因果证书没有可进入的阳性候选；只有 3 个组合损失事件。
- 结构性限制：归档事件的关系记录键仅为 `actor,address,kind,reads,word,writes`，无持久 relation ID/组件/组织身份；后继状态 `image` 仅存 `base,history,schema`，没有跨拍持久的组合组织对象。`relations.py` 声明关系为临时推导、无持久关系网络。因此 L2/L3 的“新组织 C 被机器历史形成并再次参与组合”不能仅凭现有归档记录直接成立；这是当前表示的结构缺口。

## 边界

本结果是固定归档、两个 actor 槽组件、当前合成语义和 K/Y/D 定义下的有限搜索阴性；不证明其他组件划分、任意组织定义、其他合成律或版本化候选不可能。GAP-13 保持 OPEN；下一候选须先给出可复核的组织表示和组合关系，不再重复同一搜索/扩大窗口；零新机器/自然运行、冻结基座/公开入口/GRANT 不变。待独立 D 复核。
