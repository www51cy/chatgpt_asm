"""Zero-step full opening comparison and seven-birth source reconstruction."""
from run133 import *
import csv,collections,bisect
from state_matrix import write_table,read_memory_csv,MEMORY_FIELDS

def load(d):
    for l in (d/'SHA256SUMS').read_text().splitlines():
        h,n=l.split(maxsplit=1);assert H(d/n)==h,n
    return dict(map(json.loads,gzip.open(d/'states.jsonl.gz','rt'))),json.load(gzip.open(d/'events.json.gz','rt'))

def projection(cp,drop=()):
    a=cp['payload'];s=dict(a['pool_state']['items']);return ({k:v for k,v in a.items() if k not in ('pool_class','pool_mro','profile_record','pool_state','run_id')},{k:v for k,v in s.items() if k not in drop})

def main():
    cp,make=prepare();assert cp==r.read_checkpoint(OUT/'start.json');A,E=load(OLD);B,G=load(OUT);C,F=load(f.OUT)
    assert list(B)==list(range(END+1)) and all(B[t]==A[t] for t in range(20556)) and all(B[t]==C[t] for t in C)
    assert projection(r.read_checkpoint(OUT/'birth20555.json'),('waiting_organizations','organization_events'))==projection(r.read_checkpoint(OLD/'birth20555.json'))
    assert projection(r.read_checkpoint(OUT/'end.json'))==projection(r.read_checkpoint(f.OUT/'end.json'))
    _,_,fresh=r.prepare();old=restore(r.read_checkpoint(OLD/'birth20555.json'),lambda:fresh(f.f.InheritedSealContinuityPool));start=restore(r.read_checkpoint(OLD/'start.json'),lambda:fresh(f.f.InheritedSealContinuityPool));offset={k:len(v)-len(r.logs(start)[k]) for k,v in r.logs(old).items()}
    assert all(G[k]==E[k][:offset[k]]+F[k] for k in E) and G['organization_events']==F['organization_events']
    with (OUT/'attempts.jsonl').open() as z:
        for t in B:assert json.loads(next(z))==['attempt',t] and json.loads(next(z))==['done',t]
        assert not z.read()
    tr={(x['tick'],x['uid']):x for x in G['trace']};refresh=collections.defaultdict(list)
    for x in G['trace']:
        if x['op'] in (1,6):refresh[x['uid']].append(x['tick'])
    node=lambda t,u:next(n for n in B[t] if n[0]==u)
    births=[];sources=[]
    for e in G['events']:
        if e[0]!='BIRTH':continue
        t,u,c=e[1:4];a,b=node(t,u),node(t,c);assert b[5] and b[3][48:]==e[5] and tr[t,u]['op']==4
        full=next(i for i in B if any(n[0]==c and all(v is not None for v in n[3]) for n in B[i]));assert full<=t
        checks=[x for x in G['copy_checks'] if x['writer']==u and x['recipient']==c and x['tick']<=t];prov=[x for x in G['provenance'] if x['writer']==u and x['recipient']==c and x['tick']<=t];assert len(checks)==len(prov)
        last={x['ptr']:x for x in checks};lp={x['ptr']:x for x in prov};assert set(last)==set(lp)==set(range(48,92)) and all(lp[i]['new']==b[3][i] for i in lp)
        verified=[x for x in checks if x['actual_read']]
        for x in verified:
            s=x['source'];i=x['ptr'];wt=x['tick'];rd=tr[s['tick'],u];wr=tr[wt,u];assert s['tick']<wt and s['op']==1 and s['ptr']==i
            assert (rd['op'],rd['pc'],rd['ptr'])==(1,s['pc'],i) and node(s['tick'],u)[8]==s['value']
            assert (wr['op'],wr['arg'],wr['ptr'],wr['reg'],wr['child'])==(2,0,i,s['value'],c) and node(wt,c)[3][i]==s['value']
            assert bisect.bisect_left(refresh[u],wt)==bisect.bisect_right(refresh[u],s['tick'])
        for i,x in sorted(last.items()):
            s=x['source'];assert x['actual_read'] and s['value']==lp[i]['new'];sources.append([u,c,t,i,x['tick'],s['tick'],s['pc'],x['pc'],s['value']])
        births.append(dict(tick=t,parent=u,child=c,full=full,pc=tr[t,u]['pc'],checks=len(checks),verified=len(verified),final_verified=len(last),program_matches=sum(a[3][i]==b[3][i] for i in range(48,92))))
    assert [x['tick'] for x in births]==[2248,3124,20007,20555,22131,22565,23055]
    assert len(sources)==308
    cps=[]
    for p in sorted(OUT.glob('*.json')):
        if p.name=='summary.json':continue
        z=r.read_checkpoint(p);q=restore(z,make);rid=z['payload']['run_id'];t=z['payload']['last_completed_tick'];m,_=r.capture_node_tables(q,run_id=rid,tick=max(0,t));ids,mat=r.memory_rows_to_matrix(m);assert r.capture_checkpoint(q,run_id=rid)==z and [list(x) for x in mat]==[n[3] for n in r.ns(q)]
        if t in B:assert r.ns(q)==B[t]
        if p.name=='end.json':write_table(P/'terminal133.csv',m,MEMORY_FIELDS);assert read_memory_csv(P/'terminal133.csv')==(ids,mat)
        cps.append([p.name,t])
    with (P/'final_sources133.csv').open('w',newline='') as z:
        w=csv.writer(z,lineterminator='\n');w.writerow(['parent','child','birth','address','write_tick','read_tick','read_pc','write_pc','value']);w.writerows(sources)
    with (P/'births133.csv').open('w',newline='') as z:
        w=csv.DictWriter(z,fieldnames=list(births[0]),lineterminator='\n');w.writeheader();w.writerows(births)
    first=next(t for t in B if B[t]!=A[t]);assert first==20739
    print(enc(dict(steps=len(B),attempt_rows=2*len(B),offline_steps=0,opening_prefix_equal=20556,suffix_equal=len(C),original_first_difference=first,old_ledgers_equal=len(E),new_ledgers_equal=len(F),birth20555_projection_equal=True,terminal_full_projection_equal=True,births=births,source_rows=len(sources),organization=G['organization_events'],checkpoints=cps,uid7_dispatch=dict(collections.Counter(x['op'] for x in G['trace'] if x['uid']==7)),uid7_refusals=sum(x['uid']==7 for x in G['refusal_events']),terminal=[[n[0],n[1],n[5],sum(v is not None for v in n[3])] for n in B[END]])))
if __name__=='__main__':main()
