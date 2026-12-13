"""Zero-step reconstruction and checks against full native ledgers and archived states."""
import csv,gzip,json
from itertools import zip_longest
import run200 as m
from run200 import r,C,T,O,B

def main():
    n=m.check(O);assert n==6
    p,start=m.start();assert start==r.load(O/'start.json.gz')
    end=r.load(O/'end.json.gz');q=r.exact(end,r._decode(r.verify_checkpoint(end)['pool_state']),C)
    assert q._next_tick==68488
    a=r.load(B/'events.json.gz');b=r.load(O/'events.json.gz');assert set(b)==set(a)|{'alternate_branch_events'}
    for k,v in b.items():assert json.loads(r.enc(getattr(q,k)))==v
    control_end=r.load(B/'seg01/end.json.gz');Base=C.__mro__[1];control=r.exact(control_end,r._decode(r.verify_checkpoint(control_end)['pool_state']),Base)
    for k,v in a.items():assert json.loads(r.enc(getattr(control,k)))==v
    alt=b['alternate_branch_events']; flow=b['flow_events']; delivery=b['delivery_events']; trace=b['trace'];
    for e in alt:
        uid,c=e['pair'];t=e['tick'];s=e['source'];assert s['op']==1 and 'feedback_product' not in s and s['ptr']==e['ptr'] and e['material_address']!=e['ptr'] and e['value']==s['value']
        assert any(d['kind']=='advance' and d['pair']==e['pair'] and d['tick']==e['delivery_tick'] and d['address']==e['material_address'] and d['source']==s for d in delivery)
        assert any(w['tick']==e['delivery_tick'] and w['uid']==uid and w['child']==c and w['op']==2 and w['arg']==0 and w['ptr']==e['material_address'] and w['reg']==e['value'] for w in trace)
        assert e['native_hit']==(e['reg']==0) and e['relation_hit']==(e['reg']==e['value'])
        assert any(x['tick']==t and x['uid']==uid and x['pc']==e['pc'] and x['op']==7 and x['arg']==e['arg'] and x['next_pc']==e['next_pc']==(e['pc']+1+(e['arg'] if e['relation_hit'] else 0))%11 for x in flow)
    targets={57344,68487}|{x['tick'] for x in alt};matrix=[];diff=0;first=None;last=None;count=0
    with gzip.open(O/'states.jsonl.gz','rt') as rows,gzip.open(O/'attempts.jsonl.gz','rt') as log:
        for i,(l,k) in enumerate(zip_longest(m.refs(),rows)):
            assert l is not None and k is not None
            t,x=json.loads(l);u,y=json.loads(k);assert t==u==i;count+=1
            assert json.loads(next(log))==['attempt',t] and json.loads(next(log))==['done',t]
            assert len(y)<=3
            if x!=y:
                diff+=1
                if first is None:first=t;targets.add(t)
            if t in targets:
                aa={z[0]:z[3] for z in x};bb={z[0]:z[3] for z in y}
                for uid in sorted(aa.keys()|bb.keys()):
                    for j in range(92):matrix.append([t,uid,j,aa.get(uid,[None]*92)[j],bb.get(uid,[None]*92)[j],uid in aa,uid in bb])
            last=y
        assert not log.read()
    assert count==68488 and last==r.row(q)
    status=r.load(O/'status.json');assert status['steps']==count and status['first']==first and status['different_node_ticks']==diff and status['alternate']==len(alt) and status['end']==end['sha256']
    births=lambda e:[x for x in e['events'] if x[0]=='BIRTH']
    alloc=lambda e:[x for x in e['events'] if x[0]=='ALLOC']
    advances=lambda e:[x for x in e['delivery_events'] if x['kind']=='advance']
    equal=[k for k in a if a[k]==b[k]]
    shared=0
    for x,y in zip(births(a),births(b)):
        if x!=y:break
        shared+=1
    ps=r._decode(control_end['payload']['pool_state']);qs=r._decode(end['payload']['pool_state']);pool_diff=sorted(k for k in ps.keys()|qs.keys() if k not in a and k!='alternate_branch_events' and ps.get(k)!=qs.get(k))
    with (T/'matrix200.csv').open('w',newline='') as f:
        w=csv.writer(f,lineterminator='\n');w.writerow(['tick','uid','address','control','candidate','control_present','candidate_present']);w.writerows(matrix)
    with (T/'conditions200.csv').open('w',newline='') as f:
        w=csv.writer(f,lineterminator='\n');w.writerow(['tick','pair','pc','ptr','material_address','value','reg','native_hit','relation_hit','next_pc','delivery_tick']);w.writerows([[x['tick'],r.enc(x['pair']),x['pc'],x['ptr'],x['material_address'],x['value'],x['reg'],x['native_hit'],x['relation_hit'],x['next_pc'],x['delivery_tick']] for x in alt])
    result=dict(steps=count,attempt_done_rows=count*2,raw_items=n,first_difference=first,different_node_ticks=diff,alternate_consumptions=len(alt),alternate_changed_predicates=sum(x['native_hit']!=x['relation_hit'] for x in alt),alternate_pairs=sorted({tuple(x['pair']) for x in alt}),birth_counts=[len(births(a)),len(births(b))],identical_birth_prefix=shared,allocation_counts=[len(alloc(a)),len(alloc(b))],delivery_counts=[len(advances(a)),len(advances(b))],relation_branch_counts=[len(a['relation_branch_events']),len(b['relation_branch_events'])],feedback_counts=[len(a['feedback_events']),len(b['feedback_events'])],equal_ledger_classes=len(equal),equal_ledger_records=sum(len(a[k]) for k in equal),different_ledger_classes=sorted(set(a)-set(equal)),different_nonledger_pool_fields=pool_diff,terminal_nodes_equal=r.row(q)==r.row(control),terminal_rng_equal=end['payload']['rng_state']==control_end['payload']['rng_state'],matrix_rows=len(matrix),peak=status['peak'],terminal=end['sha256'],alternate_events=alt)
    r.write(T/'verified200.json',result);print(r.enc(result))
if __name__=='__main__':main()
