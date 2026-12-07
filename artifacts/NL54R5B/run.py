import ast,copy,csv,hashlib,inspect,json,random,sys,types
from pathlib import Path
R=Path(__file__).resolve().parent;sys.path.insert(0,str(R/'dependency/nl71'))
from audit_relay import T52,T71,state_sha
from asm_core.experiments.nl15_full_state_panel_audit import restore_state,snapshot_state

def digest(x):return hashlib.sha256(json.dumps(x,sort_keys=True,separators=(',',':'),default=str).encode()).hexdigest()
def nodes(p):return {u:tuple(tuple(n.mem) if k=='mem' else getattr(n,k) for k in n.__slots__) for u,n in p.nodes.items()}
def compare(p,q):
    a,b=vars(p),vars(q); hooks={'_update_states','instruction_order','_instr_loop'}
    assert set(a)==set(b)-hooks
    for k in a:
        if k=='nodes':assert nodes(p)==nodes(q),k
        elif k=='rng':assert a[k].getstate()==b[k].getstate(),k
        else:assert a[k]==b[k],k

def run(name,tape,end,expected):
    s=json.loads((R/'dependency/results'/f'{name}_checkpoint.json').read_text());assert state_sha(s)==expected
    p,q=[restore_state(copy.deepcopy(s),tape) for _ in range(2)];start=p._next_tick
    rows=[]; phase=[]
    for k in ('_update_states','instruction_order','_instr_loop'):
        original=getattr(q,k)
        def wrap(self,*args,_k=k,_original=original,**kwargs):
            pre=state_sha(snapshot_state(self)); ret=_original(*args,**kwargs);post=state_sha(snapshot_state(self));phase.append([args[0],_k,pre,post]);return ret
        setattr(q,k,types.MethodType(wrap,q))
    for t in range(start,end+1):
        p.step(t);q.step(t);compare(p,q);rows.append([t,state_sha(snapshot_state(p)),len(vars(p)),len(p.events)])
    with (R/f'{name}_ticks.csv').open('w',newline='') as f:w=csv.writer(f);w.writerow(['tick','projection_sha','attributes','events']);w.writerows(rows)
    with (R/f'{name}_phases.csv').open('w',newline='') as f:w=csv.writer(f);w.writerow(['tick','method','before_sha','after_sha']);w.writerows(phase)
    return p,dict(start=start,end=end,ticks=len(rows),phase_calls=len(phase),attributes=len(vars(p)),births=[e[:5] for e in p.events if e[0]=='BIRTH'])
if __name__=='__main__':
    p,a=run('P11',T52,591900,'d70266e8d5f35390099caa0458d8bfbdd2084f8161b9b6984665893dab35057d');q,b=run('P59',T71,817126,'a987906836771bc8e0c2588e501733d2b4a5b088d5200966ca5ac35f092601d3')
    classes=[]; sites=[]
    for c in type(p).__mro__:
        if c is object:continue
        src=inspect.getsource(c);f=inspect.getsourcefile(c);line=inspect.getsourcelines(c)[1];classes.append([c.__name__,str(Path(f).relative_to(R)),line]);tree=ast.parse(src)
        for fn in tree.body[0].body:
            if isinstance(fn,ast.FunctionDef):
                for x in ast.walk(fn):
                    if isinstance(x,ast.Attribute) and isinstance(x.value,ast.Name) and x.value.id=='self':sites.append([c.__name__,fn.name,line+x.lineno-1,x.attr,type(x.ctx).__name__])
    with (R/'self_access.csv').open('w',newline='') as f:w=csv.writer(f);w.writerow(['class','method','line','attribute','context']);w.writerows(sites)
    result={'P11':a,'P59':b,'actual_ticks':2*(a['ticks']+b['ticks']),'classes':classes,'attributes':sorted(vars(p)),'static_self_access_sites':len(sites),'scope':'exact equality of all instance attributes except added observer methods; node slots and RNG compared explicitly; restored windows only, not universal observation proof or projection sufficiency'}
    (R/'result.json').write_text(json.dumps(result,indent=2));print(json.dumps(result,indent=2))
