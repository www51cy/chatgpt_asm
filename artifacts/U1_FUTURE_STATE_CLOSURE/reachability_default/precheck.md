# §37 运行前静态核验（precheck，零拍）

- 角色：Codex（有限工程计算；不改冻结物理，不做科学裁决）。
- 授权：decisions/U1_FUTURE_STATE_CLOSURE.md §37（A，2026-12-08）。
- 由 `run_reachability_default.py::precheck()` 在**任何 `step()` 之前**执行；任一不符 → 零拍退出非零（退出码 3），保留 `source_verify.json`。
- 本文数据为**构建单一原生实例后、零拍**实测；正式运行另见 `source_verify.json`（同一函数写入，含开工 HEAD）。

## 1. 权威镜像 `bases/U1/G14J_mirror.sha256`（119 项原字节 + 路径）

| 项 | 实测 |
|---|---|
| 清单条目 | 119 |
| present | 119 |
| absent | 0 |
| mismatch | 0 |

逐条：路径 `base/<p>` 存在且 `sha256(原字节) == 清单值`。**全 PASS**。

## 2. 实际 MRO 与预期逐项比较（15 项）

实测 MRO（`module.qualname`）：

```
asm_core.bootstrap.BootstrapPool
asm_core._bootstrap.dataflow_leases.DataflowLeasePool
asm_core._bootstrap.local_flow.LocalFlowPool
asm_core._bootstrap.exploration_entry.ExplorationEntryPool
asm_core._bootstrap.completion_entry.CompletionEntryPool
asm_core._bootstrap.cyclic_construction.CyclicConstructionPool
asm_core._bootstrap.validated_copy_leases.ValidatedCopyLeases
asm_core._bootstrap.verify_transfer.TraceCombined
asm_core._bootstrap.combined_trial.CombinedPool
asm_core._bootstrap.mutation_revival.MutationRevivalPool
asm_core._bootstrap.distributed_gate.DistributedGatePool
asm_core._bootstrap.arms.GatedPool
asm_core._bootstrap.fairpool.FairPool
asm_core._bootstrap.pool.Pool
builtins.object
```

与脚本 `EXPECTED_MRO` **逐项相等**（非子串启发式）。**PASS**。

## 3. step_fn / profile / 机制

| 项 | 实测 | 判据 |
|---|---|---|
| step_fn | `asm_core._bootstrap.state.candidate_step` | == EXPECTED_STEP_FN（PASS）|
| profile | `historical-bootstrap-path-b`（source_pin `510d1520f`）| 记录 |
| input_law | `historical` | PASS |
| reference | `False` | PASS |
| configuration_matches_defaults | `True` | PASS |
| scheduler | `uid`（scheduler_seed `960096`）| 默认机制 |
| mode / arm / gate_isa | `repair` / `default3` / `simultaneous` | 默认机制 |

## 4. 初态 / 初程序 / 容量参数

| 项 | 实测 | 判据 |
|---|---|---|
| 初态 | `"0"*48`（48 零）| == STATE（PASS）|
| 初程序 | 44 零 trit | all zero（PASS）|
| capacity | 3 | PASS |
| budget | 60000 | PASS |
| ttl | 20000 | PASS |

## 5. tape 身份

| 项 | 实测 | 判据 |
|---|---|---|
| 标量长度 | 60000 | == budget（PASS）|
| UTF-8 字节 | 180000 | == 3*60000（PASS）|
| SHA256（UTF-8）| `a4ee9d159a0cb83ea632980fe36dae1f8d15d38419dc714af6a65881c3c86948` | == TAPE_SHA（PASS）|
| 与默认生成一致 | 是 | `("乙丙丁甲"*((60000+3)//4))[:60000]`（PASS）|
| `pool.input_tape_sha256` 属性 | 同上 | == TAPE_SHA（PASS）|

## 6. 结论

17 项检查全 PASS（`ok=True`）。静态门禁满足，允许进入有界运行（≤20001 次 `step()` 调用，tick 0..20000）。零拍未消耗机器历史。

注：本文件与 `PROTOCOL.md`、`run_reachability_default.py` 在**执行前**单独提交并回读锚点，满足 §37「运行前提交独立协议与脚本/预检，回读锚点后执行」。
