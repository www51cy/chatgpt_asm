"""Bounded §117 matched token withdrawals; no changes to frozen or candidate law."""
import collections, gzip, hashlib, json, sys
from pathlib import Path
P=Path(__file__).resolve().parent; ROOT=P.parents[2]; D=P.parent/'inherited_execution/run112'; OUT=P/'run117'
for x in (ROOT,ROOT/'bases/U1/G14J/source',ROOT/'engineering/interfaces'):sys.path.insert(0,str(x))
from engineering.candidates.u1_joint_rule_response import JointRuleResponsePool
from engineering.candidates.u1_allocation_refusal import AllocationRefusalPool
from engineering.candidates.u1_rule_superposition import response
from asm_core.state import unpack,flat,candidate_step
from asm_core._bootstrap.node import Node
from checkpoint import read_checkpoint,restore_checkpoint,capture_checkpoint,write_checkpoint
from state_matrix import capture_node_tables,memory_rows_to_matrix
J=json.loads((P/'protocol117.json').read_text()); S=json.loads((P.parent/'mature_coverage/protocol105.json').read_text())
H=lambda f:hashlib.sha256(f.read_bytes()).hexdigest()
enc=lambda x:json.dumps(x,sort_keys=True,separators=(',',':'),ensure_ascii=False)
def ns(p):return [[getattr(n,k) for k in Node.__slots__] for _,n in sorted(p.nodes.items())]
def logs(p):return {k:v for k,v in vars(p).items() if isinstance(v,list)}
def prepare():
    for f,h in J['source_sha256'].items():assert H(ROOT/f)==h,f
    mf=ROOT/'bases/U1/G14J_mirror.sha256';assert H(mf)==S['frozen_manifest_sha256']
    for l in mf.read_text().splitlines():
        h,f=l.split(maxsplit=1);assert H(ROOT/'bases/U1/G14J'/f.strip())==h,f
    for l in (D/'SHA256SUMS').read_text().splitlines():
        h,f=l.split(maxsplit=1);assert H(D/f)==h,f
    assert H(D/'start.json')==J['start112_sha256']
    spec=S['inputs']['original'];tape=(ROOT/spec['path']).read_text();assert hashlib.sha256(tape.encode()).hexdigest()==spec['sha256']
    def fresh(cls=JointRuleResponsePool):return cls(S['shared']['seed'],capacity=3,ttl=40000,budget=len(tape),input_law='widened',reference=False,input_tape=tape)
    cp=read_checkpoint(D/'start.json');p=restore_checkpoint(fresh(AllocationRefusalPool),cp);rid=cp['payload']['run_id'];assert capture_checkpoint(p,run_id=rid)==cp and p._next_tick==3158
    p.__class__=JointRuleResponsePool;p.joint_events=[];p.joint_token={};new=capture_checkpoint(p,run_id=rid)
    a,b=cp['payload'],new['payload']; assert {k:v for k,v in a.items() if k not in ('pool_class','pool_mro','profile_record','pool_state')}=={k:v for k,v in b.items() if k not in ('pool_class','pool_mro','profile_record','pool_state')}
    old,newstate=dict(a['pool_state']['items']),dict(b['pool_state']['items']);assert set(newstate)-set(old)=={'joint_events','joint_token'} and all(newstate[k]==v for k,v in old.items())
    q=restore_checkpoint(fresh(),new);assert capture_checkpoint(q,run_id=rid)==new
    return q,new,fresh

def restore_exact(fresh,cp):
    q=restore_checkpoint(fresh(),cp);assert capture_checkpoint(q,run_id=cp['payload']['run_id'])==cp;return q

def run_arm(p,cp,fresh,name,cut,drop=None):
    d=OUT/name;d.mkdir();write_checkpoint(d/'start.json',cp)
    assert p._next_tick==cut+1
    rid=cp['payload']['run_id'];m,_=capture_node_tables(p,run_id=rid,tick=cut);ids,mat=memory_rows_to_matrix(m);assert [list(x) for x in mat]==[n[3] for n in ns(p)] and capture_checkpoint(p,run_id=rid)==cp
    if drop:
        key=(1,2); token=p.joint_token[key];assert token==(cut,*drop)
        z=unpack(p.nodes[2].mem[:48]);out,o,n,terms=response(z,p.input_tape[cut+1],drop[0],drop[1]);assert o is not None and n is not None and o!=n and terms[o] and terms[n]
        native=flat(candidate_step(z,p.input_tape[cut+1]));assert native!=out
        del p.joint_token[key];after=capture_checkpoint(p,run_id=rid)
        a,b=cp['payload'],after['payload'];assert all(a[k]==b[k] for k in a if k!='pool_state');aa,bb=dict(a['pool_state']['items']),dict(b['pool_state']['items']);assert {k for k in aa if aa[k]!=bb[k]}=={'joint_token'}
        write_checkpoint(d/'withdrawn.json',after);(d/'intervention.json').write_text(enc(dict(tick=cut,pair=key,token=token,old_route=o,new_route=n,terms=terms,native=list(native),joint=list(out)))+'\n')
    off={k:len(v) for k,v in logs(p).items()};issued=done=0;status='BUDGET_COMPLETE';cuts={};full=None;continuous=True
    with (d/'attempts.jsonl').open('x') as ledger,gzip.open(d/'states.jsonl.gz','wt') as f:
        for t in range(cut+1,J['end']+1):
            if not any(n.live for n in p.nodes.values()):status='NO_LIVE';break
            issued+=1;ledger.write(enc(['attempt',t,issued])+'\n');ledger.flush();p.step(t);done+=1;ledger.write(enc(['done',t,done])+'\n');ledger.flush();f.write(enc([t,ns(p)])+'\n')
            if name=='fact' and t in (3247,3351):
                cuts[t]=capture_checkpoint(p,run_id=f'117-cut-{t}');write_checkpoint(d/f'cut{t}.json',cuts[t]);assert restore_exact(fresh,cuts[t]).joint_token==p.joint_token
            if full is None and 3 in p.nodes and all(x is not None for x in p.nodes[3].mem):full=t
            if 2 not in p.nodes or p.nodes[2].mem[72:74]!=[1,1]:continuous=False
        ledger.write(enc(['end',issued,done,status])+'\n')
    end=capture_checkpoint(p,run_id=f'117-{name}-end');write_checkpoint(d/'end.json',end);assert ns(restore_exact(fresh,end))==ns(p)
    m,_=capture_node_tables(p,run_id=end['payload']['run_id'],tick=cut+done);ids,mat=memory_rows_to_matrix(m);assert capture_checkpoint(p,run_id=end['payload']['run_id'])==end
    ev={k:v[off[k]:] for k,v in logs(p).items()};
    with gzip.open(d/'events.json.gz','wt') as f:f.write(enc(ev))
    births=[x[:5] for x in ev['events'] if x[0]=='BIRTH'];bt=next((x[1] for x in births if x[2]==2),J['end']);v=[x for x in ev['copy_checks'] if x['actual_read'] and x['writer']==2 and x['recipient']==3 and x['tick']<=bt]
    result=dict(arm=name,cut=cut,issued=issued,done=done,status=status,births=births,allocations=[x for x in ev['events'] if x[0]=='ALLOC'],full=full,validated_2_3=len(v),addresses_2_3=len({x['ptr'] for x in v}),joint=[x for x in ev['joint_events'] if x['kind']=='compose'],opcode_continuous_suffix=continuous,birth_seals=[x for x in ev['trace'] if x['op']==4 and any(b[1]==x['tick'] and b[2]==x['uid'] for b in births)],terminal=[[u,sum(x is not None for x in mm)] for u,mm in zip(ids,mat)])
    (d/'summary.json').write_text(enc(result)+'\n');return result,cuts

def main():
    p,start,fresh=prepare()
    if '--preflight' in sys.argv:
        print('PASS zero steps');return
    OUT.mkdir(exist_ok=False)
    fact,cuts=run_arm(p,start,fresh,'fact',3157)
    assert fact['done']==2936 and fact['births']==[('BIRTH',6093,2,3,3)] or fact['done']==2936 and fact['births']==[['BIRTH',6093,2,3,3]]
    assert fact['full']==6090 and fact['validated_2_3']==26 and fact['addresses_2_3']==17 and fact['opcode_continuous_suffix'] and [e['tick'] for e in fact['joint']]==[3248,3352]
    result=[fact]
    for name,cut,drop in [('remove_first',3247,(1,0)),('remove_second',3351,(0,1))]:
        cp=cuts[cut];q=restore_exact(fresh,cp);r,_=run_arm(q,cp,fresh,name,cut,drop);result.append(r)
    assert sum(x['issued'] for x in result)<=8524
    (OUT/'summary.json').write_text(enc(result)+'\n');print(enc(result))
if __name__=='__main__':main()
