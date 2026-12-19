"""Finite shared-delivery admission test; no machine execution or restoration."""
import collections as C, csv, gzip, hashlib, json, sys
from pathlib import Path
T=Path(__file__).resolve().parent; R=T.parent/'coexisting_branch_condition/run200'
sys.path.insert(0,str(T.parents[2]/'engineering/interfaces'))
from checkpoint import verify_checkpoint, _decode

def load(p): return json.loads(gzip.decompress(p.read_bytes()))
def csvout(name,rows):
    with (T/name).open('w',newline='') as f:
        w=csv.writer(f,lineterminator='\n');w.writerows(rows)
def main():
    for line in (R/'SHA256SUMS').read_text().splitlines():
        h,n=line.split(None,1);p=R/n;b=p.read_bytes() if p.exists() else gzip.decompress(Path(str(p)+'.gz').read_bytes());assert hashlib.sha256(b).hexdigest()==h,n
    E=load(R/'events.json.gz');cp=load(R/'end.json.gz');verify_checkpoint(cp)
    s=_decode(cp['payload']['pool_state']);assert E==json.loads(json.dumps({k:v for k,v in s.items() if isinstance(v,list)}));del cp,s
    tr=E['trace']; ix=C.defaultdict(list); by=C.defaultdict(list); reads=C.defaultdict(list); writes=C.defaultdict(set); out=C.defaultdict(list)
    for i,x in enumerate(tr):
        ix[x['uid'],x['tick'],x['pc'],x['op'],x['ptr']].append(i);by[x['uid']].append(i)
        if x['op'] in (1,6):reads[x['uid'],x['ptr'] if x['op']==1 or x['arg']==8 else x['arg']].append(i)
    birth={x[3]:x[1] for x in E['events'] if x[0]=='BIRTH'}
    for x in E['provenance']:writes[x['recipient'],x['ptr']].add(x['tick'])
    for x in E['generic_writes']:writes[x['uid'],x['address']].add(x['tick'])
    for x in E['selfwrites_all']:writes[x['writer'],x['ptr']].add(x['tick'])
    def source(u,s):return ix[u,s['tick'],s['pc'],s['op'],s['ptr']]
    def native(u,c,t,pc,a,v):
        j=[i for i in ix[u,t,pc,2,a] if (tr[i]['arg'],tr[i]['child'],tr[i]['reg'])==(0,c,v)];assert len(j)==1;return j[0]
    Q={(q['writer'],q['recipient'],q['tick'],q['pc'],q['ptr']):q for q in E['copy_checks']};assert len(Q)==len(E['copy_checks'])
    for x in E['provenance']:
        q=Q[x['writer'],x['recipient'],x['tick'],x['instruction_pc'],x['ptr']];s=q['source'];k=source(x['writer'],s)
        if len(k)==1 and s['value']==x['new']:out[k[0]].append(x)
    P=[x for x in E['provenance'] if not x['selfwrite'] and x['tick']>birth.get(x['recipient'],10**12)]
    assert len({x['tick'] for x in P})==len(P)
    V=[];relay=[];probes=C.defaultdict(list);stats=C.Counter();readset={}
    for x in P:
        d,u,a,t,v=x['writer'],x['recipient'],x['ptr'],x['tick'],x['new'];native(d,u,t,x['instruction_pc'],a,v)
        end=min((w for w in writes[u,a] if w>t),default=68488);rr=[i for i in reads[u,a] if t<tr[i]['tick']<end];readset[t]=rr
        f=0 if not rr else sum(t<=tr[i]['tick']<=tr[rr[0]]['tick'] and tr[i]['pc']==(a-48)//4 for i in by[u])
        ww=[]
        for i in rr:
            for z in out[i]:
                if z['selfwrite'] or z['new']!=v:continue
                j=native(u,z['recipient'],z['tick'],z['instruction_pc'],z['ptr'],v);assert i<j;ww.append([t,d,u,a,v,tr[i]['tick'],i,z['tick'],j,z['recipient'],z['ptr'],z['changed']])
        relay+=ww;status='no_later_read' if not rr else 'word_fetched_before_or_at_first_read' if f else 'no_word_fetch_before_or_at_first_read';stats[status]+=1
        V.append([t,d,u,a,v,x['changed'],end,len(rr),tr[rr[0]]['tick'] if rr else '',tr[rr[-1]]['tick'] if rr else '',f,len(ww),status])
        for k in range(t,tr[rr[-1]]['tick']+1 if rr else t+1):probes[k].append((u,a,v))
    # Derive the productive relay version from the actual receipts, not a hardcoded search target.
    candidates={r[0] for r in relay};assert len(candidates)==1;t,=candidates
    p,=[x for x in P if x['tick']==t];u,a,v=p['recipient'],p['ptr'],p['new'];assert not any((g['uid'],g['address'],g['tick'])==(u,a,t) for g in E['generic_writes']) and not any((g['writer'],g['ptr'],g['tick'])==(u,a,t) for g in E['selfwrites_all']);children={r[9] for r in relay};c,=children
    A=[];readids=set(readset[t]);pair=[u,c]
    for x in E['delivery_events']:
        if x['kind']!='advance' or x['pair']!=pair:continue
        s=x['source'];k=source(u,s)
        if len(k)!=1 or k[0] not in readids or s['value']!=v:continue
        j=native(u,c,x['tick'],5,x['address'],v);assert k[0]<j and x['tick']<birth[c];A.append([t,u,a,v,s['tick'],k[0],x['tick'],j,c,x['address'],int(x['program_write'])]);probes[x['tick']].append((c,x['address'],v))
    assert {(r[7],r[9],r[10]) for r in relay}=={(r[6],r[8],r[9]) for r in A if r[10]}
    B=[x for x in E['relation_branch_events'] if x['uid']==u and x['child']==c and x['ptr']==a];assert all(x['relation_hit']==(x['reg']==x['value']) and x['next_pc']==(x['pc']+1+(x['arg'] if x['relation_hit'] else 0))%11 for x in B)
    flow=C.Counter((x['tick'],x['uid'],x['pc'],x['op'],x['ptr'],x['next_pc']) for x in E['flow_events']);assert all(flow[x['tick'],x['uid'],x['pc'],7,x['ptr'],x['next_pc']]==1 for x in B)
    other=C.Counter();allocs={(x[1],x[2]) for x in E['events'] if x[0]=='ALLOC'}
    for t0,rr in readset.items():
        if t0==t:continue
        for i in rr:
            other['reads']+=1
            for j in by[tr[i]['uid']]:
                if j<=i:continue
                x=tr[j]
                if x['op'] in (1,6):break
                if x['op']==0:other['alloc_slots']+=1;other['new_allocations']+=int((x['tick'],x['uid']) in allocs)
                if x['op']==2 and x['arg']==0:other['child_write_slots']+=1;other['write_with_child_ref']+=int(x['child']>=0)
                if x['op']==4:other['seal_slots']+=1
    # Matrix checks at sealed end-of-tick boundaries, not a claim about all internal states.
    nframes=0
    with gzip.open(R/'states.jsonl.gz','rt') as f:
        for k,line in enumerate(f):
            tick,ns=json.loads(line);assert k==tick;nframes+=1
            if k in probes:
                m={x[0]:x[3] for x in ns};assert all(m.get(u) is not None and m[u][a]==v for u,a,v in probes[k]),k
    assert nframes==68488
    csvout('versions228.csv',[['delivery_tick','donor','receiver','address','value','changed','next_logged_write','later_reads','first_read','last_read','word_fetch_before_first_read','program_relays','screen']]+V)
    csvout('deliveries228.csv',[['delivery_tick','receiver','source_address','value','read_tick','read_index','write_tick','write_index','target','target_address','program_write']]+A)
    csvout('program_relays228.csv',[['delivery_tick','donor','receiver','address','value','read_tick','read_index','write_tick','write_index','target','target_address','changed']]+relay)
    # The two alternative scalar values fail exact old delivery preservation if the native path is held fixed.
    alt=[[v,q,sum(r[3]!=q for r in A),sum(r[3]!=q and r[10] for r in A),sum(r[3]!=q and not r[10] for r in A)] for q in range(3) if q!=v]
    csvout('scalar_alternatives228.csv',[['old_value','new_value','fixed_delivery_mismatches','program_mismatches','content_mismatches']]+alt)
    # Compare sealed §226 suffix ledger prefix; no replay.
    R2=T.parent/'postproduction_feedback/run226'; relpath='seg05/end.json';hh,=[h for h,n in (l.split(None,1) for l in (R2/'SHA256SUMS').read_text().splitlines()) if n==relpath];bb=gzip.decompress((R2/(relpath+'.gz')).read_bytes());assert hashlib.sha256(bb).hexdigest()==hh
    c2=json.loads(bb);verify_checkpoint(c2);s2=_decode(c2['payload']['pool_state']);E2=json.loads(json.dumps({k:v for k,v in s2.items() if isinstance(v,list)}));del c2,s2,bb
    prefix={}
    for k in ('delivery_events','relation_branch_events','copy_checks','provenance','trace','events'):
        def before(e):return [x for x in e[k] if (x[1] if k=='events' else x['tick'])<65085]
        x,y=before(E),before(E2);assert x==y;prefix[k]=len(x)
    resource={label:[x[:4] for x in e['events'] if x[0] in ('ALLOC','RECLAIM','BIRTH') and x[1]>=64964] for label,e in [('200',E),('226',E2)]}
    z=dict(other_read_intervals=dict(other),fixed_scalar_alternatives=alt,shared_prefix226=prefix,resource_after_birth=resource,frames=nframes,postbirth=len(P),same_value=sum(not x['changed'] for x in P),later_reads=sum(len(x) for x in readset.values()),screen=dict(stats),relay_versions=len(candidates),relay_delivery=t,relay_program=len(relay),relay_program_changed=sum(x[-1] for x in relay),relay_content=sum(not x[-1] for x in A),relay_addresses=len({x[9] for x in A}),branch_events=len(B),branch_hit=sum(x['relation_hit'] for x in B),pair_total_advances=sum(x['kind']=='advance' and x['pair']==pair for x in E['delivery_events']),source_birth=birth[u],target_birth=birth[c],matrix_checks=sum(map(len,probes.values())),zero_machine_steps=True,admitted=False)
    (T/'result228.json').write_text(json.dumps(z,indent=2,sort_keys=True)+'\n');print(json.dumps(z,indent=2,sort_keys=True))
if __name__=='__main__':main()
