"""Zero-step comparison and actual mathematical response audit."""
import csv,collections,gzip,json,sys,hashlib
from pathlib import Path
P=Path(__file__).resolve().parent
sys.path.insert(0,str(P));from extract144 import load,node,A
sys.path.insert(0,str(P.parent/'offer_consumption_contract'));from verify143 import summary
B=P/'run144'
def main():
    a,e=load(A);b,f=load(B)
    assert list(a)==list(b)==list(range(22566,26246))
    for line in (B/'SHA256SUMS').read_text().splitlines():
        h,name=line.split();assert hashlib.sha256((B/name).read_bytes()).hexdigest()==h
    with (B/'attempts.jsonl').open() as h:
        for t in b:assert json.loads(next(h))==['attempt',t] and json.loads(next(h))==['done',t]
        assert not h.read()
    first=next(t for t in a if a[t]!=b[t]);assert first==25592
    delta=[]
    for x,y in zip(a[first],b[first]):
        assert x[:3]+x[4:]==y[:3]+y[4:]
        delta.extend([x[0],i,v,w] for i,(v,w) in enumerate(zip(x[3],y[3])) if v!=w)
    assert delta==[[8,34,1,0],[8,44,2,1]]
    events=f['return_events'];counts=collections.Counter(x['kind'] for x in events)
    assert counts=={'capture':16,'expire':15,'compose':1}
    carries={(t,tuple(pair),tuple(receipt),cell,old,new) for t,pair,receipt,cell,old,new in f['rule_carries']}
    for x in events:
        t,i,old,new,receipt=x['token'];pair=tuple(x['pair'])
        assert (t,pair,tuple(receipt),i+45,old,new) in carries
        if x['kind']!='capture':assert x['tick']==t+1
    c=next(x for x in events if x['kind']=='compose');assert c['tick']==first and c['token']==[25591,2,0,1,[25591,50]]
    assert c['old_route']==0 and c['new_route']==1 and c['terms']==[2,2,0]
    assert c['before']==node(a,first,8)[3][:48] and c['after']==node(b,first,8)[3][:48]
    assert e['organization_events']==f['organization_events']
    old,new=summary(a,e),summary(b,f);assert old[:2]==new[:2]
    assert old[2]['birth']==25793 and new[2]['birth'] is None and new[2]['first_full']==25751 and new[2]['seals']==0
    og={x['tick']:x for x in e['generic_writes'] if x['uid']==8 and x['tick']>=first};ng={x['tick']:x for x in f['generic_writes'] if x['uid']==8 and x['tick']>=first};gt=next(t for t in sorted(og.keys()|ng.keys()) if og.get(t)!=ng.get(t))
    result=dict(new_steps=len(b),attempt_rows=2*len(b),first_node_diff=first,first_diff=delta,return_events=dict(counts),composition=c,organization_events_equal=True,original=old,candidate=new,first_gate_receipt_difference=gt,gate_original=og.get(gt),gate_candidate=ng.get(gt),verdict='REJECT_REPLACEMENT_LIMITED_FEEDBACK_POSITIVE')
    print(json.dumps(result,sort_keys=True,indent=2))
if __name__=='__main__':main()
