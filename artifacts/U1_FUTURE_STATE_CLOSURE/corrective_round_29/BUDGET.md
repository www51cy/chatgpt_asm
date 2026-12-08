# 定向补证预算与命令预检（decisions §29，2026-12-08）

- 角色：Codex。输入 HEAD `d2283964d3d67eb11a2273f0ea5ef3adaac42c6c`（A §29）。
- 受审工程提交：`4d073ec5e94fca40a5324042df6496dd1f0dc57a`。
- 新独立预算（不覆盖、不追认 §27/§28 旧违规）：真实机器步 ≤2000 累计，每实例 ≤400；local/ref_local 调用 ≤10000 另计；MiniPool 另计，不计作机器拍。
- 禁止：`tools/verify_g14j_e4i.py`、全量 discover、长程/DriftProbe 历史重放、自然输入搜索、反事实、物理改动。
- 每脚本运行前有硬门禁（StepBudget，超限即抛错停止并封存部分结果）。

## 命令与计步预检

| 项 | 脚本 | 机器类型 | 计划机器步上限 | 说明 |
|---|---|---|---|---|
| 项 | 脚本 | 机器类型 | 计划上限 | 实际 | 说明 |
|---|---|---|---|---|---|
| P0 复现/修复/矩阵 | `p0_repro_multi_group.py`, `p0_matrix.py` + `run_p0_cases.py` | MiniPool | **0** | **0** | 纯 MiniPool + replay；不计机器拍 |
| P1 输入类 | `p1_local_ref_local.py` | 纯函数 | **0**（local/ref_local 调用 ≤10000） | **0 机器拍**；local/ref_local 各 4 调（8 总） | 不计机器拍 |
| P1 静态校验器 | `engineering/interfaces/u1_phase_contract_validate.py` + `test_u1_phase_contract_validate.py` | 纯静态 | **0** | **0** | 不计机器拍 |
| P1 TTL 删除后独立恢复 | `p1_ttl_after_restore.py` | 真实 BootstrapPool | **≤80**（两实例各 ≤40） | **8**（源 6 + 目标 2，单实例 6 ≤ 400 硬门禁） | ttl=3（保证真实删除发生） |
| P1 逐相位拒绝 | `p1_phase_refusal.py` | 真实 BootstrapPool | **≤12** | **4** | fresh/mid/post/run/failed 五相位 |
| P1 WRITE/SEAL/父写 fixture | `p1_writeseal_fixture.py` | 真实 BootstrapPool | **≤40** | **11**（A 5 / B 3 / C 3） | 可达性未证，ENGINEERING_FIXTURE |

合计实际机器步 **23**（8+4+11），远低于硬上限 2000；单实例最大 6 ≤ 400。每脚本 `StepBudget` 累加并写入结果 JSON 的 `budget` 字段。

## 硬门禁实现

每个真实机器脚本内置 `StepBudget(max_total=2000, max_instance=400)`；`spend(instance, n)` 超限即 `BudgetExceeded` 并停止，保存已得部分结果，标 `BUDGET_STOP`。
