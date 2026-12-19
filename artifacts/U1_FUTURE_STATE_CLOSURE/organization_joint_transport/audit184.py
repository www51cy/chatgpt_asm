"""Zero-machine-step audit: reconstruct joint selection from actual per-slot preimages."""
from run184 import *
from checkpoint import _decode,_canonical_bytes
from collections import Counter,defaultdict
from engineering.candidates.u1_witnessed_production_roles import production_destination
import csv

def checkpoint_rows(cp):
    fields=('uid','parent','gen','mem','born','live','pc','ptr','reg','child','halt','fault')
    return [[_decode(n)[k] for k in fields] for n in cp['payload']['nodes']]

def main():
    p=load(T/'protocol184.json');assert p['source']==H((ROOT/'engineering/candidates/u1_organization_joint_transport.py').read_bytes()) and p['runner']==H((T/'run184.py').read_bytes())
    initial=load(O/'start.json.gz');assert initial['sha256']==p['start'];prev=row(exact(initial,s,C));e=load(O/'events.json.gz');ref=load(P/'events.json.gz')
    joints=[r for r in e['joint_transport_events'] if r['kind']=='consume'];inherits=[r for r in e['joint_transport_events'] if r['kind']=='inherit']; assert len(joints)==569
    jt=defaultdict(list); tr=defaultdict(list); advances=defaultdict(list)
    source_keys={(r['uid'],r['tick'],r['op'],r['pc'],r['ptr']) for r in e['trace']}
    copy_by_tick=defaultdict(list)
    for r in e['copy_checks']:copy_by_tick[r['tick']].append(r)
    for r in joints:jt[r['tick']].append(r)
    for r in e['trace']:
        if r['tick'] in jt:tr[r['tick']].append(r)
    for r in e['delivery_events']:
        if r['kind']=='advance' and r['tick'] in jt:advances[r['tick']].append(r)
    contracts={tuple(r['pair']):r for r in e['production_role_events'] if r['kind']=='contract'}
    for r in inherits:
        assert r['old']!=r['new'] and any(x['kind']=='grant' and x['uid']==r['child'] and x['stride']==r['new'] and x['tick']==r['birth'] for x in e['delivery_events'])
        prior=[x for x in e['delivery_events'] if x['kind']=='advance' and x['pair']==[r['producer'],r['child']] and x['tick']<=r['birth']]
        assert len(prior)==r['advances'] and all(x['stride']==r['old'] for x in prior)
    first=None;diff_ticks=0;verified=0;attempts=0;peaks=[];rows=[];ends=[]
    with gzip.open(P/'states.jsonl.gz','rt') as baseline:
        for i,(a,b) in enumerate(zip(bounds,bounds[1:])):
            d=O/f'seg{i:02d}';st=load(d/'status.json');assert (st['start'],st['done'])==(a,b);peaks.append(st['peak']);cp=load(d/'end.json.gz');assert cp['payload']['next_tick']==b;ends.append(cp['sha256'])
            with gzip.open(d/'attempts.jsonl.gz','rt') as log,gzip.open(d/'states.jsonl.gz','rt') as f:
                for t in range(a,b):
                    assert json.loads(next(log))==['attempt',t] and json.loads(next(log))==['done',t];attempts+=2
                    t0,actual=json.loads(next(f));t1,control=json.loads(next(baseline));assert t0==t1==t
                    if actual!=control:
                        if first is None:first=t
                        diff_ticks+=1
                    if t in jt:
                        mem={r[0]:r[3].copy() for r in prev};queue=jt[t].copy();ds=advances[t].copy()
                        for trc in tr[t]:
                            if (trc['op'],trc['arg'])!=(2,0):continue
                            child=trc['child'];uid=trc['uid'];addr=trc['ptr'];v=trc['reg']
                            if child not in mem:continue
                            if queue and queue[0]['pair']==[uid,child] and queue[0]['address']==addr:
                                q=queue.pop(0); c=contracts[tuple(q['pair'])];assert c['tick']<t or c['tick']==t
                                assert v==q['source']['value']
                                src=q['source'];assert (uid,src['tick'],src['op'],src['pc'],src['ptr']) in source_keys
                                # Trace reg is slot-entry value, not READ result. Match the actual source record and WRITE value instead.
                                if addr>=48:assert any(x['writer']==uid and x['recipient']==child and x['ptr']==addr and x['source']==src for x in copy_by_tick[t]),(t,q)
                                old=production_destination(mem[child],q['cursor'],q['old'],v,c['cells']);new=production_destination(mem[child],q['cursor'],q['new'],v,c['cells'])
                                assert (old,new)==(q['address'],q['primary_address']),(t,old,new,q)
                                assert q['selection_changed']==(old!=new) and q['target']==(old+q['new'])%92
                                matches=[x for x in ds if x['pair']==q['pair'] and x['address']==addr and x['target']==q['target'] and x['stride']==q['new'] and x['source']==q['source']];assert matches
                                ds.remove(matches[0]);verified+=1;rows.append(dict(tick=t,pair=str(q['pair']),old=q['old'],new=q['new'],cursor=q['cursor'],old_selected=old,new_only=new,actual_write=addr,next_cursor=q['target'],source_tick=src['tick'],source_pc=src['pc'],value=v,changed=q['selection_changed']))
                            mem[child][addr]=v
                        assert not queue,(t,queue)
                    prev=actual
                assert not log.read() and not f.read() and prev==checkpoint_rows(cp)
            if i==len(bounds)-2:
                stated=dict(cp['payload']['pool_state']['items']);assert all(enc(_decode(stated[k]))==enc(v) for k,v in e.items())
        assert not baseline.read()
    assert attempts==136976 and verified==len(joints) and first==next(x['tick'] for x in joints if x['selection_changed'])
    assert e['events']==ref['events'] and e['production_role_events']==ref['production_role_events'] and e['resource_events']==ref['resource_events']
    oldend=load(P/'end.json.gz');baseline_nodes={r[0]:r for r in checkpoint_rows(oldend)}
    matrix=[dict(uid=r[0],old=baseline_nodes[r[0]][3],new=r[3],old_coverage=sum(x is not None for x in baseline_nodes[r[0]][3]),new_coverage=sum(x is not None for x in r[3]),old_missing=[i for i,x in enumerate(baseline_nodes[r[0]][3]) if x is None],new_missing=[i for i,x in enumerate(r[3]) if x is None],changed=sum(x!=y for x,y in zip(baseline_nodes[r[0]][3],r[3]))) for r in prev]
    coverage=[sum(x is not None for x in matrix[-1][k][:48]) for k in ('old','new')];program=[sum(x is not None for x in matrix[-1][k][48:]) for k in ('old','new')]
    role=contracts[(13,14)]['cells'];role_matches=[sum(matrix[-1][k][i]==v for i,v in role) for k in ('old','new')]
    counts={str(pair):dict(joint=sum(x['pair']==list(pair) for x in joints),changed=sum(x['pair']==list(pair) and x['selection_changed'] for x in joints)) for pair in ((12,13),(13,14))}
    grants=lambda v:[x for x in v['delivery_events'] if x['kind']=='grant'];assert grants(e)==grants(ref)
    formation=next(x for x in joints if x['tick']==64579 and x['pair']==[12,13]);assert not formation['selection_changed']
    count=lambda v,k,kind:sum(x.get('kind')==kind for x in v[k]);birth=lambda v:[x for x in v['events'] if x[0]=='BIRTH'];post=lambda v:sum(x['uid']==12 and x['child']==13 and x['op']==2 and x['arg']==0 and x['tick']>65254 for x in v['trace'])
    stats=dict(steps=68488,attempt_done_rows=attempts,segments=9,verified_joint_preimages=verified,first_node_difference=first,different_node_ticks=diff_ticks,peak=max(peaks),births=[len(birth(ref)),len(birth(e))],birth_records_equal=birth(ref)==birth(e),postbirth_writes=[post(ref),post(e)],advances=[count(v,'delivery_events','advance') for v in (ref,e)],new_grants_equal=True,role_events_equal=True,role_matches=role_matches,content_coverage=coverage,program_coverage=program,feedback_consumes=[count(v,'feedback_events','consume') for v in (ref,e)],carry_events=[len(v['carry_events']) for v in (ref,e)],delivery_address_events=[len(v['delivery_address_events']) for v in (ref,e)],counts=counts,inheritances=inherits,formation=formation,first_changed=next(x for x in joints if x['selection_changed']),terminal=[{k:v for k,v in r.items() if k not in ('old','new')} for r in matrix],segment_ends=ends,interrupted_segment_actual_steps='unknown 0..2952; separate authorized recovery',checkpoint_restore='PASS at segment execution; independent audit compares decoded checkpoint nodes and terminal ledgers',matrix_noninterference='PASS at segment execution',boundary='One original-opening candidate trace with a bounded last-segment recovery; local same-preimage selection contrast, not independent whole-trajectory operand withdrawal. No new birth or changed grant, feedback regression. Prior relation repurposed as selection, not proven preservation of its original functional identity.')
    write(T/'evidence184.json',stats);write(T/'matrix184.json',matrix)
    with (T/'joint184.csv').open('w',newline='') as f:
        w=csv.DictWriter(f,fieldnames=list(rows[0]));w.writeheader();w.writerows(rows)
    with (O/'SHA256SUMS').open('w') as f:
        for q in sorted(O.rglob('*')):
            if q.is_file() and q.name!='SHA256SUMS':
                name=str(q.relative_to(O));b=q.read_bytes()
                if 'interrupted' not in name and q.name in ('attempts.jsonl.gz','start.json.gz','end.json.gz'):
                    name=name.removesuffix('.gz');b=gzip.decompress(b)
                f.write(H(b)+'  '+name+'\n')
    print(enc(stats),flush=True)
if __name__=='__main__':main()
