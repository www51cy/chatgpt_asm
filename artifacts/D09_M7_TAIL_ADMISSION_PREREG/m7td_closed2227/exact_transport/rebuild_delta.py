"""Recover the original CLOSED2227 DELTA bytes from D's audited stopped131.
No machine execution, no SQL writes, no reference generation. Python stdlib.
Usage: python rebuild_delta.py <exact_stopped131> <stopped131_evidence> <new_output_dir>
This script lives in m7td_closed2227/exact_transport; its parent contains the
already published closure files. Output directory must not exist.
"""
import gzip, hashlib, json, struct, sys, zipfile, zlib
from pathlib import Path
H=lambda b:hashlib.sha256(b).hexdigest()
INV='5bdb12d29ba0c933a4742d265864889c78b42b82833df7641484ecbae4f6b82d'
DB='integrated/authority/ledger.db'
SEG='integrated/writer/segments/000000002211-000000002227'
OLD='2e4f78822822e37e8bf4d5972d4fb70d4e141cc4a1f332bfccc3db528267ecab'
NEW='ceeae690172d8006eaa3fa2553769b9686e4606a9b127a966848bc46fb88feee'
ZIP='03eee8f404744dbfa0824f1458c9ebe3405035a2f051c09d7c9185ed29564f49'
def need(b,s):
    if not b:raise ValueError(s)
def inventory(p):return {str(f.relative_to(p)):H(f.read_bytes()) for f in p.rglob('*') if f.is_file()}
def dirs(p):return sorted(str(f.relative_to(p)) for f in p.rglob('*') if f.is_dir())
def gz(b):
    x=gzip.compress(b,compresslevel=9,mtime=0)
    return x[:9]+b'\xff'+x[10:]
def main(source,evidence,out):
    here=Path(__file__).resolve().parent; parent=here.parent
    need(not out.exists() and not out.is_relative_to(source) and not source.is_relative_to(out),'fresh distinct output')
    raw=(evidence/'inventory.json').read_bytes();need(H(raw)==INV,'old inventory identity')
    idx=json.loads(raw);old=idx['files'];olddirs=idx['dirs']
    need(len(old)==2325 and inventory(source)==old and dirs(source)==olddirs,'old source identity')
    db=bytearray((source/DB).read_bytes());need(len(db)==3756032 and H(db)==OLD,'old DB identity')
    patch=(here/'ledger_xor.zlib').read_bytes();need(H(patch)=='104ce0e66b700383f247104601b4845a7a3da5e3895e31df544a87a7719f97ef','patch identity')
    x=zlib.decompress(patch);need(len(x)==7*4100,'patch length')
    pages=[]
    for j in range(0,len(x),4100):
        i=struct.unpack('>I',x[j:j+4])[0];pages.append(i)
        for k,v in enumerate(x[j+4:j+4100]):db[i*4096+k]^=v
    need(pages==[0,1,42,785,889,911,916] and H(db)==NEW,'new DB identity')
    rawseg=b''.join((source/f'plain/{i:012d}.unit').read_bytes() for i in range(2211,2228))
    need(len(rawseg)==28748 and H(rawseg)=='7cf3778964503437e8b5eec2f600d50973a5b967f8ba9eec655e16069aea0361','segment identity')
    manifest=(here/'ORIGINAL_SHA256SUMS').read_bytes();need(H(manifest)=='faed4eb56cad02ab41508e43b16b1a7526de127acdef1ecbe3f6cf743ffa762a','manifest identity')
    expected=dict((n,h) for h,n in (line.split('  ',1) for line in manifest.decode().splitlines()))
    files={n:(parent/n).read_bytes() for n in ('RAW_SHA256SUMS','README.md','logs/approval.json','restore_closed.py','verify_closed.py','verified.json','delta/'+SEG+'.json.gz','delta/recovery_operations.jsonl.gz')}
    files.update({'delta/'+DB+'.gz':gz(db),'delta/'+SEG+'.jsonl.gz.gz':gz(gz(rawseg)), 'delta/recovery_result.json.gz':(here/'recovery_result.json.gz').read_bytes(),'logs/close.time':(here/'close.time').read_bytes(),'logs/checked.json':(evidence/'result.json').read_bytes(),'logs/close.stdout':b'','logs/close.stderr':b''})
    changes={n:H(gzip.decompress(files['delta/'+n+'.gz'])) for h,n in (line.split('  ',1) for line in files['RAW_SHA256SUMS'].decode().splitlines())}
    need(all(changes[n]==h for h,n in (line.split('  ',1) for line in files['RAW_SHA256SUMS'].decode().splitlines())),'five original identities')
    removed=[f'integrated/writer/units/{i:012d}.unit' for i in range(2211,2228)]
    added_dirs=['integrated/writer/preserved-m3-active-3hvxow9k'];removed_dirs=['integrated/writer/m3-active-3hvxow9k']
    final={k:v for k,v in old.items() if k not in removed};final.update(changes)
    fi=dict(added_dirs=added_dirs,changed=sorted(changes),dirs=sorted((set(olddirs)-set(removed_dirs))|set(added_dirs)),files=final,removed=removed,removed_dirs=removed_dirs,source=old,source_dirs=olddirs)
    need(len(final)==2312,'final file count');files['inventory.json']=(json.dumps(fi,sort_keys=True,indent=2)+'\n').encode()
    need(set(files)==set(expected) and all(H(files[n])==h for n,h in expected.items()),'all original DELTA members')
    files['SHA256SUMS']=manifest
    out.mkdir();payload=out/'payload';payload.mkdir()
    for n,b in files.items():
        f=payload/n;f.parent.mkdir(parents=True,exist_ok=True);f.write_bytes(b)
    special={'inventory.json':(0,32,22),'restore_closed.py':(0,32,20),'verified.json':(0,31,52),'verify_closed.py':(0,31,48),'SHA256SUMS':(0,33,22)}
    q=out/'ASM_M7_TD_CLOSED2227_DELTA.zip'
    with zipfile.ZipFile(q,'w',compression=zipfile.ZIP_DEFLATED,compresslevel=6) as z:
        for n in [*sorted(expected),'SHA256SUMS']:
            zi=zipfile.ZipInfo(n,(2026,12,17,*special.get(n,(0,32,24))));zi.compress_type=8;zi.create_system=3;zi.external_attr=25165824 if n=='SHA256SUMS' else 2175008768
            z.writestr(zi,files[n],compress_type=8,compresslevel=6)
    need(q.stat().st_size==966087 and H(q.read_bytes())==ZIP,'ZIP compression/identity (member bytes already verified)')
    need(inventory(source)==old and dirs(source)==olddirs,'source unchanged')
    print(json.dumps(dict(status='EXACT_ORIGINAL_DELTA_REBUILT',members_verified=len(expected),raw_verified=len(changes),pages=pages,source_files=len(old),final_files=len(final),zip_bytes=q.stat().st_size,zip_sha256=ZIP,source_unchanged=True,new_advances=0,new_authority_transactions=0),sort_keys=True,indent=2))
if __name__=='__main__':main(*(Path(x).resolve() for x in sys.argv[1:]))
