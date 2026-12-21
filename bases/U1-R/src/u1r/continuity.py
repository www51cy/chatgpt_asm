"""Externally anchored engineering replay; not an authority for natural runs.

One immutable context and compact records. Expected root/head must be obtained
independently, not from the untrusted journal. A receipt hash is not a signature.
"""
from hashlib import sha256
from pathlib import Path
from dataclasses import dataclass
import os,json,tempfile
from . import World
from .state import enc,E,S,GRANT,C
from .physics import MICRO
from .transition import evolve_history,FIXED_HISTORY_COST
from .observe import observe_history

def digest(value):return sha256(enc(value)).hexdigest()

def physics_id():
    folder=Path(__file__).parent
    return digest([(name,sha256((folder/name).read_bytes()).hexdigest())
                   for name in ('__init__.py','state.py','physics.py','relations.py','resources.py','transition.py','observe.py','continuity.py')]
                  + [('microprogram',sha256(MICRO.read_bytes()).hexdigest())])

@dataclass(frozen=True)
class Context:
    root: str
    tape: str
    law: str
    profile: str
    def identity(self):return digest(('U1-R-context/v2',self.root,self.tape,self.law,self.profile))

def open_context(world,expected_root,expected_law):
    if type(world) is not World or world.digest()!=expected_root or physics_id()!=expected_law:raise ValueError('untrusted root or physics')
    return Context(expected_root,digest(world.base.tape),expected_law,world.base.profile)

def _state(w,ctx):
    b=w.base
    return digest((ctx.identity(),b.rows,b.tick,b.cursor,b.credit,w.history))

def _record(w,ctx,prev):
    after,*trace=evolve_history(w)
    evt=observe_history(w,after,trace,compact=True)
    physical,base,required,*_=trace
    # Stage-specific identities, including allocation/release epoch boundaries.
    rows=after.base.rows;pre=physical.pre_rel
    evt['boundary_handles']=[[j,w.base.rows[j][E],pre[j][E],rows[j][E],
                              w.base.rows[j][S],pre[j][S],rows[j][S]] for j in range(C)]
    evt['relation_handles']=[{'actor':[r.actor,pre[r.actor][E]],'address':r.address,
        'reads':[[j,pre[j][E],k,v] for (j,k),v in r.reads],
        'writes':[[j,pre[j][E],rows[j][E],k,v] for (j,k),v in r.writes]} for r in physical.accepted]
    evt['credit_ledger']={'grant':GRANT,'base':base,'history_delta':FIXED_HISTORY_COST,
       'compare_required':required,'compare_consumed':0 if physical.status=='CREDIT_REJECT' else required,
       'remaining':after.base.credit}
    evt['dependency_context']={'initial_status':tuple(r[S] for r in w.base.rows),
       'snapshot_actor_epochs':tuple(r[E] for r in pre),'tick':w.base.tick,
       'active':physical.active,'occupied':physical.occupied,
       'scope':'phase context and accepted relation field reads; not complete micro-operation footprint'}
    rec={'schema':'U1-R-receipt/v2','context':ctx.identity(),'previous':prev,
         'tick':w.base.tick,'cursor':w.base.cursor,'before':_state(w,ctx),'after':_state(after,ctx),
         'event':digest(evt)}
    return after,rec,evt

def replay(root,expected_root,expected_law,records,expected_head):
    """Verify exact records against real computation and independent confirmed head."""
    ctx=open_context(root,expected_root,expected_law)
    w=root;head=ctx.identity()
    for rec in records:
        w,actual,_=_record(w,ctx,head)
        if enc(rec)!=enc(actual):raise ValueError('receipt replay mismatch')
        head=digest(actual)
    if head!=expected_head:raise ValueError('unconfirmed head')
    return w

def generate(root,expected_root,expected_law,count):
    """Engineering-only bounded replay; returns *unconfirmed* receipts and evidence."""
    if type(count) is not int or count<0 or count>len(root.base.tape)-root.base.cursor:raise ValueError('invalid replay length')
    ctx=open_context(root,expected_root,expected_law)
    w=root;head=ctx.identity();records=[];events=[]
    for _ in range(count):
        w,rec,evt=_record(w,ctx,head)
        records.append(rec);events.append(evt);head=digest(rec)
    return w,records,events,head

def publish(path,record):
    """One-writer atomic, no overwrite, idempotent on identical canonical bytes."""
    path=Path(path);payload=enc(record)
    fd,tmp=tempfile.mkstemp(dir=path.parent,prefix='.receipt-')
    try:
        with os.fdopen(fd,'wb') as f:f.write(payload);f.flush();os.fsync(f.fileno())
        try:os.link(tmp,path)
        except FileExistsError:
            if path.read_bytes()!=payload:raise ValueError('receipt conflict')
        d=os.open(path.parent,os.O_RDONLY)
        try:os.fsync(d)
        finally:os.close(d)
    finally:os.unlink(tmp)

def read(path):
    raw=Path(path).read_bytes()
    record=json.loads(raw)
    if enc(record)!=raw:raise ValueError('noncanonical receipt')
    return record
