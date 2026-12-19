"""Zero-step verification against both sealed §129 arms; reconstruct final source receipts."""
from run130 import *
import gzip,csv,collections,hashlib
from state_matrix import write_table,read_memory_csv,MEMORY_FIELDS

def load(d):
    for l in (d/'SHA256SUMS').read_text().splitlines():
        h,n=l.split(maxsplit=1);assert H(d/n)==h,n
    return dict(map(json.loads,gzip.open(d/'states.jsonl.gz','rt'))),json.load(gzip.open(d/'events.json.gz'))

def main():
    cps,make=prepare();results={};sources=[];total=0
    node=lambda s,t,u:next(n for n in s[t] if n[0]==u)
    for name,cut,start in zip(('matched','opening'),(CUT,-1),cps):
        d=OUT/name;old=g.OUT/name;A,E=load(old);B,G=load(d);assert list(A)==list(B)==list(range(cut+1,END+1));assert start==r.read_checkpoint(d/'start.json')
        with (d/'attempts.jsonl').open() as z:
            for i,t in enumerate(B,1):assert json.loads(next(z))==['attempt',t,i] and json.loads(next(z))==['done',t,i]
            assert json.loads(next(z))==['end',len(B),len(B),'BUDGET_COMPLETE'] and not z.read()
        total+=2*len(B)+1
        first=next((t for t in B if A[t]!=B[t]),None)
        grants=[x for x in G['inherited_seal_events'] if x['kind']=='grant'];blocks=[x for x in G['inherited_seal_events'] if x['kind']=='block'];releases=[x for x in G['inherited_seal_events'] if x['kind']=='release']
        tr={(x['tick'],x['uid']):x for x in G['trace']};soft={(x['tick'],x['uid'],x['pc']) for x in G['soft_events']}
        prefix=g.restore(start,make);history=prefix.events+G['events'];trace=prefix.trace+G['trace']
        for x in grants:
            u,c,pc=x['key'];t=x['tick'];b,=[e for e in history if e[0]=='BIRTH' and e[3]==u]
            assert b[1]==x['birth'] and list(b[5][4*pc:4*pc+2])==[1,1] and any(e['tick']==b[1] and e['uid']==b[2] and e['op']==4 and e['pc']==pc and e['child']==u for e in trace)
            assert (tr[t,u]['pc'],tr[t,u]['op'],tr[t,u]['child'])==(pc,4,c) and (t,u,pc) in soft and node(B,t,u)[6]==(pc+1)%11 and not node(B,t,c)[5] and any(v is None for v in node(B,t,c)[3])
            rel=next((e['tick'] for e in releases if e['key']==x['key']),END+1)
            assert all(node(B,i,u)[3][48+4*pc:50+4*pc]==[1,1] for i in range(t,min(rel,END+1)))
        for b in blocks:
            u,c,pc=b['key'];assert b['address'] in (48+4*pc,49+4*pc) and any(x['key']==b['key'] and x['tick']<b['tick'] for x in grants)
            assert dict(tick=b['tick'],uid=u,address=b['address'],old=b['old'],new=b['new']) in G['blocks']
        births=[]
        for b in (x for x in G['events'] if x[0]=='BIRTH'):
            bt,u,c=b[1:4];a,z=node(B,bt,u),node(B,bt,c);assert z[5] and z[3][48:]==b[5] and tr[bt,u]['op']==4
            full=next(i for i in B if any(n[0]==c and all(v is not None for v in n[3]) for n in B[i]));assert full<=bt
            checks=[x for x in G['copy_checks'] if x['writer']==u and x['recipient']==c and x['tick']<=bt];prov=[x for x in G['provenance'] if x['writer']==u and x['recipient']==c and x['tick']<=bt];assert len(checks)==len(prov)
            last={x['ptr']:x for x in checks};lp={x['ptr']:x for x in prov};assert set(last)==set(lp)==set(range(48,92)) and all(lp[i]['new']==z[3][i] for i in lp)
            verified=[x for x in checks if x['actual_read']]
            for x in verified:
                s=x['source'];i=x['ptr'];t=x['tick'];w=tr[t,u];assert (s['op'],s['ptr'])==(1,i) and s['tick']<t
                read=tr[s['tick'],u];assert (read['op'],read['pc'],read['ptr'])==(1,s['pc'],i) and node(B,s['tick'],u)[8]==s['value']
                assert (w['op'],w['arg'],w['ptr'],w['reg'],w['child'])==(2,0,i,s['value'],c) and node(B,t,c)[3][i]==s['value']
                assert not any(y['uid']==u and s['tick']<y['tick']<t and y['op'] in (1,6) for y in G['trace'])
            for i,x in sorted(last.items()):
                s=x['source'];sources.append([name,u,c,bt,i,x['tick'],s['tick'] if s else None,s['ptr'] if s else None,s['pc'] if s else None,x['pc'],lp[i]['new'],int(x['actual_read'])])
            births.append(dict(tick=bt,parent=u,child=c,pc=tr[bt,u]['pc'],full=full,verified=len(verified),verified_addresses=len({x['ptr'] for x in verified}),final_verified=sum(x['actual_read'] for x in last.values()),program_matches=sum(a[3][i]==z[3][i] for i in range(48,92)),word_matches=sum(a[3][i:i+4]==z[3][i:i+4] for i in range(48,92,4)),words=[''.join(map(str,z[3][i:i+4])) for i in range(48,92,4)]))
        restored=[]
        for path in sorted(d.glob('*.json')):
            if path.name=='summary.json':continue
            cp=r.read_checkpoint(path);q=g.restore(cp,make);rid=cp['payload']['run_id'];tick=cp['payload']['last_completed_tick'];m,_=r.capture_node_tables(q,run_id=rid,tick=max(0,tick));ids,mat=r.memory_rows_to_matrix(m)
            assert r.capture_checkpoint(q,run_id=rid)==cp and [list(x) for x in mat]==[n[3] for n in r.ns(q)]
            if tick in B:assert r.ns(q)==B[tick]
            if path.name=='end.json':
                write_table(P/f'terminal_{name}130.csv',m,MEMORY_FIELDS);assert read_memory_csv(P/f'terminal_{name}130.csv')==(ids,mat)
            restored.append([path.name,tick])
        results[name]=dict(steps=len(B),first_diff=first,common_prefix=len(B) if first is None else first-cut-1,grants=grants,blocks=blocks,releases=releases,births=births,bootstrap=G['content_bootstrap_events'],reentry=G['active_reentry_events'],terminal=[[n[0],n[1],n[5],sum(v is not None for v in n[3][:48]),sum(v is not None for v in n[3][48:])] for n in B[END]],checkpoints=restored)
        if name=='matched':
            assert A==B and all(G[k]==v for k,v in E.items()) and not blocks
            a,b=[r.read_checkpoint(x/'end.json')['payload'] for x in (d,old)];aa,bb=dict(a['pool_state']['items']),dict(b['pool_state']['items']);assert all(a[k]==b[k] for k in a if k not in ('pool_class','pool_mro','profile_record','pool_state','run_id')) and set(aa)-set(bb)=={'inherited_seals','inherited_seal_events'} and all(aa[k]==v for k,v in bb.items())
            results[name]['old_ledgers_equal']=True;results[name]['old_terminal_state_equal']=True
        else:
            assert first==6168 and len(grants)==3 and len(blocks)==9 and len(releases)==2
            x,=[x for x in E['generic_writes'] if x['uid']==2 and x['tick']==first and x['address']==72];assert (x['old'],x['new'],x['changed'])==(1,2,1) and hashlib.sha256(bytes(node(B,first,2)[3][:48])).hexdigest()==x['state_sha256']
            assert [b['tick'] for b in births]==[2248,3124,20007,20555] and all(b['pc']==6 and b['final_verified']==44 and b['verified_addresses']==44 and b['verified']==45 for b in births[2:])
            assert ['ALLOC',21541,4,5] in G['events'] and ['RECLAIM',21540,2] in G['events'] and all(v is None for v in node(B,END,5)[3])
            loss=next(i for i in range(20555,END+1) if node(B,i,4)[3][68:70]!=[0,2]);assert loss==20739
            x,=[x for x in G['generic_writes'] if x['uid']==4 and x['tick']==loss and x['address']==69];assert (x['old'],x['new'])==(2,0)
            before=[x for x in G['trace'] if x['uid']==4 and 20555<x['tick']<loss and x['op']==2 and x['pc']==5];assert len(before)==45 and all(x['child']==-1 for x in before)
            assert not any(x['uid']==4 and x['tick']>21541 and x['op']==2 for x in G['trace'])
            assert not any(x['writer']==4 and x['recipient']==5 and x['actual_read'] for x in G['copy_checks'])
            results[name].update(first_gate=dict(tick=6168,address=72,old=1,new=2),uid4_write_loss=loss,uid4_preallocation_writes=len(before),uid4_allocation=21541,uid4_postallocation_writes=0,uid4_postallocation_seals=sum(x['uid']==4 and x['pc']==6 and x['op']==4 and x['tick']>=21542 for x in G['trace']),uid4_pending_empty=True,first_validation_by_pair=[next(x['tick'] for x in G['copy_checks'] if x['writer']==u and x['recipient']==c and x['actual_read']) for u,c in ((2,3),(3,4))])
    with (P/'final_sources130.csv').open('w',newline='') as f:
        w=csv.writer(f,lineterminator='\n');w.writerow(['arm','parent','child','birth','address','write_tick','read_tick','source_address','read_pc','write_pc','value','actual_read']);w.writerows(sources)
    print(r.enc(dict(attempt_rows=total,offline_steps=0,**results)))
if __name__=='__main__':main()
