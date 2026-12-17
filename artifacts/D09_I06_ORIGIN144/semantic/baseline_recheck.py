"""I-07 Work-0: rerun unchanged I-06 observe_history.py and I-07 production.py on pinned originals."""
import hashlib,json,os,pathlib,resource,subprocess,sys,tempfile,time
REPO=pathlib.Path(__file__).resolve().parents[3]
H=lambda b:hashlib.sha256(b).hexdigest()
FILES={
 'm5_zip':('/tmp/ASM_M5_ORIGIN128_complete_CORE.zip','e8a13146289e9aabc1bd39d7e67314b17c4bea18a42c25827a540b5ddc42a766'),
 'i06_program':('artifacts/D09_I06_ORIGIN144/observe_history.py','933f1384e906eb2f5c6efbfa99798b51b28232a36cfc3b7a1a56008e07657f85'),
 'i06_result':('artifacts/D09_I06_ORIGIN144/result.json','813a191ec01d85e455c76e33bf742c09ace86b920aae26ca99b6d515fe7fa673'),
 'i07_program':('artifacts/D09_I07_ORIGIN144/production.py','17bd43101267c1cc37306672cb5b41baebcc66dfc5dc1e5dd74d4a7d63cb59ca'),
 'i07_summary':('artifacts/D09_I07_ORIGIN144/summary.json','2a38394393d02bcce55f1559d98bf1539e892c5eb945c8fb7158d93e1e8053b3'),
 'design_edges':('design/d04_version_edges.py','0efc900c0948e9e8aa934d17b73fc20bf7307a75cb3a809af7b1272638454a8d'),
 'pkg_db_gz':('artifacts/D09_M7_TAIL_ADMISSION_PREREG/m7tg_2448/delta/integrated/authority/ledger.db.gz',None),
 'pkg_g8_gz':('artifacts/D09_M7_TAIL_ADMISSION_PREREG/m7tg_2448/delta/integrated/packs/group-08.pack.gz',None),
}
def snap():
    return {k:H((pathlib.Path(v[0]) if os.path.isabs(v[0]) else REPO/v[0]).read_bytes()) for k,v in FILES.items()}
def run(cmd,tmp):
    t0=time.monotonic();r0=resource.getrusage(resource.RUSAGE_CHILDREN)
    p=subprocess.run(cmd,cwd=REPO,stdout=subprocess.PIPE,stderr=subprocess.PIPE)
    r1=resource.getrusage(resource.RUSAGE_CHILDREN)
    return p,{'argv':cmd,'returncode':p.returncode,'wall_seconds':round(time.monotonic()-t0,6),
              'child_user_seconds':r1.ru_utime-r0.ru_utime,'child_sys_seconds':r1.ru_stime-r0.ru_stime,
              'maxrss_kib_after':r1.ru_maxrss,'stderr':p.stderr.decode('utf-8','replace')}
def main(out):
    assert __debug__
    before=snap()
    for k,(path,sha) in FILES.items():
        if sha is not None:
            p=pathlib.Path(path) if os.path.isabs(path) else REPO/path
            h=H(p.read_bytes());assert h==sha,(k,h,sha)
    res={'schema':'D09-I07-baseline-recheck-v1','source_commit':subprocess.check_output(['git','rev-parse','HEAD'],cwd=REPO).decode().strip(),
         'host':os.uname().nodename,'python':sys.version.split()[0],'inputs_before':before,'runs':{}}
    with tempfile.TemporaryDirectory(prefix='d09_semantic_base_') as td:
        t=pathlib.Path(td)
        i06out=t/'i06'
        p,meta=run([sys.executable,'-B','artifacts/D09_I06_ORIGIN144/observe_history.py',
                    str(pathlib.Path(FILES['m5_zip'][0])),'artifacts/D09_M7_TAIL_ADMISSION_PREREG/m7tg_2448',
                    'design',str(i06out)],td)
        meta['stdout_sha256']=H(p.stdout);meta['stdout_bytes']=len(p.stdout)
        committed=json.loads((REPO/'artifacts/D09_I06_ORIGIN144/result.json').read_bytes())
        art={}
        ok=p.returncode==0
        for name,want in committed['artifacts'].items():
            q=i06out/name;b=q.read_bytes() if q.exists() else b'';h=H(b)
            art[name]={'bytes':len(b),'sha256':h,'expected_bytes':want['bytes'],'expected_sha256':want['sha256'],
                       'match':h==want['sha256'] and len(b)==want['bytes']}
            ok=ok and art[name]['match']
        meta['artifacts']=art
        meta['result_stdout_matches_committed']=H(p.stdout)==FILES['i06_result'][1]
        meta['match']=ok and meta['result_stdout_matches_committed']
        res['runs']['i06']=meta
        i07out=t/'i07_result.json'
        p2,meta2=run([sys.executable,'-B','artifacts/D09_I07_ORIGIN144/production.py',
                      str(pathlib.Path(FILES['m5_zip'][0])),'artifacts/D09_M7_TAIL_ADMISSION_PREREG/m7tg_2448',
                      'design','artifacts/D09_I06_ORIGIN144/result.json',str(i07out)],td)
        summary=json.loads((REPO/'artifacts/D09_I07_ORIGIN144/summary.json').read_bytes())
        b=i07out.read_bytes() if i07out.exists() else b''
        meta2['result_bytes']=len(b);meta2['result_sha256']=H(b)
        meta2['expected_bytes']=summary['result_bytes'];meta2['expected_sha256']=summary['result_sha256']
        meta2['match']=meta2['returncode']==0 and len(b)==summary['result_bytes'] and H(b)==summary['result_sha256']
        res['runs']['i07']=meta2
    after=snap();res['inputs_after']=after;res['originals_unchanged']=before==after
    res['all_matches']=res['runs']['i06']['match'] and res['runs']['i07']['match'] and res['originals_unchanged']
    res['new_advances']=0;res['new_authority_transactions']=0;res['new_reference']=0
    p=pathlib.Path(out);p.parent.mkdir(parents=True,exist_ok=True);p.write_text(json.dumps(res,sort_keys=True,indent=2)+'\n')
    print(json.dumps({k:res[k] for k in ('all_matches','originals_unchanged','new_advances')},sort_keys=True))
    assert res['all_matches']
if __name__=='__main__':
    main(sys.argv[1] if len(sys.argv)>1 else str(pathlib.Path(__file__).resolve().parent/'baseline_recheck.json'))
