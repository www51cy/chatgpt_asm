"""CSV checkpoint for the frozen G14-J DriftProbe only. No pickle/eval.

Memory and node execution are separate matrices; typed global fields and history
rows preserve ordering, keys, empty containers, bytes, tuple/set/Counter types.
Only restore into a freshly constructed known class and source version.
"""
import csv, json, hashlib, random, collections, sys
from pathlib import Path
from asm_core._bootstrap.node import Node
from prior import DriftProbe
from state_matrix import capture_node_tables, MEMORY_FIELDS, EXECUTION_FIELDS, write_table, read_memory_csv, iter_input_rows, INPUT_FIELDS

SCHEMA='g14j-driftprobe-csv-v1'
NODE_FIELDS=tuple(Node.__slots__)
FIELDS=('field','kind','ordinal','key','value')

def enc(x):
    t=type(x)
    if x is None or t in (str,int,bool,float): return x
    if t is bytes:return ['bytes',x.hex()]
    if t is tuple:return ['tuple',[enc(v) for v in x]]
    if t is list:return ['list',[enc(v) for v in x]]
    if t is set:return ['set',sorted((enc(v) for v in x),key=dump)]
    if t in (dict,collections.Counter):return ['counter' if t is collections.Counter else 'dict',[[enc(k),enc(v)] for k,v in x.items()]]
    raise TypeError(f'unsupported value {t}')

def dec(x):
    if not isinstance(x,list):return x
    tag,v=x
    if tag=='bytes':return bytes.fromhex(v)
    if tag=='tuple':return tuple(map(dec,v))
    if tag=='list':return list(map(dec,v))
    if tag=='set':return set(map(dec,v))
    if tag in ('counter','dict'):
        pairs=[(dec(k),dec(w)) for k,w in v]
        d=dict(pairs)
        if len(d)!=len(pairs):raise ValueError('duplicate key')
        return collections.Counter(d) if tag=='counter' else d
    raise ValueError(tag)

def dump(x):return json.dumps(x,ensure_ascii=False,separators=(',',':'),allow_nan=False)
def typed(x):return dump(enc(x))
def untyped(x):return dec(json.loads(x))
def sha(p):return hashlib.sha256(Path(p).read_bytes()).hexdigest()
def ident(f):return f.__module__+':'+f.__qualname__
def source_id():
    root=Path(__file__).resolve().parents[3]/'bases'/'U1'/'G14J'
    paths=sorted([*root.glob('*.py'),*(root/'source').rglob('*.py')]);h=hashlib.sha256()
    for p in paths:h.update((str(p.relative_to(root))+':'+sha(p)+'\n').encode())
    return h.hexdigest()
def rows(p):
    for name,v in vars(p).items():
        if name in ('nodes','_input_tape','step_fn','rng'):continue
        t=type(v)
        kind={list:'list',dict:'dict',collections.Counter:'counter',set:'set'}.get(t,'scalar')
        yield dict(field=name,kind=kind,ordinal=-1,key='',value=typed(v) if kind=='scalar' else '')
        if kind=='scalar':continue
        seq=v.items() if kind in ('dict','counter') else enumerate(sorted(v,key=typed) if kind=='set' else v)
        for i,(k,x) in enumerate(seq):yield dict(field=name,kind=kind,ordinal=i,key=typed(k),value=typed(x))
def read_rows(path):
    with open(path,encoding='utf-8-sig',newline='') as f:yield from csv.DictReader(f)
def save(p,path,input_path):
    path=Path(path);path.mkdir(parents=True,exist_ok=False)
    if type(p) is not DriftProbe or p._stepping or p._ran:raise ValueError('unsupported checkpoint')
    t=p._next_tick
    # snapshot at boundary after t completed ticks; special pre-run label in manifest
    m,e=capture_node_tables(p,run_id='T3',tick=max(0,t-1),phase='initial' if t==0 else 'post_tick')
    write_table(path/'memory.csv',m,MEMORY_FIELDS);write_table(path/'execution.csv',e,EXECUTION_FIELDS)
    write_table(path/'global_history.csv',rows(p),FIELDS)
    meta=dict(schema=SCHEMA,next_tick=t,phase='initial' if t==0 else 'post_tick',source_sha256=source_id(),python=list(sys.version_info[:3]),class_id=type(p).__module__+':'+type(p).__qualname__,step_fn=ident(p.step_fn),rng=enc(p.rng.getstate()),node_order=list(p.nodes),input_sha256=hashlib.sha256(p.input_tape.encode()).hexdigest(),input_csv_sha256=sha(input_path),files={f.name:sha(f) for f in path.glob('*.csv')})
    (path/'manifest.json').write_text(json.dumps(meta,ensure_ascii=False,indent=2)+'\n',encoding='utf-8')

def read_input(path):
    out=[]
    for i,r in enumerate(read_rows(path)):
        c=r['character']
        if r['run_id']!='T3' or int(r['tick'])!=i or len(c)!=1 or int(r['codepoint'])!=ord(c) or r['utf8_hex']!=c.encode().hex():raise ValueError('invalid input row')
        out.append(c)
    return ''.join(out)
def restore(path,input_path):
    path=Path(path);m=json.loads((path/'manifest.json').read_text())
    if m['schema']!=SCHEMA or m['source_sha256']!=source_id() or m['python']!=list(sys.version_info[:3]):raise ValueError('version mismatch')
    if set(m['files'])!={'memory.csv','execution.csv','global_history.csv'}:raise ValueError('file set')
    for f,h in m['files'].items():
        if sha(path/f)!=h:raise ValueError('hash mismatch '+f)
    if sha(input_path)!=m['input_csv_sha256']:raise ValueError('input csv hash')
    tape=read_input(input_path)
    if hashlib.sha256(tape.encode()).hexdigest()!=m['input_sha256']:raise ValueError('input hash')
    p=DriftProbe(tape)
    if m['class_id']!=type(p).__module__+':'+type(p).__qualname__ or ident(p.step_fn)!=m['step_fn']:raise ValueError('class/law mismatch')
    expected=set(vars(p))-{'nodes','_input_tape','step_fn','rng'}
    fields={};counts={};kinds={}
    for r in read_rows(path/'global_history.csv'):
        n,k,i=r['field'],r['kind'],int(r['ordinal'])
        if i==-1:
            if n in fields or k not in ('scalar','list','set','dict','counter'):raise ValueError('duplicate or unsupported field')
            fields[n]=untyped(r['value']) if k=='scalar' else {'list':list,'set':set,'dict':dict,'counter':collections.Counter}[k]()
            counts[n]=0;kinds[n]=k
        else:
            if k!=kinds[n] or i!=counts[n] or k=='scalar':raise ValueError('row order')
            counts[n]+=1;v=untyped(r['value']);key=untyped(r['key'])
            if k=='list':fields[n].append(v)
            elif k=='set':
                if v in fields[n]:raise ValueError('duplicate set')
                fields[n].add(v)
            else:
                if key in fields[n]:raise ValueError('duplicate map key')
                fields[n][key]=v
    if set(fields)!=expected or fields['_next_tick']!=m['next_tick'] or fields['_stepping'] or fields['_ran']:raise ValueError('incomplete state')
    for n,v in fields.items():
        if type(v)!=type(getattr(p,n)):raise ValueError('field type '+n)
        setattr(p,n,v)
    p.rng.setstate(dec(m['rng']))
    uids,mat=read_memory_csv(path/'memory.csv');mem=dict(zip(uids,mat));nodes={}
    for r in read_rows(path/'execution.csv'):
        uid=int(r['uid']); reg=None if r['reg']==r'\N' else int(r['reg'])
        if uid in nodes:raise ValueError('duplicate node')
        if any(r[k] not in ('0','1') for k in ('live','halt','fault')):raise ValueError('bad bool')
        if r['run_id']!='T3' or int(r['tick'])!=max(0,m['next_tick']-1) or r['phase']!=m['phase']:raise ValueError('boundary mismatch')
        nodes[uid]=Node(uid,int(r['parent_uid']),int(r['generation']),list(mem[uid]),int(r['born_tick']),bool(int(r['live'])),int(r['pc']),int(r['ptr']),reg,int(r['child_uid']),bool(int(r['halt'])),bool(int(r['fault'])))
    if set(nodes)!=set(mem) or set(nodes)!=set(m['node_order']):raise ValueError('node set mismatch')
    p.nodes={uid:nodes[uid] for uid in m['node_order']}
    return p

def node_state(p):return [(k,tuple(getattr(n,f) for f in NODE_FIELDS)) for k,n in p.nodes.items()]
def equal(a,b):
    assert type(a) is type(b) and list(vars(a))==list(vars(b))
    assert node_state(a)==node_state(b)
    for n,v in vars(a).items():
        w=getattr(b,n)
        if n=='nodes':continue
        if n=='step_fn':assert v is w
        elif n=='rng':assert v.getstate()==w.getstate()
        else:assert typed(v)==typed(w),n
