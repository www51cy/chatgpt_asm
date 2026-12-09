# §51 复算说明（REPRODUCE）

工程角色 Codex；零改冻结物理。所有命令在 `chatgpt_asm` 仓库根执行。

## 0. 环境

```bash
export PYTHONPATH=engineering/interfaces:engineering/observation:bases/U1/G14J:bases/U1/G14J/source
```

## 1. 零拍预检（不推进历史，零 `step()`）

生成/校验 `fixture.json`、`source_verify.json`、`precheck.md` 与四臂 `checkpoints/<arm>_s00.json`。

```bash
python3 artifacts/U1_FUTURE_STATE_CLOSURE/organization_contract_test/run_organization_contract_test.py --precheck-only
```

期望：打印 `all_ok: true`、`PRECHECK DONE — zero machine step.`，退出 0。可核对：

- `source_verify.json`：`mirror.entries=119, present=119, mismatch=[]`、`mro_match=true`、`step_fn_match=true`、`tape.sha_matches=true`、`profile.configuration_matches_defaults=true`、四臂 `arms[k].restore_recapture_equal=true`。
- `fixture.json`：`arms[P].c_program_trits` 在 idx 4（=mem[52]）为 `null`；`arms[N3].c_program_trits` 同为 `2`；`decode_table["1002"]={op:3,raw_arg:2,eff_arg:3}`。

> 注：`fixture_sha256` 内嵌 `_head()` 字符串。预注册冻结件由开工 HEAD `115b0a9` 生成，`fixture_sha256=669acd…`；在 `cd63fee` 实跑时 `precheck()` 于该 HEAD 重算得 `d333eb…`（唯一差异字段为 `head`，其余物理内容逐字节相同），故 `run_summary.json` 记 `d333eb…`。两者指向同一程序/状态/premise/预算。

## 2. 单次真实运行（4×13 = 52 步；一次性；禁止补跑）

```bash
python3 artifacts/U1_FUTURE_STATE_CLOSURE/organization_contract_test/run_organization_contract_test.py
```

期望：`RUN DONE. total_steps=52 (<=52), uid_slots=53 (<=156)`，退出 0。生成：

- `checkpoints/<arm>_s13.json`（各臂终态 checkpoint）
- `arms/<arm>_ticks.json`（每拍全 92 格、DIRECT 记录、DERIVED 候选、计数器、active_key）
- `arms/<arm>_summary.json`（每臂 ledgers、seal_attempts、derived_vs_direct、8 判据、终态）
- `run_summary.json`（总账 + criteria_table）

## 3. 读法更正（若需在旧证据上复算判据；零 `step()`）

C1 谓词曾从 `trace` 读 op3/7/8（op3/7/8 实落在 `flow_events`）。若持旧 `arms/*_summary.json`，可只重读已封存 ledgers 重算并回写，**不重跑任何机器拍**：

```bash
python3 artifacts/U1_FUTURE_STATE_CLOSURE/organization_contract_test/run_organization_contract_test.py --reclassify
```

期望：打印四臂更正后判据、`RECLASSIFY DONE — zero machine step. total_steps=52 uid_slots=53`。

## 4. 逐文件完整性

```bash
cd artifacts/U1_FUTURE_STATE_CLOSURE/organization_contract_test
sha256sum -c SHA256SUMS
```

## 5. 单臂证据抽查示例

```bash
python3 - <<'PY'
import json
for k in ["P","N1","N2","N3"]:
    d=json.load(open(f"arms/{k}_summary.json"))
    flow=[(x["tick"],x["uid"],x["op"],x["pc"],x["next_pc"]) for x in d["ledgers"]["flow"]]
    print(k, "flow", flow, "seal", d["seal_attempts"],
          "crit", {c:v["status"] for c,v in d["criteria"].items()})
PY
```

## 边界

- 本 fixture 为人工工程构造：非自然初态、非历史 checkpoint、非合法自然可达证书。
- `profile.initial_program` 恒 `"0"*44`（硬编码，不反映注入程序）；恢复保真依赖 checkpoint 节点 `mem`。
- 不改冻结基座、不改 B/C/D 报告与原始证据、不动 CURRENT/HANDOFF、不合并 PR、不作科学裁决。
