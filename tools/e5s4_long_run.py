"""E5-S4: sparse long-history checkpoints and committed-prefix recovery.
Run from verified E4-I repository with interfaces and frozen base on PYTHONPATH.
No machine changes; an open segment is intentionally left uncommitted before replay.
"""
import json,time,resource,os,hashlib,sys,csv
from pathlib import Path
from prior import DriftProbe
from run import tape
from checkpoint import capture_checkpoint,restore_checkpoint,verify_checkpoint
from incremental_checkpoint import IncrementalCheckpointWriter,replay_from_manifest

OUT=Path(sys.argv[1]); OUT.mkdir(exist_ok=False)
T=65000; INTERVAL=20000
s=tape('T3'); p=DriftProbe(s); root=OUT/'incremental'; run_id='E5S4-T3'
w=IncrementalCheckpointWriter(root,checkpoint_every=INTERVAL,flush_every=100)
start=time.monotonic(); measurements=[]; w.start(p,run_id=run_id)
def record_stats(label,seconds):
    row=dict(label=label,next_tick=p._next_tick,seconds=round(seconds,3),peak_rss_kib=resource.getrusage(resource.RUSAGE_SELF).ru_maxrss,bytes=sum(f.stat().st_size for f in root.glob('*') if f.is_file()))
    measurements.append(row); print(row,flush=True)
for t in range(T):
    p.step(t)
    if (t+1)%INTERVAL==0 or t+1==T:
        a=time.monotonic(); w.record(p); record_stats('capture',time.monotonic()-a)
# At 65k, the new suffix exists only in an open segment; disk manifest still points to 60k.
w._delta_writer.flush()
manifest=json.loads((root/'manifest.json').read_text())
assert manifest['current_next_tick']==60000
# Read only committed files; do not finalize the open segment until recovery checked.
a=time.monotonic(); rebuilt=replay_from_manifest(root,checkpoint_index=len(manifest['checkpoints'])-1); record_stats('committed_replay',time.monotonic()-a)
assert verify_checkpoint(rebuilt)['next_tick']==60000
q=DriftProbe(s);restore_checkpoint(q,rebuilt);del rebuilt
for t in range(60000,T):q.step(t)
a=time.monotonic(); expected=capture_checkpoint(p,run_id=run_id); actual=capture_checkpoint(q,run_id=run_id); assert expected['sha256']==actual['sha256']; final_sha=expected['sha256']; del expected,actual,q
record_stats('recovered_5000_suffix',time.monotonic()-a)
w.close(); a=time.monotonic(); rebuilt=replay_from_manifest(root,checkpoint_index=0);assert rebuilt['sha256']==final_sha; del rebuilt
record_stats('full_delta_replay',time.monotonic()-a)
manifest=json.loads((root/'manifest.json').read_text()); assert manifest['current_next_tick']==T
summary=dict(ticks=T,interval=INTERVAL,committed_recovery_cut=60000,recovered_suffix_ticks=5000,final_sha256=final_sha,events=p.events,removed=p.removed,fields=len(vars(p)),measurement=measurements,total_seconds=round(time.monotonic()-start,3),checkpoints=manifest['checkpoints'],segments=manifest['segments'],input_sha256=hashlib.sha256(s.encode()).hexdigest())
(OUT/'summary.json').write_text(json.dumps(summary,indent=2,ensure_ascii=False)+'\n'); print('PASS',flush=True)
