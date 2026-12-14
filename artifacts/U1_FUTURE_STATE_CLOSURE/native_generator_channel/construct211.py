"""Finite admission test for a new native generator channel, not a simulator.
One existing idempotent native WRITE may change a pre-ALLOC child-WRITE
operand to native self-WRITE; retain the exact static PC lasso and all other
instruction words, and a distinct READ/LOAD--WRITE0--SEAL production cycle.
No UID/address constants, no new source/slot, no future information in options.
Historical scan uses tick boundaries, never calls a slot preimage exact.
"""
import collections as co
import csv, gzip, hashlib, json, sys
from pathlib import Path
from asm_core._bootstrap.isa import decode_code
from production_projection import verify, states, normalized
from checkpoint import verify_checkpoint, _decode

F=Path(__file__).resolve().parent.parent
A=F/'coexisting_branch_condition/run200'
V=F/'production_opportunity_closure/interface_v1/projection'
H=lambda b:hashlib.sha256(b).hexdigest()

def word(m,pc): return m[48+4*pc:52+4*pc]
def op(m,pc):
    w=word(m,pc)
    return None if len(w)!=4 or None in w else normalized(w,True)

def lasso(m,entry=0):
    """Deterministic frozen-code graph only; unknown, HALT, BRANCH, falloff reject."""
    pc=entry; path=[]; ops=[]
    while 0<=pc<11 and pc not in path:
        q=op(m,pc)
        if q is None or q[0] in (5,7): return None
        path.append(pc); ops.append(q)
        pc=(pc+1+q[1])%11 if q[0]==8 else (pc+1)%11 if q[0]==3 else pc+1
    if pc not in path:return None
    return path,ops,path.index(pc)

def options(m,value=None,entry=0):
    """Exact enumeration for this finite construct family, not all mechanisms."""
    q=lasso(m,entry)
    if q is None:return []
    path,ops,k=q
    if (2,1) in ops or not any(o[0]==0 for o in ops):return []
    a=next(i for i,o in enumerate(ops) if o[0]==0)
    cycle=ops[k:]
    if a>=k or not any(o==(2,0) for o in cycle) or not any(o[0] in (1,6) for o in cycle) or not any(o[0]==4 for o in cycle):return []
    # The productive suffix must not repeat ALLOC; no branches in this family.
    if any(o[0]==0 for o in cycle):return []
    out=[]
    for i in range(a):
        if ops[i]!=(2,0):continue
        pc=path[i]
        for addr in range(48+4*pc+2,52+4*pc):
            for v in range(3) if value is None else (value,):
                if m[addr]==v:continue
                trial=list(m);trial[addr]=v
                r=lasso(trial,entry)
                if r is None or r[0]!=path or r[2]!=k:continue
                expected=ops.copy();expected[i]=(2,1)
                if r[1]==expected:out.append((addr,v,pc))
    return out

def write_csv(path,rows,keys):
    with path.open('w',newline='',encoding='utf-8') as f:
        w=csv.DictWriter(f,fieldnames=keys);w.writeheader();w.writerows(rows)

def study(out):
    out=Path(out);out.mkdir(exist_ok=False)
    hashes=verify(A); manifest=json.loads((V/'manifest.json').read_text())
    assert hashes==manifest['source_logical_sha256']
    assert all(H((V/k).read_bytes())==v for k,v in manifest['output_sha256'].items())
    q=json.load(gzip.open(A/'start.json.gz','rt')); cfg=_decode(verify_checkpoint(q)['pool_state'])
    assert cfg['local_next'] and cfg['relative_flow'] and cfg['normalize_operands']
    e=json.load(gzip.open(A/'events.json.gz','rt'))
    births={x[3]:x for x in e['events'] if x[0]=='BIRTH'}
    allocs={x[3]:x for x in e['events'] if x[0]=='ALLOC'}
    assert len(births)==14 and len(allocs)==15
    successful=co.defaultdict(list)
    for c,b in births.items():successful[b[2]].append(b)
    # Actual source receipts are only available for program-band writes.
    checks=co.defaultdict(list)
    for z in e['copy_checks']:checks[z['tick'],z['writer'],z['recipient'],z['pc'],z['ptr']].append(z)
    writes=co.defaultdict(list); byuid=co.defaultdict(list); gen=co.defaultdict(list)
    for z in e['trace']:
        byuid[z['uid']].append(z)
        if z['op']==2 and z['arg']==0 and z['child']>=0:writes[z['tick']].append(z)
    for z in e['selfwrites_all']:
        if z['changed'] and z['band']=='program':gen[z['writer']].append(z['tick'])
    first_full={}; born_rows={}; prev={}; opportunities=[]; totals=co.Counter(); bychild=co.defaultdict(co.Counter)
    for t,rr in states(A):
        for z in writes[t]:
            child=z['child'];uid=z['uid'];r=prev.get(child);p=prev.get(uid); addr=z['ptr'];v=z['reg']
            if not r or r[5] or r[1]!=uid or not p or not p[5] or not 0<=addr<92 or v not in (0,1,2):continue
            c=bychild[child];c['pending_prev_trace']+=1
            if None not in r[3]:c['full_prev_trace']+=1
            if r[3][addr]!=v:continue
            c['idempotent_prev_trace']+=1
            prior_generation=any(x<t for x in gen[uid]); c['prior_gen_idempotent']+=int(prior_generation)
            if not prior_generation:continue
            found=options(r[3],v,r[6]);c['static_supply_match']+=int(bool(found))
            receipt=checks[t,uid,child,z['pc'],addr]
            qualified=any(x['source'] and x['source']['op'] in (1,6) and x['source']['value']==v and x['source']['tick']<t for x in receipt)
            c['program_receipt']+=int(qualified)
            if found:opportunities.append(dict(tick=t,parent=uid,child=child,original=addr,value=v,full=int(None not in r[3]),receipt=int(qualified),options=json.dumps(found,separators=(',',':'))))
        for uid,r in rr.items():
            if not r[5] and None not in r[3]:first_full.setdefault(uid,t)
            if uid in births and t==births[uid][1]:
                assert r[5] and r[3][48:]==births[uid][5];born_rows[uid]=r
        prev=rr
    assert set(born_rows)==set(births)
    rows=[]; all_options=[]
    for uid,r in sorted(born_rows.items()):
        m=r[3];q=lasso(m,r[6]); opts=options(m,entry=r[6]); transactions=successful.get(uid,[])
        # Actual first successful allocation, and actual pre-ALLOC WRITE0 with no child.
        first=min((a[1] for a in allocs.values() if a[2]==uid),default=None)
        soft=[z for z in byuid[uid] if z['child']==-1 and z['op']==2 and z['arg']==0 and (first is None or z['tick']<first)]
        d=bychild[uid];rows.append(dict(uid=uid,birth_tick=births[uid][1],parent=r[1],complete_pending_tick=first_full.get(uid,''),successful_child_count=len(transactions),path='' if q is None else json.dumps(q[0],separators=(',',':')),cycle_start='' if q is None else q[2],birth_options=len(opts),actual_prealloc_soft=len(soft),actual_prealloc_program_soft=sum(z['ptr']>=48 for z in soft),pending_prev_trace=d['pending_prev_trace'],full_prev_trace=d['full_prev_trace'],idempotent_prev_trace=d['idempotent_prev_trace'],prior_gen_idempotent=d['prior_gen_idempotent'],program_receipt=d['program_receipt'],static_supply_match=d['static_supply_match']))
        for addr,v,pc in opts:
            actual=[z for z in soft if z['pc']==pc]
            n=m.copy();n[addr]=v
            all_options.append(dict(uid=uid,pc=pc,address=addr,old=m[addr],new=v,before=''.join(map(str,word(m,pc))),after=''.join(map(str,word(n,pc))),observed_soft_ticks=json.dumps([z['tick'] for z in actual]),observed_soft_ptrs=json.dumps([z['ptr'] for z in actual]),observed_soft_regs=json.dumps([z['reg'] for z in actual])))
    write_csv(out/'birth_feasibility211.csv',rows,list(rows[0]));write_csv(out/'single_edit211.csv',all_options,['uid','pc','address','old','new','before','after','observed_soft_ticks','observed_soft_ptrs','observed_soft_regs']);write_csv(out/'supply_opportunities211.csv',opportunities,['tick','parent','child','original','value','full','receipt','options'])
    totals=co.Counter()
    for d in bychild.values():totals.update(d)
    result=dict(source_sha=hashes,projection_sha=manifest['output_sha256'],confirmed_ticks=t+1,births=len(births),allocations=len(allocs),successful_born_nodes=sum(bool(successful.get(u)) for u in births),birth_structural_options=len(all_options),birth_nodes_with_options=sorted({x['uid'] for x in all_options}),counts=dict(totals),opportunities=len(opportunities),scope='previous confirmed tick boundary, actual trace record; not exact slot preimage, no claim of general impossibility',machine_ticks=0)
    (out/'feasibility211.json').write_text(json.dumps(result,indent=2,sort_keys=True)+'\n');print(json.dumps(result,ensure_ascii=False))

if __name__=='__main__':study(sys.argv[1])
