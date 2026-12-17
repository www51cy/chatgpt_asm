"""Reconstruct STOPPED132 original raw bytes from the audited closed2227 scene. No engine calls."""
import argparse,gzip,hashlib,json,lzma,shutil
from pathlib import Path
from codec import H,need,decode_obs,decode_db,unframe
HERE=Path(__file__).resolve().parent
OLD_INV='bdeab7300cfa7a3794d275f22f23a1bb400f6aed87ee572a692df0b154833a88'
NEW_INV='0e9538808be0239ab5db150d944aa39162cb343cea3b1e973da3fda4288dbf4d'
RAW='6a9572ef92c94c6c1cfddeef77cdcfd2317c5c3ae2eb03f6268b4583da7e16c4'
PATCHES={'db.xz':'1611a33152bfc680418f3484982eb75022070eca19d9c0e79116c01b8e8cfad7','units.xz':'7efb12d7bc4e18a3b38539e7ee10419bfc7f7f5909549894751e55a65ec8caa3','obs-small.xz':'f079ed1e19431f586de67da2225ec41818d7ccb387f00c2829e23fa2f8c407bb','obs-2232.xz':'33b485c84aaa31948e897590d4c0f4f789548b8c42ae808474d31644210a384f','obs-2238.xz':'3b3a59330e593f3fbf3556c3f4920b105da94c11f07583dfbbda16f8d3fc939d'}
def inv(p):return {str(f.relative_to(p)):H(f.read_bytes()) for f in p.rglob('*') if f.is_file()}
def dirs(p):return sorted(str(f.relative_to(p)) for f in p.rglob('*') if f.is_dir())
def main(source,old_evidence,remote_evidence,out):
    need(not out.exists() and all(not out.is_relative_to(q) and not q.is_relative_to(out) for q in (source,old_evidence,remote_evidence)),'distinct new output')
    b=(old_evidence/'inventory.json').read_bytes();need(H(b)==OLD_INV,'old inventory');old=json.loads(b)
    need(len(old['files'])==2312 and inv(source)==old['files'] and dirs(source)==old['dirs'],'exact old scene')
    raw=(remote_evidence/'RAW_SHA256SUMS').read_bytes();need(H(raw)==RAW,'original RAW manifest');m={n:h for h,n in (line.split('  ',1) for line in raw.decode().splitlines())};need(len(m)==48,'manifest count')
    def patch(n):
        p=HERE/n
        if p.is_file():b=p.read_bytes()
        else:
            chunks=sorted(HERE.glob(n+'.part-*'));need(len(chunks)>0,'patch parts '+n);b=b''.join(p.read_bytes() for p in chunks)
        need(H(b)==PATCHES[n],'patch hash '+n);return lzma.decompress(b)
    result={};db='integrated/authority/ledger.db';result[db]=decode_db((source/db).read_bytes(),patch('db.xz'))
    for i,b in zip(range(2228,2245),unframe(patch('units.xz'),17)):
        result[f'plain/{i:012d}.unit']=b
        if i<=2240:result[f'integrated/writer/units/{i:012d}.unit']=b
    small=iter(unframe(patch('obs-small.xz'),11))
    for i in range(2228,2241):
        p=patch(f'obs-{i}.xz') if i in (2232,2238) else next(small)
        result[f'integrated/writer/obs/{i:012d}.unit']=decode_obs((source/f'integrated/writer/obs/{i-17:012d}.unit').read_bytes(),p)
    for n in ('TAIL_IN_PROGRESS.json','TAIL_ORIGIN.json','tail-operations.jsonl','tail-reference-132.json'):
        result[n]=gzip.decompress((remote_evidence/'delta'/(n+'.gz')).read_bytes())
    need(set(result)==set(m) and all(H(b)==m[n] for n,b in result.items()),'48 original hashes')
    d='integrated/writer/m3-active-nzmsa1ji';x=dict(source=old['files'],source_dirs=old['dirs'],files=old['files']|m,dirs=sorted(old['dirs']+[d]),changed=sorted(m),added_dirs=[d]);b=(json.dumps(x,sort_keys=True,indent=2)+'\n').encode();need(H(b)==NEW_INV,'exact original inventory')
    out.mkdir();(out/'inventory.json').write_bytes(b);(out/'RAW_SHA256SUMS').write_bytes(raw)
    for n,v in result.items():p=out/'delta'/(n+'.gz');p.parent.mkdir(parents=True,exist_ok=True);p.write_bytes(gzip.compress(v,compresslevel=9,mtime=0))
    for n in ('README.md','restore_delta.py','check_stopped.py','result.json'):
        shutil.copyfile(remote_evidence/n,out/n)
    if (remote_evidence/'logs').is_dir():shutil.copytree(remote_evidence/'logs',out/'logs')
    need(inv(source)==old['files'] and dirs(source)==old['dirs'],'source unchanged')
    print(json.dumps({'status':'EXACT_48_RAW_AND_INVENTORY','raw_files':len(result),'inventory_files':len(x['files']),'inventory_sha256':NEW_INV,'db_sha256':H(result[db]),'new_advances':0,'new_transactions':0,'source_unchanged':True},sort_keys=True,indent=2))
if __name__=='__main__':
    p=argparse.ArgumentParser();p.add_argument('source',type=Path);p.add_argument('old_evidence',type=Path);p.add_argument('remote_evidence',type=Path);p.add_argument('out',type=Path);a=p.parse_args();main(*(x.resolve() for x in (a.source,a.old_evidence,a.remote_evidence,a.out)))
