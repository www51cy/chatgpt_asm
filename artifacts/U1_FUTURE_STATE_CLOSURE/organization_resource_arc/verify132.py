"""Zero-step actual organization, source and production verification."""
from run132 import *
import csv,collections
from state_matrix import write_table,read_memory_csv,MEMORY_FIELDS
from engineering.candidates.u1_organization_resource_arc import allocation_arc
from engineering.candidates.u1_source_port_contract import matching_read

def load(d):
    for l in (d/'SHA256SUMS').read_text().splitlines():
        h,n=l.split(maxsplit=1);assert H(d/n)==h,n
    return dict(map(json.loads,gzip.open(d/'states.jsonl.gz','rt'))),json.load(gzip.open(d/'events.json.gz','rt'))

def main():
    cp,make=prepare();assert cp==r.read_checkpoint(OUT/'start.json');A,E=load(f.OUT/'fact');C,K=load(f.OUT/'veto');B,G=load(OUT);assert list(A)==list(B)==list(C)==list(range(CUT+1,END+1))
    with (OUT/'attempts.jsonl').open() as z:
        for t in B:assert json.loads(next(z))==['attempt',t] and json.loads(next(z))==['done',t]
        assert not z.read()
    node=lambda S,t,u:next(n for n in S[t] if n[0]==u)
    first=next(t for t in B if A[t]!=B[t]);assert first==20739
    diff=[]
    for a,b in zip(A[first],B[first]):
        assert a[:3]+a[4:]==b[:3]+b[4:]
        diff.extend([a[0],i,x,y] for i,(x,y) in enumerate(zip(a[3],b[3])) if x!=y)
    assert diff==[[4,69,0,2]]
    tr={(x['tick'],x['uid']):x for x in G['trace']};fl={(x['tick'],x['uid']):x for x in G['flow_events']};soft={(x['tick'],x['uid'],x['pc']) for x in G['soft_events']}
    grant,b1,b2,route,release=G['organization_events'];assert [x['kind'] for x in (grant,b1,b2,route,release)]==['grant','block','block','route','release']
    assert grant['tick']==20613 and grant['roles']==[7,5,8] and grant['denied_tick']==20607 and grant['jump_tick']==20612
    assert any(x['tick']==20607 and x['uid']==4 and x['pc']==7 and x['occupancy']==3 for x in G['refusal_events']);assert tr[20607,4]['op']==0
    src=grant['source'];assert (tr[20611,4]['op'],tr[20611,4]['pc'],tr[20611,4]['ptr'])==(1,7,0) and node(B,20611,4)[8]==src['value']==1 and fl[20612,4]['next_pc']==5
    assert (tr[20613,4]['op'],tr[20613,4]['pc'],tr[20613,4]['child'],tr[20613,4]['reg'])==(2,5,-1,1) and (20613,4,5) in soft
    assert allocation_arc(node(B,20613,4)[3],7,5,8)==(10,)
    for b in (b1,b2):
        t=b['tick'];a=b['address'];x,=[x for x in G['generic_writes'] if x['tick']==t and x['uid']==4];y,=[x for x in E['generic_writes'] if x['tick']==t and x['uid']==4];assert x['changed']==0 and y['changed']==1 and all(x[k]==y[k] for k in ('address','old','new','state_sha256'))
        assert x['address']==a and x['state_sha256']==b['digest'] and x['program_before']==x['program_after']
        assert allocation_arc(node(B,t,4)[3],7,5,8);m=node(B,t,4)[3].copy();m[a]=b['new'];assert not allocation_arc(m,7,5,8)
    assert [(b['tick'],b['address']) for b in (b1,b2)]==[(20739,69),(21037,76)]
    assert all(allocation_arc(node(B,t,4)[3],7,5,8) for t in range(20613,21541))
    assert route['tick']==21540 and route['native_pc']==5 and route['next_pc']==9 and fl[21540,4]['next_pc']==5 and node(B,21540,4)[6]==9
    assert allocation_arc(node(B,21540,4)[3],7,5,8)==(9,) and ['RECLAIM',21540,2] in G['events'] and len(B[21540])==2
    assert tr[21539,4]['op']==1 and node(B,21539,4)[8]==route['source']['value'] and tr[21541,4]['op']==0 and tr[21541,4]['pc']==9 and ['ALLOC',21541,4,5] in G['events'] and release['tick']==21541
    assert node(B,21541,4)[3][68:70]==[0,2] and node(B,21541,4)[3][76:78]==[0,1]
    assert node(B,21543,4)[11] and any(x['uid']==4 and x['tick']==21761 and x['was_fault'] for x in G['revivals'])
    assert tr[21763,4]['op']==2 and tr[21763,4]['child']==5 and tr[21764,4]['op']==1 and tr[21766,4]['op']==2 and tr[21766,4]['pc']==5 and tr[21764,4]['pc']==7
    births=[];sources=[];traceby=collections.defaultdict(list)
    for x in G['trace']:traceby[x['uid']].append(x)
    for e in G['events']:
        if e[0]!='BIRTH':continue
        t,u,c=e[1:4];a,b=node(B,t,u),node(B,t,c);assert b[5] and b[3][48:]==e[5] and tr[t,u]['op']==4 and tr[t,u]['pc']==6
        full=next(i for i in B if any(n[0]==c and all(v is not None for v in n[3]) for n in B[i]));assert full<=t
        checks=[x for x in G['copy_checks'] if x['writer']==u and x['recipient']==c and x['tick']<=t];prov=[x for x in G['provenance'] if x['writer']==u and x['recipient']==c and x['tick']<=t];assert len(checks)==len(prov)
        last={x['ptr']:x for x in checks};lp={x['ptr']:x for x in prov};assert set(last)==set(lp)==set(range(48,92)) and all(lp[i]['new']==b[3][i] for i in lp)
        verified=[x for x in checks if x['actual_read']]
        for x in verified:
            s=x['source'];i=x['ptr'];wt=x['tick'];rd=tr[s['tick'],u];wr=tr[wt,u];assert s['tick']<wt and s['op']==1 and s['ptr']==i
            assert (rd['op'],rd['pc'],rd['ptr'])==(1,s['pc'],i) and node(B,s['tick'],u)[8]==s['value']
            assert (wr['op'],wr['arg'],wr['ptr'],wr['reg'],wr['child'])==(2,0,i,s['value'],c) and node(B,wt,c)[3][i]==s['value']
            assert not any(s['tick']<y['tick']<wt and y['op'] in (1,6) for y in traceby[u])
        for i,x in sorted(last.items()):
            s=x['source'];assert x['actual_read'] and s['value']==lp[i]['new'];sources.append([u,c,t,i,x['tick'],s['tick'],s['pc'],x['pc'],s['value']])
        births.append(dict(tick=t,parent=u,child=c,full=full,pc=6,checks=len(checks),verified=len(verified),final_verified=len(last),program_matches=sum(a[3][i]==b[3][i] for i in range(48,92))))
    assert [(x['tick'],x['full'],x['verified'],x['final_verified']) for x in births]==[(22131,22130,45,44),(22565,22564,45,44),(23055,23052,45,44)]
    assert not any(x[0]=='BIRTH' for L in (E,K) for x in L['events'])
    assert [x['tick'] for x in G['content_bootstrap_events']]==[21763,22197] and not G['active_reentry_events']
    assert collections.Counter(x['kind'] for x in G['coverage_events'])=={'activate':3,'advance':271,'release':3}
    assert ['ALLOC',26009,5,8] in G['events'] and not any(x['recipient']==8 for x in G['copy_checks'])
    assert sum(v is not None for v in node(B,END,8)[3])==1 and not any(x[0]=='ALLOC' and x[2]==7 for x in G['events'])
    cps=[]
    for p in sorted(OUT.glob('*.json')):
        if p.name=='summary.json':continue
        z=r.read_checkpoint(p);q=f.f.g.restore(z,make);rid=z['payload']['run_id'];t=z['payload']['last_completed_tick'];m,_=r.capture_node_tables(q,run_id=rid,tick=t);ids,mat=r.memory_rows_to_matrix(m);assert r.capture_checkpoint(q,run_id=rid)==z and [list(x) for x in mat]==[n[3] for n in r.ns(q)]
        if t in B:assert r.ns(q)==B[t]
        if p.name=='end.json':write_table(P/'terminal132.csv',m,MEMORY_FIELDS);assert read_memory_csv(P/'terminal132.csv')==(ids,mat)
        cps.append([p.name,t])
    with (P/'final_sources132.csv').open('w',newline='') as z:
        w=csv.writer(z,lineterminator='\n');w.writerow(['parent','child','birth','address','write_tick','read_tick','read_pc','write_pc','value']);w.writerows(sources)
    with (P/'organization132.csv').open('w',newline='') as z:
        w=csv.writer(z,lineterminator='\n');w.writerow(['tick','uid','kind','read_pc','write_pc','jump_pc','next_pc','address']);w.writerows([[x['tick'],x['uid'],x['kind'],*x.get('roles',[None]*3),x.get('next_pc'),x.get('address')] for x in G['organization_events']])
    print(enc(dict(steps=len(B),attempt_rows=2*len(B),offline_steps=0,common_prefix=first-CUT-1,first_diff=first,first_diff_cells=diff,organization=G['organization_events'],allocations=[x[:5] for x in G['events'] if x[0]=='ALLOC'],births=births,coverage=dict(collections.Counter(x['kind'] for x in G['coverage_events'])),bootstrap_ticks=[x['tick'] for x in G['content_bootstrap_events']],first_verified_ticks=[next(x['tick'] for x in G['copy_checks'] if x['writer']==b['parent'] and x['recipient']==b['child'] and x['actual_read']) for b in births],source_rows=len(sources),revival=21761,terminal=[[n[0],n[1],n[5],sum(v is not None for v in n[3])] for n in B[END]],checkpoints=cps)))
if __name__=='__main__':main()
