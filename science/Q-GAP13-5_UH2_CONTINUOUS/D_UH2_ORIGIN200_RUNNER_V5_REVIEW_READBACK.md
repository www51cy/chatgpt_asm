# D · UH2 v5 independent review readback, reproducibility, and additional blocking counterexample

- Date: 2026-12-27 (科研经理客户端日期).
- Remote readback HEAD: `a12307e5407f4213d58159b0a36af9f8e24e85fd`.
- Reviewed runner: `168e44079c7ce222e77ec4c2b85edf683583f40d`.
- Prior D static audit: `c27c6c726a6291903bcfa18b18024201828c6361`.
- Role/scope: D append-only evidence review; inherits zero-native review scope, not execution admission or user one-shot authorization.
- Decision: **BLOCKED_NOT_ADMITTED**. No real global claim created or consumed locally, no native transition, no physics modification, no CURRENT/HANDOFF edit, no real credential issuance.

## 1. Remote identity and evidence boundaries

The remote comparison from c27c6c72 to a12307e5 is ahead 1 / behind 0, exactly three added files (report, harness, raw JSON). Read the governing README, AGENTS, CHARTER, GOVERNANCE, PROJECT_MAP, CURRENT and relevant HANDOFF at the reviewed commit; these paths were unchanged in this update. Recovered pinned bytes via the GitHub connector into a disposable local directory (not a full Git clone or authenticated original host). Computed Git blob SHA-1 and SHA256 independently on 21 objects: 3 added + 6 original + 12 frozen source/contract dependencies, all expected Git blob IDs matched. Reconstructed all 13 runner FROZEN paths; the successful verifier runs validate their SHA256 locks and canonical restored root, tick/cursor 0, tape 68488. No machine transition needed for root restoration.

| Object | Git blob | SHA256 |
|---|---|---|
| `D_UH2_ORIGIN200_RUNNER_V5_INDEPENDENT_REVIEW.md` | `088199b7cccbd6b3c6a9fecb948b0f7ac61af516` | `e1dae6ad2a2e4d42e00c5774fdf5e6f76d7acc238273ffaf56dbeeebaf8a1d30` |
| `d_v5_independent_review_harness.py` | `9f27f212de930d7505323e11624085dc79a0f3e5` | `1bbd1044a670c359748bf6e5a801614b09a4ecceb8d7c04e21eae1c5244aeedb` |
| `d_v5_independent_review_raw.json` | `26157832ec5711c5fd32316387898275d8f9ac96` | `c0b04be0179b90287c39e4815920242d59c2d97e1b4c220bd149585143ba4b7d` |
| `uh2_origin200_long_runner.py` | `5fdb18315a570bd2e937f19ea69b7f786e52619f` | `d62c778c564a2b2e363edcf77366e91689f38c85e29d8231c7c279797207ba68` |
| `verify_uh2_origin200_long_runner.py` | `d26a305579864d9b450886b89c16293a392a0dfa` | `1822e58b2be1bebdddbf13e68c92b7acf74144c4d5f32f23637a23b747440573` |
| `uh2_origin200_long_runner_v5_preflight_result.json` | `c7431f2caf1c90d16abd9953a75c709faccc053b` | `71791395990057b46f754450f62d1947d52082c2df4c4c5998ac4e0808fc2009` |
| `uh2_segment_archive.py` | `5dfbf8def56c2b887d45270e5197379d7decbe77` | `ee683b473fe8a5aea755364754f250daaee0272818c95a41e6f66e51b1b48a4e` |
| `uh2_lifecycle_observer.py` | `7eb87e575a57a370b80ae90cbfabfad004194b03` | `4c5647f68bdf06acdac658c46fe32d6e919dd43b255083dd9c607b58bd506f9e` |
| `uh2_origin200_root.json.gz` | `973ad044091cd8bbe0f6b03922bf40d42be251cd` | `fecfe43a156bd41a37630eea64c791fb15fcaf2c9a334ff90fb0e7f60a179a5f` |

## 2. D report vs raw evidence

- Accept the structural non-self-referential positive fixture and branch coverage as reported with raw exit 0, `valid=true`, all six synthetic bound paths absent. The original report's digest prefixes `3b71c562...` / `e1c8690e...` do not match its archived raw stdout. Correct readback:
- Synthetic D admission SHA256: `629baaa27986a4b94e8fe4dfdb05d12d46e34c9afe196bff17c93be8736fd0db`.
- Synthetic user authorization SHA256: `f994753dd5f2c03de4df06692bd7ce13779bc67afce5a6da89512c301d9b7645`.

These are synthetic raw-output values, not real signatures, and the temporary credential bytes are not archived here; this is an append-only correction, not a replacement of the D report. The synthetic positive test does not authenticate the publisher. Archive host_identity equals prior A preflight host_identity, so do not infer hardware-independent testing from separate worktree/role. D harness uses a hardcoded job temp path and records HEAD without asserting the exact required commit; the D preflight subprocess overwrites its outer sys.setprofile guard during its own guarded check_static, then clears it. Thus the external guard was not continuously active in that child; its zero-native evidence is supported by the inner guard and source/observed logs, not by independent continuous outer surveillance. This is a test-coverage limitation, not evidence of actual native transitions.

## 3. Local independent zero-native replication

Original verifier recovered byte-for-byte. First attempt with default TMPDIR=/tmp (free 5,225,697,280 bytes) actually failed at D3 fake claim case: resource check correctly refused before intended injection; assertion expected exit 2 but got SystemExit('REFUSED: disk free below remaining storage bound + reserve'). Required storage_bound+reserve = 11,694,047,232 bytes. This confirms host-dependent fixture portability gap, not a failure of frozen physics. Repeated twice using TMPDIR on workspace volume with >19 GB free, no patch to runner/verifier. External Python sys.settrace guard independent of the runner's sys.setprofile, explicitly aborts process on known native entry name; it is a name-based call guard and not a universal proof against arbitrary hidden operations.

Both reruns exit 0, print negatives 11/preflight_ok, identical local bytes. Output is identical as JSON to committed v5 preflight except static_preflight.host_identity:
- A/D declared host_identity: `d282-run:9935e1ac4ec6c9c7`; local host_identity: `74cd865b846f:90f7ad191093bd0b` (different runtime namespace, not a cryptographically authenticated physical host).
- Local output SHA256 both times: `aa818076c5867f39dec909f4756ae2698be27c639ddf6c8ef6228ff54d1b44db`.
- Original committed output SHA256: `71791395990057b46f754450f62d1947d52082c2df4c4c5998ac4e0808fc2009`.

- Default failure: 9 ARMED, no FORBIDDEN; reruns each 9 ARMED, no FORBIDDEN; fault probe 1 ARMED, no FORBIDDEN. Real global claim path was absent before/after locally; all fake claims disposable. No native calls observed, no actual remote storage acceptance.

## 4. Additional measured blocking defect

Direct runner create_claim short-write replication reproduces exactly D's 36→5 bytes, returned SHA256 equal to truncated payload. Additional test on persist_failure_receipt itself: injected os.write writes 5 bytes, helper returns successful target and empty errors; actual content hex 7b22657272, not valid JSON, sibling fallback absent. **The failure-receipt fallback is silently bypassed on a short write.** This is not merely a claim integrity risk: the failure evidence itself can become unreadable while helper marks persistence successful. fsync EIO after a complete payload leaves final file physically present, so consumed/uncertain claim status must not be inferred solely from an exception or nullable SHA. No retry from uncertainty.

Resource replication: begin local+remote files total 12126 logical bytes, 24576 allocated; quarantine fixture 10000 data bytes + manifest = 10150 logical / 16384 allocated omitted from archive-only allocated measurement. Different manifest label explains 10150 vs original D's 10160, not a science discrepancy. 256 one-byte files allocated 1048576 bytes on local filesystem, not a universal filesystem ratio. Same-device path passes disk check; second persist ENOSPC leaves a.bin on the remote surrogate. These are disposable filesystem tests, not true remote fault/quota tests. The stated absolute storage cap must be enforced pre-write for allocations (including all auxiliary files and in-flight partials); post-mirror accounting is insufficient.

## 5. Formal item decisions

| Gate | Result | Required next evidence |
|---|---|---|
| D1 | PARTIAL/BLOCKED | Local commit-chain self-reference removed; trusted D and user identity/release anchors must be defined independently and verified. Branch-specific fail-closed tests, controlled refusal for absent blob. |
| D2 | BLOCKED | One trusted atomic monotonic one-shot ledger across hosts/worktrees/rollback; authenticated remote identity and durable uncertain-state semantics. O_EXCL on host not sufficient. |
| D3 | BLOCKED / new local counterexample | Robust write-all/zero-progress/short-write detection; fsync + reread exact expected bytes before success; uncertain claim state with no-retry; exercise primary and fallback short writes, fsync failure after creation, all receipts failing after consumption. |
| D4 | BLOCKED | Full logical and allocated accounting, pre-write conservative reserve and partial/in-flight files, real independently identified remote quota/loss/ENOSPC tests. |
| D5 | Retraction maintained | No promotion of false historical root chain. |

A should correct v6 engineering gates and D should independently retest; no need to wait for the long run to detect these issues. Trusted identity, claim service and actual remote storage are external dependencies requiring real evidence rather than synthetic fixtures. D cannot issue admission now. No authorization for 68488 native transitions. GAP13, U10, common Phi OPEN, Stage 9b/10 not passed. This is an engineering/evidence reliability increment, not new natural-history machinery capability or Stage 9/10 evidence. Do not spend the one-shot budget to debug the runner.

## 6. Raw replication record (append-only)

Commands: in a disposable reconstruction of pinned reviewed bytes, set `PYTHONDONTWRITEBYTECODE=1`, `PYTHONPATH=<guard directory>`, `D_UH2_TRACE_LOG=<unique log>`; run `python -B <checkout>/science/Q-GAP13-5_UH2_CONTINUOUS/verify_uh2_origin200_long_runner.py`; first default TMPDIR, then TMPDIR on workspace volume with sufficient space for two repetitions. Probe command: `python -B d_v5_readback_probe.py <checkout>`, same guard and workspace TMPDIR. Probe uses no native execution path. To rerun, extract exact guard and probe sources below into isolated files; use reviewed commit, not an unpinned current checkout.

### guard/sitecustomize.py
SHA256: `0c8bd3c6828c300ad141f9f9632e06c6a9eba91f9531cf4636b7c783b89c193a`


```python
import os, sys
log = os.environ["D_UH2_TRACE_LOG"]
def rec(s):
    with open(log, "a", encoding="utf-8") as f: f.write(s+"\n")
def trace(frame, event, arg):
    if event == "call" and "/u1r/" in frame.f_code.co_filename.replace("\\", "/"):
        n = frame.f_code.co_name
        if n.startswith(("step","advance","evolve","_evolve","prepare","_prepare")) or n in ("_successor","physical","_physical","step_law","_input_one","input_one","age_one","gate_one","widened","_decoded_expression","_formation_permit","shared_prepare"):
            rec("FORBIDDEN "+str(os.getpid())+" "+n)
            os._exit(97)
    return None
rec("ARMED "+str(os.getpid()))
sys.settrace(trace)
```

### d_v5_readback_probe.py
SHA256: `0fe03f9a6e43bfd0a5ac834747a29652953c80fddb8f33a0962eb02f5ac89c5f`


```python
"""D readback probe. Only temporary filesystem writes; no authority or native steps."""
import errno, hashlib, json, os, sys, tempfile
from pathlib import Path
from unittest.mock import patch
root = Path(sys.argv[1]).resolve()
sys.path.insert(0, str(root / "science/Q-GAP13-5_UH2_CONTINUOUS"))
import uh2_origin200_long_runner as r
assert hashlib.sha256(Path(r.__file__).read_bytes()).hexdigest() == "d62c778c564a2b2e363edcf77366e91689f38c85e29d8231c7c279797207ba68"
assert not r.GLOBAL_CLAIM_PATH.exists()
import uh2_segment_archive as a
out = {}
with tempfile.TemporaryDirectory(prefix="d_v5_readback_") as td:
    t=Path(td)
    payload=b"0123456789abcdefghijklmnopqrstuvwxyz"
    real_write=os.write
    def short(fd,b): return real_write(fd,b[:5])
    with patch.object(r.os,"write",short):
        p=t/"claim"
        returned=r.create_claim(p,payload)
        data=p.read_bytes()
        out["short_write"]={"expected_bytes":len(payload),"actual_bytes":len(data),"actual_hex":data.hex(),"returned":returned,"expected_sha256":r.sha(payload),"matches_partial":returned==r.sha(data)}
        assert len(data)==5 and returned==r.sha(data) and returned!=r.sha(payload)
        result=t/"result.json"
        target,errors=r.persist_failure_receipt(result,{"state":"FAILED","error":"TEST"})
        try: json.loads(result.read_bytes()); valid=True
        except json.JSONDecodeError: valid=False
        out["short_failure_receipt"]={"reported_success":target==str(result) and errors==[],"actual_hex":result.read_bytes().hex(),"valid_json":valid,"sibling_exists":result.with_name(result.name+".FAILURE_FALLBACK.json").exists()}
        assert out["short_failure_receipt"]["reported_success"] and not valid and not out["short_failure_receipt"]["sibling_exists"]
    p=t/"fsync_claim"
    with patch.object(r.os,"fsync",side_effect=OSError(errno.EIO,"injected fsync")):
        try: r.create_claim(p,payload); raise AssertionError("no EIO")
        except OSError as e: out["fsync"]={"errno":e.errno,"exists":p.exists(),"size":p.stat().st_size}
    assert out["fsync"]=={"errno":5,"exists":True,"size":36}
    L,R=t/"local",t/"remote"
    a.begin(L,r.ROOT_GZ.read_bytes(),r.ROOT_SHA,r.SEGMENT_SIZE)
    a.begin(R,r.ROOT_GZ.read_bytes(),r.ROOT_SHA,r.SEGMENT_SIZE)
    logical=sum(p.stat().st_size for p in [*L.iterdir(),*R.iterdir()])
    allocation=r.allocated_tree_bytes([L,R])
    q=t/"quarantine";q.mkdir()
    qbytes,_=r.persist_oversize_quarantine(q,"sample",b"x"*10000,a)
    qalloc=r.allocated_tree_bytes([q])
    out["accounting"]={"begin_logical":logical,"begin_allocated":allocation,"quarantine_logical":qbytes,"quarantine_allocated":qalloc,"archive_allocated_after_quarantine":r.allocated_tree_bytes([L,R]),"same_device":L.stat().st_dev==R.stat().st_dev}
    assert logical==12126 and out["accounting"]["archive_allocated_after_quarantine"]==allocation
    r.check_resources(L,R,0)
    out["accounting"]["same_device_resource_check_passed"]=True
    one=t/"small";one.mkdir()
    for k in range(256): (one/str(k)).write_bytes(b"x")
    out["small_files"]={"logical":256,"allocated":r.allocated_tree_bytes([one])}
    s=a.segpath(L,1);a.mkdir(s);a.persist(s/"a.bin",b"a");a.persist(s/"b.bin",b"b")
    orig=a.persist
    def fail_second(p,b,*args,**kwargs):
        if p.name=="b.bin": raise OSError(errno.ENOSPC,"injected second mirror write")
        return orig(p,b,*args,**kwargs)
    with patch.object(a,"persist",fail_second):
        try: r.mirror_segment(L,R,1,a); raise AssertionError("no ENOSPC")
        except OSError as e: out["mirror"]={"errno":e.errno,"remaining":sorted(p.name for p in a.segpath(R,1).iterdir())}
    assert out["mirror"]["remaining"]==["a.bin"]
assert not r.GLOBAL_CLAIM_PATH.exists()
print(json.dumps(out,indent=2,sort_keys=True))
```

### probe.json
SHA256: `3d9ec0eb0ee9cf62de038e51cfc8272cecdedb6713e17fc7a42683f1dc3d8f1a`


```json
{
  "accounting": {
    "archive_allocated_after_quarantine": 24576,
    "begin_allocated": 24576,
    "begin_logical": 12126,
    "quarantine_allocated": 16384,
    "quarantine_logical": 10150,
    "same_device": true,
    "same_device_resource_check_passed": true
  },
  "fsync": {
    "errno": 5,
    "exists": true,
    "size": 36
  },
  "mirror": {
    "errno": 28,
    "remaining": [
      "a.bin"
    ]
  },
  "short_failure_receipt": {
    "actual_hex": "7b22657272",
    "reported_success": true,
    "sibling_exists": false,
    "valid_json": false
  },
  "short_write": {
    "actual_bytes": 5,
    "actual_hex": "3031323334",
    "expected_bytes": 36,
    "expected_sha256": "74e7e5bb9d22d6db26bf76946d40fff3ea9f0346b884fd0694920fccfad15e33",
    "matches_partial": true,
    "returned": "c565fe03ca9b6242e01dfddefe9bba3d98b270e19cd02fd85ceaf75e2b25bf12"
  },
  "small_files": {
    "allocated": 1048576,
    "logical": 256
  }
}
```

### local_result_1.json
SHA256: `aa818076c5867f39dec909f4756ae2698be27c639ddf6c8ef6228ff54d1b44db`


```json
{"fake_failure_path":{"attempt_before_call":true,"claims_created":true,"failure_receipt":true,"fake_calls":1,"native_calls":0,"no_event":true},"limits":{"fake_mechanism_test_only":true,"no_full_long_run":true,"no_native_admission":true,"no_real_authority_acceptance":true,"no_repo_claim":true},"native_calls":0,"negative_count":11,"negatives":[{"exit":1,"test":"no_args"},{"exit":2,"test":"bad_mode"},{"exit":1,"test":"execute_missing_args"},{"exit":1,"test":"missing_authority"},{"exit":1,"test":"wrong_schema"},{"exit":1,"test":"self_created_untrusted_authority"},{"exit":1,"test":"fake_commit_under_repo_refused"},{"rejected":"ValueError","test":"D2_changed_bound_path_refused"},{"rejected":"SystemExit","test":"D4_low_disk_refused_before_claims"},{"exit":2,"test":"D3_remote_claim_failure_receipt"},{"exit":2,"test":"D3_result_receipt_fallback"}],"runner_sha256":"d62c778c564a2b2e363edcf77366e91689f38c85e29d8231c7c279797207ba68","schema":"uh2-origin200-long-runner-v5-preflight/v1","scope":"zero-native runner trust/refusal/path/resource/claim-failure preflight; no native execute; fake-step harness in temp only","static_preflight":{"archive_interface_sha256":"ee683b473fe8a5aea755364754f250daaee0272818c95a41e6f66e51b1b48a4e","budget":68488,"caps":{"attempt":4096,"boundary":16384,"event":65536,"verified":4096},"cursor":0,"host_identity":"74cd865b846f:90f7ad191093bd0b","native_calls":0,"profile":"unified","reserve_bytes":2147483648,"root_gzip_sha256":"fecfe43a156bd41a37630eea64c791fb15fcaf2c9a334ff90fb0e7f60a179a5f","root_sha256":"e941beb38a11d2e982d01ee6ea7f766b7c52b25b011717a77772fbbd7309c75e","runner_sha256":"d62c778c564a2b2e363edcf77366e91689f38c85e29d8231c7c279797207ba68","segment_size":128,"storage_bound_bytes":9546563584,"tape_tokens":68488,"tick":0}}
```

### verify_default_tmp.stderr
SHA256: `3291a23c31c8892194cef5090f571079c9f4265597c8a68b684c94b590e792d7`


```text
Traceback (most recent call last):
  File "/workspace/scratch/eaf963060a5a/v5_audit/reconstructed/science/Q-GAP13-5_UH2_CONTINUOUS/uh2_origin200_long_runner.py", line 269, in run_authorized
    check_resources(local, remote, 0)
  File "/workspace/scratch/eaf963060a5a/v5_audit/reconstructed/science/Q-GAP13-5_UH2_CONTINUOUS/uh2_origin200_long_runner.py", line 229, in check_resources
    raise RuntimeError('disk free below remaining storage bound + reserve')
RuntimeError: disk free below remaining storage bound + reserve

During handling of the above exception, another exception occurred:

Traceback (most recent call last):
  File "/workspace/scratch/eaf963060a5a/v5_audit/reconstructed/science/Q-GAP13-5_UH2_CONTINUOUS/verify_uh2_origin200_long_runner.py", line 135, in <module>
    runner.run_authorized(a3, step_fn=lambda w:(calls3.append(1),(_ for _ in ()).throw(RuntimeError('no call')))[1])
  File "/workspace/scratch/eaf963060a5a/v5_audit/reconstructed/science/Q-GAP13-5_UH2_CONTINUOUS/uh2_origin200_long_runner.py", line 271, in run_authorized
    refusal(str(exc))
  File "/workspace/scratch/eaf963060a5a/v5_audit/reconstructed/science/Q-GAP13-5_UH2_CONTINUOUS/uh2_origin200_long_runner.py", line 54, in refusal
    def refusal(msg): raise SystemExit('REFUSED: ' + msg)
                      ^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^
SystemExit: REFUSED: disk free below remaining storage bound + reserve

During handling of the above exception, another exception occurred:

Traceback (most recent call last):
  File "/workspace/scratch/eaf963060a5a/v5_audit/reconstructed/science/Q-GAP13-5_UH2_CONTINUOUS/verify_uh2_origin200_long_runner.py", line 138, in <module>
    assert ex.code==2 and calls3==[]
           ^^^^^^^^^^^^^^^^^^^^^^^^^
AssertionError
```

### verify_1.stdout
SHA256: `7937fa1f0863cfe2c39159b1f586248ed05b25e5816bd052cae4edf123c7f8ab`


```text
runner d62c778c564a2b2e363edcf77366e91689f38c85e29d8231c7c279797207ba68 negatives 11 preflight_ok
```

### verify_2.stdout
SHA256: `7937fa1f0863cfe2c39159b1f586248ed05b25e5816bd052cae4edf123c7f8ab`


```text
runner d62c778c564a2b2e363edcf77366e91689f38c85e29d8231c7c279797207ba68 negatives 11 preflight_ok
```

### trace_default_tmp.log
SHA256: `ffa306e315a233aba423c221c8abb10757f8d8aa20c1ce2aebbf423b57ed5f5f`


```text
ARMED 7
ARMED 8
ARMED 9
ARMED 10
ARMED 11
ARMED 12
ARMED 13
ARMED 14
ARMED 15
```

### trace_1.log
SHA256: `f7893fc14f1c2579ad24a04e458eb80b2280d28b2d186cdcc3ebd71060970d65`


```text
ARMED 10
ARMED 11
ARMED 12
ARMED 13
ARMED 14
ARMED 15
ARMED 16
ARMED 17
ARMED 18
```

### trace_2.log
SHA256: `1d4837934536ea7a56124f7e9507d0bd90fb46c5dc121ef4b2c5f02ad698031a`


```text
ARMED 22
ARMED 23
ARMED 24
ARMED 25
ARMED 26
ARMED 27
ARMED 28
ARMED 29
ARMED 30
```

### trace_probe.log
SHA256: `643a68a63e91b286bd62ba0b6cd98604b7e552cdaa6032b5804203c87a3972f4`


```text
ARMED 6
```

Both rerun stderr files empty. Rerun output bytes identical (cmp exit 0). Local global claim absent at final check. No admission.
