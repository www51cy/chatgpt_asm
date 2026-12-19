"""§119: exact §83 relation consumer combined with §116, fixed continuation."""
import collections,csv,gzip,hashlib,json,sys
from pathlib import Path
P=Path(__file__).resolve().parent; D=P.parent/'joint_contribution'; sys.path.insert(0,str(D))
import run117 as r
from engineering.candidates.u1_joint_relation_branch import JointRelationBranchPool
from asm_core._bootstrap.isa import decode_instruction
CUT=3351; END=26245; OUT=P/'run119'; FACT=D/'run117/fact'; H=r.H; enc=r.enc

def prepare():
    J=json.loads((P/'protocol119.json').read_text())
    for path,h in J['source_sha256'].items(): assert H(r.ROOT/path)==h,path
    _,_,fresh=r.prepare()
    for path,h in J['fact_sha256'].items():assert H(FACT/path)==h,path
    cp=r.read_checkpoint(FACT/'cut3351.json'); p=r.restore_exact(fresh,cp)
    assert p._next_tick==CUT+1 and p.joint_token=={(1,2):(CUT,0,1)}
    assert JointRelationBranchPool.__mro__[1].__name__=='RelationBranchPool' and JointRelationBranchPool.__mro__[2] is r.JointRuleResponsePool
    p.__class__=JointRelationBranchPool;p.relation_branch_events=[]
    new=r.capture_checkpoint(p,run_id=cp['payload']['run_id']);a,b=cp['payload'],new['payload']
    assert all(a[k]==b[k] for k in a if k not in ('pool_class','pool_mro','profile_record','pool_state'))
    aa,bb=dict(a['pool_state']['items']),dict(b['pool_state']['items']);assert set(bb)-set(aa)=={'relation_branch_events'} and all(bb[k]==v for k,v in aa.items())
    def make():return fresh(JointRelationBranchPool)
    q=r.restore_exact(make,new);assert q.joint_token==p.joint_token
    m,_=r.capture_node_tables(q,run_id=new['payload']['run_id'],tick=CUT);ids,mat=r.memory_rows_to_matrix(m);assert [list(x) for x in mat]==[n[3] for n in r.ns(q)] and r.capture_checkpoint(q,run_id=new['payload']['run_id'])==new
    return q,new,make

def screen():
    s=dict(map(json.loads,gzip.open(FACT/'states.jsonl.gz','rt')));e=json.load(gzip.open(FACT/'events.json.gz'));node=lambda t,u:next((n for n in s[t] if n[0]==u),None)
    f={(x['tick'],x['uid']):x for x in e['flow_events'] if x['op']==7};v=[]
    # Tick-end preceding row screen, not proof of actual branch slot eligibility.
    validated=set(); checks=iter(sorted((x['tick'],x['writer'],x['recipient']) for x in e['copy_checks'] if x['actual_read'] and x['writer']!=x['recipient']));k=next(checks,None)
    for t,u,h,a in sorted(e['branches']):
        while k and k[0]<t:validated.add(k[1:]);k=next(checks,None)
        if (t,u) not in f or t<3901:continue
        p=node(t-1,u);q=node(t-1,p[9]) if p else None
        if not q or q[5] or q[1]!=u or q[3][p[7]] is None or all(x is not None for x in q[3]):continue
        reg,c=p[8],q[3][p[7]];assert (reg==0)==h
        v.append(dict(tick=t,uid=u,child=q[0],ptr=p[7],reg=reg,child_value=c,native_hit=h,relation_hit=reg==c,prior_verified=(u,q[0]) in validated))
    assert v
    return v

def run():
    p,start,make=prepare();OUT.mkdir(exist_ok=False);r.write_checkpoint(OUT/'start.json',start)
    off={k:len(v) for k,v in r.logs(p).items()};done=0;status='BUDGET_COMPLETE'; first_branch_cut=False
    with (OUT/'attempts.jsonl').open('x') as ledger,gzip.open(OUT/'states.jsonl.gz','wt') as f:
        for t in range(CUT+1,END+1):
            if not any(n.live for n in p.nodes.values()):status='NO_LIVE';break
            ledger.write(enc(['attempt',t,done+1])+'\n');ledger.flush();p.step(t);done+=1;ledger.write(enc(['done',t,done])+'\n');ledger.flush();f.write(enc([t,r.ns(p)])+'\n')
            if not first_branch_cut and p.relation_branch_events and p.relation_branch_events[-1]['tick']==t and p.relation_branch_events[-1]['native_hit']!=p.relation_branch_events[-1]['relation_hit']:
                r.write_checkpoint(OUT/'first_changed_branch.json',r.capture_checkpoint(p,run_id='119-first-branch'));first_branch_cut=True
            if t==6093:r.write_checkpoint(OUT/'boundary6093.json',r.capture_checkpoint(p,run_id='119-boundary'))
        ledger.write(enc(['end',done,done,status])+'\n')
    end=r.capture_checkpoint(p,run_id='119-end');r.write_checkpoint(OUT/'end.json',end);assert r.capture_checkpoint(r.restore_exact(make,end),run_id='119-end')==end
    m,_=r.capture_node_tables(p,run_id='119-end',tick=CUT+done);ids,mat=r.memory_rows_to_matrix(m);assert r.capture_checkpoint(p,run_id='119-end')==end
    ev={k:v[off[k]:] for k,v in r.logs(p).items()}
    with gzip.open(OUT/'events.json.gz','wt') as f:f.write(enc(ev))
    result=dict(issued=done,done=done,status=status,births=[x[:5] for x in ev['events'] if x[0]=='BIRTH'],terminal=[[u,sum(x is not None for x in mm)] for u,mm in zip(ids,mat)],relation_events=len(ev['relation_branch_events']),changed=sum(x['native_hit']!=x['relation_hit'] for x in ev['relation_branch_events']))
    (OUT/'summary.json').write_text(enc(result)+'\n');(OUT/'SHA256SUMS').write_text(''.join(H(f)+'  '+f.name+'\n' for f in sorted(OUT.iterdir()) if f.is_file()));print(enc(result))

if __name__=='__main__':
    if '--preflight' in sys.argv:
        p,_,_=prepare();v=screen();print(enc(dict(status='PASS',steps=0,screen=len(v),screen_changed=sum(x['native_hit']!=x['relation_hit'] for x in v),prior_verified=sum(x['prior_verified'] for x in v),prior_verified_changed=sum(x['prior_verified'] and x['native_hit']!=x['relation_hit'] for x in v),first_changed=next(x for x in v if x['native_hit']!=x['relation_hit']),mro=[c.__name__ for c in type(p).__mro__])))
    else:run()
