"""Source audit + counterfactual clearing of four candidate observation ledgers.
This is a diagnostic intervention on a separate instance, never a base change.
"""
import ast,csv,inspect,textwrap,json,time,hashlib,sys
from pathlib import Path
from prior import DriftProbe
from run import tape
from checkpoint import capture_checkpoint
from state_runtime import validate_pool_attribute_coverage
OUT=Path(sys.argv[1]); OUT.mkdir(exist_ok=False)
CUT=int(sys.argv[2]) if len(sys.argv)>2 else 60000; END=int(sys.argv[3]) if len(sys.argv)>3 else 65000; CANDIDATES=('trace','uid_before','uid_after','copy_writes')
s=tape('T3'); a=DriftProbe(s);b=DriftProbe(s)
# Source inventory: direct self attributes within definitions of actual MRO.
# This is syntactic evidence, not a complete alias/call-graph proof.
root=Path(inspect.getfile(type(a))).parents[2]
rows=[]
for cls in type(a).mro():
    if cls is object: continue
    lines,start=inspect.getsourcelines(cls); tree=ast.parse(textwrap.dedent(''.join(lines)))
    for method in tree.body[0].body:
        if not isinstance(method,(ast.FunctionDef,ast.AsyncFunctionDef)):continue
        for n in ast.walk(method):
            if isinstance(n,ast.Attribute) and isinstance(n.value,ast.Name) and n.value.id=='self' and n.attr in vars(a):
                rows.append(dict(field=n.attr,cls=cls.__name__,method=method.name,file=str(Path(inspect.getfile(cls)).relative_to(root)),line=start+n.lineno-1,expression=lines[n.lineno-1].strip()))
with (OUT/'source_access.csv').open('w',newline='',encoding='utf-8') as f:
    w=csv.DictWriter(f,fieldnames=tuple(rows[0]));w.writeheader();w.writerows(rows)
for t in range(CUT):a.step(t);b.step(t)
assert capture_checkpoint(a,run_id='control')['sha256']==capture_checkpoint(b,run_id='control')['sha256']
# All four ledgers are external diagnostic outputs per direct source scan.
# Preserve their existing prefix separately in the control instance; remove only from diagnostic instance.
old_lengths={k:len(getattr(a,k)) for k in CANDIDATES}
old_bytes={k:len(json.dumps(getattr(a,k) if isinstance(getattr(a,k),list) else [(str(x),y.hex()) for x,y in getattr(a,k).items()],ensure_ascii=False,separators=(',',':')).encode()) for k in CANDIDATES}
old_keys={k:set(getattr(a,k)) for k in CANDIDATES if isinstance(getattr(a,k),dict)}
for k in CANDIDATES:getattr(b,k).clear()

def node_state(p):return [(uid,tuple(getattr(n,k) for k in n.__slots__)) for uid,n in p.nodes.items()]
for t in range(CUT,END):
    a.step(t);b.step(t)
    assert node_state(a)==node_state(b),t
    for k in ('parent_map','leases','validated','reg_source','checked','pair_checked','nextid','_next_tick','events','removed'):
        assert getattr(a,k)==getattr(b,k),(t,k)
for k in vars(a):
    if k in CANDIDATES or k=='nodes':continue
    if k=='rng':assert a.rng.getstate()==b.rng.getstate();continue
    if k=='step_fn':assert a.step_fn is b.step_fn;continue
    assert type(getattr(a,k)) is type(getattr(b,k)) and getattr(a,k)==getattr(b,k),k
for k in CANDIDATES:
    av,bv=getattr(a,k),getattr(b,k)
    if isinstance(av,list):assert av[old_lengths[k]:]==bv,k
    else:
        assert {key:val for key,val in av.items() if key not in old_keys[k]}==bv,k
        assert not (set(bv)&old_keys[k]),k
summary=dict(cut=CUT,end=END,per_tick_equal=END-CUT,cleared_fields=list(CANDIDATES),old_lengths=old_lengths,estimated_raw_json_bytes=old_bytes,new_lengths={k:len(getattr(b,k)) for k in CANDIDATES},all_other_fields_equal=True,all_new_candidate_suffix_equal=True,removed=a.removed,source_access_rows=len(rows),field_count_initial=len(set(r['field'] for r in rows)),actual_fields=list(vars(a)),source_access_candidates=[r for r in rows if r['field'] in CANDIDATES])
(OUT/'history_audit.json').write_text(json.dumps(summary,indent=2,ensure_ascii=False)+'\n');print(json.dumps(summary,ensure_ascii=False),flush=True)
