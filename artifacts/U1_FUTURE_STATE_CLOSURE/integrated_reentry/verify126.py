"""Zero-step verification of fixed integration and its staged comparator."""
from run126 import *
import csv,collections
from state_matrix import write_table,read_memory_csv,MEMORY_FIELDS

def main():
    _,start,make=prepare();assert start==r.read_checkpoint(OUT/'start.json')
    def load(d):
        for l in (d/'SHA256SUMS').read_text().splitlines():
            h,n=l.split(maxsplit=1);assert H(d/n)==h,n
        return dict(map(json.loads,gzip.open(d/'states.jsonl.gz','rt'))),json.load(gzip.open(d/'events.json.gz'))
    A,E=load(g.f.f.OUT);D,F=load(g.f.OUT);K,L=load(g.OUT);B,G=load(OUT);S=A|D|K
    assert list(B)==list(range(CUT+1,END+1)) and set(S)==set(B)
    with (OUT/'attempts.jsonl').open() as z:
        for i,t in enumerate(B,1):assert json.loads(next(z))==['attempt',t,i] and json.loads(next(z))==['done',t,i]
        assert json.loads(next(z))==['end',len(B),len(B),'BUDGET_COMPLETE'] and not z.read()
    node=lambda s,t,u:next(n for n in s[t] if n[0]==u)
    t=next(t for t in B if B[t]!=S[t]);assert t==5386
    diff=[]
    for a,b in zip(S[t],B[t]):
        assert a[:3]+a[4:]==b[:3]+b[4:]
        diff.extend([a[0],j,x,y] for j,(x,y) in enumerate(zip(a[3],b[3])) if x!=y)
    assert diff==[[2,69,0,1]]
    def proposal(i,addr):
        b=next(x for x in E['blocks'] if x['uid']==2 and x['tick']==i and x['address']==addr)
        a=next(x for x in G['generic_writes'] if x['uid']==2 and x['tick']==i and x['address']==addr)
        assert all(a[k]==b[k] for k in ('tick','uid','address','old','new')) and a['changed']==1
        return b
    proposals=[proposal(5386,69),proposal(5919,72)]
    def lease_union(i):return sorted({j for x in G['copy_checks'] if x['writer']==2 and x['recipient']==3 and x['actual_read'] and x['tick']<i for pc in (x['pc'],x['source']['pc']) for j in range(48+4*pc,52+4*pc)})
    l0,l1=lease_union(5386),lease_union(5919);assert 69 not in l0 and 72 not in l1
    loss=next(i for i in B if node(B,i,2)[3][72:74]!=[1,1]);assert loss==5919 and node(A,loss,2)[3][72:74]==[1,1]
    assert any(x['uid']==2 and x['tick']==loss and x['pc']==6 and x['op']==7 for x in G['flow_events'])
    births=[x for x in G['events'] if x[0]=='BIRTH'];assert [x[:5] for x in births]==[['BIRTH',6485,2,3,3]]
    assert any(x['uid']==2 and x['tick']==6485 and x['pc']==10 and x['op']==4 for x in G['trace'])
    full=next(i for i in B if any(n[0]==3 and all(v is not None for v in n[3]) for n in B[i]));assert full==6469
    assert not G['active_reentry_events'] and not G['content_bootstrap_events']
    assert ['ALLOC',9929,0,4] in G['events'] and ['RECLAIM',7796,2] in G['events']
    refuses=[x for x in G['refusal_events'] if x['uid']==3];assert len(refuses)==13 and refuses[0]['tick']==14365 and all(x['occupancy']==3 for x in refuses)
    # Original successor: genuine ALLOC but no legal slot; all later slots HALT.
    a=[x for x in L['trace'] if x['uid']==4];later=[x for x in a if x['tick']>=24380]
    assert len(later)==27 and all(x['pc']==3 and x['op']==5 for x in later)
    assert all(node(K,i,4)[6]==3 for i in range(24380,END+1))
    assert ['RECLAIM',25324,3] in L['events'] and sum(x['tick']>25324 for x in later)==11
    cps=[]
    for path in sorted(OUT.glob('*.json')):
        if path.name=='summary.json':continue
        cp=r.read_checkpoint(path);q=r.restore_exact(make,cp);rid=cp['payload']['run_id'];tick=cp['payload']['last_completed_tick'];m,_=r.capture_node_tables(q,run_id=rid,tick=tick);ids,mat=r.memory_rows_to_matrix(m);assert r.capture_checkpoint(q,run_id=rid)==cp
        if tick in B:assert r.ns(q)==B[tick]
        if path.name=='end.json':
            write_table(P/'terminal126.csv',m,MEMORY_FIELDS);assert read_memory_csv(P/'terminal126.csv')==(ids,mat)
        cps.append([path.name,tick])
    with (P/'conflict126.csv').open('w',newline='') as z:
        w=csv.writer(z,lineterminator='\n');w.writerow(['tick','uid','address','old','proposed','staged_result','integrated_result','integrated_prior_pair_lease'])
        for b,l in zip(proposals,[l0,l1]):w.writerow([b['tick'],2,b['address'],b['old'],b['new'],b['old'],b['new'],';'.join(map(str,l))])
    terminal=lambda s:[[n[0],n[1],n[5],sum(v is not None for v in n[3])] for n in s[END]]
    res=dict(steps=len(B),offline_steps=0,attempt_rows=2*len(B)+1,first_diff=t,equal_prefix=t-CUT-1,first_diff_cells=diff,accepted_vs_blocked=proposals,pair_lease_unions=[l0,l1],pc6_loss=loss,pc6_executions_before_loss=sum(x['uid']==2 and x['pc']==6 and x['op']==4 and x['tick']<loss for x in G['trace']),full=full,births=[x[:5] for x in births],birth_pc=10,coverage=dict(collections.Counter(x['kind'] for x in G['coverage_events'])),relation_count=len(G['relation_branch_events']),changed_relations=sum(x['relation_hit']!=x['native_hit'] for x in G['relation_branch_events']),uid2_crossnode_validations=sum(x['writer']==2 and x['recipient']==3 and x['actual_read'] for x in G['copy_checks']),uid3_alloc_refusals=len(refuses),uid3_first_refusal=refuses[0]['tick'],uid3_crossnode_validations=sum(x['writer']==3 and x['recipient']!=3 and x['actual_read'] for x in G['copy_checks']),staged_uid4_halt_dispatches=len(later),staged_uid4_halt_after_reclaim=sum(x['tick']>25324 for x in later),staged_terminal=terminal(S),integrated_terminal=terminal(B),checkpoints=cps)
    print(enc(res))
if __name__=='__main__':main()
