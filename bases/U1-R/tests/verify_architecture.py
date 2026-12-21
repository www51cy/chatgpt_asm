"""Re-run exact G0 verifier against G0A plus per-boundary observation isolation."""
import argparse, gzip, hashlib, importlib, json, pathlib, runpy, subprocess, sys
P=pathlib.Path(__file__).resolve().parent
ROOT=P.parents[2]
sys.path.insert(0,str(P.parent/'src'))
import world as reference
import g0a as new

def run():
    a=argparse.ArgumentParser()
    a.add_argument('--segments',type=pathlib.Path,nargs='+',required=True)
    a.add_argument('--old',type=pathlib.Path,required=True)
    a.add_argument('--objects',type=pathlib.Path,required=True)
    a.add_argument('--output',type=pathlib.Path,required=True)
    args=a.parse_args();out=args.output;out.mkdir(parents=True,exist_ok=True)
    # The original G0 verifier operates on exact same raw objects and protocol;
    # import substitution is test harness only, never machine state.
    sys.modules['world']=new
    original_argv=sys.argv
    try:
        sys.argv=[str(P/'verify_world.py'),'--segments',*map(str,args.segments),'--old',str(args.old),'--out',str(out/'result.json'),'--ledger',str(out/'world.jsonl.gz')]
        runpy.run_path(str(P/'verify_world.py'),run_name='__main__')
        sys.argv=[str(P/'verify_age_boundary.py'),'--objects',str(args.objects),'--out',str(out/'age_boundary.json')]
        sys.path.insert(0,str(P))
        runpy.run_path(str(P/'verify_age_boundary.py'),run_name='__main__')
    finally:
        sys.argv=original_argv;sys.modules['world']=reference
    original=ROOT/'artifacts/U1_R_G0'
    comparisons={}
    for name in ('result.json','world.jsonl.gz','age_boundary.json'):
        x,y=(original/name).read_bytes(),(out/name).read_bytes()
        comparisons[name]={'identical':x==y,'sha256':hashlib.sha256(y).hexdigest()}
        assert x==y,name
    records=[json.loads(line) for line in gzip.decompress((original/'world.jsonl.gz').read_bytes()).splitlines()]
    stats={'reference_and_modular_exact':0,'unobserved_equal':0,'observation_repeat_equal':0,'mutated_observation_state_equal':0}
    # Each record's pre-boundary is recoverable from the preceding event except
    # first in each case. Reconstruct those first from pinned original cuts.
    import verify_world as helper
    groups=helper.v.verify_raw(args.segments)
    indexed={u:(r,helper.parse(r,s)) for group in groups.values() for u,(r,s) in group.items()}
    for i,rec in enumerate(records):
        if i%8==0:
            initial=indexed[rec['source_boundary']][1]
            tape=tuple(x['token'] for x in records[i:i+8])
            seed=reference.World(rec['profile'],initial[0],initial[1],tape)
            oldw=seed;neww=new.World.restore(seed.checkpoint())
        before=neww.checkpoint()
        old_after,old_event=reference.advance(oldw)
        after,trace=new.evolve(neww)
        event=new.observe(neww,after,trace)
        assert old_after.checkpoint()==after.checkpoint() and old_event==event
        stats['reference_and_modular_exact']+=1
        assert new.advance_state(neww).checkpoint()==after.checkpoint()
        stats['unobserved_equal']+=1
        assert new.observe(neww,after,trace)==event
        stats['observation_repeat_equal']+=1
        event['image']['credit']=-99
        if event['offered']:event['offered'][0]['kind']='FORGED_OBSERVATION'
        assert neww.checkpoint()==before and after.checkpoint()==old_after.checkpoint() and new.observe(neww,after,trace)==old_event
        stats['mutated_observation_state_equal']+=1
        oldw,neww=old_after,after
    result={'status':'ARCHITECTURE_EQUIVALENCE_BOUNDED','source_commit':'0568fff8d21be9bce0ab15902c7bf10d9ae442b9','archive_comparisons':comparisons,'per_boundary':stats,'boundary':'Same G0 physical law, no new natural trajectory or scientific stage. Observer isolated from transition; no persistent relation network, activation or organization added.'}
    (out/'architecture_result.json').write_text(json.dumps(result,indent=2)+'\n')
    print(json.dumps(result,indent=2))
if __name__=='__main__':run()
