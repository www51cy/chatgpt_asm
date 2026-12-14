"""Export deterministic evidence tables and hash complete/truncated raw separately."""
import csv, gzip, hashlib, json
from pathlib import Path
T=Path(__file__).resolve().parent;O=T/'run230';H=lambda b:hashlib.sha256(b).hexdigest()

def main():
    raw=[];logical=[];interrupted=[]
    for p in sorted(O.rglob('*')):
        if not p.is_file() or p.name in ('SHA256SUMS','INTERRUPTED_SHA256SUMS'):continue
        n=str(p.relative_to(O));b=p.read_bytes();r=dict(path=n,size=len(b),sha256=H(b),gitBlob=hashlib.sha1(f'blob {len(b)}\0'.encode()+b).hexdigest())
        if n.startswith('seg49152_57344/'):
            r['status']='INTERRUPTED_GZIP';interrupted.append(f'{H(b)}  {n}\n')
        else:
            d=gzip.decompress(b) if p.suffix=='.gz' else b
            r.update(status='SEALED',logical_sha256=H(d),logical_size=len(d));logical.append(f"{H(d)}  {n[:-3] if p.suffix=='.gz' else n}\n")
        raw.append(r)
    assert len(logical)==25 and len(interrupted)==2
    (O/'SHA256SUMS').write_text(''.join(logical));(O/'INTERRUPTED_SHA256SUMS').write_text(''.join(interrupted));(T/'raw_identities230.json').write_text(json.dumps(raw,indent=2)+'\n')
    z=json.loads((T/'verified230.json').read_text())
    with (T/'births230.csv').open('w',newline='') as f:
        w=csv.writer(f,lineterminator='\n');w.writerow(['arm','tick','parent','child','generation'])
        for arm in ['control','candidate']:w.writerows([[arm,*x[1:]] for x in z[arm+'_births']])
    with (T/'segments230.csv').open('w',newline='') as f:
        w=csv.DictWriter(f,fieldnames=list(z['segments'][0]),lineterminator='\n');w.writeheader();w.writerows(z['segments'])
    with (T/'routes230.csv').open('w',newline='') as f:
        w=csv.writer(f,lineterminator='\n');w.writerow(['route_tick','donor','receiver','capture_tick','read_tick','read_ptr','read_value','addresses','before','after']);w.writerows([[x['route_tick'],*x['pair'],x['capture_tick'],x['source_read']['tick'],x['source_read']['ptr'],x['source_read']['value'],json.dumps(x['addresses']),json.dumps(x['before']),json.dumps(x['after'])] for x in z['route_links']])
if __name__=='__main__':main()
