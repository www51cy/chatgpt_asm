# M3 机器构造与零原生评估报告：统一 ACTIVE 旧继承 + 公共材料非复制功能形成

- 日期：2026-12-31
- 角色：B/C/Codex 联合工程成果（候选/评估/测试/数学约束）；独立 D 审计与 A 裁决尚未进行
- 输入提交：`489bb1e50552c1cb0d36e3cbfe4f55b515014014`
- 任务：`M3_UNIFIED_ACTIVE_LEGAL_SUBJECT_INHERITANCE_AND_FUNCTIONAL_FORMATION`
- 状态：**候选工程评估完成（M3_ACTIVE_UNIFIED_PASS）；待 D 独立审计/A 裁决；非自然运行，无 READY_TO_RUN，未进入 Stage 9/10**
- 交付：
  - 候选合同 [M3_CANDIDATE_CONTRACT.md](../../artifacts/M3_UNIFIED_ACTIVE_INHERITANCE/M3_CANDIDATE_CONTRACT.md)
  - 数学约束 [M3_ACTIVE_INVARIANCE_AND_NONCOPY_FORMATION.md](../../mathematics/M3_ACTIVE_INVARIANCE_AND_NONCOPY_FORMATION.md)
  - 候选源码 `artifacts/M3_UNIFIED_ACTIVE_INHERITANCE/m3_candidate.py` SHA256 `96feae535a8ef1ea3f234fa9ad1199464dca3b48c9a0f79768ef23e6fcb7be9b`
  - 评估 `artifacts/M3_UNIFIED_ACTIVE_INHERITANCE/evaluate_m3_active.py` SHA256 `ac025f7e89803828fbdb90e8df7700cd1c11ac5504a3d7000f88b081bb3d2b4b`
  - 测试 `artifacts/M3_UNIFIED_ACTIVE_INHERITANCE/test_m3_candidate.py` SHA256 `bdf73f1e521d818791efa22bdf5a30e784eb75f7439d69cc66bc8ba8ff5beb74`
  - 结果 `artifacts/M3_UNIFIED_ACTIVE_INHERITANCE/m3_capability_result.json` SHA256 `9581435320f8e0a5f461fa1b05758acfdce3f039fce5b79f70ae9192d4a676a7`

## 1. 继承的既有事实与触发本轮的缺口（§58 五问回复）

1. **为何产生这一步**：D M2 审计（`5e3ff039`）有限接受 M2 公共材料因果/空白复制形成，但 active 320 旧前像 251/320 失败（249 非法后继+2 信用不足；仅 7/320 digest 相同），M2 层未检查分配 S=1 即改/清 row1，H 被替换为 legacy 后像行、`legacy_obs` 丢弃、credit 用 `min` 偏离旧刷新，checkpoint 未绑定源码/ROM，且 27/27 形成只是源 P 恒等复制+固定 F 模板。A 裁决关闭 M2 active 路线，开启 M3 三项同时要求。
2. **继承了什么**：冻结 U1-R 320 archived 历史前像/后像与 SHA256SUMS；`u1r.step/advance_state` 未修改旧物理、生命周期、关系、资源、观察账本；M2 的公共输出清空→生产→空白形成→公共反馈因果次序与显式成本边界；D 指出的 active/接口反证。
3. **新科学/工程问题**：能否在**无兼容关闭开关的单一 active 候选**中，对全部 320 认证旧前像保持旧后继/旧 H/旧账本/旧 credit，同时在候选材料状态中让冻结旧处理与公共材料形成/反馈同一 active step 共存，并形成不同于公共源映射与固定 F 模板的新加工功能类型？
4. **若解决增加什么机器能力**：同一候选可复算地同时给出旧档案 320/320 精确 active 继承、旧+新完整账本、27/27 非复制新映射形成、动态签名与单键反馈/恢复；阳性支持继续独立审计此统一候选，而非回退 M2 兼容分支。
5. **若失败如何修正认识**：若 D/A 证明触发 skip 只是旧档案直通、固定 `T` 不构成功能类型重组、或旧物理交互未闭合，则 M3 应记 NEGATIVE/边界并停止扩张，不用测试数量或单拍材料变化替代整机能力。

## 2. 实测结果（FACT，来自已提交评估 JSON）

评估命令：`python3 -I artifacts/M3_UNIFIED_ACTIVE_INHERITANCE/evaluate_m3_active.py`；测试：`python3 -I artifacts/M3_UNIFIED_ACTIVE_INHERITANCE/test_m3_candidate.py` 输出 `M3_TESTS_PASS`；18/18 门通过，`status=M3_ACTIVE_UNIFIED_PASS`。

### 2.1 Active 无开关与 320 认证旧前像继承

- 候选源码不含 `composition_enabled` 标识；`M3World` 唯一字段 `state`；`step` 参数仅 `self, record`。
- 输入 `artifacts/U1_R_G1/world.jsonl.gz` SHA256 `4b938e583df5334783964badc241ccb0b234dada79842f7012c4936964fab04c`，解压 `world.jsonl` SHA256 `519b0ad2ba027f3aaaaa5a7f233427808ce6cf781aeae931a89763293747fa80`，均与 `SHA256SUMS` 一致；40 窗 320 拍。
- 候选材料触发在这 320 旧前像命中 **0/320**；因此按命题 M3-1 精确走冻结旧后继：
  - 合法后继 **320/320**，内部 digest 与归档后像精确相等 **320/320**；
  - 旧观察账本规范值等于直接 `u1r.step` **320/320**（完整保留 accepted/active/occupied/relation/delta/status/cost/after 等字段）；
  - 旧 H、旧 credit 各有 **320/320** 精确相等；
  - record=False 状态/credit 与 record=True 相等且无观察 **320/320**。
- 该结果证明候选对这些认证旧前像不破坏旧后继；不等同任意 U1-R 状态/自然演化证明。

### 2.2 同一 active 状态旧处理 + 新形成/反馈共存

- 合法 fixture：源 A 在 base0 完整，P=(1,0,0,0)，map `Y=(1,2,1)`，F=(1,0,2,1)（动态签名）；base8 8 格全 HOLE，OUT 初始全 HOLE；冻结旧 row0 active、row1 S=1、row2 free。
- 第1拍（active 正常，无开关）：冻结 `u1r.step` 与 M3 层同拍执行并返回完整旧账本（规范值等于直接 `u1r.step`）；源 A 写公共 OUT `Y=(1,2,1)`、token 消费并经公共反馈恢复、F ack=1；空白 B 由实际公共 OUT `Y` 形成新 map `Z=(0,1,1)`，P词 `(1,2,2,0)`、F词 `(1,0,2,0)`；`Z≠Y`，P/F 均非源恒等复制/固定模板；显式成本 `4+4+2=10`，credit 差额相对 legacy 后继=10；保留 legacy H 不变。
- 单键 `with_material_cell(0,0)` 仅改 A token 1→0，H/credit 精确不变；第2拍 B 产生公共 OUT `Z=(0,1,1)≠Y`（旧源能力保持但本拍不输出 Y），公共 Z 反馈恢复 B token、ack 前进；A mismatch；成本 `4+2=6`，旧账本仍完整返回；第3拍持续产生 Z，ack 1→2，B P/F 仅 token/ack 周期变化。
- 从初态单键令 A token=0：OUT 清空、无生产、B 保持全 HOLE（`source_dependency`），仅 A mismatch；证明形成非预置。
- 形成阻断或公共 OUT 非法 `(3,3,3)`：B 保持全 HOLE、无 FORM 事件。

### 2.3 非复制功能类型形成与公开因果（27 覆盖 + 覆盖反事实）

- 固定组合算子 `T`：`Z=(y1+y2, y0+2y2+1, 2y0+y1) mod3`，线性行列式 `2 mod3` 可逆、F3^3 上双射；代数证明无不动点（数学文档 M3-2）。
- 27/27 完整三态公共输出经反事实覆盖后：27/27 形成 `Z=T(Y)`；`Z≠Y` **0/27 复制公共映射**；27 个 Z 两两不同（27 个不同新映射/P 词）；27/27 F 词等于对应 Z 的动态签名；形成事件 27/27。
- 诚实边界：因 T 是双射，恰有 1/27 公共输入 `(2,0,1)` 经 T 映到初始源固定 map `(1,2,1)`，形成 P 词等于初始源 P 词；它不是对实际公共材料 `(2,0,1)` 的复制，但“永不等于任一固定源词”不成立，已保留于结果与数学边界。
- 反馈只读实际公共 OUT：在 B 保存 map Z 且 A token=0 的状态，覆盖 OUT=Z 时仅 B 反馈恢复（B token=1, ack=1）；覆盖 OUT=Y 时 B mismatch/token0、A 恢复；覆盖其他 `(2,2,2)` 时无匹配无恢复。反馈阻断：B 产生 Z 但 token 保持0、ack=0；下一拍公共 OUT 清空、无新生产；单键恢复 B token 0→1 仅 1 格材料变化、H/credit 不变、合法，下一拍恢复产生公共 Z。

### 2.4 checkpoint/身份、成本与观察者

- checkpoint 往返状态/字节相等；envelope 绑定 candidate_id/law/完整结构（含成本）/候选源码 SHA256/冻结 U1-R 7 源文件+sha48/microprogram 启动 pins/inner U1-R-G1 checkpoint；hash、结构、core pins、候选源 hash 篡改均拒绝。
- 显式成本差额实测精确；`_charge_credit` 30 组边界正确；默认合法存档最小 legacy 后继 credit=14610 远大于默认单拍成本，因此默认拒绝分支不可达；以临时合成高成本压力测试 record=True/False 对称抛 `M3 credit insufficient`（合成测试，不冒充实存档耗尽）。
- record True/False 的 inner digest/材料/H/credit 精确相等；record=False 无事件、无 legacy 观察，符合观察非干扰。
- 诚实来源：每个 active step 都实际调用冻结 `u1r.step/advance_state`；本轮是零新自然运行工程复算，不是“native 零 legacy 调用”，不改冻结基座/旧证据/原始结果，不构造 READY。

## 3. NEGATIVE / BOUNDARY / 待独立审计项

- **未闭合**：触发式候选层只改合法 row1 `S=1` 材料；旧 archive 0 命中只作有限事实，不能声称任意旧 U1-R 材料状态都不会进入层或所有旧物理/关系交互已形式化闭合。
- **科学强度边界**：固定 `T` 为本候选律的固定仿射组合算子，不是学习获得/任意函数复合机制；“功能类型形成/重组”只按 27 三元映射非复制、双射新类型、动态 F 签名与公共反馈因果证据申报；独立 D 可判定是否充分或仅工程映射变换。
- **旧能力保持范围**：320 archived 精确旧后继 + 冻结旧调用/完整旧账本证明有限继承；同 active fixture 展示旧源生产/反馈与新形成共存，但未做全状态空间旧物理与候选层长期交互统计。
- **观察者/checkpoint 信任边界**：pin 是可信进程启动身份绑定，不是恶意宿主运行时度量；所有评估为有限固定夹具，不是自然运行/频率/全状态证明。
- **停止/反证**：若 D/A 判定 active 触发式 skip 未满足“active 始终启用整机继承”、或固定 T 不构成所需功能类型形成、或成本/旧物理交互缺口重大，应记 NEGATIVE/有限结项回 A，不自动扩轮、不重跑旧自然预算、不将本报告等同 Stage 9/10。
- 下一步：等待独立 D 审计绑定本提交后由 A 最终裁决；B/C/Codex 本轮不修改 `CURRENT.md`/`HANDOFF.md`/manifest，不代替 D/A。
