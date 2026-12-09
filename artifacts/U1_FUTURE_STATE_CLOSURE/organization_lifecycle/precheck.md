# §45 零拍预检记录（不推进历史，不调用 step）

- **角色**：Codex（有限工程计算）。
- **授权**：`decisions/U1_FUTURE_STATE_CLOSURE.md` §45。
- **性质**：本预检只做**静态核验 + 一次 `restore`+`recapture` 等价**（不调用 `step`，不产生任何 tick 历史）。正式运行另行 restore 并前瞻重放 tick 20001..59999——**只有正式运行产生 tick 历史**。
- **预检开工 HEAD**：`b4c2bcbe61807d88809ba3f3d6ded80bb43a35a6`（本地工作树；证据源取自已提交原树 `02ed7c38…`）。
- **可复算命令**：
  ```bash
  PYTHONPATH=engineering/interfaces:engineering/observation:bases/U1/G14J:bases/U1/G14J/source \
    python3 artifacts/U1_FUTURE_STATE_CLOSURE/organization_lifecycle/run_organization_lifecycle.py --precheck-only
  ```
  产物：`source_verify.json`（本预检的机器可读记录）。

## 1. 静态核验（20 项，全 PASS）

| # | 检查 | 实测 |
|---|---|---|
| 1–3 | 权威镜像 `bases/U1/G14J_mirror.sha256` | 119 条；present 119、absent 0、mismatch 0（逐条原字节+路径）|
| 4 | 实际 MRO vs `EXPECTED_MRO` | 15 项逐项相等（BootstrapPool→…→Pool→object）|
| 5 | step_fn | `asm_core._bootstrap.state.candidate_step` |
| 6–8 | profile | `historical-bootstrap-path-b`、input_law=historical、reference=False、configuration_matches_defaults=True、scheduler=uid（scheduler_seed=960096）|
| 9–11 | 容量/预算/TTL | capacity=3、budget=60000、ttl=20000 |
| 12–14 | tape | 60000 标量 / 180000 UTF-8 字节 / SHA256 `a4ee9d159a0cb83ea632980fe36dae1f8d15d38419dc714af6a65881c3c86948`（== 默认生成）|
| 15 | `pool.input_tape_sha256` | == tape SHA |
| 16–18 | 原 `checkpoint_s20001.json` | 外字节 SHA `18c376c055a6efe3c9b32f1b546da728665b395acc3649880c67176add5635d0`；内 payload SHA `ff0a19abceda23c9f62300ea05bf8e8ab80ea1aecc781a12c6efeabaaf53bf37`；next_tick 20001；文件 36342704 字节；format ok |
| 19 | **restore+recapture 等价** | 见 §2 |
| 20 | **起点节点态 match §45** | 见 §3 |

`source_verify.json::checks` 全 true，`ok=true`（20/20）。

## 2. restore+recapture 等价（不调用 step）

- 接口：`restore_checkpoint(pool, read_checkpoint(checkpoint_s20001.json))`，进入独立目标 `next_tick=20001`；随后 `capture_checkpoint(pool, run_id="organization-lifecycle-bounded")` 回采。
- 比对：recapture payload 与原件 payload **除 `run_id` 外逐项相等**（`equal_modulo_run_id=true`）。
- 强制核对：把 recapture 的 `run_id` 换回原件 `reachability-default-bounded` 后重算 canonical SHA == **原件内 SHA `ff0a19ab…53bf37`**（`forced_sha_matches_orig_internal=true`）。
- 换 run_id 后的 recapture 自身内 SHA = `13f8469e160b32c021786baac15c9f9a2d0ae2cd215c0322991db625ee19ca0a`（因 `run_id` 不同而不同，属预期）。
- **结论：restore 进干净池可逐项复现原 payload（模 run_id），原 checkpoint 可认证、可恢复。** 未调用任何 `step`，未推进历史。

## 3. s20001 恢复态节点（§45 起点核对）

| uid | parent | gen | live | halt | fault | pc | ptr | reg | child | born | holes | program |
|---|---|---|---|---|---|---|---|---|---|---|---|---|
| 1 | 0 | 1 | True | True | False | 9 | 73 | 1 | -1 | 8132 | 0 | `01101022200022110201000011100210212112222012` |
| 2 | 0 | 1 | True | True | False | 9 | 35 | 2 | 3 | 11586 | 0 | `22202101111100011110112112200020111012101000` |
| 3 | 2 | 2 | False | False | False | 0 | 0 | 0 | -1 | 18669 | 92 | `NNNN…NNNN`（全 92 孔）|

uid0 已 RECLAIM（不在场）。uid1/uid2 `live+halt`；uid3 pending（`live=False`、92 孔、`parent=2`、`born=18669`）——与 §45 声明逐项一致。
旧 TTL 边界（`born+20000`）：uid1=**28132**、uid2=**31586**、uid3=**38669**（声明值，须在正式运行中实测）。

## 4. 预检结论

静态 20/20 PASS，restore+recapture 等价 PASS。s20001 可认证、可恢复——**不触发零拍 BLOCKER**。可进入正式运行：restore 一次并前瞻重放 tick 20001..59999（≤39999 步）。
