"""Fixed matched material restoration after actual §224 feedback. No new law."""
import csv,gzip,hashlib,json,sys
from pathlib import Path
T=Path(__file__).resolve().parent; F=T.parent; R=T.parents[2]
for d in ('generator_supplier_coexistence','production_opportunity_closure'):sys.path.insert(0,str(F/d))
from run206 import exact,row,step,load
from segment205 import load_end,segment
from checkpoint import capture_checkpoint,_decode,_canonical_bytes
from engineering.candidates.u1_cross_source_generator import CrossSourceGeneratorPool as C
H=lambda b:hashlib.sha256(b).hexdigest(); A=F/'coexisting_branch_condition/run200'; S=F/'cross_source_generator_composition/run224'; O=T/'run225'
ARMS=('parent','child','both'); CUT=18432; END=22132; BOUNDS=(CUT,20480,END)
def baseline():
    for line in (A/'SHA256SUMS').read_text().splitlines():
        h,name=line.split(None,1); q=A/name;assert H(q.read_bytes() if q.exists() else gzip.decompress(Path(str(q)+'.gz').read_bytes()))==h
    cp=load_end(S/'seg00'); p=exact(cp,C);assert p._next_tick==CUT
    for i in (1,2):
        assert _canonical_bytes(load_end(S/f'seg{i-1:02d}'))==_canonical_bytes(load(S/f'seg{i:02d}/start.json.gz'));load_end(S/f'seg{i:02d}')
    with gzip.open(A/'states.jsonl.gz','rt') as f:
        control=next(ns for t,ns in map(json.loads,f) if t==CUT-1)
    actual=row(p); assert [(x[0],x[1],x[2],x[4],x[5],x[9]) for x in actual]==[(x[0],x[1],x[2],x[4],x[5],x[9]) for x in control]
    diffs=[dict(uid=x[0],addr=i,old=a,new=b) for x,y in zip(actual,control) for i,(a,b) in enumerate(zip(x[3],y[3])) if a!=b];assert len(diffs)==6 and all(d['old'] in (0,1,2) and d['new'] in (0,1,2) for d in diffs)
    return cp,control,diffs

def start_for(arm,cp,diffs):
    p=exact(cp,C); ids={n.uid for n in p.nodes.values() if arm=='both' or n.live==(arm=='parent')}; edits=[d for d in diffs if d['uid'] in ids];assert len(edits)=={'parent':2,'child':4,'both':6}[arm]
    for d in edits:
        n=p.nodes[d['uid']];assert n.mem[d['addr']]==d['old'];n.mem[d['addr']]=d['new']
    out=capture_checkpoint(p,run_id='225-'+arm);exact(out,C)
    a,b=cp['payload'],out['payload']; assert {k:v for k,v in a.items() if k not in ('nodes','run_id')}=={k:v for k,v in b.items() if k not in ('nodes','run_id')}
    for na,nb in zip(map(_decode,a['nodes']),map(_decode,b['nodes'])):
        assert {k:v for k,v in na.items() if k!='mem'}=={k:v for k,v in nb.items() if k!='mem'}
        assert [(i,x,y) for i,(x,y) in enumerate(zip(na['mem'],nb['mem'])) if x!=y]==[(d['addr'],d['old'],d['new']) for d in edits if d['uid']==na['uid']]
    return out,edits
if __name__=='__main__':
    arg=sys.argv[1]
    if arg=='preflight':
        cp,control,diffs=baseline();print(json.dumps(dict(base=cp['sha256'],tape=cp['payload']['input_tape_sha256'],diffs=diffs,control=control,starts={a:start_for(a,cp,diffs)[0]['sha256'] for a in ARMS}),sort_keys=True));sys.exit()
    proto=json.loads((T/'PREREG225.json').read_text());assert H(Path(__file__).read_bytes())==proto['runner_sha256'] and H((R/'engineering/candidates/u1_cross_source_generator.py').read_bytes())==proto['candidate_sha256']
    if arg=='prepare':
        cp,control,diffs=baseline();assert cp['sha256']==proto['base'];O.mkdir(exist_ok=False)
        for a in ARMS:
            x,edits=start_for(a,cp,diffs);assert x['sha256']==proto['starts'][a];d=O/a;d.mkdir();(d/'start.json.gz').write_bytes(gzip.compress(_canonical_bytes(x),mtime=0))
        print('prepared',flush=True)
    else:
        a=arg;i=int(sys.argv[2]);assert a in ARMS;d=O/a;prior=d/f'seg{i-1:02d}' if i else None;cp=load_end(prior) if prior else load(d/'start.json.gz');assert cp['payload']['next_tick']==BOUNDS[i];assert i or cp['sha256']==proto['starts'][a]
        result=segment(d/f'seg{i:02d}',cp,BOUNDS[i+1],lambda c:exact(c,C),row,step,limit=2048,prior=prior);print(json.dumps(dict(arm=a,end=BOUNDS[i+1],sha=result['sha256'])),flush=True)
