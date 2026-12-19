# §51 有限原生组织合同验证 — 结果（RESULT）

- **角色**：Codex（有限工程计算）。不改冻结物理；不做科学裁决；不动 CURRENT/HANDOFF；不改 B/C/D 报告或原始证据；不合并 PR。
- **授权**：`decisions/U1_FUTURE_STATE_CLOSURE.md` §51（A）。
- **开工 HEAD**：`115b0a9b875754ce59527787afd673ab43b60dd8`（预注册冻结）；**实跑 HEAD**：`cd63fee1d375e081e3efa8edb4b2a682e1f6f023`。
- **继承**：C 13 拍设计 `science/U1_ORGANIZATION_DESIGN_ADMISSION.md` blob `cd21946851c2c91d8ad20932a7d875ee9deea9b1`；B 数学 `mathematics/U1_ORGANIZATION_DEVELOPMENT_PRINCIPLES.md` blob `eb243fc74853d769a27ee2afc63e0ea03cdf244c`；阶段契约 `science/U1_PHASE_STATE_CONTRACT.json` blob `c9a4c7ad29771e165503d97969a4fd2aa6d8b6aa`。
- **性质**：独立测试目录内的显式人工工程 fixture（非自然初态、非历史 checkpoint、非合法自然可达证书）。不改变真实元法则；不把人工构造当作自然阳性（§50 边界）。
- **预注册**：`PROTOCOL.md` + `fixture.json`（`fixture_sha256 669acd…`，冻结于开工 HEAD 115b0a9）+ `source_verify.json` + `precheck.md` + 四臂 `*_s00.json` 已于**真实步之前**提交（commit `cd63fee`）。

## 1. 执行摘要

- **单次真实运行**：四臂各独立从 `checkpoints/<arm>_s00.json` 恢复进全新同配置池，各跑满 **13 次真实完整 `step()`**。
- **总真实步 = 52**（≤52 上界）；**总 UID 槽 = 53**（P/N1/N2 各 13，N3 因出生后双 live = 14；≤156 上界）；退出码 **0**。无补跑、无延长、无扩预算。
- **零拍预检 all_ok = true**：镜像 119/119 present、mismatch 0；实际 MRO 15 项逐项匹配；`step_fn = asm_core._bootstrap.state.candidate_step` 匹配；输入带 SHA `a4ee9d15…` 匹配；`configuration_matches_defaults = True`；四臂起终恢复+重捕获 payload 恒等（`end_restore_recapture_equal = True` ×4）。

## 2. 四臂实际执行轨迹（DIRECT 记录；`F`=flow_events，`T`=trace）

| 臂 | 每拍 (tick, uid, op, pc→next_pc) | SEAL | 终态 |
|---|---|---|---|
| **P**（C 字面，c 孔@52） | 0:u0 op7 BRANCH pc1→3 · 1:u0 op3 NEXT pc3→4(ptr=0) · 2:u0 op1 READ pc4 · 3:u0 op2 WRITE pc5 · 4:u0 op4 SEAL pc6 · 5:u0 op5 HALT pc7 | `FAULT_SOFT_RECOVERED @t4`（c[52]=None） | nodes[0,1]；p live pc7 reg2 child1；无 birth |
| **N1**（控制词 2101→0101） | 0:u0 op1 READ pc1 · 1:u0 op5 HALT pc2 | 无（未到 SEAL） | nodes[0,1]；p live pc2；控制被替换，未跳 PC3 |
| **N2**（读词 0100→2000 LOAD） | 0:u0 op7 BRANCH pc1→3 · 1:u0 op3 NEXT pc3→4(ptr=0) · 2:u0 **op6 LOAD** pc4 · 3:u0 op2 WRITE pc5 · 4:u0 op4 SEAL pc6 · 5:u0 op5 HALT pc7 | `FAULT_SOFT_RECOVERED @t4` | nodes[0,1]；源 op6（非 READ op1） |
| **N3**（c[52]=2 满填） | 0-3 同 P · 4:u0 SEAL **BIRTH u1** · 5:u0 HALT **RECLAIM u0** + u1 op0 ALLOC→u2 · 6:u1 op7 BRANCH pc1→3 · 7:u1 op3 NEXT pc3→4(ptr=0) · 8:u1 op1 READ pc4 · 9:u1 op2 WRITE pc5 · 10:u1 op8 JUMP pc6→1 · 11:u1 op7 BRANCH pc1→2(hit) · 12:u1 op5 HALT pc2 | `BIRTH @t4`（c 满填） | nodes[1,2]（u0 被回收）；二世代控制完整执行 |

## 3. 八项预注册分项判据（逐臂，PASS / FAIL / NOT_REACHED / UNKNOWN）

| 判据 | P | N1 | N2 | N3 |
|---|---|---|---|---|
| C1 真实控制（op3/7/8 实际执行） | **PASS** | NOT_REACHED | **PASS** | **PASS** |
| C2 来源（README/LOAD 记录 src op） | **PASS**(op1) | **PASS**(op1) | **PASS**(op6) | **PASS**(op1) |
| C3 验证消费（actual_read 产生新 validated） | NOT_REACHED | NOT_REACHED | NOT_REACHED | NOT_REACHED |
| C4 满填释放（release_on_full→active_key None） | NOT_REACHED | NOT_REACHED | NOT_REACHED | **PASS** |
| C5 门先 ISA（DERIVED==DIRECT） | **PASS** | **PASS** | **PASS** | **PASS** |
| C6 资源回收与后继 ALLOC | NOT_REACHED | NOT_REACHED | NOT_REACHED | **PASS** |
| C7 旧控制后续消费（需 C3 + 后续 fetch） | NOT_REACHED | NOT_REACHED | NOT_REACHED | NOT_REACHED |
| C8 新关系实际门拒写（blocks>0） | NOT_REACHED | NOT_REACHED | NOT_REACHED | NOT_REACHED |

- **FAIL 数 = 0**：无任何臂在实测中违反预注册局部守卫（无工程反证）。
- **C5 全臂 PASS**：每拍 DERIVED 门候选（`sha256(mem[:48])` → `%27==0` / `addr%92` / `val%3`）与引擎 DIRECT `generic_writes`/`blocks` 逐条对账，mismatch / phantom_trigger / trigger_missing / veto_mismatch **均 0**；四臂均**零触发**（triggered=0，untriggered 13/13/13/14），故 “门批次先于 ISA” 在无触发情形下一致成立（对无触发候选亦登记）。
- **C3/C7/C8 全臂 NOT_REACHED** 系**条件路径未满足**（见下文最早分歧），非实现错误。

## 4. 关键工程发现

### 4.1 读法更正：op3/7/8 落在 `flow_events`，不在 `trace`（零机器步）

`LocalFlowPool._instr_loop` 对 op3（local_next）与 op7/op8（relative_flow）**内联处理**并写入 `flow_events`，**不调用** `TraceCombined.observe`，故这些相对控制指令**不进** `trace`。首版 `evaluate()` 的 C1 谓词误从 `trace` 读 op3/7/8，导致 P/N2/N3 被误标 NOT_REACHED。

- **更正方式**：把 C1 谓词改为从 `flow_events` 读 op∈{3,7,8}，并加 `--reclassify` 路径，**只重读已封存的 `arms/*_summary.json` + `*_ticks.json`，重算 8 判据并回写，`step()` 调用 0 次**（52 步预算已一次性消耗，§51 禁补跑/扩预算）。物理证据与步数不变。
- 更正后 C1：P/N2/N3 = PASS，N1 = NOT_REACHED（N1 控制词被替换为 READ，无相对控制，属条件路径未满足）。

### 4.2 最早分歧：相对拍 1 的 NEXT 解出 ptr=0（内容带），非 C 符号的 52

`normalize_operands=True` 下 `_fetch_code` 对 op3 做 `arg=(0,2,3)[arg%3]`：字面 `1002`（op3 rawarg2）→ 有效 arg3 → **ptr=0**。要得到 sum/52 需字面 `1001`，但改写即“迎合符号表”，§51 明令禁止，故保留 `1002`。

- 后果：相对拍 1 起 ptr=0，相对拍 3 的 WRITE 落在**内容带**（ptr<48），**不产生程序带 provenance** → 无 copy_check → 无新 validated pair → 验证消费链（C3）与依赖它的 C7/C8 **全臂不可达**。这正是 C 自标的“低五格 52 非已证状态律前像”之同一后果。四臂一致，N3 第二世代（相对拍 7 NEXT）同样 ptr=0。

### 4.3 SEAL 失败/成功区分（观察能分辨）

- **P / N2**：子 c 留孔 `c[52]=None` → t4 SEAL 取指控 None → fault → `soft_failures` 清除并推进 pc→7（`FAULT_SOFT_RECOVERED`），无 birth。
- **N3**：子满填（`c[52]=2`）→ t4 SEAL 真实通过 → `BIRTH u0→u1`。
- 观察面以 `seal_attempts[i].status ∈ {BIRTH, RESEAL_IGNORED, FAULT_SOFT_RECOVERED, FAULT, OK}` 精确区分，二者判然不同。

### 4.4 负例区分力

- **N1**（BRANCH→READ 控制词替换）：相对控制不执行（无 flow op3/7/8），路径在 PC2 HALT，不跳 PC3——与 P 的 “BRANCH→PC3→NEXT” 清晰区分。
- **N2**（READ→LOAD）：相对拍 2 执行 op6（LOAD）而非 op1（READ），`reg_source` 记录源 op6；在程序带写场景下将不满足 `actual_read` 的 op1 谓词（本 fixture 因 ptr=0 无程序带写，故 C3 仍 NOT_REACHED）。
- **N3**（活性/满填）：激活 `release_on_full`——t0 起 `active_key(uid0)=None` 时子 u1 **pending 且满填**（`child.live=False` 且在 t0 pre 无孔），随后真实 BIRTH、RECLAIM、后继 ALLOC 序列可观测。

### 4.5 恢复等价与旧控制租约被真实 fetch 消费

- 四臂 `end_restore_recapture_equal = True`：`*_s13.json` 经原恢复接口进全新池后重捕获，payload 恒等（零额外机器拍）。
- P 的 `leases[(0,1)]` 由 fixture 前提 `{52,53,54,55}` 经真实 fetch 扩张到 `{52..79}`（PC1..PC7 的 `48+4·pc` 窗口），证明旧控制租约被**真实取指**持续消费（属事实记录；C7 需新 pair，未满足故仍 NOT_REACHED）。

## 5. 诚实的真实边界

- **本 fixture 是人工工程构造**：不改元法则、不改门/调度/状态律；不是自然可达、不是已证形成链、不证第 9 阶、不证独立因果。
- **`profile.initial_program` 恒为 `"0"*44`**：`profile_record()` 硬编码该字段，不反映注入程序。恢复保真**依赖 checkpoint 节点 `mem`**，不依赖 profile 字段——此为已知真实边界（§51 §7 已注记）。
- **C3 链未达**：因相对拍 1 NEXT 解出 ptr=0 的**解码/符号期望分歧**（非实现错误、非 FAIL）。工程组织生成物理**未验收**。
- 单一默认参数、固定输入、每臂一次观察；不把时序相关当因果。
- **科学 8 阶局部阳性保持，9 未通过，10 未证**——本 RESULT 不作任何科学升级。

## 6. 交 A

本文件与 `fixture.json` / `arms/` / `run_summary.json` / `SHA256SUMS` 一并交 A 裁决。Codex 不改冻结基座/旧数据/CURRENT/HANDOFF，不合并 PR，不作科学裁决。复算见 `REPRODUCE.md`。
