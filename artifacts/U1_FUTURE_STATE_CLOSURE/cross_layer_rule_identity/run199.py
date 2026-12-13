"""One fixed cut: test cross-layer identity of two native-equivalent words.
Not natural evolution, not a change to the physical law. Archived control reused.
"""
import csv,gzip,json,sys,time
from pathlib import Path
T=Path(__file__).resolve().parent; F=T.parent; ROOT=T.parents[2]
sys.path.insert(0,str(F/'recursive_product_feedback'))
import run181 as r
from engineering.candidates.u1_product_feedback_consumer import ProductFeedbackConsumerPool as Base
from asm_core._bootstrap.isa import decode_code, PROGRAM_BASE
A=F/'environment_certificate_causal/run191'; B=F/'inherited_condition_formation'; W=F/'content_condition_language/word198_partial.csv'; O=T/'run199'
HEAD='1a3e943d22356be98c8567c1b620d20812465c69'

def check(path,only=None):
    n=0
    for line in (path/'SHA256SUMS').read_text().splitlines():
        digest,name=line.split(None,1)
        if only is not None and name not in only:continue
        f=path/name; data=f.read_bytes() if f.exists() else gzip.decompress((path/(name+'.gz')).read_bytes())
        assert r.H(data)==digest,name;n+=1
    return n

def refs():
    for i in range(2):
        with gzip.open(A/f'seg{i:02d}/states.jsonl.gz','rt') as f:
            for line in f:yield json.loads(line)

def restore(cp):return r.exact(cp,r._decode(r.verify_checkpoint(cp)['pool_state']),Base)

def prepare():
    assert check(A)==10 and check(B/'run197',{'common.json'})==1
    v=r.load(B/'verified197.json'); c=r.load(B/'run197/common.json.gz'); assert c['sha256']==v['common_sha256']; p=restore(c)
    t=p._next_tick; ref=r.load(A/'events.json.gz'); contract,=[x for x in ref['production_role_events'] if x['kind']=='contract' and x['tick']==t]
    uid,child=contract['pair']; pc=contract['roles']['write'][1]; base=PROGRAM_BASE+4*pc
    n=p.nodes[uid]; assert n.live and p.nodes[child].parent==uid and not p.nodes[child].live and tuple(contract['pair']) not in p.production_contracts
    old=n.mem[base:base+4]; word=list(csv.DictReader(W.open()))[-1]; new=json.loads(word['observed_word']); assert old[:2]==new[:2] and old!=new
    op0,a0=decode_code(old);op1,a1=decode_code(new);assert op0==op1==2 and a0%2==a1%2==0
    assert all(dict(contract['cells'])[base+i]==old[i] for i in range(4))
    assert r.row(p)==next(rows for tick,rows in refs() if tick==t-1)
    checked=[]
    for k,vv in ref.items():
        seq=getattr(p,k,None)
        if isinstance(seq,list):
            assert json.loads(r.enc(seq))==vv[:len(seq)],k;checked.append(k)
    n.mem[base:base+4]=new
    start=r.capture_checkpoint(p,run_id='199-equivalent-word'); cp=start['payload']; orig=c['payload']
    assert all(cp[k]==orig[k] for k in cp if k not in ('run_id','nodes'))
    x=[r._decode(z) for z in orig['nodes']]; y=[r._decode(z) for z in cp['nodes']]
    edits=[]
    for a,b in zip(x,y):
        assert all(a[k]==b[k] for k in a if k!='mem')
        edits += [[a['uid'],i,u,v] for i,(u,v) in enumerate(zip(a['mem'],b['mem'])) if u!=v]
    assert edits==[[uid,base+i,u,v] for i,(u,v) in enumerate(zip(old,new)) if u!=v]
    spec=dict(section=199,input_commit=HEAD,runner_sha256=r.H(Path(__file__).read_bytes()),start=t,end_exclusive=68488,steps=68488-t,common=c['sha256'],intervention=start['sha256'],tape=cp['input_tape_sha256'],pair=contract['pair'],writer_pc=pc,base=base,old_word=old,new_word=new,old_decode=[op0,a0],new_decode=[op1,a1],edits=edits,control_raw=10,common_raw=1,matched_ledger_prefixes=checked,word198_sha256=r.H(W.read_bytes()),evidence197_sha256=r.H((B/'verified197.json').read_bytes()),stop='one fixed suffix; no retuning, no re-run or extension',criterion='test whether same normalized WRITE representation changes actual contract, writes, births or later production; not autonomous content change')
    return start,spec

def run():
    spec=r.load(T/'protocol199.json'); assert spec['runner_sha256']==r.H(Path(__file__).read_bytes())
    start=r.load(T/'start199.json.gz'); assert start['sha256']==spec['intervention']; p=restore(start); t=spec['start']; end=spec['end_exclusive']; O.mkdir()
    r.gz(O/'start.json.gz',r._canonical_bytes(start)); n=0;peak=0;resident=0;first=None;first_other=None;diff=0; tm=time.monotonic()
    with gzip.open(O/'attempts.jsonl.gz','wt') as log,gzip.open(O/'states.jsonl.gz','wt') as states:
        for tick,old in refs():
            if tick<t:continue
            assert tick==p._next_tick and tick<end
            off=len(p.trace)+len(p.flow_events);log.write(r.enc(['attempt',tick])+'\n');p.step(tick);log.write(r.enc(['done',tick])+'\n');n+=1
            now=r.row(p);states.write(r.enc([tick,now])+'\n');peak=max(peak,len(p.trace)+len(p.flow_events)-off);resident=max(resident,len(now));assert max(peak,resident)<=p.capacity
            if now!=old:
                diff+=1
                if first is None:first=tick
            a=json.loads(r.enc(old));b=json.loads(r.enc(now)); aa={z[0]:z for z in a};bb={z[0]:z for z in b}
            for uid,addr,_,_ in spec['edits']:
                if uid in aa and uid in bb:aa[uid][3][addr]=bb[uid][3][addr]
            if a!=b and first_other is None:first_other=tick
            if n%1024==0:print('done',n,flush=True)
    assert n==spec['steps'] and p._next_tick==end
    ev={k:v for k,v in vars(p).items() if isinstance(v,list)};r.gz(O/'events.json.gz',r._canonical_bytes(ev))
    cp=r.capture_checkpoint(p,run_id='199-terminal');r.gz(O/'end.json.gz',r._canonical_bytes(cp))
    status=dict(steps=n,peak_slots=peak,peak_resident=resident,first_node_difference=first,first_noninjected_node_difference=first_other,different_node_ticks=diff,end=cp['sha256'],start=start['sha256'],births=[x[:5] for x in p.events if x[0]=='BIRTH'],elapsed_seconds=round(time.monotonic()-tm,3));r.write(O/'status.json',status)
    (O/'SHA256SUMS').write_text(''.join(f'{r.H(gzip.decompress(x.read_bytes()) if x.suffix==".gz" else x.read_bytes())}  {x.name[:-3] if x.suffix==".gz" else x.name}\n' for x in sorted(O.iterdir())))
    print(r.enc(status),flush=True)

if __name__=='__main__':
    assert __debug__
    if sys.argv[1:]==['--prepare']:
        c,s=prepare();r.write(T/'protocol199.json',s);r.gz(T/'start199.json.gz',r._canonical_bytes(c));print(r.enc(s),flush=True)
    else:run()
