"""A raw-only readback. Does not import candidate or runner; zero machine steps."""
import csv,gzip,hashlib,json
from pathlib import Path
from checkpoint import verify_checkpoint,_decode
T=Path(__file__).resolve().parent
OLD=T.parent/'waiting_source_writer/run173'
NEW=T/'run178'
def H(b):return hashlib.sha256(b).hexdigest()
def load(p):return json.loads(gzip.decompress(p.read_bytes()) if p.suffix=='.gz' else p.read_bytes())
def manifest(root):
    n=0
    for line in (root/'SHA256SUMS').read_text().splitlines():
        sha,name=line.split(None,1);p=root/name
        assert H(p.read_bytes() if p.exists() else gzip.decompress((root/(name+'.gz')).read_bytes()))==sha,name;n+=1
    return n
assert manifest(OLD)==manifest(NEW)==7
x,y=[load(p/'events.json.gz') for p in (OLD,NEW)]
S=load(NEW/'status.json');assert S['state']=='COMPLETE' and S['done']==S['attempted']==68488 and S['peak_slots']==3
for p in (OLD,NEW):
    with gzip.open(p/'attempts.jsonl.gz','rt') as f:
        for t in range(68488):assert json.loads(next(f))==['attempt',t] and json.loads(next(f))==['done',t]
        assert not f.read()
    assert verify_checkpoint(load(p/'start.json.gz'))['next_tick']==0
    assert verify_checkpoint(load(p/'end.json.gz'))['next_tick']==68488
birth=lambda e:[v for v in e['events'] if v[0]=='BIRTH']
assert birth(x)==birth(y) and len(birth(y))==13
post=lambda e:[v for v in e['trace'] if v['uid']==12 and v.get('child')==13 and v['op']==2 and v['arg']==0 and v['tick']>65254]
assert post(x)==post(y) and len(post(y))==39
pair=[13,14]
adv=lambda e:[v for v in e['delivery_events'] if v.get('pair')==pair and v['kind']=='advance']
a,b=adv(x),adv(y);assert len(a)==len(b)==len({v['address'] for v in a})==len({v['address'] for v in b})==90
# Every native delivery has a witnessed WRITE and source slot, not only a cursor update.
for e,rr in ((x,a),(y,b)):
    for r in rr:
        s=r['source'];assert any(t['uid']==13 and t['tick']==r['tick'] and t['op']==2 and t['arg']==0 and t['child']==14 and t['ptr']==r['address'] and t['reg']==s['value'] for t in e['trace'])
        assert any(t['uid']==13 and t['tick']==s['tick'] and t['pc']==s['pc'] and t['op']==s['op'] and t['ptr']==s['ptr'] for t in e['trace'])
        assert r['target']==(r['address']+r['stride'])%92
# Actual prior §177 CSV is the reference for changed relation formation, not another executed arm.
prior={int(r['formation']):r for r in csv.DictReader((T/'bridge177.csv').open())};assert len(prior)==9
# Scan matched states; retain only the necessary first window and terminal data.
window={};same=0;firstdiff=None;firstmem=None;peak=0
with gzip.open(OLD/'states.jsonl.gz','rt') as f,gzip.open(NEW/'states.jsonl.gz','rt') as g:
    for t in range(68488):
        p,q=json.loads(next(f)),json.loads(next(g));assert p[0]==q[0]==t
        peak=max(peak,len(q[1]));same+=p==q
        if p!=q and firstdiff is None:firstdiff=t
        if [(n[0],n[3]) for n in p[1]]!=[(n[0],n[3]) for n in q[1]] and firstmem is None:firstmem=t
        if 67796<=t<=67800:window[t]=(p[1],q[1])
    assert not f.read() and not g.read()
assert peak==3 and firstdiff==67797 and firstmem==67800
assert window[67798][0]==window[67798][1] and window[67799][0]==window[67799][1]
# Tie the final state rows to the complete checkpoint rather than only matrix counts.
for root,last in [(OLD,p[1]),(NEW,q[1])]:
    cp=load(root/'end.json.gz');nodes=sorted((_decode(n) for n in cp['payload']['nodes']),key=lambda n:n['uid']);assert [[n[k] if k!='mem' else list(n[k]) for k in ('uid','parent','gen','mem','born','live','pc','ptr','reg','child','halt','fault')] for n in nodes]==last
matrix=[]
for m,n in zip(p[1],q[1]):
    assert m[0]==n[0];o,v=m[3],n[3];matrix.append(dict(uid=m[0],old=o,new=v,old_coverage=sum(z is not None for z in o),new_coverage=sum(z is not None for z in v),old_missing=[i for i,z in enumerate(o) if z is None],new_missing=[i for i,z in enumerate(v) if z is None],changed_cells=sum(u!=w for u,w in zip(o,v))))
assert matrix[-1]['uid']==14 and matrix[-1]['changed_cells']==41 and matrix[-1]['new_missing']==[57,88]
# Join all real carry events to their actual formation and consumption and first subsequent delivery.
rows=[]
for c in y['carry_events']:
    t=c['tick'];origin=next(r for r in y['delivery_address_events'] if r['pair']==c['pair'] and r['token']==c['token']);assert origin['tick']==c['formation']
    assert any(r['kind']=='consume' and r['tick']==t and r['pair']==c['pair'] and r['token']==c['token'] and r['native']==c['native'] and r['result']==c['result'] for r in y['address_events'])
    assert c['delta']==(c['result']-c['native'])%92 and c['after']==(c['before']+c['delta'])%92
    nextnew=next(r for r in b if r['tick']>t);nextold=next(r for r in a if r['tick']>t)
    rows.append(dict(formation=c['formation'],consume=t,ptr_native=c['native'],ptr_result=c['result'],cursor_before=c['before'],cursor_after=c['after'],delta=c['delta'],next_write_tick=nextnew['tick'],new_address=nextnew['address'],old_write_tick=nextold['tick'],old_address=nextold['address'],new_value=nextnew['source']['value'],old_value=nextold['source']['value'],prior177_address=int(prior[c['formation']]['destination']) if c['formation'] in prior else None))
assert len(rows)==len(y['delivery_address_events'])==8
r=rows[0];assert (r['consume'],r['cursor_before'],r['cursor_after'],r['next_write_tick'],r['old_address'],r['new_address'],r['old_value'],r['new_value'])==(67797,22,13,67800,22,13,1,1)
reset=lambda e:next(v for v in e['flow_events'] if v['tick']==67798 and v['uid']==13 and v['pc']==8 and v['op']==3)
assert reset(x)['next_ptr']==reset(y)['next_ptr']==19
get=lambda z,uid:next(n for n in z if n[0]==uid)
assert [(get(z,14)[3][13],get(z,14)[3][22]) for z in window[67799]]==[(None,None),(None,None)]
assert [(get(z,14)[3][13],get(z,14)[3][22]) for z in window[67800]]==[(None,1),(1,None)]
new_form=next(r for r in y['delivery_address_events'] if r['tick']==67807);assert new_form['token']==[67807,75] and int(prior[67807]['destination'])==84
contract=next(r for r in y['production_role_events'] if r['kind']=='contract' and r['pair']==pair)
assert contract==next(r for r in x['production_role_events'] if r['kind']=='contract' and r['pair']==pair)
assert all(matrix[-1]['new'][i]==v for i,v in contract['cells'])
summary=dict(raw_manifests=[7,7],attempt_rows=136976,done=68488,peak_slots=3,original_births_preserved=13,postbirth_parent_writes_preserved=39,same_node_rows=same,first_node_difference=firstdiff,first_material_difference=firstmem,reset_tick=67798,common_reset_pointer=19,first_carry=rows[0],first_new_formation_after_carry=dict(tick=67807,prior177_address=84,new_address=75),formations=8,carries=8,delivery_advances=[90,90],program_deliveries=[sum(v['program_write'] for v in a),sum(v['program_write'] for v in b)],role_contract_matches=[len(contract['cells']),len(contract['cells'])],terminal_material_differences=41,terminal_missing=[matrix[-1]['old_missing'],matrix[-1]['new_missing']],terminal_coverage=[90,90],new_births=0,changed_event_keys=[k for k in y if x.get(k)!=y[k]],boundary='Fixed candidate comparison, not independent token withdrawal; material and relation formation changed, no new completed production or productive recursive mechanism.')
(T/'evidence178.json').write_text(json.dumps(summary,indent=2,ensure_ascii=False)+'\n')
(T/'matrix178.json').write_text(json.dumps(matrix,indent=2)+'\n')
with (T/'carry178.csv').open('w',newline='') as f:
    w=csv.DictWriter(f,fieldnames=list(rows[0]));w.writeheader();w.writerows(rows)
print(json.dumps(summary,ensure_ascii=False,indent=2))
