"""Exact-profile L567/D222/G1-C4 JSON checkpoint adapter; frozen VM untouched."""
import hashlib,json,random
from collections import Counter
from pathlib import Path
import run_l567
FORMAT='asm-l567-checkpoint-v1'
NODE_FIELDS=tuple(run_l567.G1Pool.__mro__[0].__module__ for _ in []) or ('uid','parent','gen','mem','born','live','pc','ptr','reg','child','halt','fault')

def enc(x):
    if x is None or type(x) in (bool,int,float,str): return x
    if type(x) is bytes:return {'@':'bytes','v':x.hex()}
    if isinstance(x,Counter):return {'@':'counter','v':[[enc(k),enc(v)] for k,v in x.items()]}
    if type(x) is tuple:return {'@':'tuple','v':[enc(v) for v in x]}
    if type(x) is list:return {'@':'list','v':[enc(v) for v in x]}
    if type(x) is set:return {'@':'set','v':[enc(v) for v in sorted(x,key=repr)]}
    if type(x) is dict:return {'@':'dict','v':[[enc(k),enc(v)] for k,v in x.items()]}
    raise TypeError(f'unsupported checkpoint value: {type(x).__name__}')
def dec(x):
    if not isinstance(x,dict) or '@' not in x:return x
    k=x['@'];v=x['v']
    if k=='bytes':return bytes.fromhex(v)
    if k=='counter':return Counter({dec(a):dec(b) for a,b in v})
    if k=='tuple':return tuple(dec(a) for a in v)
    if k=='list':return [dec(a) for a in v]
    if k=='set':return set(dec(a) for a in v)
    if k=='dict':return {dec(a):dec(b) for a,b in v}
    raise ValueError('unknown checkpoint value tag')
def canon(x):return json.dumps(x,sort_keys=True,separators=(',',':'),ensure_ascii=False).encode()
def digest(b):return hashlib.sha256(b).hexdigest()
def _class(c):return f'{c.__module__}:{c.__qualname__}'
def capture(pool,run_id):
    if pool._stepping or pool._ran:raise RuntimeError('checkpoint only at completed tick boundary')
    if not isinstance(run_id,str) or not run_id:raise ValueError('run_id required')
    tape=pool._input_tape
    if not isinstance(tape,str):raise TypeError('input tape missing')
    if type(pool.rng) is not random.Random:raise TypeError('unexpected RNG type')
    nodes=[]
    for uid,n in sorted(pool.nodes.items()):
        if tuple(n.__slots__)!=NODE_FIELDS:raise TypeError('unexpected Node slot schema')
        nodes.append([uid,enc({k:getattr(n,k) for k in NODE_FIELDS})])
    attrs={k:v for k,v in vars(pool).items() if k not in ('nodes','rng','step_fn')}
    payload={'format':FORMAT,'run_id':run_id,'profile':run_l567.PROFILE,
      'pool_class':_class(type(pool)),'pool_mro':[_class(c) for c in type(pool).__mro__],
      'step_fn':f'{pool.step_fn.__module__}:{pool.step_fn.__qualname__}',
      'source_manifest_sha256':run_l567.verify_base(),'input_sha256':digest(tape.encode()),
      'next_tick':pool._next_tick,'pool_attrs':enc(attrs),'nodes':nodes,'rng_state':enc(pool.rng.getstate())}
    return {'payload':payload,'sha256':digest(canon(payload))}
def verify(cp,tape):
    if set(cp)!={'payload','sha256'} or digest(canon(cp['payload']))!=cp['sha256']:raise ValueError('checkpoint envelope/hash invalid')
    p=cp['payload']
    if p.get('format')!=FORMAT or p.get('profile')!=run_l567.PROFILE:raise ValueError('wrong checkpoint format/profile')
    if p.get('source_manifest_sha256')!=run_l567.verify_base():raise ValueError('frozen source mismatch')
    if p.get('input_sha256')!=digest(tape.encode()):raise ValueError('input tape mismatch')
    return p
def restore(cp,tape,run_id):
    p=verify(cp,tape);pool=run_l567.make_pool(tape)
    if _class(type(pool))!=p['pool_class'] or [_class(c) for c in type(pool).__mro__]!=p['pool_mro']:raise TypeError('Pool class/MRO mismatch')
    if f'{pool.step_fn.__module__}:{pool.step_fn.__qualname__}'!=p['step_fn']:raise TypeError('step function mismatch')
    attrs=dec(p['pool_attrs'])
    for k,v in attrs.items():setattr(pool,k,v)
    pool.nodes={}
    Node=type(next(iter(run_l567.make_pool(tape).nodes.values())))
    for uid,fields in p['nodes']:
        f=dec(fields);pool.nodes[uid]=Node(**f)
    pool.rng.setstate(dec(p['rng_state']))
    if pool._next_tick!=p['next_tick']:raise ValueError('tick cursor mismatch')
    return pool
def signature(pool):
    return canon({'attrs':enc({k:v for k,v in vars(pool).items() if k not in ('nodes','rng','step_fn')}),
      'nodes':[[u,enc({k:getattr(n,k) for k in NODE_FIELDS})] for u,n in sorted(pool.nodes.items())],
      'rng':enc(pool.rng.getstate())})
def write(path,cp):
    path=Path(path);tmp=path.with_suffix(path.suffix+'.tmp');tmp.write_bytes(canon(cp));tmp.replace(path)
def read(path):return json.loads(Path(path).read_text(encoding='utf-8'))
