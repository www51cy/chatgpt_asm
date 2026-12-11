"""Zero-step factorial verification and downstream relation-source reconstruction."""
from run134 import *
import csv,collections,bisect
from state_matrix import write_table,read_memory_csv,MEMORY_FIELDS
from engineering.candidates.u1_organization_resource_arc import allocation_arc
from asm_core._bootstrap.isa import decode_instruction

def load(d):
    for line in (d/'SHA256SUMS').read_text().splitlines():
        h,n=line.split(maxsplit=1);assert H(d/n)==h,n
    return dict(map(json.loads,gzip.open(d/'states.jsonl.gz','rt'))),json.load(gzip.open(d/'events.json.gz','rt'))

def projection(cp,drop=()):
    a=cp['payload'];return ({k:v for k,v in a.items() if k not in ('pool_class','pool_mro','profile_record','pool_state','run_id')},{k:v for k,v in dict(a['pool_state']['items']).items() if k not in drop})

def main():
    cps,make=prepare();A,E=load(f.OLD);B,G=load(f.OUT);base=r.read_checkpoint(f.OUT/'organization20613.json');_,oldmake=f.prepare();old=f.restore(base,oldmake);off={k:len(v) for k,v in r.logs(old).items()};_,_,fresh=r.prepare();start=f.restore(r.read_checkpoint(f.OLD/'start.json'),lambda:fresh(f.f.f.InheritedSealContinuityPool));off130={k:off[k]-len(v) for k,v in r.logs(start).items()}
    data={};results={};sources=[];relations=[];total=0
    node=lambda S,t,u:next(n for n in S[t] if n[0]==u)
    for arm,cp in zip(ARMS,cps):
        d=OUT/arm;S,L=load(d);data[arm]=(S,L);assert list(S)==list(range(CUT+1,END+1));assert cp==r.read_checkpoint(d/'start.json') and projection(cp,('factorial',))==projection(base)
        with (d/'attempts.jsonl').open() as z:
            for t in S:assert json.loads(next(z))==['attempt',t] and json.loads(next(z))==['done',t]
            assert not z.read()
        total+=2*len(S)
        if arm in ('00','01'):
            assert all(S[t]==A[t] for t in S) and all(L[k]==v[off130[k]:] for k,v in E.items())
            assert projection(r.read_checkpoint(d/'end.json'),('factorial','waiting_organizations','organization_events'))==projection(r.read_checkpoint(f.OLD/'end.json'))
        if arm=='11':
            assert all(S[t]==B[t] for t in S) and all(L[k]==v[off[k]:] for k,v in G.items()) and projection(r.read_checkpoint(d/'end.json'),('factorial',))==projection(r.read_checkpoint(f.OUT/'end.json'))
        tr={(x['tick'],x['uid']):x for x in L['trace']};assert len(tr)==len(L['trace']);refresh=collections.defaultdict(list)
        for x in L['trace']:
            if x['op'] in (1,6):refresh[x['uid']].append(x['tick'])
        allocations=[];births=[]
        for e in L['events']:
            if e[0]=='ALLOC':
                t,u,c=e[1:4];assert tr[t,u]['op']==0 and node(S,t,u)[9]==c and not node(S,t,c)[5];allocations.append([t,u,c,tr[t,u]['pc']])
            if e[0]!='BIRTH':continue
            t,u,c=e[1:4];assert tr[t,u]['op']==4 and node(S,t,c)[5] and node(S,t,c)[3][48:]==e[5]
            checks=[x for x in L['copy_checks'] if x['writer']==u and x['recipient']==c and x['tick']<=t];prov=[x for x in L['provenance'] if x['writer']==u and x['recipient']==c and x['tick']<=t];assert len(checks)==len(prov)
            last={x['ptr']:x for x in checks};lp={x['ptr']:x for x in prov};assert set(last)==set(lp)==set(range(48,92)) and all(lp[i]['new']==node(S,t,c)[3][i] for i in lp)
            verified=[x for x in checks if x['actual_read']]
            for x in verified:
                s=x['source'];i=x['ptr'];wt=x['tick'];rd=tr[s['tick'],u];wr=tr[wt,u];assert s['tick']<wt and s['op']==1 and s['ptr']==i
                assert (rd['op'],rd['pc'],rd['ptr'])==(1,s['pc'],i) and node(S,s['tick'],u)[8]==s['value']
                assert (wr['op'],wr['arg'],wr['ptr'],wr['reg'],wr['child'])==(2,0,i,s['value'],c) and node(S,wt,c)[3][i]==s['value']
                assert bisect.bisect_left(refresh[u],wt)==bisect.bisect_right(refresh[u],s['tick'])
            for i,x in sorted(last.items()):
                s=x['source'];assert x['actual_read'] and s['value']==lp[i]['new'];sources.append([arm,u,c,t,i,x['tick'],s['tick'],s['pc'],x['pc'],s['value']])
            act,=[x for x in L['coverage_events'] if x['kind']=='activate' and x['pair']==[u,c]];v=[x for x in verified if x['tick']<=act['tick']];assert len(v)==2 and v[0]['ptr']==v[1]['ptr']==act['address'] and v[0]['source']['value']==v[1]['source']['value'] and v[1]['tick']==act['tick']
            relations.append([arm,u,c,v[0]['source']['tick'],v[0]['tick'],v[1]['source']['tick'],v[1]['tick'],act['address'],act['tick'],t]);births.append([t,u,c,len(verified),len(last)])
        checkpoints=[]
        for path in sorted(d.glob('*.json')):
            if path.name=='summary.json':continue
            z=r.read_checkpoint(path);q=f.restore(z,make);rid=z['payload']['run_id'];t=z['payload']['last_completed_tick'];m,_=r.capture_node_tables(q,run_id=rid,tick=t);ids,mat=r.memory_rows_to_matrix(m);assert r.capture_checkpoint(q,run_id=rid)==z and [list(x) for x in mat]==[n[3] for n in r.ns(q)]
            if t in S:assert r.ns(q)==S[t]
            if path.name=='end.json':write_table(P/f'terminal_{arm}134.csv',m,MEMORY_FIELDS);assert read_memory_csv(P/f'terminal_{arm}134.csv')==(ids,mat)
            checkpoints.append([path.name,t])
        results[arm]=dict(steps=len(S),allocations=allocations,births=births,checks=len(L['copy_checks']),verified=sum(x['actual_read'] for x in L['copy_checks']),bootstrap=len(L['content_bootstrap_events']),coverage=dict(collections.Counter(x['kind'] for x in L['coverage_events'])),organization=L['organization_events'],terminal=[[n[0],n[1],n[5],sum(v is not None for v in n[3])] for n in S[END]],checkpoints=checkpoints)
    S,L=data['10'];T,M=data['11'];first=next(t for t in S if S[t]!=T[t]);assert first==21540
    assert all(S[t]==T[t] for t in range(CUT+1,first));assert node(S,first,4)[6]==5 and node(T,first,4)[6]==9
    assert all(x==y for x,y in zip(S[first],T[first]) if x[0]!=4);a,b=node(S,first,4),node(T,first,4);assert a[:6]+a[7:]==b[:6]+b[7:]
    assert allocation_arc(node(S,22498,4)[3],7,5,8)==(9,) and not allocation_arc(node(S,22499,4)[3],7,5,8)
    assert any(x['tick']==22499 and x['uid']==4 and x['address']==84 and x['old']==0 and x['new']==2 and x['changed']==1 for x in L['generic_writes'])
    assert any(x['tick']==22844 and x['uid']==4 and x['address']==77 and x['old']==1 and x['new']==0 and x['changed']==1 for x in L['generic_writes'])
    assert decode_instruction(node(S,22843,4)[3],7)[0]==1 and decode_instruction(node(S,22844,4)[3],7)[0]==0
    assert results['10']['allocations']==[[22847,4,5,7]] and results['11']['allocations'][0]==[21541,4,5,9]
    assert data['00']==data['01'] and all(not results[a]['births'] and not results[a]['verified'] for a in ('00','01','10'))
    assert len(sources)==132 and len(relations)==3 and results['11']['verified']==135
    assert [x[0] for x in results['11']['births']]==[22131,22565,23055]
    assert not any(x['kind']=='grant' for _,L in data.values() for x in L['organization_events'])
    for name,header,rows in [('final_sources134.csv',['arm','parent','child','birth','address','write_tick','read_tick','read_pc','write_pc','value'],sources),('relations134.csv',['arm','parent','child','read1','write1','read2','write2','address','coverage_activation','birth'],relations)]:
        with (P/name).open('w',newline='') as z:w=csv.writer(z,lineterminator='\n');w.writerow(header);w.writerows(rows)
    print(enc(dict(steps=total//2,attempt_rows=total,offline_steps=0,fact_rows_equal=len(T),fact_ledgers_equal=len(G),fact_terminal_exact=True,old_law_rows_equal=len(S),old_law_ledgers_equal=len(E),common_retained_prefix=first-CUT-1,first_route_difference=first,first_route_pc=[5,9],retain_only_arc_loss=22499,retain_only_read_to_alloc=22844,source_rows=len(sources),relation_rows=relations,interaction_verified=135,interaction_births=3,new_waiting_grants=0,arms=results)))
if __name__=='__main__':main()
