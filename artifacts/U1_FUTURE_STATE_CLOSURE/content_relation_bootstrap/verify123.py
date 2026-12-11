"""Zero-tick comparison, native sources and exact checkpoint/CSV roundtrip."""
from run123 import *
from engineering.candidates.u1_verified_coverage_cursor import next_empty
from engineering.candidates.u1_source_port_contract import matching_read
from asm_core._bootstrap.isa import decode_instruction

def main():
    _,start,make=prepare();assert start==r.read_checkpoint(OUT/'start.json')
    for line in (OUT/'SHA256SUMS').read_text().splitlines():
        h,name=line.split(maxsplit=1);assert H(OUT/name)==h,name
    def load(d):return dict(map(json.loads,gzip.open(d/'states.jsonl.gz','rt'))),json.load(gzip.open(d/'events.json.gz'))
    A,E=load(f.OUT);B,G=load(OUT);assert list(A)==list(B)==list(range(CUT+1,END+1))
    with (OUT/'attempts.jsonl').open() as z:
        for i,t in enumerate(B,1):assert json.loads(next(z))==['attempt',t,i] and json.loads(next(z))==['done',t,i]
        assert json.loads(next(z))==['end',len(B),len(B),'BUDGET_COMPLETE'] and not z.read()
    node=lambda s,t,u:next(n for n in s[t] if n[0]==u)
    t=next(t for t in B if B[t]!=A[t]);assert t==13427
    diff=[(n[0],k,v,w) for n,m in zip(A[t],B[t]) for k,(v,w) in enumerate(zip(n,m)) if v!=w];assert diff==[(3,6,2,8),(3,7,43,90)]
    x,=G['content_bootstrap_events'];assert x['tick']==t and x['old']==2 and x['new']==1 and x['source']['tick']==13425
    parent=node(A,t,3);child=node(A,t,4);rule=parent[3][45+x['ptr']%3];assert next_empty(child[3],x['ptr'],rule)==90
    assert decode_instruction(parent[3],1)==(2,6) and decode_instruction(parent[3],8)[0]==1
    tr={(x['tick'],x['uid']):x for x in G['trace']};fl={(x['tick'],x['uid']):x for x in G['flow_events']}
    assert tr[13425,3]['op']==1 and tr[13427,3]['op']==2 and node(B,t,4)[3][43]==1
    assert tr[13428,3]['op']==1 and tr[13428,3]['ptr']==90 and node(B,13428,3)[8]==node(B,13428,3)[3][90]==1
    assert fl[13429,3]['op']==8 and fl[13429,3]['next_pc']==1
    assert tr[13430,3]['op']==2 and tr[13430,3]['arg']==0 and tr[13430,3]['ptr']==90 and tr[13430,3]['reg']==1
    assert node(B,13429,4)[3][90] is None and all(node(B,i,4)[3][90]==1 for i in range(13430,END+1))
    checks=[x for x in G['copy_checks'] if x['writer']==3 and x['recipient']==4];c,=checks;assert c['tick']==13430 and c['source']['tick']==13428 and c['actual_read'] and matching_read(c['source'],90,1)
    p,= [x for x in G['provenance'] if x['writer']==3 and x['recipient']==4];assert (p['tick'],p['ptr'],p['old'],p['new'])==(13430,90,None,1)
    assert not any(x['writer']==3 and x['recipient']==4 and x['actual_read'] for x in E['copy_checks'])
    assert [x for x in E['events'] if x[0]=='BIRTH']==[x for x in G['events'] if x[0]=='BIRTH']
    assert all(node(B,i,2)[3][72:74]==[1,1] for i in range(CUT+1,6173)) and tr[6172,2]['op']==4 and tr[6172,2]['pc']==6
    assert ['ALLOC',7080,3,4] in G['events'] and G['relation_branch_events']==E['relation_branch_events'] and G['source_continuation_events']==E['source_continuation_events']
    cps=[];qend=None
    for path in sorted(OUT.glob('*.json')):
        if path.name=='summary.json':continue
        cp=r.read_checkpoint(path);q=r.restore_exact(make,cp);rid=cp['payload']['run_id'];tick=cp['payload']['last_completed_tick'];m,_=r.capture_node_tables(q,run_id=rid,tick=tick);ids,mat=r.memory_rows_to_matrix(m);assert r.capture_checkpoint(q,run_id=rid)==cp
        if tick in B:assert r.ns(q)==B[tick]
        cps.append([path.name,tick])
        if path.name=='end.json':
            qend=q;write_table(P/'terminal123.csv',m,MEMORY_FIELDS);assert read_memory_csv(P/'terminal123.csv')==(ids,mat)
    assert qend.active_key(qend.nodes[3])==(3,4) and qend.address_token[3,4]==(13430,90)
    blocks=[x for x in G['blocks'] if x['uid']==3];assert len(blocks)==17 and all(x['tick']>13430 and x['address'] in qend.leases[3,4] for x in blocks)
    assert not any(x['uid']==3 for x in E['blocks']) and not qend.coverage_active
    # Counterfactual words are local arithmetic on recorded blocked proposals,
    # not re-executed gates or evidence that these changes would improve production.
    proposals=[]
    for b in blocks:
        t0=b['tick'];word=node(B,t0,3)[3][56:60];assert word==[1,2,0,0] and node(B,t0,3)[6]==2
        assert word[b['address']-56]==b['old'];proposed=list(word);proposed[b['address']-56]=b['new']
        proposals.append([t0,b['address'],''.join(map(str,word)),''.join(map(str,proposed)),3*proposed[0]+proposed[1]])
    assert sum(x[-1]!=5 for x in proposals)==8
    with (P/'protection123.csv').open('w',newline='') as z:
        w=csv.writer(z,lineterminator='\n');w.writerow(['tick','address','retained_word','proposed_word','proposed_op']);w.writerows(proposals)
    def terminal(S):return [[n[0],n[1],n[5],sum(x is not None for x in n[3][:48]),sum(x is not None for x in n[3][48:])] for n in S[END]]
    with (P/'chain123.csv').open('w',newline='') as z:
        w=csv.writer(z,lineterminator='\n');w.writerow(['tick','pc_fact','ptr_fact','pc_candidate','ptr_candidate','reg_candidate','child43','child90'])
        for i in (13427,13428,13429,13430,13431,26245):
            a,b=node(A,i,3),node(B,i,3);k=node(B,i,4);w.writerow([i,*a[6:8],*b[6:9],k[3][43],k[3][90]])
    res=dict(steps=len(B),offline_steps=0,attempt_rows=2*len(B)+1,first_diff=t,equal_prefix=t-CUT-1,first_diff_fields=diff,rule=rule,bootstrap=x,first_native_program_check=c,first_program_write=p,program_cell_retained_rows=END-13430+1,blocks=blocks,leases=sorted(qend.leases[3,4]),address_token=list(qend.address_token[3,4]),active_pair=list(qend.active_key(qend.nodes[3])),coverage_active=False,relations=len(G['relation_branch_events']),changed_relations=sum(x['native_hit']!=x['relation_hit'] for x in G['relation_branch_events']),births=[x[:5] for x in G['events'] if x[0]=='BIRTH'],allocations=[x for x in G['events'] if x[0]=='ALLOC'],fact_terminal=terminal(A),candidate_terminal=terminal(B),checkpoints=cps)
    print(enc(res))
if __name__=='__main__':main()
