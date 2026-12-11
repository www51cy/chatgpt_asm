"""One fixed withdrawal of §119 relation-consumer law, same full start.
No physical field or candidate source is changed; experimental dispatch bypass
only. The original §119 factual continuation is sealed and reused.
"""
import collections,csv,gzip,json,sys
from pathlib import Path
from unittest.mock import patch
P=Path(__file__).resolve().parent;sys.path.insert(0,str(P.parent/'joint_relation_consumer'))
import run119 as f
from engineering.candidates.u1_relation_branch import RelationBranchPool
r=f.r;CUT=f.CUT;END=f.END;OUT=P/'run120';H=r.H;enc=r.enc

def native(self,t,order):
    return super(RelationBranchPool,self)._instr_loop(t,order)

def prepare():
    p,start,make=f.prepare();assert start==r.read_checkpoint(f.OUT/'start.json')
    for line in (f.OUT/'SHA256SUMS').read_text().splitlines():
        h,name=line.split(maxsplit=1);assert H(f.OUT/name)==h,name
    J=json.loads((P/'protocol120.json').read_text())
    for name,h in J['source_sha256'].items():assert H(r.ROOT/name)==h,name
    return p,start,make

def run():
    p,start,make=prepare();OUT.mkdir(exist_ok=False);r.write_checkpoint(OUT/'start.json',start)
    off={k:len(v) for k,v in r.logs(p).items()};done=0;status='BUDGET_COMPLETE'
    with patch.object(RelationBranchPool,'_instr_loop',native), (OUT/'attempts.jsonl').open('x') as ledger,gzip.open(OUT/'states.jsonl.gz','wt') as z:
        for t in range(CUT+1,END+1):
            if not any(n.live for n in p.nodes.values()):status='NO_LIVE';break
            ledger.write(enc(['attempt',t,done+1])+'\n');ledger.flush();p.step(t);done+=1;ledger.write(enc(['done',t,done])+'\n');ledger.flush();z.write(enc([t,r.ns(p)])+'\n')
            if t in (5413,6093,6172,7080):r.write_checkpoint(OUT/f'cut{t}.json',r.capture_checkpoint(p,run_id=f'120-{t}'))
        ledger.write(enc(['end',done,done,status])+'\n')
    assert done<=END-CUT
    end=r.capture_checkpoint(p,run_id='120-end');r.write_checkpoint(OUT/'end.json',end);assert r.capture_checkpoint(r.restore_exact(make,end),run_id='120-end')==end
    ev={k:v[off[k]:] for k,v in r.logs(p).items()};assert not ev['relation_branch_events']
    with gzip.open(OUT/'events.json.gz','wt') as z:z.write(enc(ev))
    (OUT/'summary.json').write_text(enc(dict(done=done,status=status))+'\n')
    (OUT/'SHA256SUMS').write_text(''.join(H(x)+'  '+x.name+'\n' for x in sorted(OUT.iterdir()) if x.is_file()));print(enc(dict(done=done,status=status)))

def inspect():
    _,start,make=prepare();assert start==r.read_checkpoint(OUT/'start.json')
    for line in (OUT/'SHA256SUMS').read_text().splitlines():
        h,name=line.split(maxsplit=1);assert H(OUT/name)==h,name
    def load(d):return dict(map(json.loads,gzip.open(d/'states.jsonl.gz','rt'))),json.load(gzip.open(d/'events.json.gz'))
    A,E=load(f.OUT);B,G=load(OUT);C,F=load(f.FACT);assert list(B)==list(range(CUT+1,max(B)+1));assert not G['relation_branch_events']
    with (OUT/'attempts.jsonl').open() as z:
        for i,t in enumerate(B,1):assert json.loads(next(z))==['attempt',t,i] and json.loads(next(z))==['done',t,i]
        assert json.loads(next(z))[:3]==['end',len(B),len(B)] and not z.read()
    same=[t for t in B if B[t]==A[t]];first=next((t for t in B if B[t]!=A[t]),None)
    assert first==5413 and all(B[t]==A[t] for t in range(CUT+1,5413))
    a,b=A[first],B[first];diff=[(x[0],k,v,w) for x,y in zip(a,b) for k,(v,w) in enumerate(zip(x,y)) if v!=w];assert diff==[(2,6,10,1)]
    assert all(B[t]==C[t] for t in C if t in B)
    for k in ('events','copy_checks','trace','flow_events','joint_events'):
        def tick(x):return x[1] if k=='events' else x['tick']
        assert [x for x in G[k] if CUT<tick(x)<=6093]==[x for x in F[k] if CUT<tick(x)<=6093],k
    # use standard checkpoint/matrix/CSV interface on every saved boundary
    checkpoints=[]
    for path in sorted(OUT.glob('*.json')):
        if path.name=='summary.json':continue
        cp=r.read_checkpoint(path);p=r.restore_exact(make,cp);rid=cp['payload']['run_id'];tick=cp['payload']['last_completed_tick'];m,_=r.capture_node_tables(p,run_id=rid,tick=tick)
        ids,mat=r.memory_rows_to_matrix(m);assert r.capture_checkpoint(p,run_id=rid)==cp
        if tick in B:assert r.ns(p)==B[tick]
        checkpoints.append(dict(file=path.name,tick=tick,uids=list(ids)))
        if path.name=='end.json':
            from state_matrix import write_table,read_memory_csv,MEMORY_FIELDS
            write_table(P/'terminal120.csv',m,MEMORY_FIELDS);assert read_memory_csv(P/'terminal120.csv')==(ids,mat)
    def summary(S,L):
        births=[x[:5] for x in L['events'] if x[0]=='BIRTH'];alloc=[x for x in L['events'] if x[0]=='ALLOC'];out=dict(births=births,allocations=alloc,uid3_actual_checks=sum(x['writer']==3 and x['recipient']!=3 and x['actual_read'] for x in L['copy_checks']),uid3_writes=sum(x['writer']==3 and x['recipient']!=3 for x in L['provenance']),terminal=[[n[0],n[1],n[5],sum(x is not None for x in n[3])] for n in S[max(S)]])
        for birth in births:
            if birth[2]==2:
                t=birth[1];out['birth_pc']=next(x['pc'] for x in L['trace'] if x['uid']==2 and x['tick']==t and x['op']==4);out['inherited_opcode_continuous']=all(next(n for n in S[k] if n[0]==2)[3][72:74]==[1,1] for k in S if k<=t);out['child_program']=next(n for n in S[t] if n[0]==birth[3])[3][48:]
        return out
    # Mathematical contract extracted from all actual §119 branch receipts.
    counts=collections.Counter((x['reg'],x['value']) for x in E['relation_branch_events']);assert len(E['relation_branch_events'])==75
    assert all((x['native_hit']!=x['relation_hit'])==(x['value']!=0 and x['reg'] in (0,x['value'])) for x in E['relation_branch_events'])
    rows=[dict(reg=a,child=b,native=int(a==0),relation=int(a==b),actual_count=counts[a,b]) for a in range(3) for b in range(3)]
    with (P/'predicate120.csv').open('w',newline='') as z:w=csv.DictWriter(z,fieldnames=list(rows[0]),lineterminator='\n');w.writeheader();w.writerows(rows)
    result=dict(steps=len(B),first_diff=first,first_diff_fields=diff,equal_prefix=first-CUT-1,equal_total=len(same),matched117_rows=sum(t in B for t in C),checkpoints=checkpoints,fact=summary(A,E),withdrawal=summary(B,G),predicate_counts=rows)
    (P/'evidence120.json').write_text(enc(result)+'\n');print(enc(result))

if __name__=='__main__':
    if '--preflight' in sys.argv:prepare();print('PASS zero steps')
    elif '--verify' in sys.argv:inspect()
    else:run()
