# §42 零拍预检记录（不推进历史，不调用 step）

- **角色**：Codex（有限工程计算）。
- **授权**：`decisions/U1_FUTURE_STATE_CLOSURE.md` §42（A，2026-12-08）。
- **性质**：本预检只做**静态核验 + 一次 `restore`+`recapture` 等价**（不调用 `step`，不产生任何 tick 历史）。正式运行另行 restore 并重放 1726 拍——**只有正式运行产生 tick 历史**。
- **预检开工 HEAD**：`364f93270b989d9a6a716270a1b0cda12d44b5bf`（本地工作树；证据源取自已提交原树 `02ed7c380bebcf29f4864d8dbbb5ff2b1b0a3b07`）。
- **可复算命令**：
  ```bash
  PYTHONPATH=engineering/interfaces:engineering/observation:bases/U1/G14J:bases/U1/G14J/source \
    python3 artifacts/U1_FUTURE_STATE_CLOSURE/control_replay/run_control_replay.py --precheck-only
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
| 16–18 | 原 `checkpoint_s18000.json` | 外字节 SHA `19a22dbdb1fc56f76b6bcff3cbebe3cb2d4a2ebdab297779145a146bb5f4118d`；内 payload SHA `ad4c12601ba8315d721ab7b2c3fa77a7bf16720acf2c84bd62e252b7367bb48b`；next_tick 18000；文件 32854972 字节；format ok |
| 19–21 | 原 `checkpoint_s19000.json`（运行内对照预验）| 外字节 SHA `3d762157f595c6f36775c6862ece9e71eccf45785e86724f551ca48a61c13992`；内 payload SHA `1b409ec2fecc10f5768f1d3231ede4e2a60a99f7dead5330980bba9d65d12b11`；next_tick 19000；文件 35467165 字节；format ok |

`source_verify.json::checks` 全 true，`ok=true`。

## 2. restore+recapture 等价（不调用 step）

- 接口：`restore_checkpoint(pool, read_checkpoint(checkpoint_s18000.json))`，进入独立目标 `next_tick=18000`；随后 `capture_checkpoint(pool, run_id="control-replay-bounded")` 回采。
- 比对：recapture payload 与原件 payload **除 `run_id` 外逐项相等**（`equal_modulo_run_id=true`，`diff_keys=[]`）。
- 强制核对：把 recapture 的 `run_id` 换回原件 `reachability-default-bounded` 后重算 canonical SHA == **原件内 SHA `ad4c126…`**（`forced_sha_matches_orig_internal=true`）。
- 换 run_id 后的 recapture 自身内 SHA = `f66be78fd9bf21b6ad3e7c3821a15f7841168a147f2b5178dc655cfe882bd484`（因 `run_id` 不同而不同，属预期）。
- **结论：restore 进干净池可逐项复现原 payload（模 run_id），原 checkpoint 可认证、可恢复。** 未调用任何 `step`，未推进历史。

## 3. s18000 恢复态节点（供正式运行起点核对）

| uid | parent | gen | live | pc | ptr | reg | child | halt | fault | born | holes | program |
|---|---|---|---|---|---|---|---|---|---|---|---|---|
| 0 | -1 | 0 | True | 9 | 26 | 0 | 2 | False | False | 0 | 0 | `02021121010002011011010021011000011022210211` |
| 1 | 0 | 1 | True | 3 | 73 | 1 | -1 | True | False | 8132 | 0 | `21121120120012102122000211202210201112122022` |
| 2 | 0 | 1 | True | 7 | 8 | 2 | -1 | False | False | 11586 | 0 | `22202111111101001200102111200021121011021000` |

（uid2 程序为 s18000 态；经 670 拍前缀重建后应达 s18670 切点程序 `22202111111100011200102111200021111011121000`，由正式运行核验。）

## 4. 预检结论

静态 20/20 PASS，restore+recapture 等价 PASS。s18000 可认证、可恢复——**不触发零拍 BLOCKER**。可进入正式运行，restore 一次并严格重放 tick 18000..19725（≤1726 步）。
