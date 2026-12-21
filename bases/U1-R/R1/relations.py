"""R1 finite synchronous relation composition. Imports the exact R0 data decoder.
Not an autonomous full machine; no input/lifecycle/control or physical cost refinement.
"""
from pathlib import Path
import sys
from dataclasses import dataclass
from collections import defaultdict
sys.path.insert(0,str(Path(__file__).resolve().parents[1]/'R0'))
# Different module name prevents same-name module ambiguity.
import importlib.util
spec=importlib.util.spec_from_file_location('u1r_r0',Path(__file__).resolve().parents[1]/'R0'/'relations.py')
# Use the shared module if already loaded by R0 verification.
if ('relations' in sys.modules and getattr(sys.modules['relations'],'__file__',None)
        and Path(sys.modules['relations'].__file__).resolve()==Path(spec.origin).resolve()):
    R0=sys.modules['relations']
else:
    R0=importlib.util.module_from_spec(spec);sys.modules[spec.name]=R0;spec.loader.exec_module(R0)
State=R0.State
derive=R0.derive
discover=R0.discover

@dataclass(frozen=True)
class Round:
    after: State
    offered: tuple
    accepted: tuple
    contested: tuple
    rejected: tuple
    scan: int
    commit: int
    status: str

def compose(s, offered):
    """ALL relations must be exact current discovery, irrespective of enumeration order.
    Decide competition on snapshot writes, never on a desired outcome.
    """
    if not isinstance(s,State): raise ValueError('state type')
    scan=len(s.rows)*11
    if s.credit<scan: raise ValueError('insufficient scan credit')
    offered=tuple(offered)
    actual=discover(s)
    if len(offered)!=len(actual) or set(offered)!=set(actual):
        raise ValueError('incomplete/forged/stale relation set')
    offered=tuple(sorted(offered,key=lambda r:(r.actor,r.location))) # canonical reporting only
    proposals=defaultdict(set)
    for r in offered:
        for k,v in r.writes: proposals[k].add(v)
    contested=tuple(sorted((k,tuple(sorted(v))) for k,v in proposals.items() if len(v)>1))
    keys={k for k,_ in contested}
    accepted=tuple(r for r in offered if not (r.write_keys&keys))
    rejected=tuple(r for r in offered if r.write_keys&keys)
    cost=sum(r.cost for r in accepted)
    if cost>s.credit-scan:
        return Round(State(s.rows,s.credit-scan,s.revision+1),offered,(),contested,offered,scan,0,'budget')
    rows=[list(r) for r in s.rows]
    union={}
    for r in accepted:
        for k,v in r.writes:
            if k in union and union[k]!=v: raise AssertionError('incompatible accepted writes')
            union[k]=v
    for (a,b),v in union.items():rows[a][b]=v
    t=State(tuple(map(tuple,rows)),s.credit-scan-cost,s.revision+1)
    return Round(t,offered,accepted,contested,rejected,scan,cost,'commit' if accepted else 'blocked')

def round_step(s):
    if s.credit<len(s.rows)*11: raise ValueError('insufficient scan credit')
    return compose(s,discover(s))
