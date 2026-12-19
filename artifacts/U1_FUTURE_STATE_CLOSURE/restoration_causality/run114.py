"""Finite intervention at two actual live-parent write boundaries; no new candidate law."""
import csv,gzip,hashlib,json,sys
from pathlib import Path
P=Path(__file__).resolve().parent;ROOT=P.parents[2];OLD=P.parent/'inherited_function_causality';D=OLD/'run113';O=P/'run114'
for x in (ROOT,ROOT/'bases/U1/G14J/source',ROOT/'engineering/interfaces'):sys.path.insert(0,str(x))
from engineering.candidates.u1_allocation_refusal import AllocationRefusalPool as Pool
from asm_core._bootstrap.node import Node
from checkpoint import read_checkpoint,restore_checkpoint,capture_checkpoint,write_checkpoint
from state_matrix import capture_node_tables,memory_rows_to_matrix
J=json.loads((P/'protocol114.json').read_text());cut=J['cut'];end=J['end'];targets=J['events']
H=lambda f:hashlib.sha256(f.read_bytes()).hexdigest()
enc=lambda x:json.dumps(x,sort_keys=True,separators=(',',':'),ensure_ascii=False)
def ns(p):return [[getattr(n,k) for k in Node.__slots__] for _,n in sorted(p.nodes.items())]
def logs(p):return {k:v for k,v in vars(p).items() if isinstance(v,list)}
def prefix(k,v,e,t):
    if k=='seal_band':
        born={x[3]:x[1] for x in e['events'] if x[0]=='BIRTH'};return [x for x in v if born[x[0]]<=t]
    return [x for x in v if (x['tick'] if isinstance(x,dict) else x[1] if isinstance(x[0],str) else x[0])<=t]
def prepare():
    manifest=dict((f,h) for h,f in (l.split(maxsplit=1) for l in (D/'SHA256SUMS').read_text().splitlines()))
    for f in ('remove/start.json','remove/events.json.gz','remove/states.jsonl.gz'):assert H(D/f)==manifest[f]
    S=json.loads((P.parent/'mature_coverage/protocol105.json').read_text());Q=json.loads((P.parent/'inherited_execution/protocol112.json').read_text())
    for f,h in Q['source_sha256'].items():assert H(ROOT/f)==h,f
    mf=ROOT/'bases/U1/G14J_mirror.sha256';assert H(mf)==S['frozen_manifest_sha256']
    for l in mf.read_text().splitlines():
        h,f=l.split(maxsplit=1);assert H(ROOT/'bases/U1/G14J'/f.strip())==h,f
    spec=S['inputs']['original'];tape=(ROOT/spec['path']).read_text();assert hashlib.sha256(tape.encode()).hexdigest()==spec['sha256']
    def fresh(cp):return restore_checkpoint(Pool(S['shared']['seed'],capacity=3,ttl=40000,budget=len(tape),input_law='widened',reference=False,input_tape=tape),cp)
    cp=read_checkpoint(D/'remove/start.json');p=fresh(cp);assert capture_checkpoint(p,run_id=cp['payload']['run_id'])==cp and p._next_tick==J['start']+1
    rows=dict(map(json.loads,gzip.open(D/'remove/states.jsonl.gz','rt')));e=json.load(gzip.open(D/'remove/events.json.gz'));assert set(e)==set(logs(p)) and len(e)==24
    writes=[x for x in e['provenance'] if x['writer']==1 and x['recipient']==2 and x['ptr']==72]
    assert [x['tick'] for x in writes]==targets and all(x['new']==1 for x in writes)
    for t in targets:
        tr=[x for x in e['trace'] if x['tick']==t];assert next(i for i,x in enumerate(tr) if (x['uid'],x['op'],x['ptr'])==(1,2,72))<next(i for i,x in enumerate(tr) if x['uid']==2)
    return fresh,cp,rows,e,manifest

def main():
    fresh,cp,rows,sealed,manifest=prepare()
    if '--preflight' in sys.argv:
        print(enc(dict(status='PASS',steps=0,ledgers=len(sealed),events=targets)));return
    O.mkdir(exist_ok=False);issued=done=0
    (O/'identity.json').write_text(enc(dict(protocol=H(P/'protocol114.json'),runner=H(Path(__file__)),dependencies={f:h for f,h in manifest.items() if f in ('remove/start.json','remove/events.json.gz','remove/states.jsonl.gz')}))+'\n')
    with (O/'attempts.jsonl').open('x') as ledger:
        def step(p,t,a):
            nonlocal issued,done
            assert issued<J['max_steps'] and any(n.live for n in p.nodes.values());issued+=1;ledger.write(enc(['attempt',a,t,issued])+'\n');ledger.flush();p.step(t);done+=1;ledger.write(enc(['done',a,t,done])+'\n');ledger.flush()
        p=fresh(cp);base={k:len(v) for k,v in logs(p).items()}
        for t in range(J['start']+1,cut+1):step(p,t,'prefix');assert ns(p)==rows[t]
        pre=json.loads(enc({k:v[base[k]:] for k,v in logs(p).items()}));assert all(v==prefix(k,sealed[k],sealed,cut) for k,v in pre.items())
        common=capture_checkpoint(p,run_id='114-cut');write_checkpoint(O/'cut.json',common)
        native=Pool._instr_loop
        for a in ('control','suppress'):
            p=fresh(common);assert capture_checkpoint(p,run_id='114-cut')==common;d=O/a;d.mkdir();off={k:len(v) for k,v in logs(p).items()};receipts=[]
            def wrapped(self,t,order):
                def slots():
                    for uid in order:
                        if t in targets and uid==1:
                            c=self.nodes[2];old=c.mem[72];b=len(self.copy_checks);v=len(self.provenance);tr=len(self.trace)
                            yield uid
                            assert c.live and self.nodes[2] is c and self.nodes[1].child==2 and c.parent==1
                            z=[x for x in self.copy_checks[b:] if x['actual_read'] and (x['writer'],x['recipient'],x['ptr'])==(1,2,72)]
                            w=[x for x in self.provenance[v:] if (x['writer'],x['recipient'],x['ptr'])==(1,2,72)]
                            assert len(z)==len(w)==1 and w[0]['old']==old and w[0]['new']==c.mem[72]==1 and not any(x['uid']==2 for x in self.trace[tr:])
                            if a=='suppress':assert old==0;c.mem[72]=old
                            receipt=dict(tick=t,old=old,native=1,retained=c.mem[72],source=z[0]['source'],child_pc=c.pc,intervention=a=='suppress');receipts.append(receipt);f.write(enc(receipt)+'\n');f.flush()
                        else:yield uid
                native(self,t,slots())
            try:
                Pool._instr_loop=wrapped
                with gzip.open(d/'states.jsonl.gz','wt') as z,(d/'receipts.jsonl').open('x') as f:
                    for t in range(cut+1,end+1):
                        step(p,t,a);row=ns(p);z.write(enc([t,row])+'\n')
                        if a=='control':assert row==rows[t],t
                assert [x['tick'] for x in receipts]==targets
            finally:Pool._instr_loop=native
            ev=json.loads(enc({k:v[off[k]:] for k,v in logs(p).items()}));ep=capture_checkpoint(p,run_id=a+'-end');write_checkpoint(d/'end.json',ep)
            with gzip.open(d/'events.json.gz','wt') as z:z.write(enc(ev))
            if a=='control':assert all(v==sealed[k][len(pre[k]):] for k,v in ev.items())
            m,_=capture_node_tables(p,run_id=a,tick=end);ids,mat=memory_rows_to_matrix(m);assert capture_checkpoint(p,run_id=a+'-end')==ep and [list(v) for v in mat]==[x[3] for x in ns(p)]
        assert issued==done==J['max_steps'];ledger.write(enc(['end',issued,done])+'\n')
    (O/'SHA256SUMS').write_text(''.join(H(f)+'  '+str(f.relative_to(O))+'\n' for f in sorted(O.rglob('*')) if f.is_file()))
    print(enc(dict(issued=issued,done=done)))
if __name__=='__main__':main()
