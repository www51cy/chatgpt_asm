"""Zero-step comparison of source refresh, address lag and functional transfer."""
from run128 import *
import csv,collections
from state_matrix import write_table,read_memory_csv,MEMORY_FIELDS
from asm_core._bootstrap.isa import decode_instruction

def main():
    _,start,make=prepare();assert start==r.read_checkpoint(OUT/'start.json')
    def load(d):
        for l in (d/'SHA256SUMS').read_text().splitlines():
            h,n=l.split(maxsplit=1);assert H(d/n)==h,n
        return dict(map(json.loads,gzip.open(d/'states.jsonl.gz','rt'))),json.load(gzip.open(d/'events.json.gz'))
    A,E=load(f.OUT);B,G=load(OUT);assert list(A)==list(B)==list(range(CUT+1,END+1))
    with (OUT/'attempts.jsonl').open() as z:
        for i,t in enumerate(B,1):assert json.loads(next(z))==['attempt',t,i] and json.loads(next(z))==['done',t,i]
        assert json.loads(next(z))==['end',len(B),len(B),'BUDGET_COMPLETE'] and not z.read()
    node=lambda s,t,u:next(n for n in s[t] if n[0]==u)
    t=next(t for t in B if B[t]!=A[t]);assert t==6670
    diff=[[n[0],k,v,w] for n,m in zip(A[t],B[t]) for k,(v,w) in enumerate(zip(n,m)) if v!=w];assert diff==[[3,6,10,9]]
    tr={(x['tick'],x['uid']):x for k in ('trace','flow_events') for x in G[k]}
    births=[x for x in G['events'] if x[0]=='BIRTH'];old=[x for x in E['events'] if x[0]=='BIRTH'];assert births[0]==old[0] and [x[:5] for x in births]==[['BIRTH',6257,2,3,3],['BIRTH',7217,3,4,4]]
    assert tr[6257,2]['pc']==6 and tr[6257,2]['op']==4 and tr[7217,3]['op']==4 and tr[7217,3]['pc']==10
    assert all(node(B,i,2)[3][72:74]==[1,1] for i in range(CUT+1,6258))
    assert G['control_lease_events']==E['control_lease_events'] and G['coverage_events']==E['coverage_events'] and G['relation_branch_events']==E['relation_branch_events']
    ret=G['source_return_events'];assert len(ret)==91 and not G['active_reentry_events'] and not G['content_bootstrap_events']
    writes=sorted([x for (i,u),x in tr.items() if u==3 and 6668<i<=7217 and (x['op'],x['arg'],x.get('child'))==(2,0,4)],key=lambda x:x['tick']);assert len(writes)==92
    checks={x['tick']:x for x in G['copy_checks'] if x['writer']==3 and x['recipient']==4};assert len(checks)==44
    source_rows=[]
    for j,w in enumerate(writes):
        i,a=w['tick'],w['ptr'];assert (i,a)==(6669+6*j,(13+j)%92) and w['pc']==2
        st,sa=(6625,4) if j==0 else (i-4,(a-1)%92)
        rd=tr[st,3];assert (rd['op'],rd['pc'],rd['ptr'])==(1,9,sa)
        v=node(B,st,3)[8];assert node(B,st,3)[3][sa]==v==w['reg'] and a!=sa
        assert not any(u==3 and st<k<i and z['op'] in (1,6) for (k,u),z in tr.items())
        assert node(B,i-1,4)[3][a] is None and node(B,i,4)[3][a]==v
        assert sum(x!=y for x,y in zip(node(B,i-1,4)[3],node(B,i,4)[3]))==1
        if a>=48:assert checks[i]['source']==dict(tick=st,op=1,pc=9,ptr=sa,value=v) and not checks[i]['actual_read']
        if j<91:
            x=ret[j];assert (x['tick'],x['write_tick'],x['uid'],x['child'],x['pc'],x['native_pc'],x['next_pc'],x['ptr'])==(i+1,i,3,4,3,10,9,a)
            assert x['source']==dict(tick=st,op=1,pc=9,ptr=sa,value=v) and tr[i+1,3]['next_pc']==10
            assert node(B,i+1,3)[6:9]==[9,a,v] and tr[i+2,3]['op']==1 and tr[i+2,3]['ptr']==a
        source_rows.append([i,a,st,sa,v,(a-sa)%92])
    born=node(B,7217,4)[3];assert all(born[a]==v for i,a,st,sa,v,d in source_rows)
    assert births[1][5]==born[48:] and old[1][5]==[0]*44
    full=next(i for i in B if any(n[0]==4 and all(v is not None for v in n[3]) for n in B[i]));assert full==7215
    assert sum(x['writer']==3 and x['recipient']==4 and x['actual_read'] for x in G['copy_checks'])==0
    assert not any(x[0]=='ALLOC' and x[2]==4 for x in G['events']) and ['RECLAIM',7937,3] in G['events'] and ['ALLOC',9929,0,5] in G['events']
    assert all(len(B[i])==2 for i in range(7937,9929))
    gap=[x for (i,u),x in tr.items() if u==4 and 7937<i<9929];assert not any(x['op']==0 for x in gap)
    cps=[]
    for path in sorted(OUT.glob('*.json')):
        if path.name=='summary.json':continue
        cp=r.read_checkpoint(path);q=r.restore_exact(make,cp);rid=cp['payload']['run_id'];tick=cp['payload']['last_completed_tick'];m,_=r.capture_node_tables(q,run_id=rid,tick=tick);ids,mat=r.memory_rows_to_matrix(m);assert r.capture_checkpoint(q,run_id=rid)==cp
        if tick in B:assert r.ns(q)==B[tick]
        if path.name=='end.json':write_table(P/'terminal128.csv',m,MEMORY_FIELDS);assert read_memory_csv(P/'terminal128.csv')==(ids,mat)
        cps.append([path.name,tick])
    with (P/'source128.csv').open('w',newline='') as z:
        w=csv.writer(z,lineterminator='\n');w.writerow(['tick','child_address','source_tick','source_address','value','lag_mod92']);w.writerows(source_rows)
    res=dict(steps=len(B),offline_steps=0,attempt_rows=2*len(B)+1,first_diff=t,equal_prefix=t-CUT-1,first_diff_fields=diff,births=[x[:5] for x in births],full=full,returns=len(ret),writes=len(writes),distinct_source_ticks=len({x[2] for x in source_rows}),distinct_source_addresses=len({x[3] for x in source_rows}),lags=dict(collections.Counter(x[5] for x in source_rows)),program_verified=0,birth_content_values=dict(collections.Counter(born[:48])),birth_program_values=dict(collections.Counter(born[48:])),birth_words=[''.join(map(str,born[i:i+4])) for i in range(48,92,4)],uid4_ops=dict(collections.Counter(x['op'] for (i,u),x in tr.items() if u==4)),uid4_refusals=sum(x['uid']==4 for x in G['refusal_events']),free_interval=[7937,9929],free_dispatch_ops=dict(collections.Counter(x['op'] for x in gap)),uid4_allocations=0,terminal=[[n[0],n[1],n[5],sum(v is not None for v in n[3])] for n in B[END]],checkpoints=cps)
    print(enc(res))
if __name__=='__main__':main()
