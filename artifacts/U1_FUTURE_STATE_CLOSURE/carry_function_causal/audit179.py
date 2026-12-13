"""Zero-step audit of sealed matched arms and preserved interrupted attempt."""
import csv,gzip,hashlib,json,zlib,sys
from pathlib import Path
T=Path(__file__).resolve().parent; P=T.parent/'productive_contribution_carry'; O=T/'run179_recovered'; I=T/'run179_interrupted'
sys.path.insert(0,str(P));from run178 import exact,load,enc
from checkpoint import verify_checkpoint,_decode,_canonical_bytes
from engineering.candidates.u1_productive_contribution_carry import ProductiveContributionCarryPool as Pool
if not O.exists():O=T/'run179/recovered';I=T/'run179/interrupted'
partial=I/'prefix_attempts.jsonl.gz'
if not partial.exists():partial=I/'prefix_attempts.jsonl.gz.partial'
CUT,END=67797,68488
H=lambda b:hashlib.sha256(b).hexdigest()
cp=load(O/'cut.json.gz');s=_decode(verify_checkpoint(cp)['pool_state']);assert cp['payload']['next_tick']==CUT
for name in ('keep','withdraw'):
    arm=O/name;end=load(arm/'end.json.gz');exact(end,s,Pool)
    with gzip.open(arm/'attempts.jsonl.gz','rt') as f:
        for t in range(CUT,END):assert json.loads(next(f))==['attempt',t] and json.loads(next(f))==['done',t]
        assert not f.read()
    assert end['payload']['next_tick']==END
assert _canonical_bytes(load(O/'keep/end.json.gz'))==_canonical_bytes(load(P/'run178/end.json.gz'))
interv=load(O/'withdraw/intervention.json');assert len(interv)==1 and interv[0]['event']['tick']==CUT and interv[0]['restored']==22
A,B=[load(O/name/'events.json.gz') for name in ('keep','withdraw')]
rows=[];states=[]
for name in ('keep','withdraw'):
    with gzip.open(O/name/'states.jsonl.gz','rt') as f: r=list(map(json.loads,f));assert [x[0] for x in r]==list(range(CUT,END));states.append(r)
for i in range(len(states[0])):
    t,a=states[0][i];_,b=states[1][i];am={n[0]:n for n in a};bm={n[0]:n for n in b};assert am.keys()==bm.keys(); rows.append(dict(tick=t,node_equal=a==b,material_diffs=sum(sum(x!=y for x,y in zip(am[u][3],bm[u][3])) for u in am)))
def first(f):return next((r['tick'] for r in rows if f(r)),None)
def delivs(e):return [x for x in e['delivery_events'] if x['kind']=='advance' and x['pair']==[13,14]]
a,b=map(delivs,(A,B));assert len(a)==len(b)==66
fields=('tick','pc','op','ptr','value');same=[]
for u,v in zip(a,b):
    assert u['tick']==v['tick']; t=u['tick'];sx,sy=u['source'],v['source'];same.append(dict(write_tick=t,keep_address=u['address'],withdraw_address=v['address'],keep_read_tick=sx['tick'],withdraw_read_tick=sy['tick'],keep_pc=sx['pc'],withdraw_pc=sy['pc'],keep_ptr=sx['ptr'],withdraw_ptr=sy['ptr'],keep_value=sx['value'],withdraw_value=sy['value'],source_equal=all(sx[k]==sy[k] for k in fields)))
# All 132 writes must have a matching actual WRITE and actual source slot.
for e,d in [(A,a),(B,b)]:
    for r in d:
        src=r['source'];assert any(x['uid']==13 and x['tick']==r['tick'] and x['op']==2 and x['ptr']==r['address'] and x['reg']==src['value'] and x['child']==14 for x in e['trace'])
        assert any(x['uid']==13 and x['tick']==src['tick'] and x['pc']==src['pc'] and x['op']==src['op'] and x['ptr']==src['ptr'] for x in e['trace'])
mat=[]
for x,y in zip(states[0][-1][1],states[1][-1][1]):
    assert x[0]==y[0];mat.append(dict(uid=x[0],keep=x[3],withdraw=y[3],coverage=[sum(v is not None for v in n[3]) for n in (x,y)],missing=[[i for i,v in enumerate(n[3]) if v is None] for n in (x,y)],changed=sum(v!=w for v,w in zip(x[3],y[3])),live=[x[5],y[5]]))
for fn,data in [('source_compare179.csv',same),('tick_compare179.csv',rows)]:
    with (T/fn).open('w',newline='') as f:w=csv.DictWriter(f,fieldnames=list(data[0]));w.writeheader();w.writerows(data)
(T/'matrix179.json').write_text(json.dumps(mat,indent=2)+'\n')
prior=[load(T.parent/d/'events.json.gz') for d in ['delivery_address_bridge/run177','productive_contribution_carry/run178']]
pp=[[r for r in delivs(e) if r['tick']>=CUT] for e in prior];assert len(pp[0])==len(pp[1])==66
old_source_equal=all(x['tick']==y['tick'] and x['source']==y['source'] for x,y in zip(*pp));assert old_source_equal
prefix=sorted(O.glob('prefix_*.jsonl.gz'));count=0
for p in prefix:
    with gzip.open(p,'rt') as f:
        for line in f:assert json.loads(line)==(['attempt',count//2] if count%2==0 else ['done',count//2]);count+=1
assert count==2*CUT
tr=zlib.decompressobj(31);raw=tr.decompress(partial.read_bytes());complete=[x for x in raw.splitlines() if x.endswith(b']')];assert len(complete)==131392 and not tr.eof
for i,x in enumerate(complete):assert json.loads(x)==(['attempt',i//2] if i%2==0 else ['done',i//2])
summary=dict(input_commit='02f659baaf631be327309f47dc6f01413a1f2450',preflight_cut=cp['sha256'],interrupted=dict(complete_attempt_done_pairs=len(complete)//2,gzip_complete=tr.eof,raw_sha256=H(partial.read_bytes())),prefix_steps=CUT,suffix_steps=[END-CUT]*2,actual_recovery_steps=CUT+2*(END-CUT),attempt_rows=count+4*(END-CUT),terminal_restore='PASS',keep_full_terminal_parity=True,first_node_difference=first(lambda r:not r['node_equal']),first_material_difference=first(lambda r:r['material_diffs']>0),same_source_receipts=sum(r['source_equal'] for r in same),same_source_values=sum(r['keep_value']==r['withdraw_value'] for r in same),same_source_pointers=sum(r['keep_ptr']==r['withdraw_ptr'] for r in same),different_write_addresses=sum(r['keep_address']!=r['withdraw_address'] for r in same),first_source_difference=next((r for r in same if not r['source_equal']),None),first_value_difference=next((r for r in same if r['keep_value']!=r['withdraw_value']),None),new_formations=[len(e['delivery_address_events']) for e in (A,B)],carry_events=[len(e['carry_events']) for e in (A,B)],native_child_slots=[sum(x['uid']==14 for x in e['trace']+e['flow_events']) for e in (A,B)],births=[sum(x[0]=='BIRTH' for x in e['events']) for e in (A,B)],deliveries=[len(a),len(b)],terminal=[{k:v for k,v in m.items() if k not in ('keep','withdraw')} for m in mat],prior177_178_source_equal=old_source_equal,prior177_178_receipts=66,peak=[load(O/n/'status.json')['peak'] for n in ('keep','withdraw')])
(T/'evidence179.json').write_text(json.dumps(summary,indent=2)+'\n');print(json.dumps(summary,indent=2))
