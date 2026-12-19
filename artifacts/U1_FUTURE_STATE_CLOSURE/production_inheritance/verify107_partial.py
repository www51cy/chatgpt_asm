"""Verify failed fixed run without replay; no new machine steps."""
import gzip,json,hashlib,copy,sys
from pathlib import Path
P=Path(__file__).resolve().parent;ROOT=P.parents[2];D=P/'run107'
sys.path.insert(0,str(ROOT/'bases/U1/G14J/source'));sys.path.insert(0,str(ROOT/'engineering/interfaces'))
from checkpoint import read_checkpoint
from asm_core._bootstrap.isa import decode_instruction
H=lambda p:hashlib.sha256(p.read_bytes()).hexdigest()
for l in (D/'SHA256SUMS').read_text().splitlines():
 h,f=l.split(maxsplit=1);assert H(D/f)==h
rows={};events={};birth={}
for k,d,cut in [('105','mature_coverage',2248),('106','read_boundary_coverage',2240)]:
 d=P.parent/d/'original'
 for l in (d/'SHA256SUMS').read_text().splitlines():
  h,f=l.split();assert H(d/f)==h
 rows[k]={t:n for t,n in map(json.loads,gzip.open(d/'states.jsonl.gz','rt')) if t<=3157}
 events[k]=json.load(gzip.open(d/'events.json.gz'));birth[k]=next(n for n in rows[k][cut] if n[0]==1)
with (D/'attempts.jsonl').open() as f:
 for i in range(3158):
  a='105-prefix' if i<=2248 else '105-105-105'
  assert json.loads(next(f))==['attempt',a,i,i+1]
  assert json.loads(next(f))==['done',a,i,i+1]
 assert not f.read()
assert read_checkpoint(D/'105-birth.json')==read_checkpoint(D/'105-105-105/start.json')
with gzip.open(D/'105-105-105/states.jsonl.gz','rt') as f:
 for t in range(2249,3158):assert json.loads(next(f))==[t,rows['105'][t]]
 assert not f.read()
assert 'AssertionError: seal_band' in (D/'traceback.txt').read_text()
assert not (D/'105-105-105/events.json.gz').exists() and not (D/'105-105-105/end.json').exists()
assert [p.name for p in D.iterdir() if p.is_dir()]==['105-105-105']
diff=[[i,a,b] for i,(a,b) in enumerate(zip(birth['105'][3],birth['106'][3])) if a!=b];assert [x[0] for x in diff]==[2,4,7,8,46,74]
program={k:list(decode_instruction(n[3],6)) for k,n in birth.items()};assert program=={'105':[1,4],'106':[1,1]}
first={k:next(x for x in events[k]['trace'] if x['uid']==1 and x['pc']==6 and x['tick']>birth[k][4]) for k in birth}
assert all(x['op']==1 and x['ptr']==0 and x['arg']==program[k][1] for k,x in first.items())
seal=events['105']['seal_band'];assert seal==[[1,False],[2,False],[3,False],[4,False]]
birth_ids=[x[3] for x in events['105']['events'] if x[0]=='BIRTH' and 2248<x[1]<=3157]
expected=[x for x in seal if x[0] in birth_ids];wrong=[x for x in seal if 2248<x[0]<=3157];assert expected==[[2,False]] and wrong==[]
print(json.dumps(dict(status='BLOCKED',issued=3158,done=3158,prefix=2249,native_suffix_rows=909,unissued=8636,unstarted_arms=7,failed_ledger='seal_band',sealed_expected_suffix=expected,wrong_timestamp_filter=wrong,actual_failed_ledger_not_persisted=True,birth_differences=diff,pc6_decode=program,first_pc6=first,offline_steps=0),sort_keys=True,separators=(',',':')))
