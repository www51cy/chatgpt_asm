# M3-C 候选合同：统一 ACTIVE 继承与非复制功能形成原型

- 日期：2026-12-31
- 角色：Codex/C 候选实现、接口契约、可复算评估；数学约束见 [M3_ACTIVE_INVARIANCE_AND_NONCOPY_FORMATION.md](../../mathematics/M3_ACTIVE_INVARIANCE_AND_NONCOPY_FORMATION.md)，科学结果见 [M3_UNIFIED_ACTIVE_INHERITANCE_REPORT.md](../../science/Q-GAP13-5_UH2_CONTINUOUS/M3_UNIFIED_ACTIVE_INHERITANCE_REPORT.md)
- 输入提交：`489bb1e50552c1cb0d36e3cbfe4f55b515014014` 的冻结基座与历史证据；不修改 `bases/U1-R`、旧原始证据、`CURRENT.md`、`HANDOFF.md` 或 manifest
- 状态：M3 第一版零新自然运行工程候选；待独立 D 审计与 A 裁决；**不授权自然运行、不产生 READY_TO_RUN、不等于 Stage 9/10 通过**

## 1. 候选身份与文件

- 候选 ID：`M3-UNIFIED-v1`；法则 `M3-ACTIVE-PUBLIC-FORMATION-RECOMBINATION-v1`
- 实现：`artifacts/M3_UNIFIED_ACTIVE_INHERITANCE/m3_candidate.py`（SHA256 `96feae535a8ef1ea3f234fa9ad1199464dca3b48c9a0f79768ef23e6fcb7be9b`）
- 评估：`artifacts/M3_UNIFIED_ACTIVE_INHERITANCE/evaluate_m3_active.py`
- 测试：`artifacts/M3_UNIFIED_ACTIVE_INHERITANCE/test_m3_candidate.py`（运行 `python3 -I ...`，输出 `M3_TESTS_PASS`）
- 结果：`artifacts/M3_UNIFIED_ACTIVE_INHERITANCE/m3_capability_result.json`
- 单状态入口：`M3World.step(record=True)`；`M3World` 唯一字段是完整冻结 `u1r.state.HistoryWorld`，**没有兼容模式开关**（源码不含 `composition_enabled` 标识，`step` 仅接受 `self, record`）。
- 状态/历史/观察：每个 active step 无论是否触发候选层，都先调用未修改冻结 `u1r.step`（record=True）或 `u1r.advance_state`（record=False）。record=True 时返回原 `legacy_obs` 完整旧观察账本；M3 事件单独列出，不覆盖旧账本。

## 2. 固定结构与 ACTIVE 材料触发

- 结构参数固定写入 `STRUCTURE` 与 checkpoint：`PAIR_BASES=(0,8)`、每单位 P块`b..b+3`+F块`b+4..b+7`、`OUTPUT_CELLS=(80,81,82)`、`block_len=4`、costs `{producer:4, formation:4, feedback:2}`。生产 `step()` 不接受结构/模式参数。
- 单位函数由材料内容定义：`map(P)=((p1+1)%3,(p2+2)%3,(p3+1)%3)`。动态签名 `sig2(y)=(2y0+y1+1)%3`、`sig3(y)=(y1+2y2)%3`；候选单位 F 词为 `(1, ack, sig2(map), sig3(map))`，其中 `ack∈{0,1,2}` 可随反馈推进，f0=1 固定识别位。
- 识别 `is_candidate_state(state)`：仅当 row1 为已分配 `S=1`，且 canonical base `0` 或 `8` 的完整 P/F 满足 `F[0]=1,F[2]=sig2(map(P)),F[3]=sig3(map(P))`。触发只读当前合法材料内容，无侧表、无隐藏输入、无预置学习/结果查表。
- 320 个已认证 `artifacts/U1_R_G1/world.jsonl.gz` 历史前像上该触发命中 **0/320**；这些旧状态因此精确走冻结旧后继。该 0 命中是有限实测事实，不外推为全输入不重叠。

## 3. 每步有序语义

1. **旧物理先行**：对完整 `HistoryWorld` 执行冻结 `u1r.step/advance_state`，保留输入宽字符、生命周期、关系、资源、旧观察账本和旧 `HistoryWorld.history`（`legacy_after.history`）语义。未触发候选层的状态返回精确旧后继（状态 digest、H、credit、旧账本逐项保持）。
2. 触发且 legacy 后继 row1 仍为合法 `S=1` 时，按固定顺序执行候选材料层：
   - **阶段0 公共输出清空**：将 OUT 旧材料清为 HOLE，记录 `M3_CLEAR_PUBLIC_OUTPUT`。
   - **阶段1 生产**：扫描完整 P/F 且 `p0=1,f0=1` 的单位；输出 `map(P)`；不同映射冲突则全部失败关闭、不消费 token；一致写公共 OUT 并将 `p0:1→0`；记录 `M3_PRODUCE`。成本 4/接受单位。
   - **阶段2 形成/重组**：扫描全 HOLE 的 canonical 空白槽；读取**实际公共 OUT 材料**（可能是阶段1结果或反事实覆盖后的公共材料）`Y`；若 `Y` 为完整三态三元组，写新 P 词 `P_new=encode(T(Y))` 与新 F 词 `(1,0,sig2(Z),sig3(Z))`，其中 `Z=T(Y)` 是固定无不动点可逆仿射组合算子（见数学文档），记录 `M3_FORM`，成本4/形成。形成新单位不是对 `Y` 或源 P 的恒等复制；固定 F 模板 `(1,0,0,0)` 仅在特定 Z 签名下偶现，由签名动态决定。
   - **阶段3 反馈**：扫描完整单位 `p0=0,f0=1`；将该单位**自身 `map(P)`** 与**实际公共 OUT 材料**比较；相等则写回 `p0:0→1` 并推进 F ack `f1=(f1+1)%3`，记录 `M3_FEEDBACK`；不等记录 mismatch 不写；成本2/反馈单位。反馈不读私有 producer 列表/局部信号。
3. **成本与 credit**：沿用冻结 legacy 后继 credit（`legacy_after.base.credit`）作为可用额度；按阶段累加显式成本后以 `_charge_credit(available,cost)` 扣除，拒绝为对称 `ValueError('M3 credit insufficient')`；不把 M3 成本回写旧 credit 刷新公式，不重算/覆盖旧观察 cost。record=True/False 均先完成相同 legacy 提交；拒绝时无状态提交。
4. **合法性与历史**：成功后继材料行先经冻结 `st.legal` 验证；保留 `legacy_after.history` 原 H，不用候选新行替换 H。

## 4. checkpoint 与观察者

- `M3World.checkpoint()` 自定义 envelope，SHA256 绑定：`candidate_id`、`law`、完整 `STRUCTURE`（含成本）、**候选源码当前 SHA256**、**冻结 U1-R 7 个源码文件 + sha48_microprogram + microprogram 的启动 pins**、以及 inner `U1-R-G1/v1` 完整 checkpoint。restore 对这些字段全部校验；源码/ROM/结构/身份/hash 篡改均拒绝。
- 该 pin 为可信进程启动身份绑定，非运行时度量/恶意宿主隔离。
- `with_material_cell(offset,value)` 仅单材料格单键改写，保持完整 H 与 credit；用于 X-only 抑制/恢复测试。观察 `record=False` 不构造事件/账本，状态、材料、H、credit 与 `record=True` 完全一致。

## 5. 评估门与边界

- 评估结果 18 项门全部通过，状态 `M3_ACTIVE_UNIFIED_PASS`：
  - active 无开关；320/320 已认证旧前像合法、后继 digest 精确相等、旧观察账本规范相等、H/credit 相等、record=False 相等，触发0/320；
  - active 同一候选状态步1旧源产生 `Y=(1,2,1)`、新形成单位 map `Z=(0,1,1)`、P词 `(1,2,2,0)`、F `(1,0,2,0)`、旧反馈恢复源 token，同时返回旧账本；
  - 单键关闭源 token 保持 H/credit，步2新单位自主产生 `Z≠Y` 并由公共 Z 反馈恢复，成本6；步3继续维持 Z，ack 前进；
  - 27/27 公共三态覆盖均形成 `T(Y)≠Y`，27 个不同新映射，0 个复制公共 Y；27/27 F 签名为对应新映射签名；
  - 公共 OUT 反事实覆盖只让 map 与实际公共材料相等的单位反馈（Z 覆盖恢复 B、Y 覆盖恢复 A、其他不恢复）；形成阻断/非法公共输出不形成；
  - 反馈阻断→公共输出清空/无生产→单键恢复 B token 保持 H/credit→恢复产生 Z；
  - record/观察非干扰、checkpoint 往返与源码/ROM/结构/hash 篡改拒绝、显式成本和 credit 差额、辅助拒绝对称性。
- **明确边界与未闭合项**：
  - 不是“零 legacy 调用 native”：每个 active step 实际调用冻结 `u1r.step/advance_state`；本轮零新自然运行、非 READY、非自然演化证据。
  - 固定两单位/canonical bases 与固定组合算子 `T` 是候选律参数，不是通用分配律/学习获得机制；仅有限 27 覆盖 + 单/多拍夹具证明，不外推任意状态/功能空间。
  - 触发签名定义由候选律给定，旧档案0命中为实测；通用旧物理材料若恰满足签名会进入候选层，其全部未来交互未一般证明。
  - 默认合法存档 legacy 后继最小 credit 为 14610，远大于 M3 单拍默认成本，因此默认状态未实际触发信用拒绝；拒绝分支以辅助函数边界和临时合成成本压力对称测试，未做真实高成本耗尽实验。
  - 旧 U1-R 完整能力保持仅对 320 archived 前像与继承的冻结调用/账本证明；候选层只改 row1 `S=1` 材料，不承诺对全部 U1-R 物理/关系的独立增强。
  - 若后续独立 D/A 判定触发式 active 仅属旧档案直通 + 新夹具局部层，或 `T` 被判定为固定算子非充分功能重组，应按 NEGATIVE/边界处理，不将本评估等同科学阶段通过。
