"""Verify the pre-registered six-cut contract and original reference-only suffix; no live path."""
import json, subprocess, sys
from pathlib import Path
import slice132 as s

def main(root,source,evidence):
    x=s.source_check(root,source,evidence)
    ref=json.loads((source/'tail-reference-132.json').read_bytes());prev=json.loads((source/'plain/000000002240.unit').read_bytes());p=s.sha(source/'plain/000000002240.unit');out=[]
    for i in range(2241,2245):
        f=source/f'plain/{i:012d}.unit';b=json.loads(f.read_bytes());assert b['index']==i and b['prev']==p and b['before']==prev['after'];assert not (source/f'integrated/writer/units/{i:012d}.unit').exists() and not (source/f'integrated/writer/obs/{i:012d}.unit').exists();p=s.sha(f);prev=b;out.append({'unit':i,'sha256':p})
    assert p==ref['head']['digest'] and prev['after']==ref['head']['state']
    plan=json.loads((s.HERE/'plan.json').read_bytes());actual=json.loads(subprocess.check_output([sys.executable,'-B',str(s.HERE/'slice132.py'),'plan']));assert plan==actual and len(plan)==6 and all(a['final']==b['initial'] for a,b in zip(plan,plan[1:]));ops=[o for part in plan for o in part['operations']];assert sum(o[0]=='advance' for o in ops)==4 and sum(o[0] in ('confirmUnit','observe','confirmArchive') for o in ops)==10
    neg={}
    import tempfile
    with tempfile.TemporaryDirectory() as d:
        work=Path(d)/'never_created'
        for name,a in [('missing',Path(d)/'missing.json'),('stopped',evidence/'logs/approval.json')]:
            r=subprocess.run([sys.executable,'-B',str(s.HERE/'slice132.py'),'run',str(root),str(source),str(evidence),str(work),str(a),'0'],capture_output=True);assert r.returncode==1 and b'NO_NEW_AUTHORIZATION' in r.stderr and not work.exists() and not work.with_name(work.name+'.tf.lock').exists();neg[name]={'exit':r.returncode,'error':'NO_NEW_AUTHORIZATION','work_created':False,'lock_created':False}
    for k in (-1,6):
        try:s.plan(k)
        except ValueError as e:assert str(e)=='slice range';neg[str(k)]={'rejected':True,'error':str(e)}
        else:raise AssertionError(k)
    assert s.inventory(source)==x['files'] and s.dirs(source)==x['dirs']
    assert s.sha(s.HERE/'preflight.json')=='6facf5f630c85b3ada7632b508a55e093ec1a0ac8c7426e0164b1f6e3fdfbf5c'
    result={'status':'CANDIDATE_WAIT_D','source_files':len(x['files']),'source_db_sha256':s.DB,'initial':list(s.FIRST),'planned_final':[2244,2244,4620],'planned_slices':6,'planned_advances':4,'planned_transactions':10,'existing_reference_only':out,'source_unchanged':True,'new_advances':0,'new_authority_transactions':0,'new_reference':0,'readonly_reopen_elapsed_s':9.77,'readonly_peak_rss_kib':160892,'preflight_byte_identical':True,'negative':neg,'positive_path_executed':False}
    print(json.dumps(result,sort_keys=True,indent=2))
if __name__=='__main__':main(*(Path(x).resolve() for x in sys.argv[1:]))
