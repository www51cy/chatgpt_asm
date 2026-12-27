"""Finite zero-native reuse proof; no execution, production credentials or claim.
Use only the generic I08 packing loop, manifest/filebytes and save/J/H code,
never import or invoke the I08 runner, physical checkpoint or authorization.
Run with ordinary Python (not -O).  See A verdict for remote readback commands.
"""
import ast, gzip, hashlib, json, os, re, shutil, sys
from pathlib import Path, PurePosixPath
from types import SimpleNamespace
from verify_uh2_segment_archive import read_source, guard
from uh2_segment_archive import ingest, audit, sha, require

ROOT_SHA = "fff0cbbebb4e21215834e157f62e832a5b72379dc982a340bea12fefa8b95681"  # JCC1b fixture, NOT origin200
LOCKS = {
    'window.py': '8885ea4c9a4386c376f4273a2d482d65b6954ea183fcfcb48092de800d179d76',
    'publication.py': '6353eb124f14fceadb93e552ea7dfa416c02f40b595cd4e2fbf8d99fb4adaa6c',
    'publish.py': '0c8173bd264384716a068bb5c86957a8869dfac2404ccceced67d6846cd3bba6',
}
def safe(s):
    p = PurePosixPath(s)
    require(not p.is_absolute() and str(p)==s and p.parts and all(x not in ('','.','..') for x in p.parts), 'path')
    require(s in ('identity.json','boundary_00000.json.gz') or re.fullmatch(r'segment_\d{5}(?:/(?:CLOSE\.json|(?:attempt|verified)_\d{5}\.json|(?:event|boundary)_\d{5}\.json\.gz))?',s), 'UH2 archive path')
    return p

def old(lookup):
    require(__debug__, 'asserts must be on')
    trees={}
    for p,h in LOCKS.items():
        b=(lookup/p).read_bytes(); require(sha(b)==h, 'I08 source lock '+p)
        trees[p]=ast.parse(b, filename=p)
    ns=dict(json=json,gzip=gzip,hashlib=hashlib,os=os,re=re,Path=Path,CAP=512*1024)
    def install(nodes):
        exec(compile(ast.fix_missing_locations(ast.Module(body=nodes,type_ignores=[])), '<locked I08 subset>', 'exec'), ns)
    install([n for n in trees['window.py'].body if
             (isinstance(n,ast.Assign) and len(n.targets)==1 and isinstance(n.targets[0],ast.Name) and n.targets[0].id in ('J','H')) or
             (isinstance(n,ast.FunctionDef) and n.name=='save')])
    install([n for n in trees['publication.py'].body if isinstance(n,ast.FunctionDef) and n.name in ('manifest','filebytes')])
    ns['r']=SimpleNamespace(safe=safe); ns['w']=SimpleNamespace(save=ns['save'])
    pack=next(n for n in trees['publish.py'].body if isinstance(n,ast.FunctionDef) and n.name=='pack')
    loop=next(n for n in ast.walk(pack) if isinstance(n,ast.For) and isinstance(n.target,ast.Name) and n.target.id=='p')
    # Exact old loop, with UH2 path allowlist in place of I08's store/seals/lock.
    ns['pack_loop']=compile(ast.fix_missing_locations(ast.Module(body=[loop],type_ignores=[])), '<locked I08 pack loop>', 'exec')
    return ns

def inv(d):
    return {str(p.relative_to(d)):dict(bytes=p.stat().st_size,sha256=sha(p.read_bytes())) for p in sorted(d.rglob('*')) if p.is_file()}

def stage(lookup,work):
    ns=old(lookup); sys.setprofile(guard)
    try:
        rz,units=read_source()
        d=work/'archive'
        proof=ingest(d,rz,ROOT_SHA,units,segment_size=4)
        audited=audit(d,ROOT_SHA,proof['count'],proof['head'])
        require(audited['verified']==10 and audited['closed']==10 and audited['tail'] is None,'archive')
        out=work/'stage';out.mkdir();(out/'objects').mkdir()
        ns.update(d=d,out=out,files=[],dirs=[])
        exec(ns['pack_loop'],ns)
        m=dict(schema='UH2_I08_REUSE_FIXTURE_V1',previous='NEW',anchor=proof['head'],units=10,root=ROOT_SHA,proof=proof,files=ns['files'],dirs=ns['dirs'])
        ns['save'](out/'manifest.json',ns['J'](m))
        result=dict(manifest_sha256=sha((out/'manifest.json').read_bytes()),source_files=inv(d),encoded_files=inv(out),proof=proof,archive_audit=audited,native_calls=0)
        (work/'stage_result.json').write_text(json.dumps(result,sort_keys=True,indent=2)+'\n')
        return result
    finally:sys.setprofile(None)

def restore(ns,src,out,expected,head):
    m=ns['manifest'](src/'manifest.json',expected)
    require(m['schema']=='UH2_I08_REUSE_FIXTURE_V1' and m['previous']=='NEW' and m['units']==10 and m['root']==ROOT_SHA and m['anchor']==head,'external anchor')
    names=m['dirs']+[f['path'] for f in m['files']]
    require(len(names)==len(set(names)),'duplicate path')
    for n in names:safe(n)
    objects={h for f in m['files'] for h in f['chunks']}
    require(objects=={p.name for p in (src/'objects').iterdir()},'object set')
    for h in objects: require(re.fullmatch('[0-9a-f]{64}',h) and sha((src/'objects'/h).read_bytes())==h,'object hash')
    out.mkdir()
    for n in m['dirs']:(out/n).mkdir(parents=True,exist_ok=True)
    for f in m['files']:ns['save'](out/f['path'],ns['filebytes'](f,src/'objects'))
    report=audit(out,ROOT_SHA,10,head)
    require(report['verified']==10 and report['closed']==10 and report['tail'] is None,'restored audit')
    return report

def cold(lookup,work,remote,expected,head):
    ns=old(lookup);sys.setprofile(guard)
    try:
        result=restore(ns,remote,work/'restored',expected,head)
        controls={}
        def reject(label,src,e,h):
            try:restore(ns,src,work/('negative_'+label),e,h)
            except (AssertionError,ValueError,RuntimeError,FileNotFoundError) as ex:controls[label]=type(ex).__name__
            else:raise RuntimeError('negative accepted '+label)
        reject('wrong_manifest',remote,'0'*64,head)
        reject('wrong_close_head',remote,expected,'0'*64)
        neg=work/'corrupt';shutil.copytree(remote,neg);p=next((neg/'objects').iterdir());p.write_bytes(b'not original')
        reject('corrupt_object',neg,expected,head)
        shutil.rmtree(neg);shutil.copytree(remote,neg);next((neg/'objects').iterdir()).unlink()
        reject('missing_object',neg,expected,head)
        return dict(archive_audit=result,restored_files=inv(work/'restored'),negative_controls=controls,native_calls=0)
    finally:sys.setprofile(None)

if __name__=='__main__':
    op,lookup,work,*args=sys.argv[1:]
    lookup,work=Path(lookup),Path(work)
    work.mkdir(parents=True,exist_ok=True)
    result=stage(lookup,work) if op=='stage' else cold(lookup,work,Path(args[0]),args[1],args[2])
    print(json.dumps(result,sort_keys=True,indent=2))
