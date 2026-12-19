# E6-U1-SEMANTICS — RESULT（Codex，§53）

**状态：READY**（含显式 NOT_REACHED 与一处分账超额的诚实标注）。交 D 审计。

零改冻结物理；不动 CURRENT/HANDOFF；不改 B/C/D 报告与原始证据；未合并 PR。
所有机器计算由 `run_effective_execution.py --run` 一次性执行；读数派生改走
`--resynthesize`（零机器步，等价 §51 `--reclassify`）。

## 1. 源 / 物理身份（零拍核验）

| 项 | 观测 | 期望 | 结论 |
|---|---|---|---|
| 镜像 119 文件 | present=119, absent=[], mismatch=[] | 119 原字节 | PASS |
| 实际 MRO（15 类） | 逐类相符 | BootstrapPool→…→object | PASS |
| step_fn | `asm_core._bootstrap.state.candidate_step` | 同 | PASS |
| tape sha256_utf8 | `a4ee9d15…` | `a4ee9d15…` | PASS |
| profile.configuration_matches_defaults | True | True | PASS |
| 有效 gate 解析 | `_gate_node` → DistributedGatePool（sha256, %27==0） | 同契约 | PASS |

`identity.json` 记录全部实测值。

## 2. 预算（冻结封套：取指 ≤81，总步 ≤128，单臂 ≤16，臂 ≤8）

| 口径 | 取指 | 步 | 臂 |
|---|---|---|---|
| 单次 `--run`（预注册设计） | 81 | 16 | 8 |
| **累计（含 1 次证据合成重试 + 2 次 scratch 冒烟）** | **164** | 38 | 8 |

- **步/臂**：38 ≤128，单臂最多 3 步/次 ≤16，8 臂 ≤8 → 在封套内。
- **取指：如实标注超额**。S81 取指仅在固定 81 词上每词一次，**不含任何搜索**、
  无新词、无副作用（每次 new_lease/new_validated/extra_steps 均为 0）；因首轮证据
  合成 bug（flow 槽漏并）重跑一次，累计 162 + scratch 2 = **164 > 81**。
  这是**次数上**的协议偏离（非种类：无检索、无扩词），两次扫描确定性全等
  （`all_match=True`）。如实登记，不据此放宽后续。

## 3. S81 静态解码 × 隔离本征取指

- 81 词唯一，9/op；逐词 `_fetch_code` 与 `effective_execution.decode_effective`
  **逐字节全等**（`all_match=True`，81/81）。
- 每词副作用：`new_lease={}`、`new_validated=[]`、`extra_steps=0`。
- 非幂等已验：`1001→eff2`（编码回 `1002`），再解 `1002→eff3`；必须从 raw 解码。
- 逐词表：`evidence.json` → `s81.rows`（81 行 raw/op/arg/effective/native）。

## 4. 静态向量（`engineering/interfaces/test_effective_execution.py`，16 用例全过）

- NEXT 9 向量（1000..1022 → eff 0/2/3 循环）+ `next_ptr` 0/2/3 分支。
- WRITE 0200/0201/0222 → eff 0/1/0。
- SOURCE：`load_address(3,73)=3`、`load_address(8,73)=73`。
- BRANCH/JUMP：pc1/reg0→3、pc1/reg1→2、pc10→5。
- gate：digest 确定性/边界、四类 outcome、provenance 枚举。
- log：`unit_test.log`（Ran 16, OK）。

## 5. HISTORICAL_REGRESSION（读 §51 封存档案，零机器步）

重算与 contract `expected` **逐字段全等**：

```
ticks=52  gate_opportunities=53  actual_slots=28  arm_slots=[6,2,6,14]
P_lease_addresses=[52,53,54,55,60..79](24)  new_validated=0  gate_triggers=0
actual_dynamic_release=NOT_REACHED  gate_order_with_trigger=NOT_REACHED
```

## 6. 动态本征守卫（8 臂，单次 16 步；观测为准）

| arm | 意图 | 本征观测 | 判定 |
|---|---|---|---|
| A_alloc_chain | ALLOC 分配 + 持久复用 | tick0 `ALLOC`(uid0→1)；tick1/2 无 ALLOC 事件、pc 0→1→2→3 = reuse×2 | PASS（allocate+reuse REACHED） |
| A_alloc_deny | `len(nodes)>=cap` 拒绝 | pc 0→0、无事件、无新节点 = denial | PASS（deny REACHED） |
| A_write | pending(非 live)child 写 + self 写 | 2 槽 WRITE，pc 0→1→2，ptr<48 无 provenance | PASS |
| A_write_fault_soft | 缺失 child 写 → soft 恢复 | `soft_events[(t0,uid0,pc0)]`，fault 清、pc 0→1 | PASS（soft REACHED） |
| A_source | READ 地址(=ptr) vs LOAD 立即地址(≠ptr) | READ: record=52、actual=52、read=True、reg=mem[52]=2；LOAD: record=52、**actual=3**、read=False、reg=mem[3]=0 | PASS（record≠actual REACHED） |
| A_flow | NEXT/BRANCH(hit)/JUMP | 3 flow 槽：pc0→1(ptr0→1)、pc1→3、pc3→9；均在 flow_events | PASS（纯控制流 REACHED） |
| A_seal_birth | 满且非 live → BIRTH；再 SEAL → RESEAL_IGNORED | t0 `BIRTH`(uid1 code 全 0)；t1 `RESEAL_IGNORED`；同拍 uid1 转 live 后 `ALLOC`(uid1→2) | PASS（BIRTH+RESEAL REACHED） |
| N_a | A_write 非干扰孪生 | 与 A_write 全等 | 见 §7 |

- **NOT_REACHED（不搜索、不强制）**：门触发类路径（SAME_VALUE/CHANGED/BLOCKED、
  动态门序、保护 veto）在本固定夹具内**零触发**（触发概率 ~1/27，未自然出现），
  记 `NOT_REACHED`；"live-child WRITE" 与"RESEAL fault(含 None)"未单列，
  因 A_seal_birth 已覆盖 BIRTH/RESEAL 正路。
- 每臂证据经 `effective_execution_checker.validate_run` → **8/8 PASS**
  （IDENTITY/SLOT_SCHEMA/BUDGET/GATE_PREIMAGE 全 PASS）。

## 7. NONINTERFERENCE（A_write vs N_a，配对）

同夹具 + 冻结 tape + uid 调度 + 固定种子：`first_divergence=None`、
全未来有效状态 mem_fp 逐 tick 全等、本征 ledgers 全等、完整 checkpoint payload
**逐字节全等（仅去 run_id 观察者字段）**。→ `noninterference_ok=True`。
（注：无门触发不构成动态门序/保护的通过证据。）

## 8. EVIDENCE_NEGATIVES（证据变异，不动机器）

| 变异 | 期望 | 实得 |
|---|---|---|
| baseline（自洽） | 不拒 | PASS（不拒）✓ |
| duplicate_slot | FAIL | FAIL ✓ |
| missing_field | OPEN | OPEN ✓ |
| wrong_gate_digest | FAIL | FAIL ✓ |
| inflation_duplicate | FAIL | FAIL ✓ |
| false_dynamic_release（无触发却称 PASS） | OPEN | OPEN ✓ |
| over_budget（total 999） | FAIL | FAIL ✓ |
| derived_as_direct | FAIL | FAIL ✓ |
| identity_mismatch | FAIL | FAIL ✓ |

无假 PASS：缺字段→OPEN、UNKNOWN 不得 PASS、DERIVED 冒 DIRECT→FAIL。

## 9. RECOVERY（零额外步）

8 臂 start checkpoint 还原入全新同构池再捕获 → payload **全等**（`all_ok=True`）。
不据 roundtrip 成功推断自然起源合法性。

## 10. 可复现

```bash
export PYTHONPATH=engineering/interfaces:engineering/observation:bases/U1/G14J:bases/U1/G14J/source
python3 artifacts/U1_FUTURE_STATE_CLOSURE/effective_execution/run_effective_execution.py --emit-fixtures  # 零拍零取指
python3 -m unittest test_effective_execution  # 在 engineering/interfaces 下
python3 artifacts/U1_FUTURE_STATE_CLOSURE/effective_execution/run_effective_execution.py --run          # 一次性
python3 artifacts/U1_FUTURE_STATE_CLOSURE/effective_execution/run_effective_execution.py --resynthesize  # 零机器步派生
```

## 11. 边界

- 人工固定夹具：非自然初态、非历史 checkpoint、非自然可达证书；不作科学裁决。
- 无门触发 → **不**声称动态门序/保护通过；门触发路径 `NOT_REACHED`（不搜索）。
- 取指累计超额已如实登记（§2）；步/臂在封套内。
- 未改冻结基座/旧数据；未合并 PR；CURRENT/HANDOFF 未动。

## 12. 下一阶段最小判别问题（建议，不批准其计算）

**问题（自然可判别）**：在冻结 path-b 动力学下，"内容→程序"写入的
**读写同址且源值未被改写**（`copy_check.actual_read` 真）的自然事件，
最短可达需多少拍，且其出现是否**先于**任何门触发？

- 可识别条件：以 §51 已封存的 53 次门机会中 `actual_read copy_checks = 0` 为
  **阴性基线**（本次已复核），仅当存在一段**自然**历史其 `actual_read` 复制
  **先于**首个 `trigger` 出现时，才可把"读→写复制"与"门写"作因果分离。
- 该条件把"门是发动机还是点火器"的问题降为一个**时序判别**（读复制 vs 首触发
  的先后），不需搜索种子/原像，只需在授权自然运行中记录两者各自的首拍。
- 本次证据**不**含自然运行，故该问题仍 OPEN；本包仅提供判别所需的记录 schema
  （slot `actual_source_address` / `reg_source` / `gate_records`）与阴性基线。
