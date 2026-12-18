"""Read-only input, temporary archive regeneration. No engine or ledger writes."""
import gzip, json, sqlite3, sys, tempfile, zipfile, zlib
from pathlib import Path
from contextlib import closing
import regression_v2 as v
from regression_v2 import H,J,need
here=Path(__file__).resolve().parent
repo=Path(sys.argv[1]).resolve()
pkg=repo/'artifacts/D09_M7_TAIL_ADMISSION_PREREG/m7tg_2448'
core=Path(sys.argv[2])
q=here/'v2_qualify'
def pin(b,digest):
    need(H(b)==digest,'pin '+digest)
    return b
def manifest(path):
    return {n:h for h,n in (s.split('  ',1) for s in path.read_text().splitlines())}
files=manifest(q/'SHA256SUMS')
need(len(files)==7,'delivery')
for n,h in files.items():pin((q/n).read_bytes(),h)
need((q/'cuts_check.json').read_bytes()==(here/'cuts.json').read_bytes(),'cuts')
r=json.loads((q/'result.json').read_bytes())
need(r['fixed_inputs']['dependency_files']==v.DEP_PINS and r['fixed_inputs']['candidate_sha256']==v.CAND_SHA,'dependencies')
need(r['source_preserved'] and not any(r['zeros'].values()),'zero qualification')
need(r['zero_advance_measurement']['candidate_recover']['head']==v.SOURCE_HEAD,'2244 head')
pin((here/'regression_v2.py').read_bytes(),'cd4cb64c7d3b239741d54b19e2a8036f07d6c81d6f359088ae06209768e1d1b1')
pin((pkg/'RAW_SHA256SUMS').read_bytes(),v.RAW_SHA)
raw=manifest(pkg/'RAW_SHA256SUMS')
def original(n):
    return pin(gzip.decompress((pkg/'delta'/(n+'.gz')).read_bytes()),raw[n])
sources={'design/d04_stream_archive.py':'c3b5ebbbf4ae0ac0f5f8c2577a1a66b124d7812815f633d870e7bb1c673f4586',
'engineering/d09/m6/pack16.py':'8f70a2c465e9e172e27b8c07e10dca07221d59efca3becc94ec459cc695f3285',
'artifacts/D09_M7_DYNAMIC_PUBLICATION/m7/dynamic_publish.py':'502413ddf45f4e687038aa54203391c287a6232b71b053eb2f38cd37279cb31e'}
for n,h in sources.items():pin((repo/n).read_bytes(),h)
sys.path[:0]=[str((repo/n).parent) for n in sources]
import d04_stream_archive as seg, pack16 as p, dynamic_publish as d
need(v.filehash(core)=='e8a13146289e9aabc1bd39d7e67314b17c4bea18a42c25827a540b5ddc42a766','M5')
with zipfile.ZipFile(core) as z:
    root=pin(z.read('run/integrated/writer/root'),p.ROOT)
    need(z.read('design/d04_stream_archive.py')==(repo/'design/d04_stream_archive.py').read_bytes(),'archive version')
ops=list(map(json.loads,original('tg-operations.jsonl').splitlines()))
with tempfile.TemporaryDirectory() as temp:
    home=Path(temp);(home/'root').write_bytes(root)
    dbp=home/'terminal';dbp.write_bytes(pin(original('integrated/authority/ledger.db'),v.PKG_DB))
    src=home/'sealed.pack';src.write_bytes(original('integrated/packs/group-08.pack'))
    w=home/'writer';a=w/'segments';a.mkdir(parents=True);(w/'obs').mkdir()
    negatives=[]; regenerated=[]; compressed=0
    def reject(label,fn):
        try:fn()
        except ValueError as exc:negatives.append([label,str(exc)])
        else:raise ValueError('accepted '+label)
    with closing(sqlite3.connect(dbp.as_uri()+'?mode=ro&immutable=1',uri=True)) as db:
        need(db.execute('pragma integrity_check').fetchone()==('ok',),'db')
        record,data=d.record(db,home,src,8,seg)
        anchored=db.execute('select record,digest from publication where g=8').fetchone()
        need((p.J(record),H(p.J(record)))==anchored and anchored[1]==v.G8_DIGEST,'publication')
        anchor=d.anchor(db,2176)
        for tick in range(129,145):
            hi=tick*17;lo=hi-16
            stem=f'segments/{lo:012d}-{hi:012d}'
            meta=data[stem+'.json'];body=data[stem+'.jsonl.gz']
            rows=gzip.decompress(body).splitlines(keepends=True)
            need(len(rows)==17,'width')
            for i,b in enumerate(rows,lo):
                n=f'obs/{i:012d}.unit'
                if i>2244:
                    pin(b,raw[f'plain/{i:012d}.unit']);pin(data[n],raw['integrated/writer/'+n])
                (w/n).write_bytes(data[n])
            expected=json.loads(meta)
            anchor=seg.publish(a,json.loads(root),anchor,65536,expected,rows)
            need(anchor==d.anchor(db,hi),'DB anchor')
            v.segment_check(w,hi,{'integrated/writer/'+n:data[n] for n in (stem+'.json',stem+'.jsonl.gz')})
            if tick>=133:
                for n in (stem+'.json',stem+'.jsonl.gz'):
                    need((w/n).read_bytes()==original('integrated/writer/'+n),'independent delta')
                packop=ops[(tick-133)*54+51]
                v.compare_operation(packop,dict(op='packSegment',i=hi,result=dict(manifest=json.loads((w/(stem+'.json')).read_bytes()),token=ops[(tick-133)*54+50]['result']['token'],status='BUDGET_END' if hi==2448 else 'READY')))
            regenerated.append(hi);compressed+=len(body)
        dst=home/'rebuilt.pack';d.build(w,dst,8)
        new,objects=d.record(db,home,dst,8,seg)
        need(objects==data and dst.read_bytes()==src.read_bytes() and (p.J(new),H(p.J(new)))==anchored,'exact regeneration')
        # Physical bytes matter even when the entire decompressed unit stream is identical.
        n=stem+'.jsonl.gz';b=bytearray(data[n]);b[4]^=1
        need(gzip.decompress(b)==gzip.decompress(data[n]),'mtime control')
        (w/n).write_bytes(b)
        reject('gzip_mtime',lambda:v.segment_check(w,2448,{'integrated/writer/'+k:data[k] for k in (n,stem+'.json')}))
        alt=home/'alternate.pack';d.build(w,alt,8)
        changed,_=d.record(db,home,alt,8,seg)
        need(changed['last']==new['last'] and changed['pack_sha256']!=new['pack_sha256'],'logical match only')
        reject('changed_commit',lambda:v.compare_operation(ops[-1],dict(op='publish',commit=H(p.J(changed)))))
        need(v.filehash(dbp)==v.PKG_DB and v.filehash(src)==record['pack_sha256'],'unchanged')
print(json.dumps(dict(input_commit='fbc2bce2fd65cf05e6ab8a41eb48e8813dff73e2',sources=sources,
    qualified_delivery=len(files),regenerated_ends=regenerated,bytes=record['bytes'],
    gzip_bytes=compressed,objects=len(data),units=new['units'],observations=new['observations'],
    suffix_pack_operations=12,pack_sha256=new['pack_sha256'],publication=anchored[1],
    same_logical_endpoint_alternate_pack=changed['pack_sha256'],rejections=negatives,
    new_advances=0,new_authority_transactions=0,new_reference=0),indent=2,sort_keys=True))
