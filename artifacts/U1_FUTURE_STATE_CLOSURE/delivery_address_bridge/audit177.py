"""Read-only independent replay ledger joins; no machine steps."""
import csv,gzip,hashlib,itertools,json
from pathlib import Path
T=Path(__file__).resolve().parent
A=T/'run177'; B=T.parent/'waiting_source_writer/run173'
def load(p):return json.loads(gzip.decompress(p.read_bytes()) if p.suffix=='.gz' else p.read_bytes())
def verify(d):
    n=0
    for line in (d/'SHA256SUMS').read_text().splitlines():
        sha,name=line.split(None,1);p=d/name;v=p.read_bytes() if p.exists() else gzip.decompress((d/(name+'.gz')).read_bytes());assert hashlib.sha256(v).hexdigest()==sha,name;n+=1
    return n
def births(e):return [r for r in e['events'] if r[0]=='BIRTH']
def postbirth(e,p,c):
    b=next((x[1] for x in births(e) if x[2:4]==[p,c]),None)
    return [] if b is None else [x for x in e['trace'] if x['uid']==p and x['child']==c and x['tick']>b and x['op']==2 and x['arg']==0 and 0<=x['ptr']<48 and x['reg'] in (0,1,2)]
def matrix(rows,uid):return next((r[3] for r in rows if r[0]==uid),None)
def scan():
    counts=[verify(B),verify(A)];old,new=load(B/'events.json.gz'),load(A/'events.json.gz');status=load(A/'status.json');assert status['state']=='COMPLETE'
    oldbirths=births(old);newbirths=births(new);preserved=[x for x in oldbirths if x in newbirths];extra=[x[:5] for x in newbirths if x not in oldbirths];pold=postbirth(old,12,13);pnew=postbirth(new,12,13)
    advances=[x for x in new['delivery_events'] if x['kind']=='advance']; index={(tuple(x['pair']),x['tick'],x['address']):i for i,x in enumerate(advances)}
    token_rows=[]
    for x in new['delivery_address_events']:
        pair=tuple(x['pair']);tick,adr=x['token'];idx=index[(pair,tick,adr)];d=advances[idx];prev=next(e for e in reversed(advances[:idx]) if tuple(e['pair'])==pair);assert prev['tick']==x['previous_tick'] and prev['address']==x['previous_address'] and prev['target']==adr==(prev['address']+prev['stride'])%92 and prev['stride']==d['stride']==x['stride'];assert d['source']==x['source']
        s=x['source'];assert s['op']==1 and 48<=s['ptr']<92 and 48<=adr<92 and s['ptr']!=adr
        assert any(z['tick']==s['tick'] and z['uid']==pair[0] and z['pc']==s['pc'] and z['ptr']==s['ptr'] and z['op']==1 for z in new['trace'])
        assert any(z['tick']==tick and z['uid']==pair[0] and z['child']==pair[1] and z['ptr']==adr and z['op']==2 and z['arg']==0 and z['reg']==s['value'] for z in new['trace'])
        assert any(z['tick']==tick and z['writer']==pair[0] and z['recipient']==pair[1] and z['ptr']==adr and z['source']==s for z in new['copy_checks'])
        consumers=[z for z in new['address_events'] if z['kind']=='consume' and tuple(z['pair'])==pair and z['token']==x['token']];assert len(consumers)<=1
        c=consumers[0] if consumers else None
        if c:
            assert c['result']==(c['native']+adr)%92
            assert any(z['tick']==c['tick'] and z['uid']==pair[0] and z['op']==3 and z['next_ptr']==c['native'] and not z['fault'] for z in new['flow_events'])
        token_rows.append(dict(pair=list(pair),formation=tick,previous=x['previous_tick'],source=s['ptr'],destination=adr,value=s['value'],stride=x['stride'],consume_tick=c['tick'] if c else None,native=c['native'] if c else None,result=c['result'] if c else None))
    firstdiff=None;equal=0;lastold=lastnew=None
    with gzip.open(B/'states.jsonl.gz','rt') as f,gzip.open(A/'states.jsonl.gz','rt') as g:
        for i,(l,r) in enumerate(zip(f,g)):
            a,b=json.loads(l),json.loads(r);assert a[0]==b[0]==i
            if a==b:equal+=1
            elif firstdiff is None:firstdiff=i
            lastold,lastnew=a[1],b[1]
        assert i+1==status['done']
    assert firstdiff==status['first_state_difference']
    result=dict(raw_hash_counts=counts,done=status['done'],firstdiff=firstdiff,equal_rows=equal,old_births=len(oldbirths),new_births=len(newbirths),preserved_births=len(preserved),new_birth_events=extra,old_parent_writes=len(pold),new_parent_writes=len(pnew),parent_writes_exact=pold==pnew,formations=len(token_rows),consumptions=sum(x['consume_tick'] is not None for x in token_rows),formed_pairs=sorted(set(tuple(x['pair']) for x in token_rows)),old_address_consumptions=sum(x['kind']=='consume' for x in old['address_events']),new_address_consumptions=sum(x['kind']=='consume' for x in new['address_events']),old_delivery_count=len([x for x in old['delivery_events'] if x['kind']=='advance' and x['pair']==[13,14]]),new_delivery_count=len([x for x in advances if x['pair']==[13,14]]),token_rows=token_rows)
    matrices=[]
    for uid in sorted({r[0] for r in lastold+lastnew}):
        a,b=matrix(lastold,uid),matrix(lastnew,uid)
        matrices.append(dict(uid=uid,old=a,new=b,old_coverage=sum(x is not None for x in a) if a is not None else None,new_coverage=sum(x is not None for x in b) if b is not None else None,old_missing=[i for i,x in enumerate(a) if x is None] if a is not None else None,new_missing=[i for i,x in enumerate(b) if x is None] if b is not None else None,changed_cells=sum(x!=y for x,y in zip(a,b)) if a is not None and b is not None else None))
    (T/'matrix177.json').write_text(json.dumps(matrices,ensure_ascii=False,indent=2)+'\n')
    (T/'audit177.json').write_text(json.dumps(result,ensure_ascii=False,indent=2)+'\n')
    if token_rows:
        with (T/'bridge177.csv').open('w',newline='') as f:
            w=csv.DictWriter(f,fieldnames=list(token_rows[0]));w.writeheader();w.writerows(token_rows)
    print(json.dumps({k:v for k,v in result.items() if k!='token_rows'},ensure_ascii=False));print('matrix summary', [{k:v for k,v in x.items() if k not in ('old','new')} for x in matrices]);print('tokens',token_rows[:8])
if __name__=='__main__':scan()
