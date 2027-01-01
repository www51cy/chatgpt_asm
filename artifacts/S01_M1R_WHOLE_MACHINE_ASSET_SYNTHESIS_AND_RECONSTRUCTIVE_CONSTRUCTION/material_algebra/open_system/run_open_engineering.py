"""Fixed engineering tests; no blank natural origin, U1 native tick or search."""
import gzip,hashlib,json,csv
from pathlib import Path
from open_kernel import (Config,State,Body,FREE,PENDING,LIVE,HALTED,ABSENT,HOLE,
                         empty,encode,fields,legal,relations,commit,advance,checkpoint,restore,signature)
HERE=Path(__file__).resolve().parent
ROOT=HERE.parents[3]
OLD=HERE.parent/'material_algebra_ledger.json.gz'
G=ROOT/'artifacts/U1_R_G1/world.jsonl.gz'
E=ROOT/'artifacts/U1_FUTURE_STATE_CLOSURE/descendant_material_comparison/evidence195.csv'
def sha(p):return hashlib.sha256(p.read_bytes()).hexdigest()
def norm(x):return json.loads(json.dumps(x))
def body(c,fields0,epoch=1,born=0,parent=None,status=LIVE):
    return Body(status,epoch,born,parent,tuple(t for v in fields0 for t in encode(v,c.width)))
def write_word(z,i,word):z[i:i+5]=word

# 145 material preimages from earlier engineering proof. Not an execution
# of the old machine: reconstruct the shared arithmetic phase only.
with gzip.open(OLD,'rt') as f:old=json.load(f)
prev=json.loads((HERE.parent/'material_algebra_result.json').read_text())
assert sha(OLD)==prev['ledger_sha256']
reg=[]
for cat,rows in [('arithmetic',old['arithmetic']),('composition',[s for a in old['composition'] for s in a['steps']])]:
    cfg=prev['arithmetic_config' if cat=='arithmetic' else 'config']
    # Small historical arithmetic slab <48 trits never, both have >=75.
    c=Config(width=cfg['width'],fields=cfg['fields'],slots=1,credit=53248)
    for row in rows:
        b=(Body(LIVE,1,0,None,tuple(row['before'])),)
        off,_,_=relations(c,b,engineering_arithmetic=True)
        out,acc,conf,_=commit(c,b,off,0)
        assert not conf and list(out[0].trits)==row['after']
        simplified=lambda r:dict(window=r['window'],word=r['raw'],reads=r['reads'],write=[r['target'],r['value']])
        actual=[simplified(x) for x in sorted(acc,key=lambda q:q['window'])]
        expected=[{k:v for k,v in x.items() if k!='old'} for x in row['event']['accepted']]
        assert actual==expected
        reg.append(cat)
assert len(reg)==145

# One fixed archived nonblank source, one actual token vs ABSENT.
with gzip.open(G,'rt') as f:g=json.loads(next(f))
b=g['image']['base'];native=b['rows'][1][9:101]
assert len(native)==92 and set(native)<={0,1,2} and b['rows'][1][1]==2
c=Config();s=State(b['tick'],b['cursor'],(Body(LIVE,1,0,None,tuple(native)+(0,)*(c.n-92)),empty(c),empty(c)))
# Resident born at 0 would expire at tick 40882; preserve original recorded
# BORN field, in the same engineering preimage.
s= State(s.tick,s.cursor,(Body(LIVE,1,b['rows'][1][101],None,s.bodies[0].trits),*s.bodies[1:]))
assert legal(c,s) and s.tick-s.bodies[0].born<c.ttl
token=b['tape'][b['cursor']]
formation=[]
def record(c,s,token,label):
    saved=checkpoint(c,s);cc,rest=restore(saved);assert (cc,rest)==(c,s)
    out,e=advance(c,rest,token)
    assert e['status']=='COMMIT'
    assert restore(checkpoint(c,out))==(c,out)
    return out,dict(label=label,config=norm(c.__dict__),before=norm(s.__dict__ | {'bodies':[vars(q) for q in s.bodies]}),
                    event=norm(e),after=norm(out.__dict__ | {'bodies':[vars(q) for q in out.bodies]}),
                    before_sha=sha_text(saved),after_sha=sha_text(checkpoint(c,out)))
def sha_text(s):
    return hashlib.sha256(s.encode()).hexdigest()
for name,t in [('archived_token',token),('absent',ABSENT)]:
    out,ev=record(c,s,t,name);formation.append(ev)
# Compare actual signatures from material, not row digest alone.
def sig_from_rows(rows):return [signature(c,tuple(row['trits'])) for row in rows]
p0=sig_from_rows([vars(q) for q in s.bodies])
p1=sig_from_rows(formation[0]['event']['pre_rel'])
p2=sig_from_rows(formation[1]['event']['pre_rel'])
formed=[(j,k,list(a),list(z)) for j,(x,y) in enumerate(zip(p0,p1)) for k,(a,z) in enumerate(zip(x,y)) if a is not None and z is not None and a!=z]
def outcomes(ev):return sorted((e['kind'],e['actor'],e['window'],e['target'],e.get('value')) for e in ev['event']['accepted'])
actual,control=map(outcomes,formation)
diff={'changed_complete_words':formed,'actual_accepted':actual,'absent_accepted':control,
      'relation_preimage_trit_differences':sum(x!=y for a,b in zip(formation[0]['event']['pre_rel'],formation[1]['event']['pre_rel']) for x,y in zip(a['trits'],b['trits'])),
      'final_material_differences':sum(x!=y for a,b in zip(formation[0]['after']['bodies'],formation[1]['after']['bodies']) for x,y in zip(a['trits'],b['trits']))}

# Fixed preprogrammed engineering parent; no natural origin.
with E.open(newline='') as f:row=next(r for r in csv.DictReader(f) if r['kind']=='consume')
native,product=int(row['native']),int(row['material'])
c=Config(slots=2)
z=[0]*c.fields
write_word(z,0,[3,0,0,0,40])
write_word(z,5,[0,31,80,32,39])     # copy; unused b material carries modulus 80
write_word(z,10,[1,9,33,7,9])       # address advance via ordinary material
write_word(z,15,[4,0,0,0,40])
write_word(z,20,[2,35,36,32,31])
write_word(z,25,[0,30,0,7,30])
write_word(z,30,[0,0,3,1,30])
write_word(z,35,[native,product,0,0,37])
s=State(0,0,(body(c,z),empty(c)))
assert legal(c,s)
life=[]
for i in range(43):
    s,e=record(c,s,ABSENT,'fixed_parent')
    life.append(e)
events=[(r['after']['tick'],e) for r in life for e in r['event']['accepted'] if e['kind']!='WRITE']
fills=[(r['after']['tick'],e['target'],e['value']) for r in life for e in r['event']['accepted'] if e['kind']=='WRITE' and e['target']>=40]
counts=[sum(v!=HOLE for v in r['after']['bodies'][1]['trits']) for r in life]
# Separate age boundary on explicit legal engineered state, not another trajectory.
c=Config(ttl=2);s=State(2,2,(body(c,[0]*40,born=0),
    Body(PENDING,1,1,(0,1),(HOLE,)*c.n),
    body(c,[0]*40,born=1,parent=(0,1))))
s,a=record(c,s,ABSENT,'age_boundary')
assert a['event']['releases']==[[0,1],[1,1]] and s.bodies[2].status==LIVE
ledger={'formation':formation,'life':life,'age':a}
p=HERE/'open_engineering_ledger.json.gz'
p.write_bytes(gzip.compress((json.dumps(ledger,separators=(',',':'),sort_keys=True)+'\n').encode(),mtime=0))
report=dict(status='OPEN_MATERIAL_FIXED_ENGINEERING_CANDIDATE',
    native_transitions=0,natural_run=False,phase_regressions=145,full_engineering_ticks=46,
    sources={str(x.relative_to(ROOT)):sha(x) for x in (OLD,G,E,HERE/'open_kernel.py',HERE/'run_open_engineering.py',HERE/'PREREGISTRATION.md',ROOT/'bases/U1-R/src/u1r/physics.py')},
    formation=diff,life=dict(events=events,child_writes=len(fills),distinct_child_fields=len(set(x[1] for x in fills)),child_filled_trits=counts,final_status=life[-1]['after']['bodies'][1]['status']),
    age=dict(releases=a['event']['releases'],born_child_survives=True),
    max_cost=max(e['event']['cost'] for e in formation+life+[a]),ledger_sha256=sha(p))
(HERE/'open_engineering_result.json').write_text(json.dumps(report,indent=2,sort_keys=True)+'\n')
print(json.dumps(report,ensure_ascii=False,indent=2))
