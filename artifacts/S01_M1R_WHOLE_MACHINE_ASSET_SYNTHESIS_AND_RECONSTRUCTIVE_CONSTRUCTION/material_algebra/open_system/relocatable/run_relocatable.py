"""Fixed preregistered bounded engineering construction; no U1 native tick."""
import csv, gzip, hashlib, json
from pathlib import Path
import relative_kernel as k
HERE=Path(__file__).resolve().parent
ROOT=HERE.parents[4]
OLD=HERE.parent/'open_engineering_ledger.json.gz'
OLDMAT=HERE.parent.parent/'material_algebra_ledger.json.gz'
CSV=ROOT/'artifacts/U1_FUTURE_STATE_CLOSURE/descendant_material_comparison/evidence195.csv'
def sha(p):return hashlib.sha256(p.read_bytes()).hexdigest()
def norm(a):return json.loads(json.dumps(a))
def digest(a):return hashlib.sha256(a.encode()).hexdigest()
def trans(c,s,tok):
    b=k.checkpoint(c,s); cc,ss=k.restore(b);assert (cc,ss)==(c,s)
    out,e=k.advance(c,ss,tok);a=k.checkpoint(c,out);assert k.restore(a)==(c,out)
    row=dict(config=norm(vars(c)),before=norm(k.state_image(s)),event=norm(e),after=norm(k.state_image(out)),
             before_sha=digest(b),after_sha=digest(a))
    assert e['status']=='COMMIT';return out,row
with CSV.open() as f:r=next(q for q in csv.DictReader(f) if q['kind']=='consume')
native,material=int(r['native']),int(r['material'])
assert (native,material,int(r['result']))==(2,1,1)
c=k.Config(ttl=6)
def init(m):
    words=[[238,0,0,0,40],[239,0,0,0,40],[241,0,30,1,40],[241,31,9,1,71],
           [237,37,38,39,36],[237,25,36,39,70],[242,7,36,39,7],[242,0,native,m,0]]
    return k.State(0,0,(k.Body(k.LIVE,1,0,None,tuple(t for w in words for v in w for t in k.encode(v,c.width))),k.empty(c),k.empty(c)))
def run(s,n):
    rows=[]; states=[s]
    for _ in range(n):
        s,r=trans(c,s,k.ABSENT);rows.append(r);states.append(s)
    return rows,states
actual,st=run(init(material),8)
control,ct=run(init(native),8)
birth=next((i for i,s in enumerate(st) if s.bodies[1].status==k.LIVE),None)
ablation=[]; cut=None
if birth is not None:
    s=st[birth];b=s.bodies[1];s=k.State(s.tick,s.cursor,(s.bodies[0],k.patch_field(c,b,30,242),s.bodies[2]))
    cut=dict(row_index=birth,original=k.fields(c,b)[30],replacement=242)
    ablation,_=run(s,8-birth)
# Phase-level prior arithmetic; no old machine transition.
old=json.load(gzip.open(OLDMAT,'rt'))
prev=json.loads((HERE.parent.parent/'material_algebra_result.json').read_text())
reg=0
for cat,rows in [('arithmetic',old['arithmetic']),('composition',[s for a in old['composition'] for s in a['steps']])]:
    cfg=prev['arithmetic_config' if cat=='arithmetic' else 'config']
    pc=k.Config(width=cfg['width'],fields=cfg['fields'],slots=1)
    for row in rows:
        b=(k.Body(k.LIVE,1,0,None,tuple(row['before'])),)
        off,_,_=k.relations(pc,b,engineering_arithmetic=True)
        out,acc,conf,_=k.commit(pc,b,off,0)
        assert not conf and list(out[0].trits)==row['after']
        actual_rel=[dict(window=r['window'],word=r['raw'],reads=r['reads'],write=[r['target'],r['value']]) for r in sorted(acc,key=lambda x:x['window'])]
        assert actual_rel==[{key:v for key,v in x.items() if key!='old'} for x in row['event']['accepted']]
        reg+=1
# Prior full-step records, direct archived pre_rel with no advance. Report
# exact offer/reject equivalence, not an entire historical replay.
L=json.load(gzip.open(OLD,'rt'));prior=[]
for j,row in enumerate(L['formation']+L['life']+[L['age']]):
    pc=k.Config(**row['config'])
    pre=tuple(k.Body(b['status'],b['epoch'],b['born'],tuple(b['parent']) if b['parent'] else None,tuple(b['trits'])) for b in row['event']['pre_rel'])
    off,rej,_=k.relations(pc,pre)
    if norm(off)!=row['event']['offers'] or norm(rej)!=row['event']['rejected']:
        prior.append(dict(index=j,label=row['label'],tick=row['before']['tick'],
                          old_offers=len(row['event']['offers']),new_offers=len(off),
                          old_only=[q for q in row['event']['offers'] if q not in norm(off)],
                          new_only=[q for q in norm(off) if q not in row['event']['offers']]))
ledger={'actual':actual,'control':control,'ablation':ablation,'cut':cut}
raw=(json.dumps(ledger,separators=(',',':'),sort_keys=True)+'\n').encode()
p=HERE/'relocatable_ledger.json.gz';p.write_bytes(gzip.compress(raw,mtime=0))
def summarize(rows):
    results=[]
    for row in rows:
        def fs(b):return [k.decode(b['trits'][i:i+c.width]) for i in range(0,c.n,c.width)]
        before=[fs(b) for b in row['event']['pre_rel']];after=[fs(b) for b in row['after']['bodies']]
        acc=row['event']['accepted'];changed=[]
        for e in acc:
            if e['kind']=='WRITE':
                j,f=divmod(e['target'],c.fields)
                if before[j][f]!=after[j][f] and f in (7,30,36):
                    changed.append([e['actor'],e['window'],j,f,before[j][f],after[j][f],e['reads']])
        results.append(dict(t=row['after']['tick'],status=[b['status'] for b in row['after']['bodies']],
            lifecycle=[[e['kind'],e['actor'],e['target']] for e in acc if e['kind']!='WRITE'],
            selected_changes=changed,fields_7_30_36=[[b[f] for f in (7,30,36)] for b in after],
            release=row['event']['releases'],gate=row['event']['gate_changes'],conflicts=row['event']['conflicts'],
            cost=row['event']['cost']))
    return results
report=dict(input_commit='811c9222fd52b153ced0abf17edc81b61c4b40c7',natural_run=False,native_calls=0,
    fixed_engineering_steps=sum(len(r) for r in (actual,control,ablation)),phase_regressions=reg,
    old_archive_offer_reject_equal=46-len(prior),old_archive_phase_differences=prior,
    sources={str(p.relative_to(ROOT)):sha(p) for p in [CSV,OLD,OLDMAT,HERE/'PREREGISTRATION.md',HERE/'relative_kernel.py',HERE/'run_relocatable.py',ROOT/'bases/U1-R/src/u1r/physics.py']},
    ledger_sha256=sha(p),logical_sha256=hashlib.sha256(raw).hexdigest(),cut=cut,
    actual=summarize(actual),control=summarize(control),ablation=summarize(ablation))
(HERE/'relocatable_result.json').write_text(json.dumps(report,indent=2,sort_keys=True)+'\n')
print('steps',report['fixed_engineering_steps'],'regression',reg,'old_phase_equal',report['old_archive_offer_reject_equal'],'cut',cut)
for name in ('actual','control','ablation'):
    print(name)
    for z in report[name]:print(z['t'],z['status'],z['fields_7_30_36'],z['lifecycle'],'gate',z['gate'],'release',z['release'],'conflicts',z['conflicts'])
