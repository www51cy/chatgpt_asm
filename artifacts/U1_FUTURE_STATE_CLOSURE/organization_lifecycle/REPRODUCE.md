# §45 原生全机组织生命周期前瞻观察 — 可复算命令

工作目录：仓库根（`/root/chatgpt_asm`）。

## 0. 前置

```bash
export PYTHONPATH=engineering/interfaces:engineering/observation:bases/U1/G14J:bases/U1/G14J/source
```

依赖原证据树（只读复用，不复制旧包）：
- `artifacts/U1_FUTURE_STATE_CLOSURE/reachability_default/checkpoints/checkpoint_s20001.json`
  （外 SHA `18c376c0…5635d0`，内 SHA `ff0a19ab…53bf37`，next_tick 20001）

## 1. 零拍预检（不调用 step，不推进历史）

```bash
PYTHONPATH=engineering/interfaces:engineering/observation:bases/U1/G14J:bases/U1/G14J/source \
  python3 artifacts/U1_FUTURE_STATE_CLOSURE/organization_lifecycle/run_organization_lifecycle.py --precheck-only
# 期望：静态 20/20 PASS；restore+recapture 等价 PASS；
#       forced_sha_matches_orig_internal=true（== 原内 SHA ff0a19ab…）；退出码 0
```

## 2. 正式运行（一次 restore + 前瞻重放，tick 20001..，至无 live 或预算 60000）

```bash
mkdir -p artifacts/U1_FUTURE_STATE_CLOSURE/organization_lifecycle/logs
PYTHONPATH=engineering/interfaces:engineering/observation:bases/U1/G14J:bases/U1/G14J/source \
  python3 artifacts/U1_FUTURE_STATE_CLOSURE/organization_lifecycle/run_organization_lifecycle.py \
  | tee artifacts/U1_FUTURE_STATE_CLOSURE/organization_lifecycle/logs/RUN.log
# 期望：status=COMPLETED_NO_LIVE，stopped_reason=no_live_before_tick_31587，
#       step_calls=11586，退出码 0
```

## 3. 校验汇总与研究事实

```bash
python3 - <<'PY'
import json
o=json.load(open("artifacts/U1_FUTURE_STATE_CLOSURE/organization_lifecycle/replay_summary.json"))
print("status:", o["status"], "| stopped:", o["stopped_reason"], "| steps:", o["post"]["step_calls"])
print("invariant_violations:", o["invariant_violations"] or "NONE")
c=o["post"]["counts_window"]
print("revivals:", c["revivals"], "| SEAL(op4) not in counts; gw:", c["generic_writes"],
      "| birth:", c["birth"], "| alloc_events:", c["alloc"], "| validated_new:", c["validated_new_pairs"])
print("ttl_measured:", o["post"]["ttl_boundaries_measured"])
print("old_nodes_fate:", o["post"]["old_nodes_fate"])
print("final:", o["post"]["final_nodes"])
PY
```

## 4. 校验 checkpoint 完整性

```bash
PYTHONPATH=engineering/interfaces:bases/U1/G14J/source python3 - <<'PY'
import glob,hashlib
from checkpoint import read_checkpoint, verify_checkpoint
for f in sorted(glob.glob("artifacts/U1_FUTURE_STATE_CLOSURE/organization_lifecycle/checkpoints/checkpoint_s*.json")):
    cp=read_checkpoint(f); verify_checkpoint(cp)
    raw=open(f,'rb').read()
    print(f.split('/')[-1], "ext", hashlib.sha256(raw).hexdigest()[:16], "int", cp["sha256"][:16])
PY
# 期望：s20001 int 13f8469e… / s20125 int dca5c499… / s31587 int 259cb775…
```

## 5. 校验门候选完备性

```bash
python3 - <<'PY'
import json,collections
gc=json.load(open("artifacts/U1_FUTURE_STATE_CLOSURE/organization_lifecycle/gate_candidates.json"))["rows"]
print("outcomes:", collections.Counter(r["outcome"] for r in gc))
# 期望：untriggered 18951 / changed 517 / same 248 / ttl_removed 2；无 mismatch/trigger_missing/phantom/veto
o=json.load(open("artifacts/U1_FUTURE_STATE_CLOSURE/organization_lifecycle/replay_summary.json"))
print("gw:", o["post"]["counts_window"]["generic_writes"])  # 期望 765 == 517+248
PY
```

单次运行，不重跑冻结参数；证据以本目录已提交产物为准。
