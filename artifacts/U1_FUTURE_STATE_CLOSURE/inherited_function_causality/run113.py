"""One fixed withdrawal of inherited control material in the live-child continuation."""
import copy,csv,gzip,hashlib,json,sys
from pathlib import Path
P=Path(__file__).resolve().parent;ROOT=P.parents[2];OLD=P.parent/'inherited_execution';D=OLD/'run112';O=P/'run113'
for x in (ROOT,ROOT/'bases/U1/G14J/source',ROOT/'engineering/interfaces'):sys.path.insert(0,str(x))
from engineering.candidates.u1_allocation_refusal import AllocationRefusalPool as Pool
from asm_core._bootstrap.node import Node
from checkpoint import read_checkpoint,restore_checkpoint,capture_checkpoint,write_checkpoint
from state_matrix import capture_node_tables,memory_rows_to_matrix
J=json.loads((P/'protocol113.json').read_text());cut=J['cut'];end=J['end']
H=lambda f:hashlib.sha256(f.read_bytes()).hexdigest()
enc=lambda x:json.dumps(x,sort_keys=True,separators=(',',':'),ensure_ascii=False)
def ns(p):return [[getattr(n,k) for k in Node.__slots__] for _,n in sorted(p.nodes.items())]
def logs(p):return {k:v for k,v in vars(p).items() if isinstance(v,list)}
def prefix(k,v,e):
    if k=='seal_band':
        born={x[3]:x[1] for x in e['events'] if x[0]=='BIRTH'}
        assert all(len(x)==2 and type(x[1]) is bool and x[0] in born for x in v)
        return [x for x in v if born[x[0]]<=end]
    return [x for x in v if (x['tick'] if isinstance(x,dict) else x[1] if isinstance(x[0],str) else x[0])<=end]
def prepare():
    manifest=dict((f,h) for h,f in (l.split(maxsplit=1) for l in (D/'SHA256SUMS').read_text().splitlines()))
    assert manifest['start.json']=='d1fe750ad62c8295177e106e7cc9c4d8314756f14951a8c8a9a5347f37d33314'
    for f,h in manifest.items():assert H(D/f)==h,f
    S=json.loads((P.parent/'mature_coverage/protocol105.json').read_text());Q=json.loads((OLD/'protocol112.json').read_text())
    for f,h in Q['source_sha256'].items():assert H(ROOT/f)==h,f
    mf=ROOT/'bases/U1/G14J_mirror.sha256';assert H(mf)==S['frozen_manifest_sha256']
    for l in mf.read_text().splitlines():
        h,f=l.split(maxsplit=1);assert H(ROOT/'bases/U1/G14J'/f.strip())==h,f
    spec=S['inputs']['original'];tape=(ROOT/spec['path']).read_text();assert hashlib.sha256(tape.encode()).hexdigest()==spec['sha256']
    def fresh(cp):return restore_checkpoint(Pool(S['shared']['seed'],capacity=3,ttl=40000,budget=len(tape),input_law='widened',reference=False,input_tape=tape),cp)
    cp=read_checkpoint(D/'start.json');p=fresh(cp);assert capture_checkpoint(p,run_id=cp['payload']['run_id'])==cp and p._next_tick==cut+1
    assert p.nodes[2].mem[72:76]==[1,1,1,1] and p.nodes[2].live
    old=json.load(gzip.open(D/'events.json.gz'));rows={t:n for t,n in map(json.loads,gzip.open(D/'states.jsonl.gz','rt')) if t<=end};assert len(rows)==end-cut and set(old)==set(logs(p))
    sealed={k:prefix(k,v,old) for k,v in old.items()}
    for k,v in sealed.items():assert old[k][:len(v)]==v,k
    return fresh,cp,rows,sealed,manifest
def arm_start(fresh,cp,a):
    p=fresh(cp);rid=cp['payload']['run_id'];assert capture_checkpoint(p,run_id=rid)==cp
    expected=copy.deepcopy(cp['payload'])
    if a=='remove':
        p.nodes[2].mem[72]=0;dict(next(x for x in expected['nodes'] if dict(x['items'])['uid']==2)['items'])['mem']['items'][72]=0
    start=capture_checkpoint(p,run_id=rid);assert start['payload']==expected
    m,_=capture_node_tables(p,run_id=a,tick=cut);ids,mat=memory_rows_to_matrix(m);assert list(mat[ids.index(2)])==p.nodes[2].mem and capture_checkpoint(p,run_id=rid)==start
    return p,start
def main():
    fresh,cp,rows,sealed,manifest=prepare()
    if '--preflight' in sys.argv:
        for a in ('control','remove'):arm_start(fresh,cp,a)
        print(enc(dict(status='PASS',steps=0,ledgers=len(sealed),start_sha256=manifest['start.json'])));return
    O.mkdir(exist_ok=False);issued=done=0
    (O/'identity.json').write_text(enc(dict(protocol=H(P/'protocol113.json'),runner=H(Path(__file__)),dependencies=manifest))+'\n')
    with (O/'attempts.jsonl').open('x') as ledger:
        for a in ('control','remove'):
            p,start=arm_start(fresh,cp,a);d=O/a;d.mkdir();write_checkpoint(d/'start.json',start);off={k:len(v) for k,v in logs(p).items()}
            with gzip.open(d/'states.jsonl.gz','wt') as z:
                for t in range(cut+1,end+1):
                    assert any(n.live for n in p.nodes.values()) and issued<J['max_steps'];issued+=1;ledger.write(enc(['attempt',a,t,issued])+'\n');ledger.flush();p.step(t);done+=1;ledger.write(enc(['done',a,t,done])+'\n');ledger.flush();row=ns(p);z.write(enc([t,row])+'\n')
                    if a=='control':assert row==rows[t],t
            ev=json.loads(enc({k:v[off[k]:] for k,v in logs(p).items()}));ep=capture_checkpoint(p,run_id=a+'-end');write_checkpoint(d/'end.json',ep)
            with gzip.open(d/'events.json.gz','wt') as z:z.write(enc(ev))
            if a=='control':
                for k,v in ev.items():assert v==sealed[k],k
            m,_=capture_node_tables(p,run_id=a,tick=end);ids,mat=memory_rows_to_matrix(m);assert capture_checkpoint(p,run_id=a+'-end')==ep and [list(v) for v in mat]==[x[3] for x in ns(p)]
        assert issued==done==J['max_steps'];ledger.write(enc(['end',issued,done])+'\n')
    (O/'SHA256SUMS').write_text(''.join(H(f)+'  '+str(f.relative_to(O))+'\n' for f in sorted(O.rglob('*')) if f.is_file()))
    print(enc(dict(issued=issued,done=done)))
if __name__=='__main__':main()
