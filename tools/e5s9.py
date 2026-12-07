import copy,json,sys
from pathlib import Path
from prior import DriftProbe
from run import tape
from asm_core._bootstrap.isa import decode_code
class Probe(DriftProbe):
    intervention=None
    intervention_ticks=(39017,40719)
    def _gate_node(self,n,t):
        if self.intervention=='cancel' and t==39011 and n.uid==3:
            old=n.mem[73]; assert old==1
            r=super()._gate_node(n,t); assert n.mem[73]==0
            n.mem[73]=old
            self.witness.append([t,old,0,old]);return r
        return super()._gate_node(n,t)
    def _fetch_code(self,n,pc):
        code=super()._fetch_code(n,pc)
        if self.intervention in ('reset','inc') and self._next_tick in self.intervention_ticks and n.uid==3 and pc==6:
            op,arg=decode_code(code)
            if op==3:
                new=3 if self.intervention=='reset' else 0
                self.witness.append([self._next_tick,arg,new]);return (code[0],code[1],new//3,new%3)
        return code

def summary(p):
    v=[e for e in p.copy_checks if e['writer']==3 and e['recipient']==4 and e['actual_read']]
    w=[e for e in p.copy_writes if e['writer']==3]
    return dict(first_validation=v[0]['tick'] if v else None,first_validation_record=v[:1],births=[e[:5] for e in p.events if e[0]=='BIRTH'],uid3_writes=len(w),first_writes=w[:5],blocks_uid3=[e for e in p.blocks if e['uid']==3],uid3_flow=[e for e in p.flow_events if e['uid']==3 and e['pc']==6 and 39000<=e['tick']<=40725],removed=p.removed,validated=sorted(p.validated),nodes=[dict(uid=u,mem=n.mem,pc=n.pc,ptr=n.ptr,live=n.live) for u,n in p.nodes.items()],witness=p.witness)
p=Probe(tape('T3'))
for t in range(20359):p.step(t)
q=copy.deepcopy(p);q.validated.remove((0,1))
for t in range(20359,39011):p.step(t);q.step(t)
arms={'control':(p,None),'CF1':(q,None),'control_cancel':(copy.deepcopy(p),'cancel'),'CF1_cancel':(copy.deepcopy(q),'cancel'),'CF1_next_reset':(copy.deepcopy(q),'reset'),'control_next_increment':(copy.deepcopy(p),'inc'),'sham':(copy.deepcopy(p),None)}
for tick in (39017,40719):
    for label,source,mode in (("control",p,"inc"),("CF1",q,"reset")):
        x=copy.deepcopy(source);x.intervention_ticks=(tick,)
        arms[f"{label}_{mode}_{tick}"]=(x,mode)
results={}
for k,(x,mode) in arms.items():
    x.witness=[];x.intervention=mode
    for t in range(39011,65000):x.step(t)
    results[k]={'65000':summary(x)}
    print(k,results[k]['65000']['first_validation'],results[k]['65000']['uid3_writes'],flush=True)
    if k in ('control','CF1','sham'):
        for t in range(65000,160000):x.step(t)
        results[k]['160000']=summary(x)
        print(k,'full',results[k]['160000']['births'],flush=True)
assert results['control']==results['sham']
assert results['control']['65000']['first_validation']==42366
assert results['CF1']['65000']['first_validation']==61556
assert results['control_cancel']['65000']['first_validation']==results['CF1_cancel']['65000']['first_validation']==53387
assert results['control_next_increment']['65000']['first_validation']==61556
assert results['CF1_next_reset']['65000']['first_validation']==40752
Path(sys.argv[1]).write_text(json.dumps(results,indent=2))
