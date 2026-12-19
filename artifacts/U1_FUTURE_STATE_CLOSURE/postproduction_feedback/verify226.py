"""Zero-new-step reconciliation of sealed suffix, actual native receipts, and control."""
from run226 import *
from checkpoint import _decode,_canonical_bytes,verify_checkpoint
from collections import Counter
from asm_core._bootstrap.isa import decode_code

def write_csv(name,header,rows):
    with (T/name).open('w',newline='') as f:
        w=csv.writer(f,lineterminator='\n');w.writerow(header);w.writerows(rows)

def norm(v):return json.loads(json.dumps(v,sort_keys=True))

def main():
    proto=json.loads((T/'PREREG226.json').read_text());assert H(Path(__file__).with_name('run226.py').read_bytes())==proto['runner_sha256'];assert H((R/'engineering/candidates/u1_postproduction_feedback.py').read_bytes())==proto['candidate_sha256'];assert H((T/'test226.py').read_bytes())==proto['test_sha256'];assert H((T/'preflight226.json').read_bytes())==proto['preflight_sha256'];check_archive()
    e=load(A/'events.json.gz');base=load(F/'environment_certificate_causal/run191/start.json.gz');start=load(O/'start.json.gz');assert base['sha256']==proto['base_checkpoint'] and start['sha256']==proto['start_checkpoint']
    b=_decode(base['payload']['pool_state']);s=_decode(start['payload']['pool_state']);assert s.pop('postproduction_events')==[] and s.pop('alternate_branch_events')==[] and s==b;assert base['payload']['nodes']==start['payload']['nodes'] and base['payload']['rng_state']==start['payload']['rng_state']
    assert all(norm(v)==e[k][:len(v)] for k,v in b.items() if isinstance(v,list));p=exact(start,C)
    old={}
    for line in gzip.open(A/'states.jsonl.gz','rt'):
        t,ns=json.loads(line)
        if t>=proto['bounds'][0]-1:old[t]=ns
    assert row(p)==old[57343];del p
    seen={};segrows=[];prev=start;diff=0;counts=Counter();first={};lastrows=None;rowcount=0
    for i,(a,z) in enumerate(zip(proto['bounds'],proto['bounds'][1:])):
        d=O/f'seg{i:02d}';cur=load(d/'start.json.gz');assert cur==prev;cp=load(d/'end.json.gz');status=json.loads((d/'status.json').read_text());assert status['state']=='COMMITTED' and status['start']==a and status['end']==z and status['steps']==z-a and status['start_checkpoint']==cur['sha256'] and status['end_checkpoint']==cp['sha256'];assert cp['payload']['next_tick']==z;assert H((d/'SHA256SUMS').read_bytes())==status['manifest_sha256'];assert {l.split(None,1)[1] for l in (d/'SHA256SUMS').read_text().splitlines()}=={'start.json','end.json','attempts.jsonl','states.jsonl','events.json'};assert all(H(gzip.decompress((d/(n+'.gz')).read_bytes()))==h for h,n in (l.split(None,1) for l in (d/'SHA256SUMS').read_text().splitlines()));verify_checkpoint(cp)
        prev_s=_decode(cur['payload']['pool_state']);after_s=_decode(cp['payload']['pool_state']);events=load(d/'events.json.gz');assert set(events)=={k for k,v in prev_s.items() if isinstance(v,list)}=={k for k,v in after_s.items() if isinstance(v,list)};assert all(norm(after_s[k][:len(prev_s[k])])==norm(prev_s[k]) and events[k]==dict(offset=len(prev_s[k]),records=norm(after_s[k][len(prev_s[k]):])) for k in events);del prev_s,after_s,events
        with gzip.open(d/'attempts.jsonl.gz','rt') as stream:
            for k in range(a,z):assert json.loads(next(stream))==['attempt',k] and json.loads(next(stream))==['done',k]
            assert not stream.read()
        # All six segment starts/ends already restored and observed without interference by segment().
        segrows.append([i,a,z,z-a,cur['sha256'],cp['sha256']]);prev=cp
        for line in gzip.open(d/'states.jsonl.gz','rt'):
            t,ns=json.loads(line);assert t not in seen;seen[t]=ns;rowcount+=len(ns);diff+=ns!=old[t];lastrows=ns
            x={r[0]:r for r in old[t]};y={r[0]:r for r in ns}
            for u in x.keys()|y.keys():
                if x.get(u)!=y.get(u):
                    counts[u]+=1
                    if u not in first:
                        if u in x and u in y:
                            mem=[(j,v,w) for j,(v,w) in enumerate(zip(x[u][3],y[u][3])) if v!=w];other=[(j,v,w) for j,(v,w) in enumerate(zip(x[u],y[u])) if j!=3 and v!=w]
                        else:mem=[];other=['absent_control' if u not in x else 'absent_candidate']
                        first[u]=(t,mem,other)
    assert list(seen)==list(range(57344,68488));p=exact(prev,C);assert row(p)==lastrows
    S=norm({k:v for k,v in vars(p).items() if isinstance(v,list)});assert len(S['postproduction_events'])==1
    hit,=S['postproduction_events'];t,u,c,j=hit['tick'],hit['uid'],hit['child'],hit['ptr'];assert (t,u,c,j)==(65085,12,13,48)
    assert hit['result']==(hit['native']+hit['product']['new'])%3
    birth,=[r for r in S['events'] if r[0]=='BIRTH' and r[2:4]==[u,c]];assert birth==next(r for r in e['events'] if r[0]=='BIRTH' and r[2:4]==[u,c]);assert birth[1]==hit['child_birth'] and birth[5][j-48]==hit['product']['new']
    assert hit['product'] in S['provenance'];assert hit['product']['tick']<birth[1]<t
    rc=[r for r in S['copy_checks'] if (r['tick'],r['writer'],r['recipient'],r['ptr'])==(t,u,u,j)];assert len(rc)==1 and rc[0]['source']['feedback_product']=={k:v for k,v in hit.items() if k!='word_after'} and not rc[0]['actual_read']
    assert all(seen[k]==old[k] for k in range(57344,t));assert first[u][0]==t and first[u][1]==[(48,0,1)]
    # First actual fetch after generation and birth/reclaim differences.
    route=[]
    for label,X,Y in [('control',e,old),('candidate',S,seen)]:
        for r in X['trace']:
            if r['uid']==u and t<=r['tick']<=65091:
                before=next(x for x in Y[r['tick']-1] if x[0]==u);word=before[3][48+4*r['pc']:52+4*r['pc']];op,arg=decode_code(word);assert (op,arg)==(r['op'],r['arg']) or op==2 and arg%2==r['arg']
                route.append([label,r['tick'],r['pc'],''.join(map(str,word)),r['op'],r['arg'],r['ptr'],r['reg']])
    assert next(r for r in route if r[:3]==['control',65089,0])[4:6]==[2,1];assert next(r for r in route if r[:3]==['candidate',65089,0])[4:6]==[5,5]
    assert not any(x['uid']==u and x['address']==48 and x['changed'] and t<x['tick']<=65089 for x in S['generic_writes'])
    births=[];arms=[];delivery=[];evpar=[];resources=[]
    ctrl_births=[x for x in e['events'] if x[0]=='BIRTH'];ctrl_suffix=[x for x in ctrl_births if x[1]>=57344]
    for label,X,Y in [('control',e,old),('candidate',S,seen)]:
        B=[r for r in X['events'] if r[0]=='BIRTH'];A0=[r for r in X['events'] if r[0]=='ALLOC'];bf=[r for r in B if r[1]>=57344]
        for r in bf:
            match=next((x for x in ctrl_suffix if x[2:4]==r[2:4]),None);births.append([label,*r[1:5],int(r in ctrl_births),sum(v!=w for v,w in zip(r[5],match[5])) if match else None,''.join(map(str,r[5]))])
        gr=[r for r in X['delivery_events'] if r['kind']=='grant' and r['tick']>=57344]
        for r in gr:
            hits=[q for q in X['delivery_events'] if q['kind']=='advance' and q['pair'][0]==r['uid'] and q['tick']>=r['tick']];delivery.append([label,r['tick'],r['producer'],r['uid'],r['stride'],r['relation_tick'],r['source'],r['destination'],len(hits),len({q['address'] for q in hits})])
        reclaim=next(r[1] for r in X['events'] if r[0]=='RECLAIM' and r[2]==u and r[1]>=t)
        alloc=next(r[1] for r in A0 if r[2:4]==[13,14]);contract=next(r['tick'] for r in X['production_role_events'] if r['kind']=='contract' and r['pair']==[13,14]);spend=next(r['tick'] for r in X['work_events'] if r['kind']=='spend' and r['uid']==13 and r['tick']>=alloc);resources.append([label,reclaim,alloc,spend,contract])
        end=Y[68487];arms.append([label,len(B),len(bf),sum(r in ctrl_births for r in B),len(A0),sum(r[1]>=57344 for r in A0),sum(r['changed'] and r['ptr']>=48 and r['tick']>=57344 for r in X['selfwrites_all']),sum(r['changed'] and not r['selfwrite'] and r['tick']>=57344 for r in X['provenance']),sum(r['kind']=='advance' and r['tick']>=57344 for r in X['delivery_events']),len([r for r in end if r[5]]),len(end)])
    for k in sorted(e.keys()&S.keys()):
        x,y=e[k],S[k];n=0
        for a,b0 in zip(x,y):
            if a!=b0:break
            n+=1
        evpar.append([k,len(x),len(y),n,int(x==y)])
    matrices=[];x={r[0]:r for r in old[68487]};y={r[0]:r for r in seen[68487]}
    for u0 in sorted(x.keys()|y.keys()):
        for a in range(92):matrices.append([u0,a,x[u0][3][a] if u0 in x else None,y[u0][3][a] if u0 in y else None,int(u0 in x),int(u0 in y)])
    write_csv('segments226.csv',['seg','start','end','steps','start_checkpoint','end_checkpoint'],segrows)
    write_csv('route226.csv',['arm','tick','pc','word_previous_tick','op','arg','ptr','reg'],route)
    write_csv('births226.csv',['arm','tick','parent','child','generation','exact_control','program_diff','program'],births)
    write_csv('delivery226.csv',['arm','grant_tick','producer','uid','stride','receipt_tick','source','destination','actual_advances','unique_addresses'],delivery)
    write_csv('resources226.csv',['arm','reclaim12','alloc13to14','first_spend13','contract13to14'],resources)
    write_csv('arm_summary226.csv',['arm','total_births','suffix_births','exact_births_total','total_allocations','suffix_allocations','changed_self_program','changed_child_program','suffix_advances','resident_live','resident_all'],arms)
    write_csv('event_parity226.csv',['ledger','control_count','candidate_count','common_prefix','exact'],evpar)
    write_csv('first_diff226.csv',['uid','first_tick','memory_diff','other_diff','different_rows'],[[u,*first[u],counts[u]] for u in sorted(first)])
    write_csv('matrix226.csv',['uid','address','control','candidate','control_present','candidate_present'],matrices)
    result=dict(input_head=proto['input_head'],prereg='adbab2ed15cf123f88ab76d7ae7d88c1d0c25b46',scope='matched engineering suffix; no fresh original opening; no isolated mediator ablation',new_ticks=len(seen),attempt_done=2*len(seen),segments=len(segrows),first_diff=min(v[0] for v in first.values()),different_ticks=diff,node_rows=rowcount,actual_composition=hit,arms=arms,births=births,resources=resources,delivery=delivery,first_diff_by_uid={str(k):v for k,v in first.items()},endpoint=prev['sha256'])
    (T/'verified226.json').write_text(json.dumps(result,indent=2,sort_keys=True)+'\n');print(json.dumps({k:result[k] for k in ('new_ticks','different_ticks','node_rows','first_diff','arms','births','delivery','resources','endpoint')},indent=2))
if __name__=='__main__':main()
