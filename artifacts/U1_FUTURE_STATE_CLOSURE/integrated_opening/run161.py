"""One original-opening acceptance of the existing, unchanged §159 machine."""
import csv, gzip, hashlib, json, sys
from collections import Counter
from pathlib import Path
from math import gcd
from checkpoint import capture_checkpoint, restore_checkpoint, verify_checkpoint
from state_matrix import capture_node_tables, memory_rows_to_matrix, write_table, MEMORY_FIELDS
from engineering.candidates.u1_witnessed_writer_handoff import WitnessedWriterHandoffPool, handoff_destination
from engineering.candidates.u1_capability_handoff_succession import CapabilityHandoffSuccessionPool
from asm_core._bootstrap.isa import decode_instruction
P=Path(__file__).resolve().parent; ROOT=P.parents[2]; OUT=P/'run161'; ARM=OUT/'opening'
END=26245
enc=lambda x: json.dumps(x,ensure_ascii=False,sort_keys=True,separators=(',',':'))
H=lambda b: hashlib.sha256(b).hexdigest()
load=lambda p: json.loads(gzip.decompress(p.read_bytes()))
def gz(p,b): p.write_bytes(gzip.compress(b,compresslevel=6,mtime=0))
def ns(m): return [[n.uid,n.parent,n.gen,list(n.mem),n.born,n.live,n.pc,n.ptr,n.reg,n.child,n.halt,n.fault] for _,n in sorted(m.nodes.items())]
def prepare():
    spec=json.loads((P/'protocol161.json').read_text())
    assert spec['end']==END and spec['max_steps']==END+1
    for name,sha in spec['source_sha256'].items(): assert H((ROOT/name).read_bytes())==sha,name
    old=load(P.parent/'allocation_arc_continuity/run138/arc/start.json.gz')
    d=dict(verify_checkpoint(old)['pool_state']['items']); tape=d['_input_tape']
    assert len(tape)==68488 and H(tape.encode())==spec['tape_sha256']
    seed=spec['seed']; assert seed==''.join(map(str,d['initial_state']['items']))
    def fresh(): return WitnessedWriterHandoffPool(seed,capacity=3,ttl=40000,budget=len(tape),input_law='widened',reference=False,input_tape=tape)
    m=fresh(); assert m._next_tick==0 and len(m.nodes)==1 and not m.pair_only and m.factorial=={'retain':True,'route':True}
    assert not isinstance(m,CapabilityHandoffSuccessionPool)
    assert not any((m.delivery_stride,m.delivery_cursor,m.work_credit,m.writer_handoffs,m.waiting_organizations))
    assert ns(m)[0][3]==list(map(int,seed))+[0]*44
    # Consume actual earlier delivery values as a finite mathematical fixture.
    e=load(P.parent/'witnessed_writer_handoff/run159/candidate/events.json.gz')
    w=next(x for x in e['writer_handoff_events'] if x['kind']=='witness'); pair=w['pair']
    a=[x for x in e['delivery_events'] if x['kind']=='advance' and x['pair']==pair]; assert len(a)==92
    mem=[None]*92; cursor=a[0]['address']; stride=a[0]['stride']; assert gcd(stride,92)==1
    for i,x in enumerate(a):
        dest=cursor if i==0 else handoff_destination(mem,cursor,stride,x['source']['value'],w['base'],w['word'])
        assert dest==x['address'] and mem[dest] is None
        mem[dest]=x['source']['value']; cursor=(dest+stride)%92
    assert all(v is not None for v in mem) and mem[w['base']:w['base']+4]==w['word']
    # The negative fixture must never become an admission of §160 physics.
    neg=load(P.parent/'capability_handoff_succession/run160/candidate/events.json.gz')
    receipt,=neg['capability_succession_events']; assert receipt['kind']=='writer_receipt'
    hits=[x for x in neg['trace'] if x['uid']==receipt['uid'] and x['pc']==receipt['writer_pc'] and x['op']==2 and x['arg']%2==0]
    assert len(hits)==22 and all(x['child']==-1 for x in hits)
    m.profile_record(); cp=capture_checkpoint(m,run_id='161-opening'); q=restore_checkpoint(fresh(),cp)
    rows,_=capture_node_tables(q,run_id='161-opening',tick=0,phase='initial')
    assert memory_rows_to_matrix(rows)==((0,),(tuple(ns(m)[0][3]),)) and capture_checkpoint(q,run_id='161-opening')==cp
    return m,cp,fresh,dict(initial_sha256=cp['sha256'],mro=[c.__name__ for c in type(m).__mro__],fixture_159_cells=len(a),fixture_160_childless_writes=len(hits),tape_sha256=H(tape.encode()))
def run():
    assert not OUT.exists(); m,start,fresh,report=prepare(); ARM.mkdir(parents=True)
    (OUT/'preflight.json').write_text(enc(report)+'\n'); gz(ARM/'start.json.gz',enc(start).encode())
    offsets={k:len(v) for k,v in vars(m).items() if isinstance(v,list)}
    status='BUDGET_COMPLETE'; done=0; spool=ARM/'attempts.jsonl.partial'
    with spool.open('x',buffering=1) as f,gzip.open(ARM/'states.jsonl.gz','wt') as z:
        for t in range(END+1):
            if not any(n.live for n in m.nodes.values()): status='NO_LIVE'; break
            f.write(enc(['attempt',t])+'\n'); m.step(t); f.write(enc(['done',t])+'\n'); done+=1; z.write(enc([t,ns(m)])+'\n')
    gz(ARM/'attempts.jsonl.gz',spool.read_bytes()); spool.unlink()
    ev={k:getattr(m,k)[n:] for k,n in offsets.items()}; gz(ARM/'events.json.gz',enc(ev).encode())
    end=capture_checkpoint(m,run_id='161-end'); gz(ARM/'end.json.gz',enc(end).encode())
    (OUT/'status.json').write_text(enc(dict(done=done,status=status))+'\n')
    files=['start.json','end.json','attempts.jsonl','states.jsonl.gz','events.json.gz','preflight.json','status.json']
    (OUT/'SHA256SUMS').write_text(''.join(H((OUT/name).read_bytes() if name in ('preflight.json','status.json') else (ARM/name).read_bytes() if name.endswith('.gz') else gzip.decompress((ARM/(name+'.gz')).read_bytes()))+'  '+name+'\n' for name in files))
    print(enc(dict(done=done,status=status,births=[x[:5] for x in ev['events'] if x[0]=='BIRTH'])),flush=True)
def verify():
    _,_,fresh,_=prepare(); st=json.loads((OUT/'status.json').read_text())
    for line in (OUT/'SHA256SUMS').read_text().splitlines():
        h,name=line.split(); b=(OUT/name).read_bytes() if name in ('preflight.json','status.json') else (ARM/name).read_bytes() if name.endswith('.gz') else gzip.decompress((ARM/(name+'.gz')).read_bytes()); assert H(b)==h,name
    with gzip.open(ARM/'states.jsonl.gz','rt') as f: s=dict(map(json.loads,f))
    assert list(s)==list(range(st['done']))
    with gzip.open(ARM/'attempts.jsonl.gz','rt') as f:
        for t in s: assert json.loads(next(f))==['attempt',t] and json.loads(next(f))==['done',t]
        assert not f.read()
    cp=load(ARM/'end.json.gz'); q=fresh(); q.pair_only=dict(cp['payload']['pool_state']['items'])['pair_only']; restore_checkpoint(q,cp)
    assert capture_checkpoint(q,run_id='161-end')==cp and ns(q)==s[st['done']-1]
    rows,_=capture_node_tables(q,run_id='161-end',tick=st['done']-1); assert [list(x) for x in memory_rows_to_matrix(rows)[1]]==[n[3] for n in ns(q)]
    write_table(P/'terminal161.csv',rows,MEMORY_FIELDS); assert capture_checkpoint(q,run_id='161-end')==cp
    e=load(ARM/'events.json.gz'); births=[x[:5] for x in e['events'] if x[0]=='BIRTH']; coverage=[]
    with (P/'birth_material161.csv').open('w',newline='') as f:
        wr=csv.writer(f); wr.writerow(['birth_tick','parent','child','address','write_tick','actual_read','source_value','birth_value','match'])
        for _,t,u,v,*_ in births:
            n=next(n for n in s[t] if n[0]==v); last={x['ptr']:x for x in e['copy_checks'] if x['writer']==u and x['recipient']==v and x['tick']<=t and x['ptr']>=48}; verified=0
            for a in range(48,92):
                x=last.get(a); src=(x.get('source') or {}) if x else {}; match=bool(x and x['actual_read'] and src.get('value')==n[3][a]); verified+=match
                wr.writerow([t,u,v,a,x['tick'] if x else '',x['actual_read'] if x else '',src.get('value'),n[3][a],match])
            coverage.append([t,u,v,verified,sum(x is not None for x in n[3])])
    spec=json.loads((P/'protocol161.json').read_text()); slots=max(Counter(x['tick'] for k in ('trace','flow_events') for x in e[k]).values(),default=0)
    res=dict(**st,births=births,program_coverage=coverage,reported_133_births_exact=births==spec['reported_133_births'],max_slots=slots,max_occupancy=max(map(len,s.values())),organization_events=e['organization_events'],delivery_events=e['delivery_events'],writer_handoff_events=e['writer_handoff_events'],terminal=[[n[0],n[5],sum(x is not None for x in n[3])] for n in ns(q)])
    (P/'evidence161.json').write_text(enc(res)+'\n'); print(enc(res),flush=True)
if __name__=='__main__':
    assert __debug__
    if sys.argv[1:]==['--preflight']: print(enc(prepare()[-1]))
    elif sys.argv[1:]==['--verify']: verify()
    else: assert not sys.argv[1:]; run()
