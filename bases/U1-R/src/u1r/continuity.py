"""Externally anchored engineering replay; not an authority for natural runs.

One immutable context and compact records. Expected root/head must be obtained
independently, not from the untrusted journal. A receipt hash is not a signature.
"""
from hashlib import sha256
from pathlib import Path
from dataclasses import dataclass
import os,json,tempfile,stat,errno
from . import World, _core_source_pins, _LOADED_CORE_PINS
from .state import enc,E,S,GRANT,C
from .transition import evolve_history,FIXED_HISTORY_COST
from .observe import observe_history

def digest(value):return sha256(enc(value)).hexdigest()

_ADAPTER=Path(__file__)
_LOADED_ADAPTER_PIN=sha256(_ADAPTER.read_bytes()).hexdigest()

def physics_id():
    try:core=_core_source_pins();adapter=sha256(_ADAPTER.read_bytes()).hexdigest()
    except OSError as e:raise ValueError('source unavailable since process startup') from e
    if core!=_LOADED_CORE_PINS or adapter!=_LOADED_ADAPTER_PIN:
        raise ValueError('source changed since process startup')
    return digest([*core[:-1],('continuity.py',adapter),core[-1]])

_RECEIPT_FIELDS=frozenset(('schema','context','previous','tick','cursor','before','after','event'))
_HASH_FIELDS=('context','previous','before','after','event')
_MAX_RECEIPT_BYTES=2048  # Host I/O bound for this fixed v2 schema, not machine credit.

def _is_digest(value):
    return type(value) is str and len(value)==64 and all(c in '0123456789abcdef' for c in value)

def _validate_receipt(record):
    if (type(record) is not dict or set(record)!=_RECEIPT_FIELDS or
        type(record['schema']) is not str or record['schema']!='U1-R-receipt/v2' or
        any(type(k) is not str for k in record) or
        any(not _is_digest(record[k]) for k in _HASH_FIELDS) or
        any(type(record[k]) is not int or not 0<=record[k]<2**64 for k in ('tick','cursor'))):
        raise ValueError('invalid receipt schema')
    return record

@dataclass(frozen=True)
class Context:
    root: str
    tape: str
    law: str
    profile: str
    def identity(self):return digest(('U1-R-context/v2',self.root,self.tape,self.law,self.profile))

def open_context(world,expected_root,expected_law):
    if type(world) is not World or not _is_digest(expected_root) or not _is_digest(expected_law) or world.digest()!=expected_root or physics_id()!=expected_law:raise ValueError('untrusted root or physics')
    return Context(expected_root,digest(world.base.tape),expected_law,world.base.profile)

def _state(w,ctx):
    if type(w) is not World or w.base.profile!=ctx.profile:raise ValueError("state profile differs from context")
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
    if not _is_digest(expected_head):raise ValueError('invalid confirmation head')
    w=root;head=ctx.identity()
    try:records=iter(records)
    except TypeError as e:raise ValueError('invalid receipt sequence') from e
    for rec in records:
        _validate_receipt(rec)
        if (w.base.cursor==len(w.base.tape) or w.base.tick==2**64-1 or
            rec['context']!=ctx.identity() or rec['previous']!=head or
            rec['tick']!=w.base.tick or rec['cursor']!=w.base.cursor or rec['before']!=_state(w,ctx)):
            raise ValueError('invalid receipt boundary')
        w,actual,_=_record(w,ctx,head)
        if enc(rec)!=enc(actual):raise ValueError('receipt replay mismatch')
        head=digest(actual)
    if head!=expected_head:raise ValueError('unconfirmed head')
    return w

def _generation_context(root,expected_root,expected_law,count):
    if type(root) is not World or type(count) is not int or count<0 or count>min(len(root.base.tape)-root.base.cursor,2**64-1-root.base.tick):raise ValueError('invalid replay length')
    return open_context(root,expected_root,expected_law)

def _iter_context(root,ctx,count):
    w=root;head=ctx.identity()
    for _ in range(count):
        w,rec,evt=_record(w,ctx,head);head=digest(rec)
        yield w,rec,evt,head

def iter_generate(root,expected_root,expected_law,count):
    """Bounded-state engineering iterator; each yielded record is unconfirmed."""
    ctx=_generation_context(root,expected_root,expected_law,count)
    yield from _iter_context(root,ctx,count)

def generate(root,expected_root,expected_law,count):
    """Compatibility collector; prefer iter_generate for long engineering runs."""
    ctx=_generation_context(root,expected_root,expected_law,count)
    w=root;head=ctx.identity();records=[];events=[]
    for w,rec,evt,head in _iter_context(root,ctx,count):
        records.append(rec);events.append(evt)
    return w,records,events,head

def component_ids():
    """Distinct source identities; not proof that changes preserve a law."""
    full=physics_id()
    pins=dict(_LOADED_CORE_PINS)
    physical=('state.py','physics.py','relations.py','resources.py','transition.py','sha48_microprogram','microprogram')
    return {'transition_sources':digest([(k,pins[k]) for k in physical]),
            'observer_source':pins['observe.py'],'receipt_adapter_source':_LOADED_ADAPTER_PIN,
            'entry_source':pins['__init__.py'],'v2_implementation':full}

def _read_regular(path):
    # Refuse non-regular objects before reading; O_NOFOLLOW/O_NONBLOCK also
    # guard the open on platforms that support them. Trusted local directory,
    # one writer: not a multi-writer hostile-filesystem security protocol.
    if not stat.S_ISREG(os.lstat(path).st_mode):raise ValueError('receipt is not a regular file')
    flags=os.O_RDONLY|getattr(os,'O_NOFOLLOW',0)|getattr(os,'O_NONBLOCK',0)|getattr(os,'O_BINARY',0)
    try:fd=os.open(path,flags)
    except OSError as e:
        if e.errno==errno.ELOOP:raise ValueError('receipt is not a regular file') from e
        raise
    with os.fdopen(fd,'rb') as f:
        if not stat.S_ISREG(os.fstat(f.fileno()).st_mode):raise ValueError('receipt is not a regular file')
        raw=f.read(_MAX_RECEIPT_BYTES+1)
    if len(raw)>_MAX_RECEIPT_BYTES:raise ValueError('receipt exceeds fixed schema bound')
    return raw

def publish(path,record):
    """One-writer atomic, no overwrite, idempotent on identical valid bytes."""
    path=Path(path);payload=enc(_validate_receipt(record))
    fd,tmp=tempfile.mkstemp(dir=path.parent,prefix='.receipt-')
    try:
        with os.fdopen(fd,'wb') as f:f.write(payload);f.flush();os.fsync(f.fileno())
        try:os.link(tmp,path)
        except FileExistsError:
            if _read_regular(path)!=payload:raise ValueError('receipt conflict')
    finally:os.unlink(tmp)
    # Both publication and successful temporary-file cleanup precede sync.
    d=os.open(path.parent,os.O_RDONLY)
    try:os.fsync(d)
    finally:os.close(d)

def read(path):
    raw=_read_regular(path)
    try:record=_validate_receipt(json.loads(raw))
    except (UnicodeError,RecursionError) as e:raise ValueError('invalid receipt encoding') from e
    if enc(record)!=raw:raise ValueError('noncanonical receipt')
    return record
