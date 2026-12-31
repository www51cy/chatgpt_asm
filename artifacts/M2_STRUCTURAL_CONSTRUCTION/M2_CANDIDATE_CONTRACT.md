# M2-C 候选合同：M2-IFM 独立公共输出消费 / 空白形成 / 同机 U1-R 继承原型

- 日期：2026-12-31
- 角色：Codex/C（候选实现、契约与测试）；B 数学/结构约束见 [M2_INDEPENDENT_OUTPUT_CONSUMPTION_AND_NOVEL_UNIT_FORMATION.md](../../mathematics/M2_INDEPENDENT_OUTPUT_CONSUMPTION_AND_NOVEL_UNIT_FORMATION.md)
- 输入提交：`62208761cb4668af43d4bfff36231bc89b0a2cdf`
- 状态：M2 第一版固定合法原型；待独立 D 审计与 A 裁决；非自然运行/准入

## 1. 候选身份与继承

- 候选 ID：`M2-IFM-v1`；法则 `M2-ORDER-PUBLIC-OUTPUT-FORMATION-v1`
- 源码：`artifacts/M2_STRUCTURAL_CONSTRUCTION/m2_candidate.py`
- 评估：`artifacts/M2_STRUCTURAL_CONSTRUCTION/evaluate_m2_candidate.py`
- 测试：`artifacts/M2_STRUCTURAL_CONSTRUCTION/test_m2_candidate.py`（6/6通过）
- 结果：`artifacts/M2_STRUCTURAL_CONSTRUCTION/m2_capability_result.json`
- **同候选 U1-R 继承**：`M2World.step` 对完整冻结 `u1r.state.HistoryWorld` 先执行未修改 `u1r.step`（record=True）或 `u1r.advance_state`（record=False），保留开放宽字符输入、AGE/GATE/TTL/生命周期、旧关系/资源/历史执行；随后在 active 模式对普通材料执行 M2 层。`composition_enabled=False` 兼容同一候选类的 legacy-only 模式返回精确旧后继 → 320/320 archived U1-R tick 内部 digest 复现（D/A 可复核）。
- **候选 checkpoint**：自定义 envelope 绑定 `candidate_id/law/structure/composition_enabled/inner U1-R checkpoint` 与 SHA256；篡改候选/法则/结构/标志均拒绝。
- **未闭合集成边界**：active M2 fixture 为简单合法 U1-R状态，legacy step 不改变其材料；旧物理在任意活跃 M2 材料上的全部交互/成本/生命周期与旧关系目标耦合尚未完全刻画；legacy-only 320回归不等于 active 模式全物理交互闭合，标 OPEN。

## 2. 固定结构与材料布局（候选法则参数，不是宿主接口）

- `PAIR_BASES=(0,8)` 固定 canonical复合单位基址；每单位 8 格：P块 `b..b+3`、F块 `b+4..b+7`；公共输出格 `OUT=(80,81,82)`；固定且写入候选身份/checkpoint，**production `step()` 不接受 pair_bases/结构参数**（外部传参 TypeError）。
- 初始合法 fixture：复合单位 A@base0完整（P/F `(1,0,0,0)`）为源生产机制；base8 的8格全为 HOLE(3) 空白槽（**无预置B生产单位**）；OUT初值HOLE；U1-R unit0 active、unit1 S=1、unit2 free；经冻结状态类验证合法 `World/HistoryWorld`；tape可配置宽字符。
- 初态材料无私有信号/外部侧表；单元函数由当前材料词内容决定：`Y(w)=((p1+1)%3,(p2+2)%3,(p3+1)%3)`。

## 3. 每步有序阶段（active 模式，在继承的 legacy step 之后对材料执行）

0. **公共输出清空**：将 OUT 旧材料清为 HOLE（记录 `M2_CLEAR_PUBLIC_OUTPUT`）。
1. **生产阶段**：扫描固定 canonical单位材料；若P/F完整、`p0=1,f0=1`，提议输出映射Y；多活跃单位提议不同Y则全部失败关闭（`M2_OUTPUT_CONFLICT_REJECT`）；写公共 `OUT=Y`、消费 `p0:1→0`；记录 accepted `M2_PRODUCE`。
2. **形成阶段**：扫描固定 canonical空白槽（8格全HOLE）与**公共OUT材料**（非私有副本、非本拍producer列表）；若OUT为完整三态三元组Y，直接由Y写入完整新P/F单位（P词编码Y、F=(1,0,0,0)），记录 `M2_FORM`（读公共输出材料，写8格新机制）；形成成本4。
3. **反馈阶段**：扫描完整单位 p0=0,f0=1，将单位函数映射与**实际公共OUT材料值**比较；相等则写回 token `p0:0→1` 并推进F ack `f1=(f1+1)%3`；读取公共输出非私有信号；记录 `M2_FEEDBACK`；不等记录 mismatch 不写；反馈成本2。生产记录成本4/单位。
4. credit 不足时 record True/False 均同抛 `ValueError('M2 credit insufficient')`；无状态变更。successor经冻结 `World/HistoryWorld` 合法验证；历史H为legacy后像材料行。

## 4. 明确测试与限制

- 评估结果 [m2_capability_result.json](m2_capability_result.json) 显示：初始B全孔；步1由公共OUT形成B且A反馈；27种公共输出覆盖全部形成27个不同P词编码的新单位、A反馈仅基线映射匹配；27种反馈覆盖仅基线映射恢复token；源A在形成后全部位置抑制时B每拍P/F维持完整映射；从开始抑制A则无形成/无生产（诚实阴性）；阻断形成则后续抑制A无替代；阻断反馈清除输出/停止生产，单键恢复token8保持H零差异并恢复；record/信用拒绝/观察/checkpoint身份修复；320 legacy archived同候选精确复现且active宽字符输入影响credit/材料/事件。
- 限制：固定两单位几何/空位位置是候选结构参数，不是通用分配律；形成依赖源输出启动（从源全抑制不形成）；固定夹具非自然/频率/全状态证明；active旧物理交互部分OPEN；仍为研究者定义组合律原型，需D独立审计/A裁决。
