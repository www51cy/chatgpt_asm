"""Standalone frozen L567 profile. No historical experiment imports."""
import argparse,csv,hashlib,json,sys
from pathlib import Path
R=Path(__file__).resolve().parent
sys.path.insert(0,str(R/'frozen'))
from profiles import resolve_profile
from D213_G1 import G1Pool
from asm_vm.state import candidate_step,reference_step
PROFILE='L567/D222/G1-C4'
def sha(b):return hashlib.sha256(b).hexdigest()
def canonical(x):return json.dumps(x,sort_keys=True,separators=(',',':'),ensure_ascii=False).encode()
def verify_base():
    expected={n:h for h,n in (line.split('  ',1) for line in (R/'FROZEN.sha256').read_text().splitlines())}
    actual={p.relative_to(R).as_posix() for p in (R/'frozen').rglob('*.py')}
    if set(expected)!=actual or any(sha((R/n).read_bytes())!=h for n,h in expected.items()):raise ValueError('frozen source mismatch')
    return sha((R/'FROZEN.sha256').read_bytes())
def make_pool(tape,formula='candidate'):
    f=json.loads((R/'fixtures/worlds.json').read_text())
    if formula not in ('candidate','reference'):raise ValueError('unknown formula')
    return G1Pool([(f['state'],f['program'])],capacity=4,budget=len(tape),ttl=567,scheduler='uid',scheduler_seed=0,mode='disabled',arm='default3',input_tape=tape,step_fn=candidate_step if formula=='candidate' else reference_step)
def snapshot(p):return [[u,[getattr(n,k) for k in n.__slots__]] for u,n in sorted(p.nodes.items())]
def history_signature(p):return [snapshot(p),p.nextid,p.denials,p.faults,p.allocation_attempts]
def replay(tape,formula='candidate',stop=None,observe=None):
    p=make_pool(tape,formula); prefix=[]
    for t in range(len(tape) if stop is None else stop):
        p.step(t);prefix.append(sha(canonical(history_signature(p))))
        if observe:observe(p,t)
        if not p.nodes:break
    return p,prefix
def result(p,prefix):return dict(events=p.events,removed=p.removed,attempts=p.allocation_attempts,denials=p.denials,faults=p.faults,terminal=snapshot(p),prefix=prefix,program_writes=p.provenance,gate_program_writes=[w for w in p.generic_writes if w['region']=='program' and w['changed']])
def write_run(tape,formula,out):
    source=verify_base();out.mkdir(parents=True,exist_ok=False)
    with (out/'memory.csv').open('w',encoding='utf-8-sig',newline='') as m,(out/'execution.csv').open('w',encoding='utf-8-sig',newline='') as e:
        mw=csv.writer(m);ew=csv.writer(e)
        mw.writerow(['run_id','tick','phase','uid',*[f'm{i:02d}' for i in range(92)]])
        ew.writerow(['run_id','tick','phase','uid','parent_uid','generation','born_tick','live','pc','ptr','reg','child_uid','halt','fault'])
        def observe(p,t):
            for u,n in sorted(p.nodes.items()):
                mw.writerow([out.name,t,'post_tick',u,*[r'\N' if x is None else x for x in n.mem]])
                ew.writerow([out.name,t,'post_tick',u,n.parent,n.gen,n.born,int(n.live),n.pc,n.ptr,r'\N' if n.reg is None else n.reg,n.child,int(n.halt),int(n.fault)])
        p,prefix=replay(tape,formula,observe=observe)
    with (out/'input.csv').open('w',encoding='utf-8-sig',newline='') as f:
        w=csv.writer(f);w.writerow(['run_id','tick','character','codepoint','utf8_hex']);w.writerows((out.name,t,c,ord(c),c.encode().hex()) for t,c in enumerate(tape))
    with (out/'events.csv').open('w',encoding='utf-8-sig',newline='') as f:
        w=csv.writer(f);w.writerow(['run_id','tick','ordinal','event_type','uid','related_uid','payload_json']);w.writerows((out.name,ev[1],i,ev[0],ev[2] if len(ev)>2 else '',ev[3] if len(ev)>3 and ev[0] in ('ALLOC','BIRTH') else '',json.dumps(ev[2:],ensure_ascii=False,separators=(',',':'))) for i,ev in enumerate(p.events))
    (out/'result.json').write_bytes(canonical(result(p,prefix)))
    (out/'manifest.json').write_bytes(canonical(dict(profile=PROFILE,formula=formula,source_manifest_sha256=source,input_sha256=sha(tape.encode()),next_tick=p._next_tick,stop_reason='empty' if not p.nodes else 'budget',files={f.name:sha(f.read_bytes()) for f in sorted(out.iterdir())})))
    return p,prefix
def main():
    a=argparse.ArgumentParser();a.add_argument('--profile',required=True,choices=[PROFILE]);a.add_argument('--input',type=Path,required=True);a.add_argument('--formula',choices=['candidate','reference'],default='candidate');a.add_argument('--out',type=Path,required=True);x=a.parse_args();resolve_profile(x.profile,operation='run');write_run(x.input.read_bytes().decode('utf-8'),x.formula,x.out)
if __name__=='__main__':main()
