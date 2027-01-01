"""Recompute concrete historic arithmetic, then the predeclared finite fixture."""
import csv,json,hashlib,gzip
from pathlib import Path
from collections import Counter
from material_kernel import Config,image,step,values,HOLE
HERE=Path(__file__).resolve().parent
ROOT=HERE.parents[2]
BASE=ROOT/'artifacts/U1_FUTURE_STATE_CLOSURE'
PATHS=dict(r163='production_relation_causality/evidence_run163.csv',
           l171='witnessed_production_roles/lineage171.csv',
           e195='descendant_material_comparison/evidence195.csv',
           j195='descendant_material_comparison/evidence195.json',
           r230='content_route_coexistence/relations230.csv')
P={k:BASE/v for k,v in PATHS.items()}
def sha(p):return hashlib.sha256(p.read_bytes()).hexdigest()
def rd(k):
    with P[k].open(newline='') as f:return list(csv.DictReader(f))
def make_word(z,i,op,a,b,m,d):
    for j,v in enumerate((op,a,b,m,d)):
        if v is not None:z[i+j]=v

# All arithmetic actually executes from trit material, not expected output arguments.
# One complete rule window, other windows retain holes in opcode positions.
sm=Config(5,15,500)
arithmetic_ledger=[]
def sub_run(x,y,mod):
    z={6:x,7:y,8:mod}
    make_word(z,0,2,6,7,8,9)
    before=image(sm,z);end,e=step(sm,before)
    arithmetic_ledger.append(dict(before=list(before),after=list(end),event=e))
    assert e['status']=='COMMIT' and len(e['accepted'])==1
    assert e['accepted'][0]['reads']==[[6,x],[7,y],[8,mod]]
    return values(sm,end)[9]
r163=[]
for r in rd('r163'):
    x,y=map(int,(r['factual_address'],r['writer_off_address']))
    got=sub_run(x,y,92)
    assert got==(x-y)%92
    r163.append(got)
assert len(r163)==92 and sum(x!=0 for x in r163)==91
lineage=rd('l171')
strides=[]
for r in lineage:
    dest,src=int(r['new_destination']),int(r['new_source'])
    got=sub_run(dest,src,92)
    assert got==int(r['new_stride'])
    strides.append(got)
assert [r['used_stride'] for r in lineage[1:]]==list(map(str,strides[:-1]))
e195=next(r for r in rd('e195') if r['kind']=='consume')
native,product=int(e195['native']),int(e195['material'])
assert sub_run(native,product,3)==int(e195['result'])
j195=json.loads(P['j195'].read_text())
diff=[48+i for i,(a,b) in enumerate(zip(j195['candidate_successor']['program'],j195['control_successor']['program'],strict=True)) if a!=b]
assert len(diff)==16 and diff==j195['differing_birth_addresses']
rel230=rd('r230')
assert tuple(sum(int(r[k]) for r in rel230) for k in ('branches','native_landing_difference','delivery_advances'))==(2133,1768,130)

# Old and new mechanisms share the same material through B and C.
# Both compare arms keep addresses and all other trits identical.
# 8 windows, width 5. Data windows are incomplete (not protected).
c=Config(5,40,1000)
O,A,B,C=0,5,10,15
dest,src,m92,nat,prod,m3,stride,out=21,22,23,24,26,27,28,29
def run(r,arm):
    z={dest:int(r['new_destination']),src:int(r['new_source']),m92:92,
       nat:native,prod:0 if arm=='replace_product' else product,m3:3}
    make_word(z,O,None if arm=='remove_old_rule' else 2,dest,src,m92,stride)
    make_word(z,A,None if arm=='remove_new_rule' else 2,nat,prod,m3,B)
    make_word(z,B,None,stride,nat,m3,C)
    make_word(z,C,None,stride,nat,m3,out)
    state=image(c,z);records=[]
    for t in range(3):
        prev=state;state,e=step(c,state)
        assert e['status']=='COMMIT'
        records.append(dict(step=t+1,before=list(prev),after=list(state),event=e))
    x=values(c,state)
    return dict(pair=[int(r['parent']),int(r['child'])],arm=arm,stride=x[stride],
                B_op=x[B],C_op=x[C],output=x[out],steps=records)
arms=('actual','replace_product','remove_old_rule','remove_new_rule')
results=[]
for r in lineage:
    a,b,e,f=[run(r,k) for k in arms]
    assert a['output'] is not None and b['output'] is not None and a['output']!=b['output']
    assert e['output'] is None and f['output'] is None
    assert a['stride']==b['stride']==f['stride']==int(r['new_stride'])
    # Mechanism formation is physically committed ordinary material at B/C.
    for row in (a,b):
        steps=row['steps']
        assert [B,row['B_op']] in [e['write'] for e in steps[0]['event']['accepted']]
        assert [C,row['C_op']] in [e['write'] for e in steps[1]['event']['accepted']]
        assert [out,row['output']] in [e['write'] for e in steps[2]['event']['accepted']]
        assert all(any(e['window']==O and e['write']==[stride,row['stride']] for e in s['event']['accepted']) for s in steps)
        assert [e['window'] for e in steps[2]['event']['accepted']]==[O,A,B,C]
        assert all(e['cost']<=c.credit for e in (s['event'] for s in steps))
    results.extend((a,b,e,f))

report=dict(status='FINITE_MATERIAL_RULE_COMPOSITION_FIXED_ASSET_FIXTURE',
            source_commit='25ee97e6c39d1c056d0b5f468b9e1d2ecbe0b766',
            native_transitions=0, natural_run=False,
            input_sha256={str(p.relative_to(ROOT)):sha(p) for p in P.values()},
            source_sha256={p.name:sha(p) for p in (HERE/'material_kernel.py',HERE/'run_material_algebra.py',HERE/'PREREGISTRATION.md')},
            historical_arithmetic={'163_offsets':dict(sorted(Counter(r163).items())),
              '171_strides':strides,'195_result':int(e195['result']),'195_program_differences':diff,
              '230_summary':[2133,1768,130]},
            engineering_ticks={'arithmetic':len(r163)+len(lineage)+1,'composition':len(results)*3},
            config=dict(width=c.width,fields=c.fields,credit=c.credit,material_trits=c.width*c.fields),
            results=results)
# Full pre/post material and relation records stored losslessly and reproducibly.
ledger={'arithmetic':arithmetic_ledger,'composition':results}
packed=gzip.compress((json.dumps(ledger,sort_keys=True,separators=(',',':'))+'\n').encode(),mtime=0)
(HERE/'material_algebra_ledger.json.gz').write_bytes(packed)
report['ledger_sha256']=sha(HERE/'material_algebra_ledger.json.gz')
report['arithmetic_config']=dict(width=sm.width,fields=sm.fields,credit=sm.credit)
report['results']=[{k:v for k,v in r.items() if k!='steps'} for r in results]
(HERE/'material_algebra_result.json').write_text(json.dumps(report,indent=2,sort_keys=True)+'\n')
print(json.dumps({k:report[k] for k in ('status','engineering_ticks','historical_arithmetic','config')},ensure_ascii=False))
for r in results:print(r['pair'],r['arm'],r['stride'],r['B_op'],r['C_op'],r['output'])
