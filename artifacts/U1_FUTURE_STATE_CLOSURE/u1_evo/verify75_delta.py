import json,gzip,hashlib,sys,copy
from pathlib import Path
sys.path.insert(0,'engineering/interfaces')
from incremental_checkpoint import _diff,apply_delta,canonical_json
from checkpoint import verify_checkpoint
p=Path('artifacts/U1_FUTURE_STATE_CLOSURE/u1_evo/runs75_A_replication')
H=lambda b:hashlib.sha256(b).hexdigest()
for l in (p/'SHA256SUMS').read_text().splitlines():
 h,f=l.split();assert H((p/f).read_bytes())==h
names=['initial.json','cp_4096.json','cp_16384.json','end.json']; prev=None; out=[]
for name in names:
 raw=(p/name).read_bytes(); cp=json.loads(raw); target=verify_checkpoint(cp); canon=canonical_json(target); row={'name':name,'next_tick':target['next_tick'],'raw_bytes':len(raw),'gzip_bytes':len(gzip.compress(raw,mtime=0)),'payload_sha256':H(canon.encode())}
 if prev is not None:
  ds=list(_diff(prev,target)); rebuilt=copy.deepcopy(prev)
  for op,path,b,a in ds:
   rebuilt=apply_delta(rebuilt,dict(op=op,path=path,before_json='' if op=='add' else canonical_json(b),after_json='' if op=='remove' else canonical_json(a)))
  assert canonical_json(rebuilt)==canon
  row.update(delta_ops=len(ds),delta_gzip_bytes=len(gzip.compress(canonical_json(ds).encode(),mtime=0)),replay_equal=True)
 prev=target;out.append(row)
r={'checkpoints':out,'original_9_hashes_verified':True,'full_machine_steps':0,'scope':'four sealed checkpoint payloads only; no intermediate history reconstruction','state_gzip_bytes':(p/'states.jsonl.gz').stat().st_size,'event_gzip_bytes':(p/'events.json.gz').stat().st_size,'attempt_gzip_bytes':len(gzip.compress((p/'attempts.jsonl').read_bytes(),mtime=0))}
print(json.dumps(r,indent=2))
