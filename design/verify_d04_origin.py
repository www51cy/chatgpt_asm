"""Offline only. Check serialized root independently, reconstruct first fills from post-tick states."""
import base64,csv,gzip,hashlib,json
from pathlib import Path
from collections import Counter,defaultdict
if not __debug__: raise RuntimeError("assertions required")
D=Path(__file__).resolve().parent
H=D.parent/'artifacts/U1_FUTURE_STATE_CLOSURE'
P=H/'coexisting_branch_condition'
R=P/'run200'
def sha(b): return hashlib.sha256(b).hexdigest()
def rows(f):
    with f.open(encoding='utf8') as stream:return list(csv.DictReader(stream))
def obj(f):return json.loads(f.read_bytes())
def source(name):
    return (R/name).open('rb') if name=='status.json' else gzip.open(R/(name+'.gz'))
sums=dict(reversed(l.split()) for l in (R/'SHA256SUMS').read_text().splitlines())
assert len(sums)==6
for name,digest in sums.items():
    with source(name) as f: assert hashlib.file_digest(f,'sha256').hexdigest()==digest
with source('start.json') as f:p=json.load(f)['payload']
protocol=obj(P/'protocol200.json')
assert sha(json.dumps(p,ensure_ascii=False,sort_keys=True,separators=(',',':')).encode())==protocol['opening']
q=dict(p['pool_state']['items'])
m=dict(p['nodes'][0]['items'])['mem']['items']
manifest=obj(D/'verified_d04_origin.json')
root=D/'d04_origin_root.json'
assert sha(root.read_bytes())==manifest['root']
x=obj(root)
assert all(manifest[k]==v for k,v in x['identity'].items())
state=base64.b64decode(x['state'],validate=True)
expected=0
for i in range(3):
    slot=1+(2<<32) if i==0 else 0
    for j,v in enumerate(m if i==0 else [3]*92):slot|=v<<(34+2*j)
    expected|=slot<<(2665+i*387)
assert state==expected.to_bytes(479,'little')
tape=q['_input_tape']
assert sha(tape.encode())==protocol['tape']==manifest['utf8']
data=gzip.decompress((D/'d04_origin_tape.le21.gz').read_bytes())
assert data==b''.join(ord(ch).to_bytes(3,'little') for ch in tape)
assert sha(data)==x['identity']['tape21LE']
with source('events.json') as f:d=json.load(f)
alloc={e[3]:(e[1],e[2]) for e in d['events'] if e[0]=='ALLOC'}
birth={e[3]:e for e in d['events'] if e[0]=='BIRTH'}
assert len(alloc)==15 and len(birth)==14
trace={(r['tick'],r['uid'],r['child'],r['ptr'],r['reg']) for r in d['trace'] if r['op']==2 and r['arg']==0}
cells=defaultdict(dict)
full={}
matrix=rows(P/'matrix200.csv')
snap={}
peak=0
versions=[]
with source('states.jsonl') as f,source('attempts.jsonl') as log:
    for i,line in enumerate(f):
        t,nodes=json.loads(line)
        assert t==i and len(nodes)<=3
        peak=max(peak,len(nodes))
        for tag in ('attempt','done'):assert json.loads(next(log))==[tag,t]
        if 1776<=t<=2255:
            word=next(n[3][72:76] for n in nodes if n[0]==1)
            if not versions or versions[-1][1]!=word:versions.append([t,word])
        if t in (57344,68487):snap[t]={n[0]:n[3] for n in nodes}
        for u,parent,g,mem,*rest in nodes:
            if not u or u in birth and t>birth[u][1]:continue
            a,owner=alloc[u]
            assert a<=t and owner==parent and len(mem)==92
            if t==a:assert mem==[None]*92
            if len(cells[u])<92:
                for j,v in enumerate(mem):
                    if v is not None and j not in cells[u]:
                        cells[u][j]=(t,v,(t,parent,u,j,v) in trace)
            if len(cells[u])==92:full.setdefault(u,mem)
            if u in birth and t==birth[u][1]:
                assert birth[u][2:]==[parent,u,g,mem[48:]] and None not in mem
    assert i==68487 and not log.read()
assert full[1][48:]==d['full_snapshots'][0]['program']
uid1writes=[[r['tick'],r['old'],r['new']] for r in d['provenance'] if r['recipient']==1 and r['writer']==0 and r['ptr']==74]
assert uid1writes==[[1633,None,0],[1858,0,1],[1864,1,1]]
for t,_,v in uid1writes:assert (t,0,1,74,v) in trace
fetch=next(r for r in d['trace'] if r['uid']==1 and r['pc']==6)
assert (fetch['tick'],fetch['op'],fetch['arg'])==(2255,1,4)
assert versions[-1][1]==birth[1][5][24:28]
assert len(matrix)==len({(r['tick'],r['uid'],r['address']) for r in matrix})==552
for r in matrix:
    v=snap[int(r['tick'])][int(r['uid'])][int(r['address'])]
    assert r['candidate_present']=='True' and r['candidate']==('' if v is None else str(v))
out=[]
for u,(a,owner) in alloc.items():
    b=birth.get(u)
    first=next((r['tick'] for r in d['trace'] if r['uid']==u),None)
    if b:assert len(cells[u])==92 and first>b[1]
    out.append([owner,u,a,len(cells[u]),sum(v[2] for v in cells[u].values()),
                max((v[0] for v in cells[u].values()),default=None),b[1] if b else None,
                b[4] if b else None,first,sum(p==u for _,p in alloc.values()),sum(e[2]==u for e in birth.values()),
                sum(x!=y for x,y in zip(full[u][48:],b[5])) if b else None])
assert all(r[3]==r[4] for r in out)
with (D/'d04_origin_fills.csv').open('w',newline='') as f:
    w=csv.writer(f,lineterminator='\n')
    w.writerow(['parent','uid','address','tick','value','trace_match'])
    for u,(a,owner) in alloc.items():
        for j,(t,v,match) in sorted(cells[u].items()):w.writerow([owner,u,j,t,v,int(match)])
with (D/'d04_origin_lineage.csv').open('w',newline='') as f:
    w=csv.writer(f,lineterminator='\n')
    w.writerow('parent uid allocation filled first_fill_trace_matches last_first_fill birth generation first_trace allocations_by_child births_by_child program_delta_full_to_birth'.split())
    w.writerows(out)
def old(name):return [r for r in rows(H/'resource_dependency_closure'/(name+'227.csv')) if r['history']=='200']
gap=[int(r['gap']) for r in old('handoffs') if r['forced_retired_uid']]
program=sum(int(r['program_writes']) for r in old('interfaces'))
assert (program,len(gap),sum(t<=2 for t in gap))==(1377,13,5)
S=H/'shared_delivery_admission'
w=rows(S/'deliveries228.csv')
assert len(w)==98 and sum(int(r['program_write']) for r in w)==43
alt=rows(S/'scalar_alternatives228.csv')
assert {tuple(int(v) for v in r.values()) for r in alt}=={(1,0,98,43,55),(1,2,98,43,55)}
delta=rows(H/'content_route_coexistence/births230.csv')
times=[[int(r['tick']) for r in delta if r['arm']==arm] for arm in ('control','candidate')]
assert times[0]==[e[1] for e in birth.values() if e[1]<49152]
idx=rows(D/'D08_EVIDENCE_INDEX.csv')
assert sorted(int(r['section']) for r in idx)==list(range(1,231))
arms=[]
raw=gzip.decompress((D/'d04_word_arms.jsonl.gz').read_bytes())
assert sha(raw)=='ec63ca2c9f589c02ebf6fdb9fce33d921c14f628ea9e1807264532a7cc9ec7b1'
for line in raw.splitlines():
    arm=json.loads(line)
    targets={};writes=defaultdict(set);seals={};consumed=set()
    for packet in arm['packets']:
        for e in packet['events']:
            op=e['op']
            if op=='FETCH' and tuple(e['actor']) in seals:consumed.add(tuple(e['actor']))
            if op not in ('ALLOC','WRITE','SEAL'):continue
            k=tuple(e['to'])
            if op=='ALLOC':targets[k]=tuple(e['actor'])
            if op=='WRITE' and e['from']!=e['to']:
                if k in targets:assert targets[k]==tuple(e['from'])
                writes[k].add(e['cell'])
            if op=='SEAL':seals[k]=(k in targets and targets[k]==tuple(e['actor']) and writes[k]==set(range(92)))
    arms.append(dict(run=packet['run'],sealed=[dict(target=k,written=sorted(writes[k]),allocated=k in targets,
               later_fetch=k in consumed,complete_history=v) for k,v in seals.items()],
               allocated_cells=[len(writes[k]) for k in targets]))
assert len(arms)==5 and sum(len(a['sealed']) for a in arms)==4 and not any(s['complete_history'] for a in arms for s in a['sealed'])
assert sha(gzip.decompress((R/'start.json.gz').read_bytes()))==sums['start.json']
assert root.read_bytes()==json.dumps(x,separators=(',',':')).encode()
print(json.dumps(dict(index=Counter(r['locator_status'] for r in idx),raw_files=len(sums),words=len(tape),
 distinct=len(set(tape)),utf8_bytes=len(tape.encode()),state_bytes=len(state),projected_units_before_eof=len(tape)*17,
 history200=dict(ticks=i+1,peak=peak,matrix_cells=len(matrix),allocations=len(out),births=len(birth),
 program_changed_after_full=sum(bool(r[-1]) for r in out),depth=max(e[4] for e in birth.values()),born_producers=sum(r[-2]>0 for r in out),
 first_fills_born=sum(r[3] for r in out if r[6]),matched=sum(r[4] for r in out if r[6]),
 advances=sum(e['kind']=='advance' for e in d['delivery_events']),relations=len(d['relation_branch_events'])),
 uid1=dict(pc6_post_tick_changes=versions,cell74=uid1writes,first_trace_pc6=fetch),program227=program,forced_gaps=gap,shared228=len(w),births230=list(map(len,times)),third=[v[2] for v in times],
 synthetic=arms),indent=2))
