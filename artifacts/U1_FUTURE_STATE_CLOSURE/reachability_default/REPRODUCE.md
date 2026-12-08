# §37 可复算命令

工作目录：仓库根（`/root/chatgpt_asm`）。

## 1. 前置

```bash
export PYTHONPATH=engineering/interfaces:engineering/observation:bases/U1/G14J:bases/U1/G14J/source
```

## 2. 零拍预检（不消耗机器历史）

```bash
python3 - <<'PY'
import importlib.util, pathlib
p = pathlib.Path("artifacts/U1_FUTURE_STATE_CLOSURE/reachability_default/run_reachability_default.py").resolve()
s = importlib.util.spec_from_file_location("rrd", p); m = importlib.util.module_from_spec(s); s.loader.exec_module(m)
rep, pool = m.precheck()
print("precheck ok =", rep["ok"], "mirror present =", rep["mirror"]["present"], "mismatch =", rep["mirror"]["mismatch"])
PY
```

## 3. 有界运行（≤20001 step，tick 0..20000）

```bash
mkdir -p artifacts/U1_FUTURE_STATE_CLOSURE/reachability_default/logs
PYTHONPATH=engineering/interfaces:engineering/observation:bases/U1/G14J:bases/U1/G14J/source \
  python3 artifacts/U1_FUTURE_STATE_CLOSURE/reachability_default/run_reachability_default.py \
  | tee artifacts/U1_FUTURE_STATE_CLOSURE/reachability_default/logs/run.log
# 期望：status=COMPLETED_BOUNDED_WINDOW，退出码 0
```

## 4. 校验 checkpoint（全部应 PASS）

```bash
PYTHONPATH=engineering/interfaces:engineering/observation:bases/U1/G14J:bases/U1/G14J/source python3 - <<'PY'
import glob
from checkpoint import read_checkpoint, verify_checkpoint
fs = sorted(glob.glob("artifacts/U1_FUTURE_STATE_CLOSURE/reachability_default/checkpoints/checkpoint_s*.json"))
for f in fs: verify_checkpoint(read_checkpoint(f))
print("verified", len(fs), "checkpoints")
PY
```

## 5. tape 身份

```bash
python3 -c "import hashlib;b=open('artifacts/U1_FUTURE_STATE_CLOSURE/reachability_default/input_tape.txt','rb').read();print(len(b),hashlib.sha256(b).hexdigest())"
# 期望：180000 a4ee9d159a0cb83ea632980fe36dae1f8d15d38419dc714af6a65881c3c86948
```

## 6. 关键读数自检（与 RESULT 对齐）

```bash
python3 - <<'PY'
import json
o=json.load(open("artifacts/U1_FUTURE_STATE_CLOSURE/reachability_default/certificates_summary.json"))
s=o["summary"]
for k in ("step_calls","stopped_reason","total_births","generic_triggers","generic_program_changes",
          "effective_program_writes","revivals","first_hole_fill","removed"):
    print(k, "=", s[k])
print("births =", [e[:4] for e in s["all_birth_events"]])
PY
# 期望：step_calls=20001, total_births=2, effective_program_writes=349, revivals=67, removed=[]
```

单次运行，不重跑冻结参数；证据以本目录已提交产物为准。
