"""One real §108 counterfactual cut, native vs rule initialization; no natural run."""
import collections,copy,gzip,json,sys
from pathlib import Path
from run108 import P,ROOT,ns,logs,enc,H,split,read_checkpoint,restore_checkpoint,capture_checkpoint,write_checkpoint,ReadBoundaryCoveragePool
from engineering.candidates.u1_rule_initialization import RuleInitializationPool
from state_matrix import capture_node_tables,memory_rows_to_matrix
J=json.loads((P/'protocol110.json').read_text());D=P/'run108';src=D/J['source_arm'];out=P/'run110';cut=J['common_cut'];end=J['end']
def main():
    for l in (D/'SHA256SUMS').read_text().splitlines():
        h,f=l.split(maxsplit=1);assert H(D/f)==h,f
    S=json.loads((P.parent/'read_boundary_coverage/protocol106.json').read_text());spec=S['inputs']['original'];tape=(ROOT/spec['path']).read_text();import hashlib
    assert hashlib.sha256(tape.encode()).hexdigest()==spec['sha256']
    for f,h in S['source_sha256'].items():assert H(ROOT/f)==h,f
    mf=ROOT/'bases/U1/G14J_mirror.sha256';assert H(mf)==S['frozen_manifest_sha256']
    for l in mf.read_text().splitlines():
        h,f=l.split(maxsplit=1);assert H(ROOT/'bases/U1/G14J'/f.strip())==h
    expected=dict(map(json.loads,gzip.open(src/'states.jsonl.gz','rt')));sealed=json.load(gzip.open(src/'events.json.gz'));start=read_checkpoint(src/'start.json')
    def fresh(cls=ReadBoundaryCoveragePool):return cls(S['shared']['seed'],capacity=3,ttl=40000,budget=len(tape),input_law='widened',reference=False,input_tape=tape)
    p=restore_checkpoint(fresh(),start);assert capture_checkpoint(p,run_id=start['payload']['run_id'])==start
    def migrate(p,pre):
        # Explicit candidate migration, not cross-class checkpoint restore.
        q=fresh(RuleInitializationPool);q.__dict__.clear();q.__dict__.update(p.__dict__);q.rule_initializations=[];p=q
        migrated=capture_checkpoint(p,run_id=pre['payload']['run_id']);v=copy.deepcopy(migrated['payload']);old=pre['payload'];v['pool_state']['items']=[x for x in v['pool_state']['items'] if x[0]!='rule_initializations']
        for k in ('pool_class','pool_mro','profile_record'):v[k]=old[k]
        assert v==old
        return p
    identity=dict(protocol=H(P/'protocol110.json'),runner=H(Path(__file__)),candidate=H(ROOT/'engineering/candidates/u1_rule_initialization.py'),dependency=H(D/'SHA256SUMS'))
    if '--preflight' in sys.argv:
        q=migrate(p,start);c=capture_checkpoint(q,run_id='110-preflight');r=restore_checkpoint(fresh(RuleInitializationPool),c);assert capture_checkpoint(r,run_id='110-preflight')==c
        assert len(expected)==917 and set(sealed)==set(logs(restore_checkpoint(fresh(),start))) and len(sealed)==23
        for k,v in sealed.items():assert v[:len(split(k,v,cut,sealed))]==split(k,v,cut,sealed)
        print(enc(dict(status='PASS',steps=0,identity=identity,migration_exact=True,candidate_checkpoint_roundtrip=True,ledgers=len(sealed))));return
    offset={k:len(v) for k,v in logs(p).items()};out.mkdir(exist_ok=False);issued=done=0;res={}
    (out/'identity.json').write_text(enc(identity)+'\n')
    with (out/'attempts.jsonl').open('x') as f:
        def step(p,t,a):
            nonlocal issued,done
            assert issued<J['max_steps'] and any(n.live for n in p.nodes.values());issued+=1;f.write(enc(['attempt',a,t,issued])+'\n');f.flush();p.step(t);done+=1;f.write(enc(['done',a,t,done])+'\n');f.flush()
        for t in range(J['birth_cut']+1,cut+1):step(p,t,'prefix');assert ns(p)==expected[t]
        pre=capture_checkpoint(p,run_id='110-cut');write_checkpoint(out/'pre.json',pre)
        prefix=json.loads(enc({k:v[offset[k]:] for k,v in logs(p).items()}));assert all(v==split(k,sealed[k],cut,sealed) for k,v in prefix.items());offset={k:len(v) for k,v in logs(p).items()}
        for a in ('control','init'):
            d=out/a;d.mkdir();p=restore_checkpoint(fresh(),pre);assert capture_checkpoint(p,run_id='110-cut')==pre
            if a=='init':
                p=migrate(p,pre)
            cp=capture_checkpoint(p,run_id='110-cut');write_checkpoint(d/'start.json',cp);base={k:len(v) for k,v in logs(p).items()}
            with gzip.open(d/'states.jsonl.gz','wt') as z:
                for t in range(cut+1,end+1):
                    step(p,t,a);row=ns(p);z.write(enc([t,row])+'\n')
                    if a=='control':assert row==expected[t]
            ev=json.loads(enc({k:v[base[k]:] for k,v in logs(p).items()}));with_end=capture_checkpoint(p,run_id='110-'+a);write_checkpoint(d/'end.json',with_end)
            with gzip.open(d/'events.json.gz','wt') as z:z.write(enc(ev))
            if a=='control':assert all(v==sealed[k][len(prefix[k]):] for k,v in ev.items())
            m,_=capture_node_tables(p,run_id=a,tick=end);ids,mat=memory_rows_to_matrix(m);assert capture_checkpoint(p,run_id='110-'+a)==with_end
            c=list(mat[ids.index(2)]);checks=[x for x in ev['copy_checks'] if x['actual_read'] and x['writer']==1 and x['recipient']==2]
            res[a]=dict(content=sum(x is not None for x in c[:48]),program=sum(x is not None for x in c[48:]),missing=[i for i,x in enumerate(c) if x is None],rules=c[45:48],checks=len(checks),addresses=len({x['ptr'] for x in checks}),births=[x[:5] for x in ev['events'] if x[0]=='BIRTH'],rule_carries=len(ev['rule_carries']),address_consumes=sum(x['kind']=='consume' for x in ev['address_events']),coverage=sum(x['kind']=='read_advance' for x in ev['coverage_events']),initializations=ev.get('rule_initializations',[]))
        assert issued==done==J['max_steps'];f.write(enc(['end',issued,done])+'\n')
    (out/'summary.json').write_text(enc(dict(issued=issued,done=done,arms=res))+'\n');(out/'SHA256SUMS').write_text(''.join(H(f)+'  '+str(f.relative_to(out))+'\n' for f in sorted(out.rglob('*')) if f.is_file()))
    print(enc(dict(issued=issued,done=done,arms=res)))
if __name__=='__main__':main()
