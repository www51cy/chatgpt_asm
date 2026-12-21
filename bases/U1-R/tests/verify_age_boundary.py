"""Supplemental pre-registered reference regression; not a new trajectory."""
import argparse, collections, gzip, hashlib, json
from pathlib import Path
from verify_world import v, w, parse
PINS = (
    (680001,680008,50050,'330e4881bb51b74ad21b042f164861dd374f102b7a15b307c0d68f0f9e79f181'),
    (718081,718123,46472,'4f48e6b89c88f22a20aa9fac6dbfb07b02b881f42600d7ee2a1c9479f60ce0e0')
)
def run():
    a=argparse.ArgumentParser();a.add_argument('--objects',type=Path,required=True);a.add_argument('--out',type=Path,required=True);args=a.parse_args()
    ct=collections.Counter();details=[];diff=[];objects=[]
    for start,target,size,sha in PINS:
        b=(args.objects/sha).read_bytes();assert len(b)==size and hashlib.sha256(b).hexdigest()==sha
        lines=gzip.decompress(b).splitlines(keepends=True);assert len(lines)==272
        prev=None;pre=None
        for i,line in enumerate(lines,start):
            row=json.loads(line);assert row['index']==i
            post=parse(row,v.original(row));ct['verified_rows']+=1
            if prev:
                assert row['prev']==prev[0] and row['before']==prev[1];ct['chain_exact']+=1
                if row['phase']==3:
                    rows,t,_,__,occ=pre;pred,release=w.age_one(rows,row['slot'],t,occ)
                    ct['age_cases']+=1;ct['age_exact']+=pred==post[0]
                    if pred!=post[0]:diff.append(i)
                    if release:ct['release_cases']+=1;ct['slots_released']+=len(release)
                    if i==target:
                        details.append({'unit':i,'tick':t,'slot':row['slot'],'release':release,'before_status':[r[w.S] for r in rows],'after_status':[r[w.S] for r in post[0]],'exact':pred==post[0],'events':row['events']})
                        assert release and pred==post[0]
            prev=(hashlib.sha256(line).hexdigest(),row['after']);pre=post
        objects.append({'sha256':sha,'size':size,'first_unit':start,'release_unit':target})
    assert len(details)==2
    res={'status':'BOUNDED_REFERENCE_REGRESSION','source_commit':'493d6e8015536c65fffbd2505391e71cd0be3d91','objects':objects,'counts':dict(ct),'actual_release_boundaries':details,'mismatches':diff}
    args.out.write_text(json.dumps(res,indent=2)+'\n');print(json.dumps(res,indent=2))
    assert not diff
if __name__=='__main__':run()
