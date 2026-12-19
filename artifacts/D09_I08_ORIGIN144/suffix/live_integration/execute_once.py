"""A: conditional one-shot wrapper. Never replaces or patches the D-reviewed worker."""
import sys, os, time, socket, resource, shutil, subprocess, json, hashlib
from pathlib import Path
sys.dont_write_bytecode=True
HERE=Path(__file__).resolve().parent
D='dc0c256d464a288d13c3d21c6e87ea943220d79a'
V='1efd0d2dcf8a0b1e2438dd266a2a99172f282613'
Q='fbc2bce2fd65cf05e6ab8a41eb48e8813dff73e2'
ENTRY='cd4cb64c7d3b239741d54b19e2a8036f07d6c81d6f359088ae06209768e1d1b1'
TAPE='cdee7601150cea51c5c996023358e69bcc61d29b44c791420303b0a86c24a5cd'
BRANCH='engineering/e1-e2-u1-matrix-contract'
RUN=Path('/tmp/asm_i08_v2_once_dc0c256d')
CLAIM=Path('/root/.asm_i08_v2_once_dc0c256d')
def check(ok,msg):
    if not ok:raise ValueError(msg)
def digest(p):return hashlib.sha256(p.read_bytes()).hexdigest()
def review(folder):
    check(digest(folder/'audit_verify.py')=='a017157ff70d6bd9c83f593dc2a47dfadac2c56f157f2e94006d31dd07fdfd85','D verifier')
    p=folder/'audit_verified.json'
    check(digest(p)=='6f88c0912ef0dbc07f3696cdea19524dade131f072cfaf4743fbdee63789cba8','D evidence')
    x=json.loads(p.read_bytes());a=x['v2_admission'];t=x['terminal_2448']
    check(x['verdict']=={'item1_2448_terminal_and_group8_postaudit':'READY','item2_v2_entry_batch_guard_and_qualification_admission':'READY'},'D verdict')
    check(x['commits']['v2_entry_commit']==V and x['commits']['v2_qualification_commit']==Q and
          x['commits']['tg_terminal_2448_commit']=='27ee7aebeece421f336728a28b19ae16e36f2823','subjects')
    check(a['qualify_result_exact_match'] and a['source_preserved'] and not any(a['zeros'].values())
          and t['verify_success_exact'] and t['verify_repack_exact'] and t['check_cuts_exact'],'evidence')
    return x
def host():
    info=dict(host=socket.gethostname(),free=shutil.disk_usage('/tmp').free,
              nofile=resource.getrlimit(resource.RLIMIT_NOFILE)[0])
    check(info['host']=='d282-run','HOST_MISMATCH '+info['host'])
    check(info['free']>=12*1024**3 and info['nofile']>=512 and Path('/usr/bin/time').is_file(),'resources')
    return info
def unused(claim,run):
    check(not os.path.lexists(claim) and not os.path.lexists(run),"previous attempt")
def main():
    machine=host()
    check(len(sys.argv)==2 and len(sys.argv[1])==40,'exact A HEAD argument')
    check(digest(HERE/'regression_v2.py')==ENTRY,'V2')
    import regression_v2 as v
    os.chdir(v.REPO)
    def git(*args):return subprocess.check_output(['git',*args],text=True).strip()
    def identity():
        check(git('branch','--show-current')==BRANCH and git('rev-parse','HEAD')==sys.argv[1]
              and git('show','-s','--format=%P','HEAD')==D,'not the A decision')
        check(not git('status','--porcelain','--untracked-files=no'),'tracked modifications')
        for path in [Path(__file__).resolve(),HERE/'regression_v2.py',v.CAND_PATH]:
            rel=str(path.relative_to(v.REPO))
            check(git('hash-object',rel)==git('rev-parse','HEAD:'+rel),'source mismatch')
    identity()
    audit=review(v.REPO/'science/D09_I08_ORIGIN144')
    unused(CLAIM,RUN)
    def fixed():
        for k,path in dict(deps=v.DEPS,source_2244=v.SOURCE_DIR,evidence=v.EVIDENCE,reference_package=v.PKG).items():
            check(v.info_summary(v.tree_info(path))==v.TREE_PINS[k],k)
        check(digest(v.M5/'design/d04_origin_tape.le21.gz')==TAPE,'tape')
    fixed()
    pins=v.load_deps()
    v.source_check(v.SOURCE_DIR,v.EVIDENCE,{})
    v.reference_check(v.PKG,v.SOURCE_HEAD,{})
    check(audit['terminal_2448']['direct']['group8_record_sha256']==v.G8_DIGEST,'original publication')
    identity();host()
    a=dict(decision='A_MINIMAL_REAL_REGRESSION_204_AFTER_D_READY',range=[2245,2448],
        source_commit=v.SOURCE_COMMIT,authorized_host='d282-run',start_db_sha256=v.DB,
        inventory_sha256=v.INV,root=v.p.ROOT,prior=v.PRIOR,reference_package_sha256=v.RAW_SHA,
        candidate_sha256=v.CAND_SHA,frozen_commit=V,closure_d_commit=D,d_review_commit=D,
        a_authorization_commit=sys.argv[1],qualification_commit=Q,dependencies=pins,
        tape_gz_sha256=TAPE,trees=v.TREE_PINS,host_preflight=machine,
        sha256={'regression_v2.py':ENTRY,'live_obs_batch.py':v.CAND_SHA,'closure.py':v.CLOSURE,'resume.py':v.RESUME})
    # A durable exclusive claim survives /tmp cleanup. Never remove on error.
    os.umask(0o077)
    v.p.durable(CLAIM,v.J(dict(head=sys.argv[1],work=str(RUN))))
    RUN.mkdir();v.p.syncdir(RUN.parent)
    def save(n,obj):v.p.durable(RUN/n,v.J(obj))
    approval=RUN/'approval.json';save(approval.name,a);ah=v.gate(approval)
    work=RUN/'work';times=[]
    for tick in range(133,145):
        identity();host()
        check(digest(approval)==ah,'approval changed')
        label='tick-'+str(tick)
        cmd=['/usr/bin/time','-v','-o',str(RUN/(label+'.time')),sys.executable,'-B',str(HERE/'regression_v2.py'),
             'run',str(v.SOURCE_DIR),str(v.EVIDENCE),str(v.PKG),str(work),str(approval),str(tick)]
        with (RUN/(label+'.stdout')).open('xb') as out,(RUN/(label+'.stderr')).open('xb') as err:
            start=time.monotonic_ns()
            rc=subprocess.run(cmd,stdout=out,stderr=err).returncode
            ns=time.monotonic_ns()-start
        save(label+'.external.json',dict(tick=tick,wall_ns=ns,exit_code=rc))
        check(rc==0,'STOP preserve '+label)
        z=json.loads((work/f'rg-tick-{tick}.json').read_bytes())
        check(z['approval_sha256']==ah and v.token(z['final'])==v.boundary(tick*17)
              and sum(w['kind']=='advance' for w in z['worker_calls'])==17,'cut')
        times.append(ns)
    fixed();identity()
    save('completed.json',dict(approval_sha256=ah,wall_ns=times,external_seconds=sum(times)/1e9,
        baseline_seconds=3394.208079789,final=z['final'],status='WAIT_POSTAUDIT'))
if __name__=='__main__':main()
