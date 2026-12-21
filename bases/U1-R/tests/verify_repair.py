"""Audit repairs: explicit negative tests, state/field guards, unchanged physics."""
import collections,gzip,hashlib,json,pathlib,random,shutil,subprocess,sys,tempfile
from unittest.mock import patch
P=pathlib.Path(__file__).resolve().parent
ROOT=P.parents[2];SRC=P.parent/'src'
if not __debug__:raise RuntimeError('acceptance requires enabled assertions; do not use -O')
sys.path.insert(0,str(SRC))
import u1r
from u1r import state as st,physics as ph,relations as rel
# Ordered input/output digest captured from historical world.py at 38577b24
# (Git blob bb1ce5a1a022864189e7813c17a283c16b8c6789), before deleting it.
# Independent fixed answer, not generated from the current interpreter.
INPUT_ORACLE_SHA256='0877a628cd28c0529650e76eae3b2c6ad81bc256cc0c226d0fb8908783166e9b' 

def reject(fn):
    try:fn()
    except ValueError:return
    raise AssertionError('missing ValueError')

def run():
    counts=collections.Counter()
    empty=(st.free(0),)*3
    live=list(st.free(1));live[st.S]=2;live[st.M:st.BORN]=[0]*92
    live[st.PARENT]=st.handle(1,1)
    for bad in [None,[],list(empty),(None,)*3,((),)*3,(tuple(live),(),st.free(0)),(tuple(live),(True,)*102,st.free(0)),(list(st.free(0)),)*3]:
        assert st.legal(bad,0) is False;counts['malformed_state_rejected']+=1
        reject(lambda:st.World('compat',bad,0,(65,)));counts['invalid_world_rejected']+=1
    for tape in [[65],(True,),('A',),(0xd800,),(-1,),(0x110001,),None]:
        reject(lambda:st.World('compat',empty,0,tape));counts['invalid_tape_rejected']+=1
    base=st.World('compat',empty,0,(65,st.ABSENT))
    w=u1r.World.from_base(base)
    for fn in (u1r.step,u1r.advance_state):
        reject(lambda:fn(base));counts["incomplete_current_world_rejected"]+=1
    for actor,address in [(-1,0),(3,0),(True,0),(0,1),(0,92),(0,-4),(0,False)]:
        reject(lambda:rel.derive(empty,actor,address,0,(),()));counts["invalid_relation_window_rejected"]+=1
    for state in [base,w]:
        T=type(state);orig=state.checkpoint();img=json.loads(orig)['image']
        assert orig==st.enc({'image':state.image(),'sha256':state.digest()})
        assert T.restore(orig)==state and T.restore(json.dumps(json.loads(orig)))==state
        counts['checkpoint_exact_roundtrip']+=1
        malformed=[None,42,b'null',b'{}',b'[]',b'{',b'\xff',b'{"image":{},"sha256":null}',b'{"image":{},"image":{},"sha256":"bad"}',orig[:-1]+b',"extra":1}',orig.replace(b'"schema":',b'"schema":"wrong","schema":',1)]
        for bad in malformed:
            reject(lambda:T.restore(bad));counts['malformed_checkpoint_rejected']+=1
        for key,value in [('extra',0),('schema','invalid')]:
            copy=json.loads(orig)['image'];copy[key]=value
            bad=st.enc({'image':copy,'sha256':hashlib.sha256(st.enc(copy)).hexdigest()})
            reject(lambda:T.restore(bad));counts['rehashed_invalid_checkpoint_rejected']+=1
        for key,value in [('rows',{}),('rows',[None,None,None]),('tape','A'),('tick',True),('credit',-1),('cursor',4)]:
            copy=json.loads(orig)['image']
            target=copy if T is st.World else copy['base']
            target[key]=value
            reject(lambda:T.restore(st.enc({'image':copy,'sha256':hashlib.sha256(st.enc(copy)).hexdigest()})))
            counts['rehashed_invalid_checkpoint_rejected']+=1
    for key in [(-1,0),(0,-1),(3,0),(0,102),(True,0),(0,True)]:
        reject(lambda:st.patch(empty,{key:0}));counts['invalid_field_patch_rejected']+=1
        reject(lambda:rel._compose_derived(empty,[rel.Rel(0,0,(0,0,0,0),'BAD',(),((key,0),))],0));counts['invalid_relation_write_rejected']+=1
    reject(lambda:rel._compose_derived(empty,[rel.Rel(0,0,(0,0,0,0),'STALE',(((0,st.E),1),),())],0))
    counts['stale_relation_rejected']+=1
    assert st.patch(empty,{}) is empty and st.patch(empty,{(0,st.M):3}) is empty
    changed=st.patch(empty,{(1,st.E):5})
    assert changed[0] is empty[0] and changed[2] is empty[2] and changed[1][st.E]==5
    counts['snapshot_copy_checks']=3
    for cells in [[],[99],(True,)*48,(3,)*48,(0.0,)*48,None]:
        reject(lambda:ph.widened(cells,st.ABSENT));counts['invalid_absent_material_rejected']+=1
    tokens=[0,1,0x7f,0x80,0x7ff,0x800,0xd7ff,0xe000,0xffff,0x10000,0x10ffff,st.ABSENT]
    rng=random.Random(20261221)
    probes=[(tuple([v]*48),t) for v in range(3) for t in tokens]
    for _ in range(512):
        token=rng.randrange(0x110000)
        if 0xd800<=token<=0xdfff:token=0xe000
        probes.append((tuple(rng.randrange(3) for _ in range(48)),token))
    actual=[(cells,token,ph.widened(cells,token)) for cells,token in probes]
    assert hashlib.sha256(st.enc(actual)).hexdigest()==INPUT_ORACLE_SHA256
    counts['input_microprogram_exact']=len(actual)
    # Structural performance proof: one validation on admission; zero tape-token
    # validations on successor construction, with unchanged tape identity.
    tape=(65,)*68488
    with patch.object(st,'valid_token',wraps=st.valid_token) as test:
        start=u1r.World.from_base(st.World('compat',empty,0,tape))
        assert test.call_count==len(tape)
        counts['admission_token_checks']=test.call_count
        test.reset_mock()
        cur=start
        for _ in range(100):
            cur=u1r.advance_state(cur);assert cur.base.tape is tape
        assert test.call_count==0 and cur.base.cursor==100 and cur.base.tick==100
        counts['successor_token_checks']=test.call_count
        counts['long_tape_engineering_steps']=100
    # Real -O subprocess: corrupt a byte without changing the JSON schema and
    # ensure the pinned loader fails before execution even when asserts vanish.
    with tempfile.TemporaryDirectory(prefix='u1r-audit-') as tmp:
        root=pathlib.Path(tmp)
        for p in (SRC/'u1r').glob('*.py'):
            dest=root/p.relative_to(ROOT);dest.parent.mkdir(parents=True,exist_ok=True);shutil.copyfile(p,dest)
        sha_dest=root/ph.SHA_MICRO.relative_to(ROOT);sha_dest.parent.mkdir(parents=True,exist_ok=True);shutil.copyfile(ph.SHA_MICRO,sha_dest)
        dest=root/ph.MICRO.relative_to(ROOT);dest.parent.mkdir(parents=True,exist_ok=True)
        raw=ph.MICRO.read_bytes();dest.write_bytes(raw+b' ')
        proc=subprocess.run([sys.executable,'-O','-I','-c',f'import sys;sys.path.insert(0,{str(root/SRC.relative_to(ROOT))!r});import u1r'],capture_output=True,text=True)
        assert proc.returncode!=0 and 'fixed input microprogram identity' in proc.stderr
        counts['optimized_tampered_program_rejected']+=1
    proc=subprocess.run([sys.executable,'-O','-I','-c',f'import sys;sys.path.insert(0,{str(SRC)!r});from u1r import state as st,relations as r; rows=(st.free(0),)*3; r._compose_derived(rows,[r.Rel(0,0,(0,0,0,0),"STALE",(((0,st.E),1),),())],0)'],capture_output=True,text=True)
    assert proc.returncode!=0 and 'invalid or stale relation read' in proc.stderr
    counts['optimized_stale_relation_rejected']+=1
    for script in ('verify_unified.py','verify_single_engine.py','verify_repair.py'):
        proc=subprocess.run([sys.executable,'-O','-I',str(P/script)],capture_output=True,text=True)
        assert proc.returncode!=0 and 'acceptance requires enabled assertions' in proc.stderr
        counts['optimized_acceptance_rejected']+=1
    h=(st.free(100),)*3
    reject(lambda:u1r.World(base,h))
    forged=rel.Rel(0,0,(0,0,0,0),'FORGED',(((0,st.E),0),),(((0,st.E),7),))
    reject(lambda:rel.compose(empty,[forged],0))
    reject(lambda:rel.compose(empty,[forged],0,base=base))
    assert rel.compose(empty,[],0,base=base)[0]==empty
    review={'history_epoch_rejected':True,'unproven_relation_rejected':True}
    # Full original G0/G1 regression, independent isolated G1 replay, and observations.
    result=json.loads(subprocess.check_output([sys.executable,'-I',str(P/'verify_single_engine.py')]))
    print(json.dumps({'status':'BOUNDED_REPAIR_PASS','input_commit':'38577b24f293277aa5e8b9b217251dde58411b5c','repair_checks':dict(counts),'closed_counterexamples':review,'regression':result,'boundary':'Engineering fixtures only; no new natural trajectory or changed valid-state physical law.'},sort_keys=True,indent=2))
if __name__=='__main__':run()
