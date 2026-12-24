#!/usr/bin/env python3
"""D/user-gated 8-call continuous endogenous UH-2 validation with durable one-shot claim."""
if not __debug__: raise RuntimeError('assertions required')
import hashlib,importlib.util,json,os,pathlib,re,sys,time
HERE=pathlib.Path(__file__).resolve().parent; ROOT=HERE.parents[2]; SRC=ROOT/'bases/U1-R/src/u1r'
PREREG=HERE/'continuous_prereg.json'
EXPECTED_PREREG_SHA256='8af5928e0224cc18b5f35378a014dba5b4d5b02dea0acf7366a1e8cb313cdfef'
BASE_RUNNER_PATH='run_uh2_validation_after_admission.py'
BASE_RUNNER_SHA256='5d1ffe4dd76c40730e11492d767f3524697fb34425b44e6a0294cec76a53e84a'
EXPECTED_SOURCE_SHA='1802885ae7852492173330d3d039b6ac8072274417b3a0c2356510bd50d5f9e3'
CLAIM=HERE/'UH2_CONTINUOUS_ONE_SHOT_CLAIM.json'
FROZEN={'__init__.py':'c359377aab7371acfc99ce37dd5cdca28d90ddfbf7d38600a543c7679633b686','state.py':'aa20dec2b941997ad3fd67b4aa14b88fe9a32c3e08f2a459c3900dd8a221e1c9','physics.py':'2814b5ae1523ec64feb053beef6c67d6b6bf9040f8ecdeda04dab9e5d999c1ca','relations.py':'431f3f6e51f93496fbaab65633b286a5345ba695ee580feb408c70097df24eeb','resources.py':'64ea91b41d8c6b044f673a1301c47c1e373817f52363d9bd6e211f550929ce59','transition.py':'fde052e5802c4b6ae91d1b385fe8557b4ab693182412fafac5348d9cd0f28a05','observe.py':'ff3adbdb87454ca6c39cc388e3f7b37060b46d4fd0b736d73531a17118d377f4'}
DEPS={'unified_basis_v1.py':'6d29d53d905734f4f379a0689808b459194c6fc67f24e670eddce5088fb8d63c','combination_v1.py':'6b4306a8b3297bad335e204a4c8f136bee9ee592dd06345f3fd7b542bfcfec18'}
ROM={'artifacts/D09_I08_ORIGIN144/unified/candidate/D04_MICROPROGRAM_CONTRACT.json':'10c07c4bf98bc32165f97db5b9d0e94d84ef0ee5fcda4a402f4812da34a12d4d','design/D04_SHA48_MICROPROGRAM.json':'bb536f149291990824f22defcac6333af5b151636073141d8ef1e3155037b27f'}
def loadmod(name,path):
    s=importlib.util.spec_from_file_location(name,path); m=importlib.util.module_from_spec(s); s.loader.exec_module(m); return m
def eq(a,b,l):
    if a!=b: raise AssertionError(f'{l}: actual={a!r} expected={b!r}')
def main():
    if len(sys.argv)!=7 or sys.argv[2]!='--execute-after-d-admission' or sys.argv[3]!='--d-admission-file' or sys.argv[5]!='--user-authorization-file':
        raise SystemExit('REFUSED: usage OUT --execute-after-d-admission --d-admission-file D --user-authorization-file U')
    out_path=pathlib.Path(sys.argv[1]); d_path=pathlib.Path(sys.argv[4]); u_path=pathlib.Path(sys.argv[6])
    raw=PREREG.read_bytes(); prereg_sha=hashlib.sha256(raw).hexdigest()
    if prereg_sha!=EXPECTED_PREREG_SHA256: raise SystemExit('REFUSED: continuous prereg SHA mismatch')
    d=json.loads(raw)
    base_runner=HERE/BASE_RUNNER_PATH
    if not base_runner.is_file() or hashlib.sha256(base_runner.read_bytes()).hexdigest()!=BASE_RUNNER_SHA256:
        raise SystemExit('REFUSED: bound base summary runner SHA mismatch')
    rbase=loadmod('uh2r_base',base_runner)
    eq(d['schema'],'u1r-uh2-continuous-endogenous-prereg-v1','schema')
    eq(d['candidate_source']['sha256'],EXPECTED_SOURCE_SHA,'source')
    eq(d['fixed_budget_calls'],8,'budget'); eq(d['candidate_transition_calls_executed'],0,'zero_calls')
    eq(set(d['seeds']),{'S_endogenous_cond_chain','S_endogenous_no_table_write'},'seeds')
    for name,h in FROZEN.items():
        if hashlib.sha256((SRC/name).read_bytes()).hexdigest()!=h: raise SystemExit(('REFUSED: frozen mismatch',name))
    for name,h in DEPS.items():
        if hashlib.sha256((SRC/name).read_bytes()).hexdigest()!=h: raise SystemExit(('REFUSED: dep mismatch',name))
    if hashlib.sha256((SRC/'unified_history_v2.py').read_bytes()).hexdigest()!=EXPECTED_SOURCE_SHA: raise SystemExit('REFUSED: UH2 source SHA mismatch')
    for rel,h in ROM.items():
        if hashlib.sha256((ROOT/rel).read_bytes()).hexdigest()!=h: raise SystemExit(('REFUSED: ROM mismatch',rel))
    if not d_path.is_file() or not u_path.is_file(): raise SystemExit('REFUSED: D and user files required')
    adm=json.loads(d_path.read_text()); user=json.loads(u_path.read_text())
    executor_sha=hashlib.sha256(pathlib.Path(__file__).read_bytes()).hexdigest()
    if (adm.get('schema')!='u1r-uh2-continuous-d-admission-v1' or adm.get('decision')!='ADMIT_UH2_CONTINUOUS_8' or
        adm.get('prereg_sha256')!=prereg_sha or adm.get('executor_sha256')!=executor_sha or
        not re.fullmatch(r'[0-9a-f]{40}',str(adm.get('d_audit_commit',''))) or
        'UH2' not in str(adm.get('scope','')) or '8' not in str(adm.get('scope',''))):
        raise SystemExit('REFUSED: D admission does not bind continuous prereg/executor/8')
    if (user.get('schema')!='u1r-uh2-continuous-user-authorization-v1' or user.get('authorized') is not True or
        user.get('budget_calls')!=8 or user.get('prereg_sha256')!=prereg_sha or
        'UH2' not in str(user.get('scope','')) or '8' not in str(user.get('scope',''))):
        raise SystemExit('REFUSED: user authorization missing')
    # Durable one-shot claim created before importing/running machine transitions.
    if CLAIM.exists() or out_path.exists(): raise SystemExit('REFUSED: claim or result exists (no retry)')
    claim={'schema':'u1r-uh2-continuous-one-shot-claim-v1','state':'DURABLY_CLAIMED_BEFORE_FIRST_CALL','timestamp_unix':time.time(),
           'prereg_sha256':prereg_sha,'executor_sha256':executor_sha,'candidate_source_sha256':EXPECTED_SOURCE_SHA,
           'base_runner_sha256':BASE_RUNNER_SHA256,'budget_calls':8,'one_shot_consumed':True,'no_retry_after_interruption':True,'result_file':out_path.name}
    payload=(json.dumps(claim,sort_keys=True,indent=2)+'\n').encode()
    fd=os.open(str(CLAIM),os.O_WRONLY|os.O_CREAT|os.O_EXCL,0o644)
    try: os.write(fd,payload); os.fsync(fd)
    finally: os.close(fd)
    dfd=os.open(str(HERE.resolve()),os.O_RDONLY)
    try: os.fsync(dfd)
    finally: os.close(dfd)
    sys.path.insert(0,str(ROOT/'bases/U1-R/src'))
    import u1r
    from u1r import state as st, unified_history_v2 as uh
    progress={'attempted':0,'completed':0}
    out={'schema':'u1r-uh2-continuous-validation-result-v1','candidate_source_sha256':EXPECTED_SOURCE_SHA,'prereg_sha256':prereg_sha,'executor_sha256':executor_sha,'base_runner_sha256':BASE_RUNNER_SHA256,'one_shot_claim_sha256':hashlib.sha256(CLAIM.read_bytes()).hexdigest(),'state':'FAILED','executed':False,'events':{}}
    def build(sid,arm):
        s=d['seeds'][sid]; rows=tuple(tuple(r) for r in s['rows']); hist=tuple(tuple(r) for r in s['history_rows'])
        b=st.World('unified',rows,0,tuple(s['tape']),0,0); hw=st.HistoryWorld(b,hist)
        if arm=='candidate':
            w=uh.UH2World(hw); eq(w.digest(),s['candidate_world_digest'],sid+'.digest'); return w
        eq(hw.digest(),s['legacy_inner_digest'],sid+'.legacy_digest'); return hw
    def step(w,arm,label,save):
        progress['attempted']+=1
        if arm=='candidate':
            a,e=uh.step_uh2(w); progress['completed']+=1; save(e)
            eq(e['before'],w.digest(),label+'.before'); eq(e['after'],a.digest(),label+'.after'); return a,e
        a,e=u1r.step(w); progress['completed']+=1; save(e)
        eq(e['before'],w.digest(),label+'.before'); eq(e['after'],a.digest(),label+'.after'); return a,e
    try:
        for sid in sorted(d['seeds']):
            preds=d['static_predictions'][sid]; worlds={arm:build(sid,arm) for arm in ('candidate','legacy')}
            rec={'candidate':[],'legacy':[]}; out['events'][sid]=rec
            for sn in (1,2):
                before={arm:worlds[arm].digest() for arm in ('candidate','legacy')}
                for arm in ('candidate','legacy'):
                    w,e=step(worlds[arm],arm,f'{sid}.{arm}.s{sn}',rec[arm].append); worlds[arm]=w
                    rbase.compare_summary(rbase.summary_from_event(e,w,arm),preds[arm][sn-1],f'{sid}.{arm}.s{sn}')
                for arm in ('candidate','legacy'):
                    eq(rec[arm][sn-1]['before'],before[arm],f'{sid}.{arm}.s{sn}.before_world')
                    if sn>1: eq(rec[arm][sn-1]['before'],rec[arm][sn-2]['after'],f'{sid}.{arm}.s{sn}.chain')
        eq(progress['completed'],8,'total_calls')
        out.update({'state':'PASS_UH2_CONTINUOUS_8','executed':True,'total_calls':progress['completed'],'calls_attempted':progress['attempted']})
    except Exception as exc:
        out.update({'state':'FAILED','executed':False,'error':str(exc),'error_type':type(exc).__name__,'calls_attempted':progress['attempted'],'calls_completed':progress['completed']})
        out_path.write_text(json.dumps(out,sort_keys=True,indent=2)+'\n'); raise SystemExit(2)
    out_path.write_text(json.dumps(out,sort_keys=True,indent=2)+'\n')
    print(json.dumps({'state':out['state'],'executed':True,'total_calls':8},sort_keys=True))
if __name__=='__main__': main()
