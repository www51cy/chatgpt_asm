"""Zero candidate transitions: targeted material-version chain and relative-only firstfill evidence."""
import json,gzip,hashlib,collections,csv
from pathlib import Path
HERE=Path(__file__).resolve().parent
OUT=HERE/'natural_once_01'
def val(z):return None if 3 in z else sum(x*3**i for i,x in enumerate(z))
def fval(b,i):return val(b['trits'][i*5:(i+1)*5])
def h(j,b):return (j,b['epoch'])
def old_supplies(q,pre):
    """Only fixed-snapshot old decoding of this actual word, no old machine step."""
    raw,a,b,m,d=q['raw'];op=raw%6;a,b,m,d=[x%120 for x in (a,b,m,d)]
    if op>2 or d!=q['target']:return False
    j=q['actor'];actor=pre[j]
    def permitted(addr):
        x=pre[addr//40]
        return x['status'] in (2,3) or x['status']==1 and x['parent']==[j,actor['epoch']]
    args=[a,m] if op==0 else [a,b,m]
    if not permitted(d) or any(not permitted(i) or fval(pre[i//40],i%40) is None for i in args):return False
    a0,b0,m0=fval(pre[a//40],a%40),fval(pre[b//40],b%40),fval(pre[m//40],m%40)
    v=(a0 if op==0 else a0+b0 if op==1 else a0-b0)%(m0 or 243)
    return v==q['value']
def main():
    report=json.loads((OUT/'audit_result.json').read_text());assert report['status']=='FULL_NATURAL_LEDGER_RECONSTRUCTED'
    life={tuple((x['slot'],x['epoch'])):x for x in report['individuals']}
    pend={k:x for k,x in life.items() if x['parent'] is not None}
    traces={k:{} for k in pend};first={};relative_birth_live={};cons=collections.Counter();examples=[];productive=[];count=0
    # Follow all born-body versions seeded by a relative-only last effective writer from seal onward.
    for segment in json.loads((OUT/'result.json').read_text())['segments']:
        path=OUT/segment['file']
        assert hashlib.sha256(path.read_bytes()).hexdigest()==segment['gzip_sha256']
        with gzip.open(path,'rt') as f:
            for line in f:
                r=json.loads(line);e=r['event'];t=r['tick']+1;pre=e['pre_rel'];post=r['after']['bodies'];count+=1
                # Any actual external effective trit rewrite breaks identity of whole-field version, even if restored later.
                for j,tr,a,b in e['input_changes']+e['gate_changes']:
                    if a!=b:
                        for id0,fields in relative_birth_live.items():
                            if id0==h(j,pre[j]) and tr//5 in fields:fields[tr//5]['intact']=False
                groups=collections.defaultdict(list)
                for q in e['accepted']:
                    if q['kind']=='WRITE':groups[q['target']].append(q)
                # read versions are the pre_rel snapshot, before this tick's committed writes.
                for addr,qs in groups.items():
                    j,field=divmod(addr,40);target=pre[j];v0=fval(target,field);v1=qs[0]['value']
                    assert fval(post[j],field)==v1
                    if v0==v1:continue
                    target_id=h(j,target)
                    for q in qs:
                        actor_id=h(q['actor'],pre[q['actor']])
                        for a,v in q['reads']:
                            src,f0=divmod(a,40);sid=h(src,pre[src]);record=relative_birth_live.get(sid,{}).get(f0)
                            if record and record['intact'] and record['value']==v:
                                cons['effective_proposal_read_occurrences']+=1
                                obj=dict(tick=t,actor=actor_id,source=sid,source_field=f0,source_value=v,source_formed=record['formation_tick'],
                                         source_birth=life[sid]['birth_tick'],target=target_id,target_field=field,before=v0,after=v1,
                                         raw=q['raw'],reads=q['reads'])
                                if len(examples)<20:examples.append(obj)
                                if target['status']==1 and v0 is None and target['parent']==list(actor_id) and actor_id==sid:
                                    cons['own_inherited_relative_to_child_firstfill_occurrences']+=1
                                    if len(productive)<20:productive.append(obj)
                    if target['status']==1:
                        rec=dict(tick=t,field=field,before=v0,value=v1,raws=[q['raw'] for q in qs],
                                 producers=[dict(actor=h(q['actor'],pre[q['actor']]),window=q['window'],raw=q['raw'],reads=q['reads'],span_index=q.get('span_index')) for q in qs],
                                 relative_only=all(q['raw'][0]>=235 for q in qs),
                                 old_word_could_supply=any(old_supplies(q,pre) for q in qs if q['raw'][0]>=235))
                        traces[target_id][field]=rec
                        if v0 is None:first[(target_id,field)]=rec
                for addr,qs in groups.items():
                    j,field=divmod(addr,40);id0=h(j,pre[j]);rec=relative_birth_live.get(id0,{}).get(field)
                    if rec is not None and fval(pre[j],field)!=qs[0]['value']:rec['intact']=False
                for j,b in enumerate(post):
                    if b['status']==2 and pre[j]['status']==1:
                        i=h(j,b);z=traces[i];assert len(z)==40
                        assert all(fval(b,f)==rec['value'] for f,rec in z.items())
                        relative_birth_live[i]={f:dict(value=rec['value'],formation_tick=rec['tick'],intact=True)
                            for f,rec in z.items() if rec['relative_only'] and not rec['old_word_could_supply']}
    assert count==68488
    rows=[]
    for i,x in sorted(pend.items(),key=lambda z:z[1]['allocated_tick']):
        ff=[r for (id0,f),r in first.items() if id0==i];last=list(traces[i].values())
        rows.append(dict(slot=i[0],epoch=i[1],generation=x['generation'],birth_tick=x['birth_tick'],parent=x['parent'],firstfill_count=len(ff),
            firstfill_relative_only=sum(r['relative_only'] for r in ff),firstfill_relative_only_old_word_not_same_output=sum(r['relative_only'] and not r['old_word_could_supply'] for r in ff),
            firstfill_span_proposal_count=sum(sum(q['raw'][0]==241 for q in r['producers']) for r in ff),
            last_effective_relative_only_to_birth=sum(r['relative_only'] and not r['old_word_could_supply'] for r in last) if x['birth_tick'] is not None else None,
            firstfill_version_intact_to_birth=sum(first[(i,r['field'])]['tick']==r['tick'] for r in last) if x['birth_tick'] is not None else None))
    output=dict(status='FULL_RAW_BIRTH_TRANSFER_ANALYZED',rows=rows,read_occurrences=dict(cons),effective_read_examples=examples,productive_read_examples=productive,
       firstfills=[dict(body=i,**v) for (i,f),v in first.items()],last_pending_effective_versions=[dict(body=i,**v) for i,fields in traces.items() for v in fields.values()],new_transitions=0)
    (OUT/'birth_transfer_analysis.json').write_text(json.dumps(output,sort_keys=True,indent=2)+'\n')
    with (OUT/'birth_transfer.csv').open('w',newline='') as f:
        w=csv.DictWriter(f,fieldnames=list(rows[0]));w.writeheader();w.writerows(rows)
    print(json.dumps(dict(rows=rows,read_occurrences=dict(cons),productive=productive[:4],effective_examples=examples[:2]),ensure_ascii=False,indent=2))
if __name__=='__main__':main()
