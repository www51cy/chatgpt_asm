"""Matched withdrawal of one actual SEAL-forming gate mutation; no new physics."""
import copy,csv,gzip,hashlib,json,sys
from pathlib import Path
P=Path(__file__).resolve().parent;ROOT=P.parents[2];OLD=P.parent/'production_inheritance';D=OLD/'run108';SRC=D/'105-105-105'
sys.path.insert(0,str(OLD))
from run108 import ns,logs,enc,H,split,read_checkpoint,restore_checkpoint,capture_checkpoint,write_checkpoint,MatureCoveragePool,capture_node_tables,memory_rows_to_matrix
J=json.loads((P/'protocol111.json').read_text());cut=J['early_cut'];late=J['late_cut'];end=J['end'];birth=J['birth_cut'];out=P/'run111'
def main():
    manifest=dict((f,h) for h,f in (l.split(maxsplit=1) for l in (D/'SHA256SUMS').read_text().splitlines()))
    for f in ('105-105-105/start.json','105-105-105/states.jsonl.gz','105-105-105/events.json.gz','105-105-105/end.json'):assert H(D/f)==manifest[f],f
    S=json.loads((P.parent/'read_boundary_coverage/protocol106.json').read_text());spec=S['inputs']['original'];tape=(ROOT/spec['path']).read_text();assert hashlib.sha256(tape.encode()).hexdigest()==spec['sha256']
    for f,h in S['source_sha256'].items():assert H(ROOT/f)==h,f
    mf=ROOT/'bases/U1/G14J_mirror.sha256';assert H(mf)==S['frozen_manifest_sha256']
    for l in mf.read_text().splitlines():
        h,f=l.split(maxsplit=1);assert H(ROOT/'bases/U1/G14J'/f.strip())==h
    rows=dict(map(json.loads,gzip.open(SRC/'states.jsonl.gz','rt')));sealed=json.load(gzip.open(SRC/'events.json.gz'));start=read_checkpoint(SRC/'start.json')
    def fresh(cp):return restore_checkpoint(MatureCoveragePool(S['shared']['seed'],capacity=3,ttl=40000,budget=len(tape),input_law='widened',reference=False,input_tape=tape),cp)
    p=fresh(start);assert capture_checkpoint(p,run_id=start['payload']['run_id'])==start
    assert len(sealed)==23 and set(sealed)==set(logs(p)) and len(rows)==end-birth
    def node(t,u):return next(n for n in rows[t] if n[0]==u)
    gate=[x for x in sealed['generic_writes'] if x['tick']==cut and x['uid']==1 and x['address']==72];assert len(gate)==1 and (gate[0]['old'],gate[0]['new'])==(0,1)
    assert node(cut-1,1)[3][72:74]==[0,1] and node(cut,1)[3][72:74]==[1,1] and node(cut,1)[6]==10
    assert all(v is not None for v in node(late,2)[3]) and not node(late,2)[5] and node(late,1)[3][72]==1
    for k,v in sealed.items():
        for t in (cut,late,end):assert v[:len(split(k,v,t,sealed))]==split(k,v,t,sealed)
    if '--preflight' in sys.argv:
        print(enc(dict(status='PASS',steps=0,ledgers=len(sealed),gate_tick=cut,late_full=True,start_sha256=H(SRC/'start.json'))));return
    out.mkdir(exist_ok=False);issued=done=0;results={}
    (out/'identity.json').write_text(enc(dict(protocol=H(P/'protocol111.json'),runner=H(Path(__file__)),dependencies={f:manifest[f] for f in manifest if f.startswith('105-105-105/')},frozen=H(mf),input=spec['sha256']))+'\n')
    with (out/'attempts.jsonl').open('x') as f:
        def step(p,t,a):
            nonlocal issued,done
            assert issued<J['max_steps'] and any(n.live for n in p.nodes.values());issued+=1;f.write(enc(['attempt',a,t,issued])+'\n');f.flush();p.step(t);done+=1;f.write(enc(['done',a,t,done])+'\n');f.flush()
        base={k:len(v) for k,v in logs(p).items()}
        for t in range(birth+1,cut+1):step(p,t,'prefix');assert ns(p)==rows[t]
        prefix=json.loads(enc({k:v[base[k]:] for k,v in logs(p).items()}));assert all(v==split(k,sealed[k],cut,sealed) for k,v in prefix.items())
        early=capture_checkpoint(p,run_id='111-early');write_checkpoint(out/'early.json',early)
        for a in ('control','early_remove','late_remove'):
            cp=read_checkpoint(out/'late.json') if a=='late_remove' else early;lo=late if a=='late_remove' else cut;rid=cp['payload']['run_id'];p=fresh(cp);assert capture_checkpoint(p,run_id=rid)==cp
            d=out/a;d.mkdir()
            if a!='control':
                assert p.nodes[1].mem[72]==1;p.nodes[1].mem[72]=0
            actual=capture_checkpoint(p,run_id=rid);expected=copy.deepcopy(cp['payload']);n=next(n for n in expected['nodes'] if dict(n['items'])['uid']==1)
            if a!='control':dict(n['items'])['mem']['items'][72]=0
            assert actual['payload']==expected;write_checkpoint(d/'start.json',actual);base={k:len(v) for k,v in logs(p).items()}
            with gzip.open(d/'states.jsonl.gz','wt') as z:
                for t in range(lo+1,end+1):
                    step(p,t,a);row=ns(p);z.write(enc([t,row])+'\n')
                    if a=='control':
                        assert row==rows[t]
                        if t==late:write_checkpoint(out/'late.json',capture_checkpoint(p,run_id='111-late'))
            ev=json.loads(enc({k:v[base[k]:] for k,v in logs(p).items()}));ep=capture_checkpoint(p,run_id=a+'-end');write_checkpoint(d/'end.json',ep)
            with gzip.open(d/'events.json.gz','wt') as z:z.write(enc(ev))
            if a=='control':assert all(v==sealed[k][len(prefix[k]):] for k,v in ev.items())
            mem,_=capture_node_tables(p,run_id=a,tick=end);ids,mat=memory_rows_to_matrix(mem);assert capture_checkpoint(p,run_id=a+'-end')==ep
            c=list(mat[ids.index(2)]);checks=[x for x in ev['copy_checks'] if x['actual_read'] and (x['writer'],x['recipient'])==(1,2)];writes=[x for x in ev['trace'] if x['uid']==1 and x['op']==2 and x['arg']%2==0 and x['child']==2]
            results[a]=dict(fills=[sum(v is not None for v in c[:48]),sum(v is not None for v in c[48:])],live=p.nodes[2].live,checks=len(checks),addresses=len({x['ptr'] for x in checks}),content_writes=len([x for x in writes if x['ptr']<48]),seal=[x['tick'] for x in ev['trace'] if x['uid']==1 and x['op']==4],births=[x[:5] for x in ev['events'] if x[0]=='BIRTH'],carries=len(ev['rule_carries']),coverage=sum(x['kind']=='advance' for x in ev['coverage_events']),address_consumes=sum(x['kind']=='consume' for x in ev['address_events']),end_word=p.nodes[1].mem[72:76],child_program=c[48:])
        assert issued==done==J['max_steps'];f.write(enc(['end',issued,done])+'\n')
    (out/'summary.json').write_text(enc(dict(issued=issued,done=done,arms=results))+'\n');(out/'SHA256SUMS').write_text(''.join(H(f)+'  '+str(f.relative_to(out))+'\n' for f in sorted(out.rglob('*')) if f.is_file()))
    print(enc(dict(issued=issued,done=done,arms=results)))
if __name__=='__main__':main()
