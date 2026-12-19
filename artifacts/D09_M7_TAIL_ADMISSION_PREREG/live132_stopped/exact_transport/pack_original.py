"""Recreate the original DELTA container from exact rebuilt files and original ZIP metadata."""
import hashlib,sys,zipfile
from pathlib import Path
H=lambda b:hashlib.sha256(b).hexdigest()
TARGET='5d1f0c5444c4c142b653912faa60a7602e9ccbb11e7879bc4d148ba62adc13cd'
def pack(evidence,output):
    assert not output.exists() and not output.is_relative_to(evidence)
    files=sorted(str(f.relative_to(evidence)) for f in evidence.rglob('*') if f.is_file() and f.name!='SHA256SUMS')
    assert len(files)==59
    data={n:(evidence/n).read_bytes() for n in files}
    data['SHA256SUMS']=''.join(f'{H(data[n])}  {n}\n' for n in files).encode()
    default=(2026,12,17,1,29,56)
    dates={'check_stopped.py':(2026,12,17,1,29,10),'restore_delta.py':(2026,12,17,1,29,54),'result.json':(2026,12,17,1,29,14),'SHA256SUMS':(2026,12,17,1,30,2)}
    for n in ('logs/approval.json','logs/tick132.stderr','logs/tick132.stdout','logs/tick132.time'):dates[n]=(2026,12,17,1,26,30)
    with zipfile.ZipFile(output,'x') as z:
        for n,b in data.items():
            i=zipfile.ZipInfo(n,dates.get(n,default));i.compress_type=zipfile.ZIP_DEFLATED;i.create_system=3;i.create_version=i.extract_version=20;i.external_attr=25165824 if n=='SHA256SUMS' else 2175008768
            z.writestr(i,b,compress_type=zipfile.ZIP_DEFLATED,compresslevel=6)
    assert output.stat().st_size==1256954 and H(output.read_bytes())==TARGET,'archive byte identity (requires compatible gzip/zlib)'
    with zipfile.ZipFile(output) as z:assert z.testzip() is None and len(z.namelist())==60
    print(TARGET,output.stat().st_size)
if __name__=='__main__':pack(*(Path(x).resolve() for x in sys.argv[1:]))
