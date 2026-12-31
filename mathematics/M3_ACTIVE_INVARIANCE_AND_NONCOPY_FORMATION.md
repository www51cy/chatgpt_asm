# M3 数学约束：ACTIVE 旧继承保持、公共材料因果形成与非复制映射

- 日期：2026-12-31
- 角色：B 数学整理（输入：M2 审计反证、冻结 `u1r.state/transition` 语义、M3 候选合同）
- 输入提交：`489bb1e50552c1cb0d36e3cbfe4f55b515014014`
- 类型边界：本文为**工程候选律的有限数学判据**，不是自然物理定理、不是全能域证明、不授权自然运行；机器实测分别标注 FACT，证明标注 PROVED（对该固定候选律/有限域）。

## 1. 域与记号

- 冻结旧转移：`u1r.step`（record=True）或 `u1r.advance_state`（record=False）在合法完整 `HistoryWorld s` 上产生旧后继 `L(s)`、旧观察 `O(s)`（record=False 为 None）。其内部状态行、credit 刷新、关系与历史 H 均不修改。
- 候选状态：`s` 的 row1 必须为已分配 `S=1`；材料 `m(s)` 在 canonical base `b∈{0,8}` 的 P/F 块完整三态，且
  `F[0]=1, F[2]=σ2(Y(P)), F[3]=σ3(Y(P))`，其中 `Y(P)=((p1+1) mod3,(p2+2) mod3,(p3+1) mod3)`，`σ2(y)=(2y0+y1+1) mod3`，`σ3(y)=(y1+2y2) mod3`。
  记该材料谓词为 `C(s)`，不读取外部侧表/历史未存字段/输入外的私有内存；ack `F[1]` 不限制。
- 候选层 `Φ`：在 `L(s)` 的行1材料上按固定四阶段（清公共 OUT→生产→形成→反馈）执行；若 `C(s)=false` 跳过。`M3(s)` 输出 `(new_state, m3_events, legacy_obs)`。

## 2. 命题 M3-1：无触发状态精确继承旧律（PROVED，按候选代码分支）

若 `C(s)=false`，则 `M3(s)` 的新状态严格等于 `L(s)`（同一 `HistoryWorld`，包括 base rows/credit/history），record=True 时旧观察规范值等于 `O(s)`，record=False 时无新事件/观察且状态与 credit 等于 `L(s)`。

证明：按 `m3_candidate.py::_step_impl`，先无条件计算 `L(s)`；`if not trigger:` 分支直接返回 `M3World(legacy_after)`、空候选事件及原 legacy_obs/None，无其他写。∎

**有限实测（FACT，非全称）**：对 `artifacts/U1_R_G1/world.jsonl.gz` 的 40 窗 320 个认证前像（输入哈希经 `SHA256SUMS` 验证），`C(s)` 命中 0/320；`M3(s,record=True)` 320/320 合法且内部 digest 等于归档后像，旧观察规范值 320/320 等于直接 `u1r.step`，H/credit 320/320 相等；record=False 320/320 状态/credit 相等且无观察。该结果只覆盖这 320 个有限状态，不证明任意旧状态 `C(s)=false`。

## 3. 命题 M3-2：组合算子无不动点且双射（PROVED on F3^3）

定义 `T: F3^3→F3^3`
`T(y0,y1,y2)=(y1+y2, y0+2y2+1, 2y0+y1) mod3`。

- **仿射线性部分行列式**：`A=[[0,1,1],[1,0,2],[2,1,0]]`，`det A = 5 ≡ 2 mod3 ≠0`，故 `A` 可逆，`T` 为 F3^3 上双射，27 个输入给出 27 个不同输出。
- **无不动点**：若 `T(y)=y`，由 `y2=2y0+y1` 代入 `y0=y1+y2`：
  `y0=y1+2y0+y1 ⇒ y0+2y1≡0 ⇒ y0≡y1`（因 `-2≡1 mod3`）。
  再由 `y1=y0+2y2+1` 与 `y0=y1` 得 `0=2y2+1 ⇒ 2y2≡2 ⇒ y2≡1`。
  再由 `y2=2y0+y1=3y1≡0`，与 `y2=1` 矛盾。故对所有 27 个 y，`T(y)≠y`。∎

**形成非复制推论**：候选在公共输出材料 `Y` 上形成的新单位函数映射为 `Z=T(Y)`，其 P 词 `encode(Z)` 与单位 F 词 `(1,0,σ2(Z),σ3(Z))` 由实际公共 OUT 决定。对全部 27 个完整三态公共输出，`Z≠Y`、27 个 Z 两两不同、F 两两由对应 Z 签名（FACT：评估 27/27 满足）。因此不是恒等复制公共材料，也不是固定写入固定 P/F 模板。

**边界**：因 `T` 是双射，对固定初始源映射 `Y_src=(1,2,1)`，存在唯一公共输入 `Y=(2,0,1)` 使 `T(Y)=Y_src`，故 27 扫描中恰 1 个形成 P 词等于初始源 P 词；该输入的实际公共材料并非 `Y_src`，不是对实际公共材料的复制。该事实如实保留，不外称“永不等于任一固定词”。

## 4. 命题 M3-3：反馈仅由实际公共材料选择匹配函数（对该候选律 PROVED）

在阶段3，单位 `u` 反馈写 `p0:0→1` 且 `f1←(f1+1) mod3` 当且仅当：u 完整、`p0=0,f0=1`，且 `Y(P_u)` 等于阶段3实际公共 OUT 三元组。证明：代码仅在 `own_map == out_tuple` 分支写，否则记录 mismatch 不写。公共 OUT 可被反事实覆盖，因此内部生产者的旧提议不保持私有回执。∎
**有限实测（FACT）**：在 B 已保存新 map Z 的状态，公共 OUT 覆盖为 Z 时仅 B 恢复；覆盖为源 Y 时仅源 A（若其 token=0 且完整）恢复、B mismatch；覆盖其他值无匹配；反馈阻断后 B token 保持0且下一拍公共输出清空、无新生产；单键恢复 B token 保持 H/credit 不变并恢复产生 Z。

## 5. 命题 M3-4：成本、历史与观察一致性（候选代码结构 + 有限实测）

- **成本**：阶段成本显式固定 `PRODUCER=4, FORMATION=4, FEEDBACK=2`；新 credit 等于冻结 legacy 后继 credit 减去触发拍实际阶段累加成本，不重算旧成本、不取 `min(state0)`。实测步1 成本10、步2成本6，差额分别等于直接 legacy 后继 credit 减 M3 后继 credit。拒绝时调用 `_charge_credit` 对称抛 `ValueError('M3 credit insufficient')`（临时合成高成本对 record True/False 对称实测；默认合法存档 legacy 后继最小 credit 14610 远大于默认成本，默认拒绝未实际到达，标边界）。
- **历史 H**：候选层不改写 `legacy_after.history`；实测候选步1、步2均保持 legacy 后继 H 与旧观察账本。
- **观察非干扰**：record=True/False 在相同初态产生相同 inner digest、材料、H、credit；record=False 无 M3 事件、legacy_obs=None（实测）。
- **checkpoint 身份**：自定义 envelope 绑定候选源 SHA、冻结 U1-R 7 源文件 + sha48/microprogram 启动哈希、结构/成本、law；任意字段篡改被拒绝（有限实测）。这是启动身份绑定，不是运行时可信执行证明。

## 6. 反证条件与停止边界

本候选在三项 M3 要求上的声明仅限：
1. 上述固定触发式 active 统一层对**认证 320 旧前像**精确保持旧后继/账本/H/credit（FACT）；未证明任意旧物理/材料状态；
2. 同一 active step 内冻结旧调用与新公共材料形成/反馈同时成立、旧账本完整返回（有限夹具 FACT）；
3. 形成映射 `T(Y)` 非公共复制、27 映射互异、动态 F 签名（PROVED 算子 + 27 有限实测）。

若独立 D/A 认为：(a) 触发式 skip 不能代表“active 始终启用”的完整旧物理继承，或 (b) 固定 `T` 不构成足够功能类型形成/重组，或 (c) 旧 320 留存只证明直通未证明整机共存，则应按对应反证降级或记 NEGATIVE，不扩张声明、不重跑自然预算。本轮无新自然运行，未闭合 Stage 9/10。
