"""Bounded recovery after a real timeout, using the existing §179 legal cut
before any carry. Compare the §180 arm to its complete archived end and all
native/derived ledgers before interpreting the §181 suffix. Not a new full run.
"""
from run181 import *
from checkpoint import _decode,_canonical_bytes
from engineering.candidates.u1_productive_contribution_carry import ProductiveContributionCarryPool
CUT=T.parent/'carry_function_causal/run179/recovered/cut.json.gz'
REC=T/'recovered181'

def prepare_cut():
    cut=load(CUT);s=_decode(verify_checkpoint(cut)['pool_state']);assert cut['sha256']=='f7e25e14e22e90fd16691b58878944573432875b9e3d734749e37cb560398dd8'
    assert cut['payload']['next_tick']==67797 and not s['carry_events']
    sums= CUT.parent.parent/'SHA256SUMS'
    entries={name:sha for sha,name in (r.split(None,1) for r in sums.read_text().splitlines())}
    rel=str(CUT.relative_to(sums.parent));assert entries.get(rel)==H(CUT.read_bytes()) or entries.get(rel.removesuffix('.gz'))==H(gzip.decompress(CUT.read_bytes()))
    old=load(RAW/'events.json.gz');base=load(RAW/'start.json.gz');bs=_decode(verify_checkpoint(base)['pool_state']);assert s['_input_tape']==bs['_input_tape']
    for key in ('feedback_pending','feedback_products','feedback_events'):assert not bs[key]
    p=exact(cut,s,ProductiveContributionCarryPool)
    # Full prefix ledgers from cut vs archived §180, not merely node projection.
    checked=[]
    for k,v in vars(p).items():
        if isinstance(v,list):
            assert enc(v)==enc(old[k][:len(v)]),k;checked.append(k)
    with gzip.open(RAW/'states.jsonl.gz','rt') as f:
        for i in range(67797):last=json.loads(next(f));assert last[0]==i
    assert last[1]==row(p)
    p.__class__=ProductFeedbackConsumerPool;p.feedback_pending={};p.feedback_products={};p.feedback_events=[]
    keep=capture_checkpoint(p,run_id='181-common-180');exact(keep,s,ProductFeedbackConsumerPool)
    p.__class__=RecursiveProductFeedbackPool
    treat=capture_checkpoint(p,run_id='181-common-181');exact(treat,s,RecursiveProductFeedbackPool)
    assert keep['payload']['pool_state']==treat['payload']['pool_state'] and keep['payload']['nodes']==treat['payload']['nodes'] and keep['payload']['rng_state']==treat['payload']['rng_state']
    REC.mkdir(exist_ok=False);gz(REC/'common180.json.gz',_canonical_bytes(keep));gz(REC/'common181.json.gz',_canonical_bytes(treat))
    interrupted=T/'interrupted181';n=0;last=None;err=None
    try:
        with gzip.open(interrupted/'attempts.jsonl.gz','rt') as f:
            for i,l in enumerate(f):
                x=json.loads(l);assert x==(['attempt' if i%2==0 else 'done',i//2]);n+=1;last=x
    except (EOFError,json.JSONDecodeError) as e:err=repr(e)
    protocol=dict(input_commit='ca24b819382b2d58d264336c0c82660a61714b05',cut=cut['sha256'],cut_gzip_sha256=H(CUT.read_bytes()),start=67797,end=68488,budget=1382,arms=['keep','recursive'],prefix_ledger_fields=checked,prefix_ledger_entries=sum(len(s[k]) for k in checked),keep=keep['sha256'],recursive=treat['sha256'],failed_attempt_complete_pairs=n//2,failed_attempt_last=last,failed_attempt_read_error=err,failed_gzip={f.name:H(f.read_bytes()) for f in interrupted.iterdir() if f.is_file()},source=H((ROOT/'engineering/candidates/u1_recursive_product_feedback.py').read_bytes()),runner=H(Path(__file__).read_bytes()),boundary='Recovery from archived §179 cut; no newly executed original-opening prefix. Keep must reproduce archived §180 full terminal, all ledgers and suffix rows. No retuning or further retry.')
    write(REC/'protocol.json',protocol);print(enc(protocol),flush=True)

def arm(name):
    spec=load(REC/'protocol.json');assert spec['runner']==H(Path(__file__).read_bytes());assert spec['source']==H((ROOT/'engineering/candidates/u1_recursive_product_feedback.py').read_bytes())
    if name=='recursive':assert load(REC/'keep/status.json')['control_parity']=='PASS'
    klass=ProductFeedbackConsumerPool if name=='keep' else RecursiveProductFeedbackPool
    start=load(REC/('common180.json.gz' if name=='keep' else 'common181.json.gz'));assert start['sha256']==spec[name]
    s=_decode(verify_checkpoint(start)['pool_state']);p=exact(start,s,klass)
    out=REC/name;out.mkdir(exist_ok=False);attempted=done=peak=0;first=None;diff=None;t0=time.monotonic()
    try:
        with gzip.open(RAW/'states.jsonl.gz','rt') as ref,gzip.open(out/'states.jsonl.gz','wt') as f,gzip.open(out/'attempts.jsonl.gz','wt') as j:
            for _ in range(spec['start']):next(ref)
            for tick in range(spec['start'],spec['end']):
                assert any(n.live for n in p.nodes.values());old=json.loads(next(ref));assert old[0]==tick
                before=len(p.trace)+len(p.flow_events);j.write(enc(['attempt',tick])+'\n');attempted+=1
                p.step(tick);done+=1;j.write(enc(['done',tick])+'\n');a=[tick,row(p)];f.write(enc(a)+'\n')
                if first is None:
                    hits=[r for r in p.feedback_events if r['kind']=='consume' and r['product'].get('recapture')];first=hits[0]['tick'] if hits else None
                if a!=old and diff is None:diff=tick
                assert (name=='recursive' and first is not None) or a==old,('pre-consume or keep divergence',tick)
                peak=max(peak,len(p.trace)+len(p.flow_events)-before);assert peak<=p.capacity and len(p.nodes)<=p.capacity
            assert not ref.read()
        end=capture_checkpoint(p,run_id='180-terminal' if name=='keep' else '181-recovered-terminal');gz(out/'end.json.gz',_canonical_bytes(end));events={k:v for k,v in vars(p).items() if isinstance(v,list)};gz(out/'events.json.gz',_canonical_bytes(events))
        parity=None
        if name=='keep':
            archived=load(RAW/'end.json.gz');assert _canonical_bytes(end)==_canonical_bytes(archived),('full checkpoint parity',end['sha256'],archived['sha256']);assert enc(events)==enc(load(RAW/'events.json.gz'));parity='PASS'
        status=dict(state='COMPLETE',attempted=attempted,done=done,peak_slots=peak,first_recursive_consume=first,first_state_difference=diff,terminal=end['sha256'],control_parity=parity,elapsed_seconds=round(time.monotonic()-t0,3))
    except BaseException as e:
        status=dict(state='FAIL',attempted=attempted,done=done,peak_slots=peak,first_recursive_consume=first,first_state_difference=diff,error=repr(e),traceback=traceback.format_exc());write(out/'status.json',status);raise
    write(out/'status.json',status);print(enc(status),flush=True)

if __name__=='__main__':
    if sys.argv[1]=='prepare':prepare_cut()
    else:arm(sys.argv[1])
