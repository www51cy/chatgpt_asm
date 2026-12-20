"""Independent local check of exact published window receipt and manifests, not all object bytes."""
import argparse,hashlib,json
from pathlib import Path
H=lambda x:hashlib.sha256(x).hexdigest()
def main():
 p=argparse.ArgumentParser();p.add_argument('--prior',type=Path,required=True);p.add_argument('--current',type=Path,required=True);p.add_argument('--receipt',type=Path,required=True);p.add_argument('--zip',type=Path,required=True);p.add_argument('--zip-sha',required=True);p.add_argument('--artifact-id',type=int,required=True);p.add_argument('--out',type=Path,required=True);args=p.parse_args()
 b1=args.prior.read_bytes();b2=args.current.read_bytes();m1=json.loads(b1);m2=json.loads(b2);rec=json.loads(args.receipt.read_bytes())
 h1=H(b1);h2=H(b2);hz=H(args.zip.read_bytes());assert hz==args.zip_sha and h1==m2['previous'] and h2==rec['manifestSHA']
 s1=m1['proof']['seal'];s2=m2['proof']['seal'];assert m2['anchor']==rec['anchor']==m2['proof']['anchor'];assert m1['anchor']==s2['prev']
 assert rec['rawSHA']==m2['proof']['rawSHA'] and rec['first']==m1['units']+1==s2['first']
 assert rec['last']==m2['units']==s2['state']['token']['u']==s2['state']['token']['a']
 assert s1['auth']==s2['auth'] and s1['code']==s2['code'] and s1['state']['identity']==s2['state']['identity'] and s1['state']['root']==s2['state']['root']
 assert s2['state']['globals']['tick_cursor']*17==m2['units']
 assert s2['state']['globals']['phase']==0 and s2['state']['globals']['scratch_zero']
 x={f['path']:f for f in m1['files']};y={f['path']:f for f in m2['files']};assert len(x)==len(m1['files']) and len(y)==len(m2['files']) and x.keys()<=y.keys()
 changed=[k for k,v in x.items() if y[k]!=v];assert changed==['store/authority/ledger.db']
 obj=lambda m:{c for f in m['files'] for c in f['chunks']}
 r=dict(receipt=rec,artifactId=args.artifact_id,artifactSHA256=hz,manifestSHA256=h2,previousManifest=h1,previousAnchor=m1['anchor'],unchangedPriorFiles=len(x)-len(changed),changedPriorFiles=changed,manifestFiles=len(y),uniqueObjects=len(obj(m2)),newObjects=len(obj(m2)-obj(m1)),rawBytes=sum(f['size'] for f in y.values()),token=s2['state']['token'],globals=s2['state']['globals'],boundary='Hosted actual cold restore by frozen driver; local ZIP/receipt/manifest SHA, exact prior entries and root/code/tape/anchor checks. No local full object cold restore or new physical step by verifier.')
 args.out.write_text(json.dumps(r,indent=2)+'\n');print(json.dumps(r))
if __name__=='__main__':main()
