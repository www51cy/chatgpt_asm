"""Verify the M7-T-F2 reconstruction candidate and guards; no live path or mutating ASM call."""
import json, subprocess, sys, tempfile
from pathlib import Path
import slice132 as s

A_EXPECTED={
    'slice132.py':'f7b55af712d9a6299cc4132bf71da7ec8e100b42ef038b2e4ece4050b5b8ddf6',
    'PROTOCOL.md':'6a0ad939ea067e25f3fd75fbd23f1f87139b45d77d4b2f6a4aeef2501c7df465',
    'verify_candidate.py':'d764aeb447336c1a86f75e79579a7d66cc937734e7fbe7ac5645f88c96905d32',
}

def main(root,source,evidence):
    x=s.source_check(root,source,evidence)
    s.host_check()
    env=json.loads(s.HOST_ENV.read_bytes())
    host_identity={k:env[k] for k in ('hostname','machine_id','boot_id')}
    ref=json.loads((source/'tail-reference-132.json').read_bytes());prev=json.loads((source/'plain/000000002240.unit').read_bytes());p=s.sha(source/'plain/000000002240.unit');out=[]
    for i in range(2241,2245):
        f=source/f'plain/{i:012d}.unit';b=json.loads(f.read_bytes());assert b['index']==i and b['prev']==p and b['before']==prev['after'];assert not (source/f'integrated/writer/units/{i:012d}.unit').exists() and not (source/f'integrated/writer/obs/{i:012d}.unit').exists();p=s.sha(f);prev=b;out.append({'unit':i,'sha256':p})
    assert p==ref['head']['digest'] and prev['after']==ref['head']['state']
    old_plan=(s.HERE.parent/'m7tf'/'plan.json').read_bytes();plan_bytes=subprocess.check_output([sys.executable,'-B',str(s.HERE/'slice132.py'),'plan'])
    assert plan_bytes==old_plan and (s.HERE/'plan.json').read_bytes()==old_plan
    plan=json.loads(old_plan);assert len(plan)==6 and all(a['final']==b['initial'] for a,b in zip(plan,plan[1:]));ops=[o for part in plan for o in part['operations']];assert sum(o[0]=='advance' for o in ops)==4 and sum(o[0] in ('confirmUnit','observe','confirmArchive') for o in ops)==10
    assert s.sha(s.HERE.parent/'m7tf'/'slice132.py')=='be34ce127c00ec98e642cba83ca3ac57335d11e5e2e1ce53bceae69fe26e6bd3'
    assert s.sha(s.HERE.parent/'m7tf'/'PROTOCOL.md')=='27208c5a984da9b9be955a44654028e7df9e34d44b8c1559a3796c7d01020819'
    neg={}
    with tempfile.TemporaryDirectory() as d:
        work=Path(d)/'never_created'
        old_approval=s.HERE.parent/'live132_sliced'/'logs'/'approval.json'
        for name,a in [('missing',Path(d)/'missing.json'),('old',old_approval)]:
            r=subprocess.run([sys.executable,'-B',str(s.HERE/'slice132.py'),'run',str(root),str(source),str(evidence),str(work),str(a),'0'],capture_output=True);assert r.returncode==1 and b'NO_NEW_AUTHORIZATION' in r.stderr and not work.exists() and not work.with_name(work.name+'.tf.lock').exists();neg[name]={'exit':r.returncode,'error':'NO_NEW_AUTHORIZATION','work_created':False,'lock_created':False}
        guards={}
        real_gate,real_source_check,real_env=s.gate,s.source_check,s.HOST_ENV
        def poisoned(*a,**kw):raise AssertionError('entered source_check')
        s.gate=lambda a:'0'*64;s.source_check=poisoned
        try:
            w=Path(d)/'absent_parent'/'work'
            try:s.run(root,source,evidence,w,Path(d)/'mocked.json',0)
            except ValueError as e:assert str(e)=='work parent missing';guards['parent']={'rejected':True,'error':str(e),'work_created':w.exists(),'lock_created':w.with_name(w.name+'.tf.lock').exists()};assert not w.exists() and not w.with_name(w.name+'.tf.lock').exists()
            else:raise AssertionError('parent guard')
            wrong=dict(env)
            for field,val in [('hostname','wrong-host'),('machine_id','0'*32),('boot_id','00000000-0000-0000-0000-000000000000')]:
                bad=dict(wrong);bad[field]=val;badp=Path(d)/('bad-'+field+'.json');badp.write_text(json.dumps(bad));s.HOST_ENV=badp
                w=Path(d)/('work-'+field)
                try:s.run(root,source,evidence,w,Path(d)/'mocked.json',0)
                except ValueError as e:assert str(e)=='host identity';guards['host:'+field]={'rejected':True,'error':str(e),'work_created':w.exists(),'lock_created':w.with_name(w.name+'.tf.lock').exists()};assert not w.exists() and not w.with_name(w.name+'.tf.lock').exists()
                else:raise AssertionError('host guard '+field)
        finally:s.gate,s.source_check,s.HOST_ENV=real_gate,real_source_check,real_env
        for k in (-1,6):
            try:s.plan(k)
            except ValueError as e:assert str(e)=='slice range';neg[str(k)]={'rejected':True,'error':str(e)}
            else:raise AssertionError(k)
    assert s.inventory(source)==x['files'] and s.dirs(source)==x['dirs']
    actual={n:s.sha(s.HERE/n) for n in A_EXPECTED}
    result={'status':'RECONSTRUCTION_CANDIDATE_DIFFERS_FROM_A_SHA' if any(actual[n]!=A_EXPECTED[n] for n in ('slice132.py','PROTOCOL.md')) else 'CANDIDATE_WAIT_D','source_files':len(x['files']),'source_db_sha256':s.DB,'initial':list(s.FIRST),'planned_final':[2244,2244,4620],'planned_slices':6,'planned_advances':4,'planned_transactions':10,'plan_byte_identical_to_m7tf':True,'existing_reference_only':out,'source_unchanged':True,'m7tf_originals_unchanged':True,'host_identity':host_identity,'host_identity_verified':True,'actual_sha256':actual,'a_expected_sha256':A_EXPECTED,'matches_a_expected':{n:actual[n]==A_EXPECTED[n] for n in A_EXPECTED},'new_advances':0,'new_authority_transactions':0,'new_reference':0,'negative':neg,'guards':guards,'positive_path_executed':False}
    print(json.dumps(result,sort_keys=True,indent=2))
if __name__=='__main__':main(*(Path(x).resolve() for x in sys.argv[1:]))
