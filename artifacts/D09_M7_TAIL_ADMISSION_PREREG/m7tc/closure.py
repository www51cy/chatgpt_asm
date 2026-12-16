"""M7-T-C: effective configuration correction; default zero-advance."""
import dis, sys, types
from pathlib import Path
HERE=Path(__file__).resolve().parent
sys.path.insert(0,str(HERE.parent/'m7tail'))
import tail as t
KEYS=('BUDGET','BOUNDARY_POINTS','HERE')
TAIL_SHA='e1b23cdf870be02eb3db2d416d620863181844f14700dfd6876a5ac0ea0f0552'

def globals_used(code):
    found={i.argval for i in dis.get_instructions(code) if i.opname in ('LOAD_GLOBAL','LOAD_NAME')}
    for x in code.co_consts:
        if isinstance(x,types.CodeType):found.update(globals_used(x))
    return found

def consumers(m,cls):
    result={}
    for owner in cls.__mro__:
        for name,f in owner.__dict__.items():
            if not isinstance(f,types.FunctionType):continue
            g=f.__globals__; module=g.get('__name__')
            if module not in (m.__name__,m.m1.__name__):continue
            used=set(KEYS)&globals_used(f.__code__)
            if used:result[owner.__name__+'.'+name]=(g,used,m.__dict__ if module==m.__name__ else m.m1.__dict__)
    return result

def snapshot(m,cls):
    def val(v):return str(v.name) if isinstance(v,Path) else list(v) if isinstance(v,tuple) else v
    return {n:{'copied':g is not canonical,'values':{k:val(g[k]) for k in sorted(keys)}} for n,(g,keys,canonical) in consumers(m,cls).items()}

def check(m,cls):
    t.need(m.BUDGET==m.m1.BUDGET==2448 and m.WIDTH==17,'module configuration')
    t.need(m.BOUNDARY_POINTS==(2176,2193,2448),'boundary configuration')
    for n,(g,keys,canonical) in consumers(m,cls).items():
        for k in keys: t.need(g[k]==canonical[k], 'effective config '+n+':'+k)

def configure(repo,allow_advance=False):
    t.need(t.p.filehash(Path(t.__file__))==TAIL_SHA,'M7-T source identity')
    m,cls=t.configure(repo,allow_advance=allow_advance)
    before=snapshot(m,cls)
    # Make the real post-start checkpoint a measurement boundary as well.
    m.BOUNDARY_POINTS=(2176,2193,2448)
    copied={n:sorted(keys) for n,(g,keys,canonical) in consumers(m,cls).items() if g is not canonical}
    t.need(copied=={'Integrated._full_auth':['BOUNDARY_POINTS','BUDGET'],'Integrated._record_boundary':['BOUNDARY_POINTS']},'unexpected effective consumers')
    for n,(g,keys,canonical) in consumers(m,cls).items():
        if g is not canonical:
            for k in keys:g[k]=canonical[k]
    check(m,cls)
    return m,cls,before,snapshot(m,cls)
