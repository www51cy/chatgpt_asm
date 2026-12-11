"""Zero-step comparison of exact raw reference and candidate; LOAD is not READ."""
import collections,csv,gzip,hashlib,json
from pathlib import Path
import run146 as q
from engineering.candidates.u1_resource_succession import demand_triplet
P=Path(__file__).resolve().parent
EXPECTED={'attempts.jsonl':'2c6c48a8e582a220013046d356c7bb49dcc309215dc6bd1e03f3c3d64132fe4b','end.json':'ac89ef132b10db29b518a3990457d8c2a0e4599c8adc9d42a46b743717b21d14','events.json.gz':'6cbcb0875f1fd546881545bcedc82319ac81fe14cc338f3ca46c53a68f5ad652','start.json':'2606d045890fe24e0f2393f8df93aa43af5da18744b713d0872315b7efb67e5b','states.jsonl.gz':'bb83f68b2b0b0f741c6ec9a32c283c4dcf579f1e1cf4e3150c562cef7e073864'}

def H(p):return hashlib.sha256(p.read_bytes()).hexdigest()
def load(p):
    with gzip.open(p/'states.jsonl.gz','rt') as h:s=dict(map(json.loads,h))
    with gzip.open(p/'events.json.gz','rt') as h:e=json.load(h)
    assert list(s)==list(range(q.CUT+1,q.END+1))
    with (p/'attempts.jsonl').open() as h:
        for t in s:assert json.loads(next(h))==['attempt',t] and json.loads(next(h))==['done',t]
        assert not h.read()
    return s,e

def node(s,t,u):return next((n for n in s[t] if n[0]==u),None)
def main():
    for name,h in EXPECTED.items():assert H(q.SOURCE/name)==h,name
    for line in (q.OUT/'SHA256SUMS').read_text().splitlines():
        h,name=line.split();assert H(q.OUT/name)==h,name
    a,e=load(q.SOURCE);b,f=load(q.OUT)
    first=next(t for t in a if a[t]!=b[t]);assert first==25800
    assert len(f['succession_events'])==1
    r=f['succession_events'][0];p,c,t=r['parent'],r['child'],r['tick']
    assert (p,c,t)==(8,9,first) and r['parent_fault'] and r['parent_pc']==11
    assert [n for n in a[t] if n[0]!=p]==b[t] and node(a,t,p)[11]
    assert r['occupancy_before']==len(a[t])==3 and r['occupancy_after']==len(b[t])==2
    soft={(x['tick'],x['uid'],x['pc']) for x in f['soft_events']}
    assert demand_triplet(r['trace'],soft,r['refusal'],r['source'])==r['address']==0
    assert all(x in f['trace'] and x in e['trace'] for x in r['trace']) and r['refusal'] in e['refusal_events'] and r['refusal'] in f['refusal_events']
    assert node(a,25798,c)[8]==r['source']['value']
    # Negative fixtures: wrong effective LOAD address, source value, missing soft receipt.
    wrong=[dict(x) for x in r['trace']];wrong[0]['arg']=1
    assert demand_triplet(wrong,soft,r['refusal'],r['source']) is None
    wrong_source=dict(r['source'],value=1)
    assert demand_triplet(r['trace'],soft,r['refusal'],wrong_source) is None
    assert demand_triplet(r['trace'],set(),r['refusal'],r['source']) is None
    old_births=[x for x in e['events'] if x[0]=='BIRTH'];new_births=[x for x in f['events'] if x[0]=='BIRTH'];assert old_births==new_births
    assert e['organization_events']==f['organization_events']
    assert ['ALLOC',25801,9,10] in f['events'] and not any(x[0]=='ALLOC' and x[2]==c for x in e['events'])
    old_cp=q.r.read_checkpoint(q.SOURCE/'start.json'); fields=dict(old_cp['payload']['pool_state']['items']);assert not fields['boundary_flag'] and fields['capacity']==3
    assert all(len(ns)<=3 for ns in b.values())
    rows=[];src=None
    for x in f['trace']:
        if x['uid']!=c:continue
        tick=x['tick'];ptr=x['ptr']
        if x['op'] in (1,6):src=(x,node(b,tick,c)[8])
        if x['op']==2 and x['arg']==0 and x['child']==10:
            assert (tick,c,x['pc']) not in soft
            old=node(b,tick-1,10)[3][ptr];new=node(b,tick,10)[3][ptr]
            assert src is not None and new==x['reg'] and not node(b,tick,10)[5]
            source,value=src;address=source['ptr'] if source['op']==1 or source['arg']==8 else source['arg']
            assert source['op']==6 and value==x['reg']
            rows.append(dict(tick=tick,pc=x['pc'],target=10,address=ptr,old=old,new=new,source_tick=source['tick'],source_pc=source['pc'],source_op=source['op'],source_address=address,source_value=value,same_address=address==ptr,first_fill=old is None,changed=old!=new))
    assert len(rows)==102 and sum(x['same_address'] for x in rows)==8 and sum(x['first_fill'] for x in rows)==36 and sum(x['changed'] for x in rows)==60
    final=node(b,q.END,10); assert final and not final[5] and all(x is not None for x in final[3][:36]) and all(x is None for x in final[3][36:])
    assert not any(x['writer']==c for x in f['copy_checks']) and not any(x['uid']==c and x['kind']=='grant' for x in f['organization_events'])
    lost=[x for x in e['trace'] if x['uid']==p and x['tick']>t]
    rev=[x for x in e['revivals'] if x['uid']==p and x['tick']>t]
    assert len(rev)==1 and rev[0]['tick']==26040 and len(lost)==9
    live_writes=[x for x in lost if x['op']==2 and x['arg']==0 and x['child']==c];assert len(live_writes)==2
    for x in live_writes:
        assert node(a,x['tick'],c)[5] and node(a,x['tick'],c)[3][x['ptr']]==x['reg']
    with (P/'writes146.csv').open('w',newline='') as h:
        w=csv.DictWriter(h,fieldnames=list(rows[0]));w.writeheader();w.writerows(rows)
    result=dict(new_steps=len(b),attempt_rows=2*len(b),first_node_diff=first,equal_prefix_rows=first-q.CUT-1,release=r,births=[x[:5] for x in new_births],organization_events_equal=True,new_alloc=['ALLOC',25801,9,10],child_content_writes=len(rows),same_address_load_writes=sum(x['same_address'] for x in rows),changed_writes=sum(x['changed'] for x in rows),new_content_cells=sum(x['first_fill'] for x in rows),program_cells=0,terminal_pending_cells=sum(x is not None for x in final[3]),new_births=0,native_verified_checks=0,lost_parent_revival=rev,lost_parent_slots=len(lost),lost_parent_live_child_writes=live_writes,max_occupancy=max(map(len,b.values())),verdict='LIMITED_RESOURCE_AND_CONTENT_POSITIVE_REJECT_REPLACEMENT')
    print(json.dumps(result,sort_keys=True,indent=2))
if __name__=='__main__':main()
