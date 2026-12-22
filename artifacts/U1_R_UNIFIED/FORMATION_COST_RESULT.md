# A · U1-R 形成候选 D04 成本精化：合法最坏例超出固定 GRANT 的反证

- **状态**：`NEGATIVE_WORST_CASE_GRANT_EXCEEDED / STOP_AT_COUNTEREXAMPLE`
- **范围**：私有 `formation_trial` 成本核算；零自然运行、零机器恢复/取指、未修改冻结基座、公开 `u1r.step`、`GRANT` 或物理法则。
- **固定输入**：`transition.py` fde052e5…、`relations.py` 431f3f6e…、`resources.py` 64ea91b4…；固定 `GRANT=53248`、`C=3`、`FIXED_HISTORY_COST=612`、候选抽象预留 `128/offered`。
- **实际复算**：`python3 -I bases/U1-R/tests/verify_formation_cost.py artifacts/U1_R_UNIFIED/formation_cost_result.json`

## 1. 实际构造的合法边界

构造 3 个合法 LIVE 槽（epoch 1/2/3，92 格全 0，无 HOLE，其余字段合法），`profile=unified`，输入 token 为合法 Unicode scalar `U+0000`（token int 0），tick 0。`state.legal(rows,0)` 为真；每槽 23 个窗口，全部产出关系：

| 项 | 数值 |
|---|---:|
| active / occupied | 3 / 3 |
| offered 关系 | **69**（= C×23 上界） |
| offered 读项合计 | 414 |
| 不含 128 预留的 compare_cost | 483 |
| 128/offered 预留 | 8,832 |
| compare_cost 合计 | 9,315 |
| base_cost | 45,920 |
| FIXED_HISTORY_COST | 612 |
| 需求总额 | **55,847** |
| 固定 GRANT | 53,248 |
| 超出 | **2,599** |
| 实际状态 | **CREDIT_REJECT**（cost=46,532；无 accepted；后态行=X；credit余6,716） |

若去掉 128 预留，所需为 47,015，低于固定 GRANT；因此不是旧的 `base+fixed` 下界测试。测试专用边界（仅 patch 测试内 `tr.GRANT`，不改常数）：阈值 `55846` 时 `CREDIT_REJECT`，`55847` 时 `COMMIT`，精确隔离 128 预留边界。

对照实际运行：

- `unified` + `ABSENT`：同样 69 offered，required=49,703，`COMMIT`；
- `compat` + NUL：33 offered，required=41,771，`COMMIT`；
- `compat` + ABSENT：33 offered，required=35,627，`COMMIT`。

## 2. 结论与停止条件

1. **在当前形成的成本核算下，固定 `GRANT=53248` 与“所有合法输入/关系数”不相容**：`unified` 最多有 `C×23=69` 个 offered，单是 `128×69=8832` 已超过 `GRANT-(base+fixed)=6716` 的余额；实际合法 69-offer 边界在 fixed GRANT 下已 `CREDIT_REJECT`。
2. 结构性下界：即使忽略读项，只按每关系至少 1 次比较查找 + 128 预留计，最坏下界为 `45920+612+69×129=55433 > 53248`；实际含读项为 55,847。
3. 因而本轮**不能**声称 D04 完整控制/资源成本与固定 GRANT 相容，停止在真实反例；不提高 GRANT、不修改预算/物理/公开法则，不把抽象 128 预留当作已证完整成本。后续若继续，必须给出实际可执行的逐项微动作/工作区上界并证明在固定额度内（或由委方另裁新预算），不能靠调大常数。
4. 复算回归（源码未改）：600 拍集成 `credit_reject=0`、`screen_semantics_exact=600`；280 拍留出 `LIMITED_HOLDOUT_PASS`（lost=0，新增1）；默认单引擎 `BOUNDED_SINGLE_ENGINE_PASS`（320 拍）。固定 D04 完整 Q/谱系前像仍 OPEN；本结果仅工程成本反证，不是新自然证据。
