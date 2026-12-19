import runpy,contextlib,io,json,gzip
from pathlib import Path
p=Path('artifacts/U1_FUTURE_STATE_CLOSURE/u1_evo')
with contextlib.redirect_stdout(io.StringIO()):
 g=runpy.run_path(str(p/'verify75_structural.py'))
from asm_core.law import local
step,donors,T,R,rows=g['step'],g['donors'],g['T'],g['R'],g['rows']
actual={}
for line in gzip.open(p/'runs75_A_replication/states.jsonl.gz','rt'):
 t,ns=json.loads(line)
 if t in {e['tick']+2 for e in R}:actual[t]={n[0]:n for n in ns}
def contributions(x,ch):
 s=[local(list(x[i*14:i*14+7]),list(x[i*14+7:i*14+14]),ch,i) for i in range(3)]
 return [[i,d,None if d is None else s[d][s[d][0]%7],False if d is None else s[i][0]==0] for i,d in enumerate(donors(x))]
out=[]
for e in R:
 t,u=e['tick'],e['uid']; z=step(rows[t-1][u][3][:48],T[t]); x=list(z);x[e['address']]=e['new']; a=step(z,T[t+1]);b=step(x,T[t+1]); ca=contributions(a,T[t+2]);cb=contributions(b,T[t+2]); aa,bb=step(a,T[t+2]),step(b,T[t+2]);out.append(dict(tick=t,without=ca,with_redirect=cb,next_content_diff=sum(i!=j for i,j in zip(aa,bb)),actual_content_match=list(bb)==actual[t+2][u][3][:48],actual_gate=g['gate'](bb)))
print(json.dumps(out))
