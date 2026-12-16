"""A-side read-only test: distinguish logical ledger identity from exact pack identity.
No authority transaction, machine step, physical change or candidate installation.
"""
import gzip, hashlib, json, sqlite3, struct, sys
from pathlib import Path
H=lambda x:hashlib.sha256(x).hexdigest()
J=lambda x:json.dumps(x,sort_keys=True,separators=(',',':')).encode()
root,packs,design=map(Path,sys.argv[1:4])
sys.path.insert(0,str(design))
import d04_stream_archive as seg
w=root/'writer'; dbp=root/'authority/ledger.db'; before=H(dbp.read_bytes())
assert before=='a5e78b405bc3c2c98d0f97eb9fff9d0104e10e0b660e04ce04a5a98bdbfb8931'
root_obj=json.loads((w/'root').read_bytes()); anchor=seg.root_anchor(root_obj)
cat_raw=(packs/'catalog.json').read_bytes(); assert H(cat_raw)=='1cab21daf71e35327754aa2b181da1c9c22c267c4aaea8dd158e7788fac31905'
cat=json.loads(cat_raw); result=[]; counts=dict(observations=0,manifests=0,canonical_rows=0,alternate_gzip_bodies=0,distinct_pack_hashes=0)
with sqlite3.connect(dbp.as_uri()+'?mode=ro&immutable=1',uri=True) as db:
    assert db.execute('select u,a,rev from runs').fetchone()==(2176,2176,4480)
    assert db.execute('select count(*) from requests').fetchone()==(4480,)
    for group in cat['groups']:
        g=group['group']; path=packs/group['file']; original=hashlib.sha256(); alternative=hashlib.sha256(); data=[]; sample=None
        with path.open('rb') as f:
            prefix=f.read(16); assert prefix[:8]==b'ASMPACK1'; n=struct.unpack('>Q',prefix[8:])[0]; header=f.read(n); idx=json.loads(header); assert J(idx)==header and idx['group']==g
            original.update(prefix+header); newrows=[]; pending=None; off=0
            for name,offset,size,expected in idx['rows']:
                assert offset==off; off+=size; b=f.read(size); assert len(b)==size and H(b)==expected; original.update(b)
                i=int(Path(name).name[:12]); new=b
                if name.startswith('obs/'):
                    h,unit=db.execute('select h,unit from obs where i=?',(i,)).fetchone(); assert h==H(b) and db.execute('select side,unit from issued where i=?',(i,)).fetchone()==(h,unit) and db.execute('select h from units where i=?',(i,)).fetchone()==(unit,)
                    counts['observations']+=1
                elif name.endswith('.json'):
                    assert pending is None; pending=json.loads(b); assert db.execute('select m,h from archives where i=?',(pending['last'],)).fetchone()==(b,H(b)); counts['manifests']+=1
                elif name.endswith('.jsonl.gz'):
                    assert pending and pending['first']==i and b[:3]==b'\x1f\x8b\x08' and not b[3]&2
                    # Only change gzip MTIME; do not change compressed payload or CRC.
                    new=b[:4]+bytes([b[4]^1])+b[5:]; assert len(new)==len(b) and H(new)!=H(b)
                    raw=gzip.decompress(b); assert gzip.decompress(new)==raw
                    s=seg.Segment(root_obj,anchor,65536)
                    for row in raw.splitlines(keepends=True):
                        s.add(row); x=json.loads(row); assert db.execute('select h,b,z from units where i=?',(x['index'],)).fetchone()==(H(row),x['before'],x['after']); counts['canonical_rows']+=1
                    m,anchor=s.finish(); assert m==pending; counts['alternate_gzip_bodies']+=1; pending=None
                    if sample is None:sample={'name':name,'original_sha256':H(b),'alternative_sha256':H(new),'raw_sha256':H(raw),'raw_bytes':len(raw)}
                else:raise ValueError(name)
                data.append(new);newrows.append([name,offset,size,H(new)])
            assert not f.read(1) and pending is None and original.hexdigest()==group['sha256']
        newhead=J(dict(group=g,rows=newrows)); assert len(newhead)==len(header)
        alternative.update(b'ASMPACK1'+struct.pack('>Q',len(newhead))+newhead)
        for b in data:alternative.update(b)
        assert alternative.hexdigest()!=original.hexdigest();counts['distinct_pack_hashes']+=1
        result.append(dict(group=g,original_sha256=original.hexdigest(),alternate_sha256=alternative.hexdigest(),sample=sample))
assert counts==dict(observations=2176,manifests=128,canonical_rows=2176,alternate_gzip_bodies=128,distinct_pack_hashes=8)
assert H(dbp.read_bytes())==before and anchor['index']==2176 and anchor['state']==cat['head']['state'] and anchor['digest']==cat['head']['unit']
print(json.dumps(dict(status='COUNTEREXAMPLE_LOGICAL_IDENTITY_DOES_NOT_UNIQUELY_BIND_GZIP_BYTES',authority_sha256=before,root_sha256=seg.root_anchor(root_obj)['digest'],counts=counts,head=anchor,groups=result,new_machine_advances=0,authority_writes=0,scope='In-memory alternative gzip MTIME and pack hashes; not installed or accepted by the existing pinned pack reader; source originals unchanged; no claim of physical state difference.'),indent=2))
