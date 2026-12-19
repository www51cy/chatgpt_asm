"""Zero-step comparison, actual guard receipts and second-production source closure."""
from run127 import *
import csv,collections
from state_matrix import write_table,read_memory_csv,MEMORY_FIELDS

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
    t=next(t for t in B if B[t]!=A[t]);assert t==5386
    diff=[]
    for a,b in zip(A[t],B[t]):
        assert a[:3]+a[4:]==b[:3]+b[4:];diff.extend([a[0],j,x,y] for j,(x,y) in enumerate(zip(a[3],b[3])) if x!=y)
    assert diff==[[2,69,1,0]]
    tr={(x['tick'],x['uid']):x for k in ('trace','flow_events') for x in G[k]};soft={(x['tick'],x['uid'],x['pc']) for x in G['soft_events']}
    guards=G['control_lease_events'];assert len(guards)==6
    blocks=G['blocks'];assert len(blocks)==6
    protected=set();gblocks=[]
    for x in guards:
        i=x['tick'];u,c=x['pair'];pc=x['pc'];op=x['op'];z=tr[i,u]
        assert (z['pc'],z['op'],z['child'])==(pc,op,c) and op in (0,4)
        n,ch=node(B,i,u),node(B,i,c);assert n[6]==(pc+1)%11 and not n[10] and not n[11] and not ch[5] and any(v is None for v in ch[3])
        assert n[3][48+4*pc:50+4*pc]==x['word'] and set(x['added'])<=set(range(48+4*pc,50+4*pc))
        assert op==0 or (i,u,pc) in soft
        protected.update(x['added'])
    for b in blocks:
        i,a=b['tick'],b['address'];earlier=[x for x in guards if x['tick']<i and a in x['added']]
        if earlier:
            dataflow={j for x in G['copy_checks'] if x['writer']==2 and x['recipient']==3 and x['actual_read'] and x['tick']<i for pc in (x['pc'],x['source']['pc']) for j in range(48+4*pc,52+4*pc)}
            assert a not in dataflow
            gblocks.append(b)
    assert [(b['tick'],b['address']) for b in gblocks]==[(5386,69),(5597,76),(5919,72)]
    for b in (gblocks[0],gblocks[-1]):
        z=next(x for x in E['generic_writes'] if x['tick']==b['tick'] and x['uid']==b['uid'] and x['address']==b['address'])
        assert all(z[k]==b[k] for k in ('tick','uid','address','old','new')) and z['changed']==1
    births=[x for x in G['events'] if x[0]=='BIRTH'];assert [x[:5] for x in births]==[['BIRTH',6257,2,3,3],['BIRTH',7126,3,4,4]]
    assert all(node(B,i,2)[3][72:74]==[1,1] for i in range(CUT+1,6258))
    seals=[tr[x[1],x[2]] for x in births];assert [(x['pc'],x['op']) for x in seals]==[(6,4),(10,4)]
    first_full=[next(i for i in B if any(n[0]==u and all(v is not None for v in n[3]) for n in B[i])) for u in (3,4)];assert first_full==[6254,7124]
    for x in guards:
        pc=x['pc'];assert all(node(B,i,2)[3][48+4*pc:50+4*pc]==x['word'] for i in range(x['tick'],6255))
    assert ['ALLOC',6668,3,4] in G['events'] and ['RECLAIM',6666,2] in G['events']
    # All second-production trits from one real pre-allocation READ; no further source refresh.
    source=tr[6625,3];assert (source['op'],source['pc'],source['ptr'])==(1,9,4) and node(B,6625,3)[8]==node(B,6625,3)[3][4]==0
    assert not any(u==3 and 6625<i<=7126 and x['op'] in (1,6) for (i,u),x in tr.items())
    writes=sorted([x for (i,u),x in tr.items() if u==3 and i<=7126 and x['op']==2 and x['arg']==0 and x.get('child')==4],key=lambda x:x['tick'])
    assert len(writes)==92 and {x['ptr'] for x in writes}==set(range(92)) and all(x['reg']==0 and x['pc']==2 for x in writes)
    checks=[x for x in G['copy_checks'] if x['writer']==3 and x['recipient']==4];assert len(checks)==44
    expected_source=dict(op=1,pc=9,ptr=4,tick=6625,value=0)
    assert all(not x['actual_read'] and x['source']==expected_source for x in checks)
    changes=[]
    for i in range(6669,7127):
        a=node(B,i-1,4)[3];b=node(B,i,4)[3];d=[(j,v,w) for j,(v,w) in enumerate(zip(a,b)) if v!=w]
        if d:
            assert len(d)==1 and d[0][1:] == (None,0);x=tr[i,3];assert (x['op'],x['arg'],x['ptr'],x['reg'],x['child'])==(2,0,d[0][0],0,4);changes.append([i,d[0][0],6625,4,0])
    assert len(changes)==92 and node(B,7126,4)[3]==[0]*92 and births[1][5]==[0]*44
    assert not G['active_reentry_events'] and not G['content_bootstrap_events']
    assert not any(x['writer']==4 and x['recipient']!=4 and x['actual_read'] for x in G['copy_checks'])
    assert not any(x[0]=='ALLOC' and x[2]==4 for x in G['events'])
    uid4_refusals=[x for x in G['refusal_events'] if x['uid']==4];assert len(uid4_refusals)==2174
    assert ['RECLAIM',8074,3] in G['events'] and ['ALLOC',9929,0,5] in G['events']
    gap=[x for (i,u),x in tr.items() if u==4 and 8074<i<9929];assert len(gap)==30 and all(x['op']==5 for x in gap)
    assert all(len(B[i])==2 for i in range(8074,9929))
    cps=[]
    for path in sorted(OUT.glob('*.json')):
        if path.name=='summary.json':continue
        cp=r.read_checkpoint(path);q=r.restore_exact(make,cp);rid=cp['payload']['run_id'];tick=cp['payload']['last_completed_tick'];m,_=r.capture_node_tables(q,run_id=rid,tick=tick);ids,mat=r.memory_rows_to_matrix(m);assert r.capture_checkpoint(q,run_id=rid)==cp
        if tick in B:assert r.ns(q)==B[tick]
        if path.name=='end.json':write_table(P/'terminal127.csv',m,MEMORY_FIELDS);assert read_memory_csv(P/'terminal127.csv')==(ids,mat)
        cps.append([path.name,tick])
    with (P/'source127.csv').open('w',newline='') as z:
        w=csv.writer(z,lineterminator='\n');w.writerow(['tick','child_address','source_tick','source_address','value']);w.writerows(changes)
    with (P/'guards127.csv').open('w',newline='') as z:
        w=csv.writer(z,lineterminator='\n');w.writerow(['tick','parent','child','pc','op','added']);w.writerows([[x['tick'],*x['pair'],x['pc'],x['op'],';'.join(map(str,x['added']))] for x in guards])
    res=dict(steps=len(B),offline_steps=0,attempt_rows=2*len(B)+1,first_diff=t,equal_prefix=t-CUT-1,first_diff_cells=diff,guard_grants=guards,guard_blocks=gblocks,all_blocks=len(blocks),pc6_executions=sum(x['uid']==2 and x['pc']==6 and x['op']==4 and x['tick']<=6257 for x in G['trace']),pc6_continuous=True,full_ticks=first_full,births=[x[:5] for x in births],birth_pcs=[x['pc'] for x in seals],uid2_verified=sum(x['writer']==2 and x['recipient']==3 and x['actual_read'] for x in G['copy_checks']),uid3_verified=0,uid3_child_writes=len(writes),uid3_program_writes=len(checks),uid3_source=expected_source,uid4_birth_all_zero=True,uid4_alloc_refusals=len(uid4_refusals),uid4_halt_while_slot_free=len(gap),coverage=dict(collections.Counter(x['kind'] for x in G['coverage_events'])),relation_count=len(G['relation_branch_events']),changed_relations=sum(x['native_hit']!=x['relation_hit'] for x in G['relation_branch_events']),terminal=[[n[0],n[1],n[5],sum(v is not None for v in n[3])] for n in B[END]],checkpoints=cps)
    print(enc(res))
if __name__=='__main__':main()
