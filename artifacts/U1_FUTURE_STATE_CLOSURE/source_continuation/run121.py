"""One fixed source-continuation candidate run; sealed §119 comparator."""
import collections,csv,gzip,json,sys
from pathlib import Path
P=Path(__file__).resolve().parent;sys.path.insert(0,str(P.parent/'joint_relation_consumer'))
import run119 as f
from engineering.candidates.u1_source_continuation import SourceContinuationPool,read_continuation
from asm_core._bootstrap.isa import decode_instruction
r=f.r;CUT=f.CUT;END=f.END;OUT=P/'run121';H=r.H;enc=r.enc


def screen():
    s=dict(map(json.loads,gzip.open(f.OUT/'states.jsonl.gz','rt')));e=json.load(gzip.open(f.OUT/'events.json.gz'))
    checks=iter(sorted((x['tick'],x['writer'],x['recipient']) for x in e['copy_checks'] if x['actual_read'] and x['writer']!=x['recipient']));k=next(checks,None);validated=set();last={};rows=[]
    for x in e['trace']:
        t,u=x['tick'],x['uid'];op=x['op'];pc=x['pc'];ptr=x['ptr'];reg=x['reg']
        while k and k[0]<t:validated.add(k[1:]);k=next(checks,None)
        n=next((n for n in s[t] if n[0]==u),None)
        if op in (1,6) and n is not None:last[u]=dict(tick=t,op=op,ptr=ptr,value=n[8])
        if op!=2 or x['arg']!=0 or t<=CUT+1 or (u,x['child']) in validated or n is None:continue
        c=next((n for n in s[t-1] if n[0]==x['child']),None)
        if c is None or c[5] or c[1]!=u or c[3][ptr]==reg:continue
        target=read_continuation(n[3],pc,last.get(u),ptr,reg)
        if target is not None:rows.append(dict(tick=t,uid=u,child=c[0],pc=pc,ptr=ptr,raw=decode_instruction(n[3],pc)[1],target=target,source=last.get(u)))
    return rows


def prepare():
    J=json.loads((P/'protocol121.json').read_text());assert J['cut']==CUT and J['end']==END
    for path,h in J['source_sha256'].items():assert H(r.ROOT/path)==h,path
    _,start,make=f.prepare();assert start==r.read_checkpoint(f.OUT/'start.json')
    for line in (f.OUT/'SHA256SUMS').read_text().splitlines():
        h,name=line.split(maxsplit=1);assert H(f.OUT/name)==h,name
    p=r.restore_exact(make,start);p.__class__=SourceContinuationPool;p.source_continuation_events=[]
    new=r.capture_checkpoint(p,run_id=start['payload']['run_id']);a,b=start['payload'],new['payload'];aa,bb=dict(a['pool_state']['items']),dict(b['pool_state']['items'])
    assert all(a[k]==b[k] for k in a if k not in ('pool_class','pool_mro','profile_record','pool_state'))
    assert set(bb)-set(aa)=={'source_continuation_events'} and all(bb[k]==v for k,v in aa.items())
    _,_,fresh=r.prepare()
    def factory():return fresh(SourceContinuationPool)
    q=r.restore_exact(factory,new);assert q.joint_token==p.joint_token
    m,_=r.capture_node_tables(q,run_id=new['payload']['run_id'],tick=CUT);ids,mat=r.memory_rows_to_matrix(m);assert r.capture_checkpoint(q,run_id=new['payload']['run_id'])==new and [list(x) for x in mat]==[n[3] for n in r.ns(q)]
    return q,new,factory


def run():
    p,start,make=prepare();OUT.mkdir(exist_ok=False);r.write_checkpoint(OUT/'start.json',start)
    off={k:len(v) for k,v in r.logs(p).items()};done=0;status='BUDGET_COMPLETE';first=False
    with (OUT/'attempts.jsonl').open('x') as ledger,gzip.open(OUT/'states.jsonl.gz','wt') as z:
        for t in range(CUT+1,END+1):
            if not any(n.live for n in p.nodes.values()):status='NO_LIVE';break
            ledger.write(enc(['attempt',t,done+1])+'\n');ledger.flush();p.step(t);done+=1;ledger.write(enc(['done',t,done])+'\n');ledger.flush();z.write(enc([t,r.ns(p)])+'\n')
            if not first and p.source_continuation_events:
                r.write_checkpoint(OUT/'first.json',r.capture_checkpoint(p,run_id='121-first'));first=True
            if t==6172:r.write_checkpoint(OUT/'boundary6172.json',r.capture_checkpoint(p,run_id='121-boundary'))
        ledger.write(enc(['end',done,done,status])+'\n')
    cp=r.capture_checkpoint(p,run_id='121-end');r.write_checkpoint(OUT/'end.json',cp);assert r.capture_checkpoint(r.restore_exact(make,cp),run_id='121-end')==cp
    ev={k:v[off[k]:] for k,v in r.logs(p).items()}
    with gzip.open(OUT/'events.json.gz','wt') as z:z.write(enc(ev))
    res=dict(done=done,status=status,events=ev['source_continuation_events'],births=[x[:5] for x in ev['events'] if x[0]=='BIRTH'])
    (OUT/'summary.json').write_text(enc(res)+'\n');(OUT/'SHA256SUMS').write_text(''.join(H(x)+'  '+x.name+'\n' for x in sorted(OUT.iterdir()) if x.is_file()));print(enc(res))


def inspect():
    _,start,make=prepare();assert start==r.read_checkpoint(OUT/'start.json')
    for line in (OUT/'SHA256SUMS').read_text().splitlines():
        h,name=line.split(maxsplit=1);assert H(OUT/name)==h,name
    def load(d):return dict(map(json.loads,gzip.open(d/'states.jsonl.gz','rt'))),json.load(gzip.open(d/'events.json.gz'))
    A,E=load(f.OUT);B,G=load(OUT);assert list(B)==list(range(CUT+1,max(B)+1))
    with (OUT/'attempts.jsonl').open() as z:
        for i,t in enumerate(B,1):assert json.loads(next(z))==['attempt',t,i] and json.loads(next(z))==['done',t,i]
        assert json.loads(next(z))[:3]==['end',len(B),len(B)] and not z.read()
    first=next((t for t in B if B[t]!=A[t]),None);node=lambda s,t,u:next((n for n in s[t] if n[0]==u),None)
    events=G['source_continuation_events'];tr={(x['tick'],x['uid']):x for x in G['trace']};rows=[]
    for x in events:
        t,u,c=x['tick'],x['uid'],x['child'];a,b=node(B,t,u),node(B,t,c);z=tr[t,u]
        assert z['op']==2 and z['arg']==0 and z['pc']==x['pc'] and z['ptr']==x['ptr'] and z['reg']==x['reg'] and z['child']==c
        assert a[6]==x['next_pc']==(x['pc']+1+x['raw'])%11 and b[3][x['ptr']]==x['reg']
        assert decode_instruction(a[3],a[6])[0]==1
        following=next((y for y in G['trace'] if y['uid']==u and y['tick']>t),None)
        rows.append(dict(**x,next_dispatch=following))
    if first is not None:
        assert events and first==events[0]['tick'];x=events[0];diff=[(n[0],k,v,w) for n,m in zip(A[first],B[first]) for k,(v,w) in enumerate(zip(n,m)) if v!=w];assert diff==[(x['uid'],6,x['native_pc'],x['next_pc'])]
    else:diff=[]
    cps=[]
    for path in sorted(OUT.glob('*.json')):
        if path.name=='summary.json':continue
        cp=r.read_checkpoint(path);p=r.restore_exact(make,cp);rid=cp['payload']['run_id'];tick=cp['payload']['last_completed_tick'];m,_=r.capture_node_tables(p,run_id=rid,tick=tick);ids,mat=r.memory_rows_to_matrix(m);assert r.capture_checkpoint(p,run_id=rid)==cp
        if tick in B:assert r.ns(p)==B[tick]
        cps.append(dict(file=path.name,tick=tick,uids=list(ids)))
        if path.name=='end.json':
            from state_matrix import write_table,read_memory_csv,MEMORY_FIELDS
            write_table(P/'terminal121.csv',m,MEMORY_FIELDS);assert read_memory_csv(P/'terminal121.csv')==(ids,mat)
    def metrics(S,L):
        births=[x[:5] for x in L['events'] if x[0]=='BIRTH'];out=dict(births=births,allocations=[x for x in L['events'] if x[0]=='ALLOC'],uid3_checks=[x for x in L['copy_checks'] if x['writer']==3 and x['recipient']!=3 and x['actual_read']],uid3_program_writes=[x for x in L['provenance'] if x['writer']==3 and x['recipient']!=3],relation_count=len(L['relation_branch_events']),relation_changed=sum(x['native_hit']!=x['relation_hit'] for x in L['relation_branch_events']),terminal=[[n[0],n[1],n[5],sum(x is not None for x in n[3])] for n in S[max(S)]])
        for x in births:
            if x[2]==2:
                out['inherited_pc6']=all(node(S,t,2)[3][72:74]==[1,1] for t in S if t<=x[1]) and any(y['uid']==2 and y['tick']==x[1] and y['pc']==6 and y['op']==4 for y in L['trace'])
        return out
    res=dict(steps=len(B),offline_steps=0,attempt_rows=2*len(B)+1,screen=screen(),first_diff=first,first_diff_fields=diff,equal_prefix=(first-CUT-1 if first else len(B)),checkpoints=cps,events=rows,fact=metrics(A,E),candidate=metrics(B,G))
    print(enc(res))

if __name__=='__main__':
    if '--preflight' in sys.argv:prepare();print(enc(dict(status='PASS',steps=0,screen=screen())))
    elif '--verify' in sys.argv:inspect()
    else:run()
