"""Zero-step verification of fixed-law reproduction and independent opening."""
from run129 import *
import csv,collections
from state_matrix import write_table,read_memory_csv,MEMORY_FIELDS

def load(d):
    for line in (d/'SHA256SUMS').read_text().splitlines():
        h,name=line.split(maxsplit=1);assert H(d/name)==h,name
    return dict(map(json.loads,gzip.open(d/'states.jsonl.gz','rt'))),json.load(gzip.open(d/'events.json.gz'))

def main():
    cp,opening,make=prepare();A,E=load(OUT/'matched');B,G=load(OUT/'opening')
    S,F=load(g.f.f.OUT);T,H0=load(g.f.OUT);U,I=load(g.OUT);C=S|T|U
    assert list(A)==list(range(3352,26246)) and list(B)==list(range(26246)) and A==C
    def compare_checkpoint(a,b,extra):
        a,b=a['payload'],b['payload'];aa,bb=dict(a['pool_state']['items']),dict(b['pool_state']['items'])
        assert all(a[k]==b[k] for k in a if k not in ('pool_class','pool_mro','profile_record','pool_state','run_id'))
        assert set(aa)-set(bb)==set(extra) and all(aa[k]==v for k,v in bb.items())
    compare_checkpoint(r.read_checkpoint(OUT/'matched/selection.json'),r.read_checkpoint(g.f.OUT/'start.json'),['active_reentry_events','protection_selection_events'])
    compare_checkpoint(r.read_checkpoint(OUT/'matched/end.json'),r.read_checkpoint(g.OUT/'end.json'),['protection_selection_events'])
    node=lambda s,t,u:next(n for n in s[t] if n[0]==u)
    results={};total=0
    for name,rows,ev,start,cut in [('matched',A,E,cp,CUT),('opening',B,G,opening,-1)]:
        d=OUT/name;assert r.read_checkpoint(d/'start.json')==start
        with (d/'attempts.jsonl').open() as z:
            for i,t in enumerate(rows,1):assert json.loads(next(z))==['attempt',t,i] and json.loads(next(z))==['done',t,i]
            assert json.loads(next(z))==['end',len(rows),len(rows),'BUDGET_COMPLETE'] and not z.read()
        total+=2*len(rows)+1
        select,=ev['protection_selection_events'];e=select['bootstrap'];assert e in ev['content_bootstrap_events']
        t=select['tick'];u,c=select['pair'];assert t==e['tick'] and node(rows,t,u)[6:8]==[e['next_pc'],e['next_ptr']]
        assert node(rows,t,c)[3][e['ptr']]==e['new'] and node(rows,t-1,c)[3][e['ptr']]==e['old']
        tr={(x['tick'],x['uid']):x for k in ('trace','flow_events') for x in ev[k]}
        assert tr[t,u]['op']==2 and tr[t,u]['ptr']==e['ptr'] and tr[t,u]['child']==c
        assert tr[e['source']['tick'],u]['op']==1 and tr[e['source']['tick'],u]['ptr']==e['ptr']
        cps=[]
        for path in sorted(d.glob('*.json')):
            if path.name=='summary.json':continue
            v=r.read_checkpoint(path);q=restore(v,make);rid=v['payload']['run_id'];tick=v['payload']['last_completed_tick']
            m,_=r.capture_node_tables(q,run_id=rid,tick=max(0,tick));ids,mat=r.memory_rows_to_matrix(m)
            assert r.capture_checkpoint(q,run_id=rid)==v and [list(x) for x in mat]==[n[3] for n in r.ns(q)]
            if tick in rows:assert r.ns(q)==rows[tick]
            if path.name=='selection.json':assert q.pair_only and q.pair_checked==select['checked'] and not any(q.active_key(n) for n in q.nodes.values())
            if path.name=='end.json':
                file=P/f'terminal_{name}129.csv';write_table(file,m,MEMORY_FIELDS);assert read_memory_csv(file)==(ids,mat)
            cps.append([path.name,tick])
        births=[]
        for b in (x for x in ev['events'] if x[0]=='BIRTH'):
            bt,u,c=b[1:4];a,z=node(rows,bt,u),node(rows,bt,c);assert z[5] and z[3][48:]==b[5] and tr[bt,u]['op']==4
            full=next(i for i in rows if any(n[0]==c and all(v is not None for v in n[3]) for n in rows[i]));assert full<=bt
            pc=tr[bt,u]['pc'];matches=sum(a[3][i:i+2]==z[3][i:i+2] for i in range(48,92,4));words=sum(a[3][i:i+4]==z[3][i:i+4] for i in range(48,92,4));checks=sum(x['writer']==u and x['recipient']==c and x['actual_read'] and x['tick']<=bt for x in ev['copy_checks'])
            births.append(dict(tick=bt,parent=u,child=c,pc=pc,full=full,opcode_matches=matches,word_matches=words,verified_checks=checks))
        results[name]=dict(steps=len(rows),selection=select,births=births,bootstrap=len(ev['content_bootstrap_events']),reentry=len(ev['active_reentry_events']),terminal=[[n[0],n[1],n[5],sum(v is not None for v in n[3][:48]),sum(v is not None for v in n[3][48:])] for n in rows[END]],checkpoints=cps)
    assert results['matched']['selection']['tick']==13427 and results['matched']['reentry']==1
    assert [b['tick'] for b in results['matched']['births']]==[6172,24360]
    assert [b['tick'] for b in results['opening']['births']]==[2248,3124]
    assert results['opening']['births'][1]['opcode_matches']==11 and results['opening']['reentry']==0
    assert results['opening']['selection']['tick']==23968
    loss=next(i for i in range(3124,END+1) if node(B,i,2)[3][72:74]!=[1,1]);assert loss==6168
    proposal,=[x for x in G['generic_writes'] if x['uid']==2 and x['tick']==loss and x['address']==72];assert (proposal['old'],proposal['new'],proposal['changed'])==(1,2,1)
    before=sum(x['uid']==2 and x['pc']==6 and x['op']==4 and 3124<x['tick']<loss for x in G['trace']);assert before==4
    checks=[x for x in G['copy_checks'] if x['writer']==2 and x['recipient']==3];assert len(checks)==36 and all(x['actual_read'] for x in checks)
    tr={(x['tick'],x['uid']):x for k in ('trace','flow_events') for x in G[k]};sources=[]
    for x in checks:
        t,a=x['tick'],x['ptr'];s=x['source'];u=2;c=3;v=s['value']
        assert s['op']==1 and s['ptr']==a and s['tick']<t
        read=tr[s['tick'],u];write=tr[t,u];assert (read['op'],read['pc'],read['ptr'])==(1,s['pc'],a) and node(B,s['tick'],u)[8]==v
        assert (write['op'],write['pc'],write['ptr'],write['reg'],write['child'])==(2,x['pc'],a,v,c)
        assert node(B,t,c)[3][a]==v and not any(y['uid']==u and s['tick']<y['tick']<t and y['op'] in (1,6) for y in G['trace'])
        sources.append([t,a,s['tick'],s['pc'],x['pc'],v])
    last={x[1]:x[-1] for x in sources};assert len(last)==35 and all(node(B,END,3)[3][a]==v for a,v in last.items())
    assert checks[0]['tick']==23971 and checks[-1]['tick']==25720 and loss<checks[0]['tick']
    cov=collections.Counter(x['kind'] for x in G['coverage_events'] if x['pair']==[2,3]);assert cov=={'activate':1,'advance':35}
    halt=[x for x in G['trace'] if x['uid']==2 and x['tick']>25720 and x['op']==5];assert len(halt)==4 and all(x['pc']==9 for x in halt)
    assert all(len(B[i])==2 for i in range(4611,END+1))
    refuses=[x for x in E['refusal_events'] if x['uid']==4];assert len(refuses)==1 and refuses[0]['tick']==24378
    freehalt=[x for x in E['trace'] if x['uid']==4 and x['tick']>25324];assert len(freehalt)==11 and all(x['op']==5 and x['pc']==3 for x in freehalt)
    with (P/'opening_sources129.csv').open('w',newline='') as z:
        w=csv.writer(z,lineterminator='\n');w.writerow(['write_tick','address','read_tick','read_pc','write_pc','value']);w.writerows(sources)
    results.update(matched_equal_node_rows=len(A),matched_terminal_state_equal_excluding_new_receipt=True,matched_selection_state_equal_excluding_new_receipts=True,attempt_rows=total,offline_steps=0,opening_pc6_first_loss=loss,opening_pc6_expressions_before_loss=before,opening_first_check=checks[0]['tick'],opening_last_check=checks[-1]['tick'],opening_new_verified=len(checks),opening_distinct_program_addresses=len(last),opening_coverage=dict(cov),opening_terminal_halt_dispatches=len(halt),opening_free_capacity_rows=END-4611+1,matched_successor_refusal=refuses[0],matched_successor_halt_after_reclaim=len(freehalt))
    print(enc(results))
if __name__=='__main__':main()
