"""Zero-step comparison against sealed §123, with native checks and matrix roundtrip."""
from run124 import *
import csv,collections
from state_matrix import write_table,read_memory_csv,MEMORY_FIELDS
from engineering.candidates.u1_source_port_contract import matching_read

def main():
    p,start,make=prepare();assert start==r.read_checkpoint(OUT/'start.json')
    for line in (OUT/'SHA256SUMS').read_text().splitlines():
        h,name=line.split(maxsplit=1);assert H(OUT/name)==h,name
    def load(d):return dict(map(json.loads,gzip.open(d/'states.jsonl.gz','rt'))),json.load(gzip.open(d/'events.json.gz'))
    A,E=load(f.OUT);B,G=load(OUT);assert list(B)==list(range(CUT+1,END+1))
    with (OUT/'attempts.jsonl').open() as z:
        for i,t in enumerate(B,1):assert json.loads(next(z))==['attempt',t,i] and json.loads(next(z))==['done',t,i]
        assert json.loads(next(z))==['end',len(B),len(B),'BUDGET_COMPLETE'] and not z.read()
    node=lambda s,t,u:next(n for n in s[t] if n[0]==u)
    t=next(t for t in B if B[t]!=A[t]);assert t==14230 and all(A[i]==B[i] for i in range(CUT+1,t))
    diff=[]
    for a,b in zip(A[t],B[t]):
        assert a[:3]+a[4:]==b[:3]+b[4:]
        diff.extend((a[0],i,x,y) for i,(x,y) in enumerate(zip(a[3],b[3])) if x!=y)
    assert diff==[(3,55,1,0)]
    first=G['blocks'][0];assert first==dict(tick=14230,uid=3,address=55,old=0,new=1)
    fg=next(x for x in E['generic_writes'] if x['uid']==3 and x['tick']==t);assert [fg[k] for k in ('address','old','new')]==[55,0,1]
    checks=[x for x in G['copy_checks'] if x['writer']==3 and x['recipient']==4];assert len(checks)==2
    c=checks[0];assert c==next(x for x in E['copy_checks'] if x['writer']==3 and x['recipient']==4)
    assert c['actual_read'] and c['tick']==13430 and matching_read(c['source'],90,1) and not checks[1]['actual_read']
    assert A[13430]==B[13430]
    assert all(node(B,i,4)[3][90]==1 for i in range(13430,END+1))
    leases=set(range(52,56))|set(range(80,84));cps=[]
    for name in ('start.json','validation.json','end.json'):
        cp=r.read_checkpoint(OUT/name);q=r.restore_exact(make,cp);rid=cp['payload']['run_id'];tick=cp['payload']['last_completed_tick']
        m,_=r.capture_node_tables(q,run_id=rid,tick=tick);ids,mat=r.memory_rows_to_matrix(m);assert r.capture_checkpoint(q,run_id=rid)==cp
        if tick in B:assert r.ns(q)==B[tick]
        if tick>=13430:assert q.active_key(q.nodes[3])==(3,4) and q.leases[3,4]==leases
        if name=='end.json':
            assert not q.coverage_active and not q.address_token
            write_table(P/'terminal124.csv',m,MEMORY_FIELDS);assert read_memory_csv(P/'terminal124.csv')==(ids,mat)
        cps.append([name,tick])
    for pc in (1,8):
        w=node(B,13430,3)[3][48+4*pc:52+4*pc]
        assert all(node(B,i,3)[3][48+4*pc:52+4*pc]==w for i in range(13430,END+1))
    blocks=G['blocks'];assert len(blocks)==31 and all(x['uid']==3 and x['address'] in leases for x in blocks)
    tr={(x['tick'],x['uid']):x for x in G['trace']};fl={(x['tick'],x['uid']):x for x in G['flow_events']}
    assert node(A,16658,3)[3][56:58]==[1,2] and node(B,16658,3)[3][56:58]==[1,1]
    assert tr[16658,3]['op']==4 and tr[16658,3]['pc']==2 and node(B,16658,3)[6]==3
    assert node(A,16658,3)[6]==2
    b=G['relation_branch_events'][0];assert b['tick']==16660 and b['ptr']==90 and b['reg']==b['value']==1 and b['relation_hit'] and not b['native_hit']
    assert fl[16660,3]['next_pc']==b['next_pc']==9 and node(B,16660,4)[3][90]==1
    rel=G['relation_branch_events'];changed=sum(x['native_hit']!=x['relation_hit'] for x in rel);assert len(rel)==996 and changed==191
    capture,consume=G['address_events'];assert capture['token']==[13430,90] and consume==dict(kind='consume',native=58,pair=[3,4],result=56,tick=19424,token=[13430,90])
    assert (consume['native']+consume['token'][1])%92==consume['result']==node(B,19424,3)[7]
    assert fl[19424,3]['next_ptr']==58 and fl[19426,3]['arg']==3 and node(B,19426,3)[7]==0 and tr[19427,3]['op']==1 and tr[19427,3]['ptr']==0
    assert not G['events'] and not G['coverage_events'] and not any(x[0]=='BIRTH' and x[1]>CUT for x in E['events'])
    # Full matrix growth; each changed pending cell after the cut has an actual child WRITE.
    growth=[];changes=[];last=node(A,CUT,4)[3]
    for i in B:
        cur=node(B,i,4)[3];d=[(a,v,w) for a,(v,w) in enumerate(zip(last,cur)) if v!=w]
        if d:
            assert len(d)==1;addr,old,new=d[0];x=tr[i,3];assert (x['op'],x['arg'],x['ptr'],x['reg'],x['child'])==(2,0,addr,new,4)
            row=[i,addr,old,new];changes.append(row)
            if old is None:growth.append(row)
        last=cur
    assert [x[:2] for x in growth]==[[13430,90],[19619,54],[19632,27],[19639,33],[19652,45],[19659,36],[19672,12],[19679,38],[20257,0]]
    writes=[x for x in G['trace'] if x['uid']==3 and x['op']==2 and x['arg']==0 and x['child']==4]
    assert len(writes)==282 and sum(x['ptr']==0 for x in writes)==274
    def filled(s):return [[i,v] for i,v in enumerate(node(s,END,4)[3]) if v is not None]
    assert len(filled(A))==2 and len(filled(B))==10
    with (P/'growth124.csv').open('w',newline='') as z:
        w=csv.writer(z,lineterminator='\n');w.writerow(['tick','address','old','new']);w.writerows(growth)
    with (P/'consumers124.csv').open('w',newline='') as z:
        w=csv.writer(z,lineterminator='\n');w.writerow(['tick','event','pc','ptr','reg','child_filled'])
        for i,event in [(13430,'verified_WRITE'),(14230,'first_gate_difference'),(16658,'HALT_to_SEAL'),(16660,'relation_BRANCH'),(19424,'address_consume'),(19426,'NEXT_reset'),(19427,'READ'),(19619,'program_WRITE'),(20257,'last_new_cell'),(END,'end')]:
            n=node(B,i,3);w.writerow([i,event,*n[6:9],sum(v is not None for v in node(B,i,4)[3])])
    res=dict(steps=len(B),offline_steps=0,attempt_rows=2*len(B)+1,first_diff=t,equal_prefix=t-CUT-1,first_memory_diff=diff,validation=c,second_program_write=checks[1],leases=sorted(leases),blocks=len(blocks),blocks_by_pc=dict(collections.Counter((x['address']-48)//4 for x in blocks)),protected_words_continuous=True,halt_escape=16658,first_relation=b,relations=len(rel),changed_relations=changed,address_consume=consume,address_reset=19426,child_fills=growth,child_write_dispatches=len(writes),child_writes_ptr0=sum(x['ptr']==0 for x in writes),fact_child=filled(A),candidate_child=filled(B),retained90_rows=END-13430+1,new_births=0,checkpoints=cps)
    print(enc(res))
if __name__=='__main__':main()
