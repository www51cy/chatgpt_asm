"""D read-only reproduction: origin bytes and historical pending-material versions.
Run at repo root with Python 3.12. No Pool, candidate execution, or checkpoint restore.
Pinned audit input 477eb74f4094e8c5bc75dbd707e395fb93ab2f90.
"""
import base64,csv,gzip,hashlib,json
from collections import Counter,defaultdict
from pathlib import Path
assert __debug__, "assertions required"
ROOT=Path(__file__).resolve().parents[2]
D=ROOT/'design'
H=ROOT/'artifacts/U1_FUTURE_STATE_CLOSURE/coexisting_branch_condition'
R=H/'run200'
def sha(x):return hashlib.sha256(x).hexdigest()
def wire(x):return json.dumps(x,ensure_ascii=False,separators=(',',':')).encode()
def read(p):return json.loads(p.read_bytes())
def raw(n):return (R/n).read_bytes() if n=='status.json' else gzip.decompress((R/(n+'.gz')).read_bytes())
sums={n:h for h,n in (l.split() for l in (R/'SHA256SUMS').read_text().splitlines())}
assert len(sums)==6
for n,h in sums.items():assert sha(raw(n))==h
opening=json.loads(raw('start.json'));p=opening['payload'];q=dict(p['pool_state']['items']);founder=dict(p['nodes'][0]['items'])
protocol=read(H/'protocol200.json');assert sha(json.dumps(p,ensure_ascii=False,sort_keys=True,separators=(',',':')).encode())==opening['sha256']==protocol['opening']
assert (p['last_completed_tick'],p['next_tick'],len(p['nodes']),q['capacity'],q['ttl'],q['input_law'])==(-1,0,1,3,40000,'widened')
m=founder['mem']['items'];assert len(m)==92 and m[48:]==[0]*44
root=read(D/'d04_origin_root.json');manifest=read(D/'verified_d04_origin.json')
assert sha((D/'d04_origin_root.json').read_bytes())==manifest['root']
layout=read(D/'D04_ARCHITECTURE_CONTRACT.json')
off={};pos=0
for f in layout['fields']:off[f['name']]=pos;pos+=f['bits']
assert pos==387
state=0
for i in range(3):
    slot=0
    if i==0:slot|=1<<off['slot_epoch'];slot|=2<<off['status']
    for k,v in enumerate(m if i==0 else [3]*92):slot|=v<<(off['payload']+2*k)
    state|=slot<<(2665+387*i)
packed=base64.b64decode(root['state'],validate=True)
assert packed==state.to_bytes(479,'little')
t=q['_input_tape'];tape=gzip.decompress((D/'d04_origin_tape.le21.gz').read_bytes())
assert tape==b''.join(ord(ch).to_bytes(3,'little') for ch in t)
assert sha(t.encode())==protocol['tape'] and sha(tape)==root['identity']['tape21LE']
assert len(t)==68488 and len(set(t))==25
sources=['d04_resume.js','d04_bounded.js','d04_control.js','d04_aligned.js','d04_units.js','d04_isa_rom.js','d04_transaction.js','d04_composition.js']+['D04_'+x+'.json' for x in ('ARCHITECTURE_CONTRACT','GENERATION_LIFECYCLE_CONTRACT','ENVIRONMENT_CONTROL_CONTRACT','MICROPROGRAM_CONTRACT','SHA48_MICROPROGRAM')]+['d04_last_use.js','d04_last_resume.js','d04_admission.js','d04_latch.js','d04_latch_resume.js','d04_word.js','d04_word_rom.js','d04_word_guard.js']
assert sha(wire({f:sha((D/f).read_bytes()) for f in sources}))==root['identity']['engine']
assert sha((D/'d04_word_journal.js').read_bytes())==root['identity']['journal']
for i in range(len(packed)*8):
    b=bytearray(packed);b[i//8]^=1<<(i%8)
    assert sha(wire(dict(root,state=base64.b64encode(b).decode())))!=manifest['root']
k=next(i for i in range(3,len(tape),3) if tape[i:i+3]!=tape[:3])
variants=[tape[3:],tape[:-3],(0x110000).to_bytes(3,'little')+tape[3:],b'\0'*3+tape[3:],tape[k:k+3]+tape[3:k]+tape[:3]+tape[k+3:]]
assert all(sha(v)!=root['identity']['tape21LE'] for v in variants)
d=json.loads(raw('events.json'))
alloc={e[3]:(e[1],e[2]) for e in d['events'] if e[0]=='ALLOC'}
birth={e[3]:e for e in d['events'] if e[0]=='BIRTH'}
def during(u,t):return u in alloc and alloc[u][0]<=t<=(birth[u][1] if u in birth else 68487)
# Native WRITE trace is not the entire memory-update alphabet.
native=defaultdict(list);extra=defaultdict(list);provenance={}
for e in d['trace']:
    u=e['child'];t=e['tick']
    if e['op']==2 and e['arg']==0 and during(u,t):
        native[t].append(dict(u=u,k=e['ptr'],v=e['reg'],writer=e['uid'],kind='native'))
for t,pair,token,k,old,v in d['rule_carries']:
    if during(pair[1],t):extra[t].append(dict(u=pair[1],k=k,v=v,writer=pair[0],old=old,trigger=token[1],kind='rule_carry'))
for e in d['composition_events']:
    if during(e['child'],e['tick']):extra[e['tick']].append(dict(u=e['child'],k=e['address'],v=e['new'],writer=e['uid'],old=e['old'],trigger=e['ptr'],kind='composition'))
for e in d['provenance']:
    if during(e['recipient'],e['tick']):provenance[(e['tick'],e['writer'],e['recipient'],e['ptr'],e['new'])]=e
mem={u:[None]*92 for u in alloc};last={u:[None]*92 for u in alloc};first={u:{} for u in alloc};full={};full_tick={};at_birth={};seen=set()
stats=Counter();after_full=Counter();compared=0;peak=0;snap={}
with gzip.open(R/'states.jsonl.gz','rt') as states,gzip.open(R/'attempts.jsonl.gz','rt') as attempts:
    for i,line in enumerate(states):
        t,nodes=json.loads(line);assert t==i
        peak=max(peak,len(nodes));assert len(nodes)<=3
        for tag in ('attempt','done'):assert json.loads(next(attempts))==[tag,t]
        if t in (57344,68487):snap[t]={n[0]:n[3] for n in nodes}
        for e in native[t]+extra[t]:
            u,k,v,w,kind=[e[x] for x in ('u','k','v','writer','kind')]
            old=mem[u][k];assert alloc[u][1]==w and 0<=k<92 and v in (0,1,2)
            typ='first' if old is None else 'same' if old==v else 'overwrite'
            stats[kind,typ]+=1
            if u in full:after_full[kind,typ]+=1
            if kind=='native':
                if typ=='first':first[u][k]=(t,v)
                if k>=48:
                    key=(t,w,u,k,v);pr=provenance[key]
                    assert pr['old']==old and pr['changed']==int(old!=v);seen.add(key)
            else:
                assert old==e['old'] and old is not None and old!=v
                assert any(x['u']==u and x['writer']==w and x['k']==e['trigger'] for x in native[t])
                assert not any(x['u']==u and x['k']==k for x in native[t])
            prior=last[u][k];last[u][k]=dict(write=t,change=t if old!=v else prior['change'],kind=kind,value=v)
            mem[u][k]=v
        for u,parent,g,m,*_ in nodes:
            if not during(u,t):continue
            assert parent==alloc[u][1] and len(m)==92 and m==mem[u],(t,u)
            compared+=92
            if u not in full and None not in m:full[u]=m.copy();full_tick[u]=t
            if u in birth and t==birth[u][1]:
                assert birth[u][2:]==[parent,u,g,m[48:]] and None not in m
                at_birth[u]=m.copy()
    assert i==68487 and not attempts.read()
assert seen==set(provenance)
assert compared==4893848 and stats['native','first']==1290
assert (stats['native','overwrite'],stats['native','same'],stats['rule_carry','overwrite'],stats['composition','overwrite'])==(869,1273,86,1)
assert (after_full['native','same'],after_full['native','overwrite'])==(628,31)
with (D/'d04_origin_fills.csv').open() as f:
    rows=list(csv.DictReader(f))
assert len(rows)==1290
for x in rows:
    u,k,t,v,pa,matched=[int(x[y]) for y in ('uid','address','tick','value','parent','trace_match')]
    assert first[u][k]==(t,v) and alloc[u][1]==pa and matched==1
with (H/'matrix200.csv').open(encoding='utf-8-sig') as f:
    matrix=list(csv.DictReader(f))
assert len(matrix)==552
for x in matrix:
    v=snap[int(x['tick'])][int(x['uid'])][int(x['address'])]
    assert x['candidate_present']=='True' and x['candidate']==('' if v is None else str(v))
with (D/'d04_origin_lineage.csv').open() as f:lineage=list(csv.DictReader(f))
for row in lineage:
    u=int(row['uid']);b=birth.get(u)
    def opt(x):return '' if x is None else str(x)
    assert int(row['parent'])==alloc[u][1] and int(row['allocation'])==alloc[u][0]
    assert int(row['filled'])==int(row['first_fill_trace_matches'])==len(first[u])
    assert int(row['last_first_fill'])==max(x[0] for x in first[u].values())
    assert row['birth']==opt(b[1] if b else None)
    assert row['generation']==opt(b[4] if b else None)
    assert row['first_trace']==opt(next((r['tick'] for r in d['trace'] if r['uid']==u),None))
    assert int(row['allocations_by_child'])==sum(p==u for _,p in alloc.values())
    assert int(row['births_by_child'])==sum(e[2]==u for e in birth.values())
    assert row['program_delta_full_to_birth']==opt(sum(a!=b for a,b in zip(full[u][48:],at_birth[u][48:])) if b else None)
deltas=[[u,sum(a!=b for a,b in zip(full[u][:48],m[:48])),sum(a!=b for a,b in zip(full[u][48:],m[48:]))] for u,m in at_birth.items()]
assert [x for x in deltas if x[1] or x[2]]==[[1,3,1],[9,2,0]]
assert last[1][74]==dict(write=1864,change=1858,kind='native',value=1)
print(json.dumps(dict(root=manifest['root'],source_count=len(sources),historical_files=len(sums),ticks=i+1,peak=peak,allocations=len(alloc),births=len(birth),born_fills=sum(len(first[u]) for u in birth),all_fills=len(rows),matrix=len(matrix),compared=compared,difference=0,updates={f'{k}/{t}':n for (k,t),n in stats.items()},after_full={f'{k}/{t}':n for (k,t),n in after_full.items()},full_to_birth=deltas,uid1_cell74=last[1][74],new_machine_units=0),indent=2))
