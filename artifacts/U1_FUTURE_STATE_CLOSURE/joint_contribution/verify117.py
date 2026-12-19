"""Offline §117 verifier: zero whole-machine steps."""
from run117 import *
import csv
p,start,fresh=prepare();assert start==read_checkpoint(OUT/'fact/start.json')
assert H(OUT/'fact/start.json')=='e7e8ee9cce5fc61552c86f8c46972f977663ba2894b0a0917a81e828c509eb51'
old=dict(map(json.loads,gzip.open(D/'states.jsonl.gz','rt')));old_e=json.load(gzip.open(D/'events.json.gz'));rows={};events={};metrics=[];matrix=[]
node=lambda s,t,u:next(n for n in s[t] if n[0]==u)
for name,cut in [('fact',3157),('remove_first',3247),('remove_second',3351)]:
    d=OUT/name;s=rows[name]=dict(map(json.loads,gzip.open(d/'states.jsonl.gz','rt')));e=events[name]=json.load(gzip.open(d/'events.json.gz'));assert list(s)==list(range(cut+1,6094))
    with (d/'attempts.jsonl').open() as f:
        for i,t in enumerate(s,1):assert json.loads(next(f))==['attempt',t,i] and json.loads(next(f))==['done',t,i]
        assert json.loads(next(f))==['end',len(s),len(s),'BUDGET_COMPLETE'] and not f.read()
    cp=read_checkpoint(d/'start.json');q=restore_exact(fresh,cp);end=read_checkpoint(d/'end.json');qend=restore_exact(fresh,end);assert ns(qend)==s[6093]
    if name!='fact':
        assert cp==read_checkpoint(OUT/'fact'/f'cut{cut}.json');v=read_checkpoint(d/'withdrawn.json');qv=restore_exact(fresh,v)
        assert set(q.joint_token)-set(qv.joint_token)=={(1,2)};assert all(q.joint_token[k]==x for k,x in qv.joint_token.items())
        a,b=cp['payload'],v['payload'];assert all(a[k]==b[k] for k in a if k!='pool_state');aa,bb=dict(a['pool_state']['items']),dict(b['pool_state']['items']);assert {k for k in aa if aa[k]!=bb[k]}=={'joint_token'}
    loss=next((t for t in s if node(s,t,2)[3][72:74]!=[1,1]),None)
    if loss is not None:assert any(x['tick']==loss and x['uid']==2 and x['address'] in (72,73) and x['changed'] for x in e['generic_writes'])
    b=[x for x in e['events'] if x[0]=='BIRTH'];bt=b[0][1] if b else None;pc=next((x['pc'] for x in e['trace'] if x['uid']==2 and x['tick']==bt and x['op']==4),None)
    metrics.append(dict(arm=name,steps=len(s),first_diff112=next((t for t in s if s[t]!=old[t]),None),equal112=sum(s[t]==old[t] for t in s),opcode_loss=loss,birth=bt,birth_pc=pc,successor_word=b[0][5][24:28] if b else None,compose=[x['tick'] for x in e['joint_events'] if x['kind']=='compose'],full=next((t for t in s if any(n[0]==3 and all(v is not None for v in n[3]) for n in s[t])),None)))
    for t in sorted(set([cut+1,6093]+([loss] if loss else [])+([bt] if bt else []))):
        for n in s[t]:matrix.append([name,t,n[0],n[1],n[5],n[6],*n[3][72:76],sum(v is not None for v in n[3][:48]),sum(v is not None for v in n[3][48:])])
for name,t,expected in [('remove_first',3248,[(2,20,0,2),(2,43,0,2)]),('remove_second',3352,[(2,6,0,2),(2,42,1,0)])]:
    a,b=rows['fact'][t],rows[name][t];assert [n[:3]+n[4:] for n in a]==[n[:3]+n[4:] for n in b];assert [(n[0],i,x,y) for n,m in zip(a,b) for i,(x,y) in enumerate(zip(n[3],m[3])) if x!=y]==expected
assert metrics[0]['opcode_loss'] is None and metrics[0]['birth']==6093 and metrics[0]['birth_pc']==6 and metrics[0]['compose']==[3248,3352]
assert metrics[1]['opcode_loss']==3378 and metrics[1]['birth']==5198 and metrics[1]['birth_pc']==5 and metrics[1]['first_diff112']==5289 and metrics[1]['equal112']==2041
assert next(x for x in events['remove_first']['events'] if x[0]=='BIRTH')==next(x for x in old_e['events'] if x[0]=='BIRTH')
assert metrics[2]['opcode_loss']==6022 and metrics[2]['birth'] is None and metrics[2]['compose']==[] and metrics[2]['full'] is None
assert sum(m['steps'] for m in metrics)==8524
with (P/'matrix117.csv').open('w',newline='') as f:
    w=csv.writer(f,lineterminator='\n');w.writerow(['arm','tick','uid','parent','live','pc','m72','m73','m74','m75','content_filled','program_filled']);w.writerows(matrix)
print(enc(dict(metrics=metrics,steps=8524,offline_steps=0,attempt_rows=17051,first_cut_changes=[[2,20,0,2],[2,43,0,2]],second_cut_changes=[[2,6,0,2],[2,42,1,0]],matrix_rows=len(matrix),fact_start_exact=True,nonempty_cuts_recovered=2,first_withdrawal_birth_matches112=True)))
