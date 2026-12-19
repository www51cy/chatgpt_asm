"""One fixed original-opening candidate; immutable bounds, no retry."""
import csv, gzip, hashlib, json, sys
from pathlib import Path
T=Path(__file__).resolve().parent; F=T.parent; R=T.parents[2]
for d in ('generator_supplier_coexistence','production_opportunity_closure'):
    sys.path.insert(0,str(F/d))
from run206 import exact, load, row, step, Base
from segment205 import segment, load_end
from checkpoint import capture_checkpoint, _decode, _canonical_bytes
from engineering.candidates.u1_ancestral_relation_composition import AncestralRelationCompositionPool as C, ancestral_paths
A=F/'coexisting_branch_condition/run200'; O=T/'run223'; H=lambda b:hashlib.sha256(b).hexdigest()

def check_inputs():
    for line in (A/'SHA256SUMS').read_text().splitlines():
        h,name=line.split(None,1); q=A/name
        assert H(q.read_bytes() if q.exists() else gzip.decompress(Path(str(q)+'.gz').read_bytes()))==h
    V=F/'production_opportunity_closure/interface_v1/projection'
    manifest=json.loads((V/'manifest.json').read_text())
    assert all(H((V/k).read_bytes())==v for k,v in manifest['output_sha256'].items())
    e=load(A/'events.json.gz'); grants={g['uid']:g for g in e['delivery_events'] if g['kind']=='grant'}
    births=[b for b in e['events'] if b[0]=='BIRTH']
    rows=[]; active=[]
    for b in births:
        paths=ancestral_paths(e,b[1],b[2],b[3],b[5]); hit=paths[-1] if paths else None
        rows.append(dict(child=b[3],birth=b[1],normal_grant=grants.get(b[3],{}).get('stride'),paths=len(paths),selected=json.dumps(hit,sort_keys=True)))
        if hit and b[3] not in grants:active.append(hit)
    assert len(active)==1 and (active[0]['origin_tick'],active[0]['tick'],active[0]['source'],active[0]['destination'])==(16218,20354,69,70)
    with (T/'archived_paths223.csv').open(newline='') as f:actual=list(csv.DictReader(f))
    assert actual==[{k:'' if v is None else str(v) for k,v in r.items()} for r in rows]
    with (F/'rule_ancestry_dynamics/transfers220.csv').open() as f:
        x,y=[r for r in csv.DictReader(f) if (r['writer'],r['recipient'],r['tick'],r['target_address']) in [('2','3','16218','70'),('3','4','20354','70')]]
    assert x['root']==y['root'] and x['value']==y['value']=='2' and x['source_address']=='69' and y['source_address']=='70'
    with (F/'production_generation_reachability/coexpression221.csv').open() as f:assert len(list(csv.DictReader(f)))==3
    with (F/'feedback_relation_selection/actual_grants222.csv').open() as f:assert len(list(csv.DictReader(f)))==3
    with (F/'feedback_relation_selection/selector_comparison222.csv').open() as f:assert [int(r['different_completed_tick_provisional_winner']) for r in csv.DictReader(f)]==[119,17,0]
    cp=load(A/'start.json.gz'); p=exact(cp,Base); assert p._next_tick==0
    p.__class__=C;p.ancestral_relation_events=[];start=capture_checkpoint(p,run_id='223-ancestral-relation-composition');exact(start,C)
    s0=_decode(cp['payload']['pool_state']);s1=_decode(start['payload']['pool_state']);assert s1.pop('ancestral_relation_events')==[] and s1==s0
    assert start['payload']['nodes']==cp['payload']['nodes'] and start['payload']['rng_state']==cp['payload']['rng_state']
    return start,cp,active

if __name__=='__main__':
    arg=sys.argv[1]
    if arg=='preflight':
        start,cp,active=check_inputs();print(json.dumps(dict(start=start['sha256'],base=cp['sha256'],paths=active,tape=start['payload']['input_tape_sha256'],mro=start['payload']['pool_mro']),sort_keys=True));sys.exit(0)
    protocol=json.loads((T/'PREREG223.json').read_text())
    assert H(Path(__file__).read_bytes())==protocol['runner_sha256']
    assert H((R/'engineering/candidates/u1_ancestral_relation_composition.py').read_bytes())==protocol['candidate_sha256']
    assert H((T/'archived_paths223.csv').read_bytes())==protocol['archived_paths_sha256']
    assert all(H((F/k).read_bytes())==v for k,v in protocol['prior_csv_sha256'].items())
    if arg=='prepare':
        start,cp,_=check_inputs();assert start['sha256']==protocol['start_checkpoint'] and cp['sha256']==protocol['base_checkpoint']
        O.mkdir(exist_ok=False);(O/'start.json.gz').write_bytes(gzip.compress(_canonical_bytes(start),mtime=0))
        print(json.dumps(dict(start=start['sha256'],mro=start['payload']['pool_mro'])),flush=True)
    else:
        i=int(arg);bounds=protocol['bounds'];a,b=bounds[i:i+2]
        prev=O/f'seg{i-1:02d}' if i else None;cp=load_end(prev) if prev else load(O/'start.json.gz')
        assert cp['payload']['next_tick']==a
        if not i:assert cp['sha256']==protocol['start_checkpoint']
        end=segment(O/f'seg{i:02d}',cp,b,lambda c:exact(c,C),row,step,limit=4096,prior=prev)
        print(json.dumps(dict(end=b,checkpoint=end['sha256'],new_grants=len(_decode(end['payload']['pool_state'])['ancestral_relation_events']))),flush=True)
