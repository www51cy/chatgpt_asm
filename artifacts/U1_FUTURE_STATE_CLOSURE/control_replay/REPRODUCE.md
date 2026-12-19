# §42 恢复复算 — 可复算命令

工作目录：仓库根（`/root/chatgpt_asm`）。

## 0. 前置

```bash
export PYTHONPATH=engineering/interfaces:engineering/observation:bases/U1/G14J:bases/U1/G14J/source
```

依赖原证据树（只读复用，不复制旧包）：
- `artifacts/U1_FUTURE_STATE_CLOSURE/reachability_default/checkpoints/checkpoint_s18000.json`
- `artifacts/U1_FUTURE_STATE_CLOSURE/reachability_default/checkpoints/checkpoint_s19000.json`
- `artifacts/U1_FUTURE_STATE_CLOSURE/reachability_default/ledger_ticks.json`
- `artifacts/U1_FUTURE_STATE_CLOSURE/reachability_default/ledger_events.json`

## 1. 零拍预检（不调用 step，不推进历史）

```bash
PYTHONPATH=engineering/interfaces:engineering/observation:bases/U1/G14J:bases/U1/G14J/source \
  python3 artifacts/U1_FUTURE_STATE_CLOSURE/control_replay/run_control_replay.py --precheck-only
# 期望：静态 20/20 PASS；restore+recapture 等价 PASS；
#       forced_sha_matches_orig_internal=true（== 原内 SHA ad4c126…）；退出码 0
```

## 2. 正式运行（一次 restore + 1726 步，tick 18000..19725）

```bash
mkdir -p artifacts/U1_FUTURE_STATE_CLOSURE/control_replay/logs
PYTHONPATH=engineering/interfaces:engineering/observation:bases/U1/G14J:bases/U1/G14J/source \
  python3 artifacts/U1_FUTURE_STATE_CLOSURE/control_replay/run_control_replay.py \
  | tee artifacts/U1_FUTURE_STATE_CLOSURE/control_replay/logs/RUN.log
# 期望：status=COMPLETED_BOUNDED_RESTORE_REPLAY，stopped_reason=reached_end，
#       steps_executed=1726，退出码 0
```

## 3. 校验 26 项判据（全 PASS）

```bash
python3 - <<'PY'
import json
o=json.load(open("artifacts/U1_FUTURE_STATE_CLOSURE/control_replay/replay_summary.json"))
print("status:", o["status"], "| steps:", o["post"]["steps_executed"])
bad=[k for k,v in o["checks"].items() if not v]
print("FAIL checks:", bad if bad else "NONE (26/26 PASS)")
print("diffs non-empty:", {k:len(v) for k,v in o["diffs"].items() if v} or "NONE")
print("P_at_cut:", o["post"]["P_at_cut"])
print("final  :", o["post"]["final_program_uid2"])
print("slots  :", o["post"]["slot_counts_window"], "total", o["post"]["slot_total_window"])
PY
```

## 4. 校验 checkpoint 完整性

```bash
PYTHONPATH=engineering/interfaces:engineering/observation:bases/U1/G14J:bases/U1/G14J/source python3 - <<'PY'
import glob
from checkpoint import read_checkpoint, verify_checkpoint
fs=sorted(glob.glob("artifacts/U1_FUTURE_STATE_CLOSURE/control_replay/checkpoints/checkpoint_s*.json"))
for f in fs: verify_checkpoint(read_checkpoint(f))
print("verified", len(fs), "checkpoints")
PY
```

## 5. checkpoint 身份（内 payload SHA）

```bash
python3 - <<'PY'
import json,hashlib
from checkpoint import read_checkpoint
def isha(p):
    o=json.load(open(p)); return o["sha256"]
for s in ("18000","18670","19000","19726"):
    p=f"artifacts/U1_FUTURE_STATE_CLOSURE/control_replay/checkpoints/checkpoint_s{s}.json"
    print(s, isha(p))
PY
# 期望：18000 f66be78f… / 18670 e127bd54… / 19000 2a966148… / 19726 10ed1ab8…
```

单次运行，不重跑冻结参数；证据以本目录已提交产物为准。
