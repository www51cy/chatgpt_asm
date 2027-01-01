"""Evidence-only audit. Derive relations on archived snapshots, no machine advance."""
import gzip, hashlib, json, sys
from pathlib import Path
root=Path(__file__).resolve().parents[2]
sys.path.insert(0,str(root/'bases/U1-R/src'))
from u1r import state as S, relations as R
def sha(p):return hashlib.sha256(p.read_bytes()).hexdigest()
def art(n,file):return next((root/'artifacts').glob(f'U1H{n}_*/u1h{n}_'+file))
def canon(x):return json.loads(json.dumps(x))
def rows(x):return tuple(map(tuple,x))
def diff(x,y):return [[i,j,v,w] for i,(a,b) in enumerate(zip(x,y,strict=True)) for j,(v,w) in enumerate(zip(a,b,strict=True)) if v!=w]
def load(n,h):
    p=art(n,'events.jsonl.gz')
    assert sha(p)==h
    pins=json.loads(art(n,'pins.json').read_text())
    for path,d in pins['sources'].items():assert sha(root/path)==d
    assert sha(p.parent/f'candidate/candidate_ord{n-10}.py')==pins['candidate_sha256']
    with gzip.open(p) as f:data=list(map(json.loads,f))
    ev={(r['arm'],r['step']):r['event'] for r in data}
    assert len(ev)==len(data)=={17:35,18:15}[n]
    return [[ev['candidate_ord_'+arm,i] for i in range(len(data)//5)] for arm in ('actual','qual_only')]
p=art(19,'analysis_result.json')
assert sha(p)=='e66a50d90dd26fb98896daaa0615d33a385dd648eeba90611aaf47c2c1aca0e8'
claim=json.loads(p.read_text())['fixed_evidence']
a,b=load(17,'da842aae2e2f456373eda4f65ec779863ed464c8a4623b1fb8e3b9f2bcf4e488')
report=dict(reviewed='31cf31da2bd0f54e521d9848df17ccd27925836a',machine_transitions=0,analysis_sha256=sha(p),arms=[])
target=(0,9)
assert diff(a[5]['image']['base']['rows'],b[5]['image']['base']['rows'])==[[0,9,1,0]]
assert a[6]['history']==b[6]['history'] and diff(a[6]['pre_rel'],b[6]['pre_rel'])==[[0,9,1,0]]
for chain,v in [(a,1),(b,0)]:
    before,e=chain[5:]
    assert before['tick']==41063 and e['tick']==41064
    assert before['firstfill']==[[0,0,v]] and before['after']==e['before']
    assert before['image']['base']['rows'][1][1]==2
    X=rows(e['pre_rel']);H=rows(e['history'])
    assert e['active']==[1] and e['occupied']==[0,1] and X[0][1]==1 and X[1][1]==2
    assert not e['age_releases'] and not e['gate'] and all(edit[0]==1 for edit in e['input_changes'])
    assert X[0]==tuple(before['image']['base']['rows'][0])
    assert X[0][9:11]==(v,3) and X[0][9:101].count(3)==90 and H[0][9]==3
    assert X[1][2]==0 and X[1][4]==1 and H[1][4]==0
    offered=[];eligible=[];readers=[]
    for k in range(0,92,4):
        au={}
        r=R.derive(X,1,k,41064,[0,1],[1],audit=au)
        if r:
            offered.append(r)
            keys=[f for f in set(dict(r.reads))|{(1,0)} if X[f[0]][f[1]]!=H[f[0]][f[1]]]
            if keys and r.writes:eligible.append(r)
        used=dict(au['consumed'])
        if target not in used:continue
        assert used[target]==v
        if k==76:
            assert r.kind=='WRITE' and dict(r.writes)=={target:1} and used[1,4]==1
            assert set(keys)>={target,(1,4)}
        else:
            assert r is None and au['reason']=='seal-guard' and used[0,10]==3
            assert X[1][9+k:11+k]==(1,1)
        readers.append(dict(address=k,reason=au['reason'],writes=au['writes'],material_reads=[(f,x) for f,x in used.items() if f[0]==0 and f[1]>=9]))
    assert [r['address'] for r in readers]==[48,60,76,84,88]
    assert canon(list(map(vars,offered)))==e['offered'] and canon(list(map(vars,eligible)))==e['activated']
    Y,accepted,conf,status=R._compose_derived(X,eligible,41064)
    assert status=='COMMIT' and canon(Y)==e['image']['base']['rows']
    assert canon([vars(r) for r in sorted(accepted,key=lambda z:z.address)])==e['accepted']
    assert Y[0][9]==1 and Y[1][1]==3
    au={}
    assert R.derive(S.patch(Y,{(1,1):2}),1,0,41064,[0,1],[1],audit=au) is None
    assert au['reason']=='seal-guard' and dict(au['consumed'])[target]==1
    report['arms'].append(dict(value=v,windows=23,offered=len(offered),activated=len(eligible),accepted=len(accepted),readers=readers,postwrite_attempt=au['reason']))
x,y=a[6],b[6]
assert x['image']['base']==y['image']['base'] and x['image']['base']['cursor']==len(x['image']['base']['tape'])==8
assert diff(x['image']['history'],y['image']['history'])==[[0,9,1,0]]
assert [i['address'] for i,j in zip(x['accepted'],y['accepted'],strict=True) if i!=j]==[76]
assert [{k:v for k,v in z.items() if k!='reads'} for z in x['accepted']]==[{k:v for k,v in z.items() if k!='reads'} for z in y['accepted']]
assert claim['u1h17_idx72_last_tick_41064']['actual_qual_only_final_base_equal']
a,b=load(18,'f6dfe6c4359ff1cb6505a8b77cdb0440cdeb89ef22081a8b6d56b2eb9d8b36bf')
for x,y in zip(a,b,strict=True):
    assert x['image']['history']==y['image']['history'] and x['image']['base']['rows']==y['image']['base']['rows']
assert a[2]['accepted']==b[2]['accepted'] and a[2]['image']==b[2]['image']
assert [sum(z['kind']=='LOAD' and z['address']==28 for z in arm[1]['accepted']) for arm in (a,b)]==[1,0]
assert not claim['u1h18_idx124']['c6_output_difference']
report.update(h17_final_base_equal=True,h17_final_history_diff=[[0,9,1,0]],h18_load28_counts=[1,0],h18_matched_row_differences=0)
print(json.dumps(report,indent=2))
