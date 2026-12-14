"""Zero-step archived profile regression; not a repair of missing §229 checkpoint."""
import json
from run229 import A,load,_decode,new,CoexistingBranchPool,restore_checkpoint,capture_checkpoint

def main():
    cp=load(A/'end.json.gz');s=_decode(cp['payload']['pool_state']);p=new(CoexistingBranchPool,s)
    a=p.profile_record();b=_decode(cp['payload']['profile_record'])
    differences=[[k,a.get(k),b.get(k)] for k in sorted(set(a)|set(b)) if a.get(k)!=b.get(k)]
    assert differences==[['pair_only',False,True]]
    try:restore_checkpoint(p,cp)
    except ValueError as e:assert str(e)=='target profile/configuration does not match checkpoint'
    else:raise AssertionError('expected fresh profile mismatch')
    p.pair_only=s['pair_only'];restore_checkpoint(p,cp)
    assert capture_checkpoint(p,run_id=cp['payload']['run_id'])==cp
    print(json.dumps(dict(profile_differences=differences,exact_recovery_after_profile_adaptation=True,steps=0,actual_229_checkpoint_available=False)))
if __name__=='__main__':main()
