#!/usr/bin/env python3
"""Zero-machine-transition math check: dependency-tagged partial revisions + history."""
if not __debug__: raise RuntimeError("assertions required")
import itertools, json, pathlib
ROOT=pathlib.Path(__file__).resolve().parents[3]
OUT=pathlib.Path(__file__).resolve().parent
N=4
# State: current values tuple + pending history map (p -> tuple of old values)
def apply_op(state, D, HReq, W, F):
    vals, hist = state
    if any(p not in hist or not hist[p] for p in HReq):
        return None  # disabled
    newvals=list(vals); h={p:tuple(v) for p,v in hist.items()}
    args={p:vals[p] for p in sorted(D)}
    hargs={p:hist[p][-1] for p in sorted(HReq)}
    out=F(args,hargs)
    for p,v in out.items():
        if p not in W: raise ValueError('write outside W')
        old=newvals[p]
        if v!=old:
            h.setdefault(p,()); h[p]=(h[p]+(old,))[-4:]
        newvals[p]=v
    for p in HReq:
        if p in h and h[p]: h[p]=h[p][:-1]
    return (tuple(newvals), {k:v for k,v in h.items() if v})
# Dependency/order example (AUD-334)
def U(args,h): return {0:2}
def V(args,h): return {1: 1 if args[0]==1 else (2 if args[0]==2 else 0)}
X=((1,0,0,0),{})
uv=apply_op(apply_op(X,set(),set(),{0},U),{0},set(),{1},V)
vu=apply_op(apply_op(X,{0},set(),{1},V),set(),set(),{0},U)
assert uv[0]==(2,2,0,0) and vu[0]==(2,1,0,0)
# Disjoint independent op W writes pos3, no read dependency: commutes with U
def Wop(args,h): return {3:1}
wu = apply_op(apply_op(X,set(),set(),{3},Wop),set(),set(),{0},U)
uw = apply_op(apply_op(X,set(),set(),{0},U),set(),set(),{3},Wop)
assert wu == uw
# Exhaustively verify independence condition over N=4 for a representative
# deterministic op family parameterized by read/write masks and current values.
# We verify commutation of pure current-value ops when W_a∩W_b and cross W/D empty.
def make_op(seed):
    def f(args,h):
        return {p:(sum(args.values())+seed+p)%3 for p in []} # replaced below
    return f
# Direct exhaustive check on all state values and small op alphabets defined below.
checked=0
for vals in itertools.product(range(3),repeat=N):
    for write_a in [{0},{1},{2},{3}]:
        for write_b in [{0},{1},{2},{3}]:
            for Da in [set(),{0},{1},{2},{3}]:
                for Db in [set(),{0},{1},{2},{3}]:
                    # only evaluate chosen satisfying independence conditions
                    if (write_a & write_b) or (write_a & Db) or (write_b & Da):
                        continue
                    def fa(args,h,wa=write_a,Da=Da):
                        # deterministic based only on its declared reads/sentinel
                        return {p:(1+sum(args.values())+p)%3 for p in wa}
                    def fb(args,h,wb=write_b,Db=Db):
                        return {p:(2+sum(args.values())+p)%3 for p in wb}
                    s=((vals),{})
                    # ensure D masks match actual reads for the check; use generic
                    # operations that only read declared positions if nonempty,
                    # otherwise constant offset to keep condition meaningful.
                    def make(w,off,reads):
                        def f(args,h):
                            base=off + (sum(args[k] for k in sorted(reads)) if reads else 0)
                            return {p:(base+p)%3 for p in sorted(w)}
                        return f
                    fa=make(write_a,1,Da); fb=make(write_b,2,Db)
                    # Since our apply_op passes declared D args only, construct calls
                    s_ab=apply_op(apply_op(s,Da,set(),write_a,fa),Db,set(),write_b,fb)
                    s_ba=apply_op(apply_op(s,Db,set(),write_b,fb),Da,set(),write_a,fa)
                    if s_ab != s_ba:
                        raise AssertionError((vals,write_a,write_b,Da,Db,s_ab,s_ba))
                    checked+=1
# History effectiveness: same current values, different pending history
A=(0,0,0,0)
def Hop(args,h): return {1:h[0]}
state_no=((0,0,0,0),{})
state_hist=((0,0,0,0),{0:(1,)})
assert apply_op(state_no,set(),{0},{1},Hop) is None
out=apply_op(state_hist,set(),{0},{1},Hop)
assert out[0]==(0,1,0,0)
# History consumed after read
assert 0 not in out[1]
result={
 'schema':'u1r-common-basis-dependency-history-algebra-v1',
 'zero_machine_transitions':True,
 'commutation_dependency_checked_cases':checked,
 'commutation_condition':['W_a∩W_b=∅','W_a∩D_b=∅','W_b∩D_a=∅'],
 'order_dependence_example':{'initial':[1,0,0,0],'U_then_V':list(uv[0]),'V_then_U':list(vu[0]),
   'note':'U writes pos0; V reads pos0 to resolve conflict writing pos1; W disjoint op commutes'},
 'history_effectiveness_example':{'same_current':[0,0,0,0],
   'without_pending':'disabled','with_pending_pos0_old1':'writes pos1=1 then consumes pending',
   'note':'same current material, different effective history -> different successor'},
 'candidate_relation_shape':{'D':'read/dependency positions','H':'required effective-history entries','W':'write positions','F':'deterministic partial revision on D,H->W'},
 'boundaries':['Zero-transition math enumeration only.',
   'Dependency masks and history are analytic objects; not required as physical fields.',
   'Unified Phi still requires finite material construction and old-U1-R mapping.']}
(OUT/'dependency_history_algebra_result.json').write_text(json.dumps(result,indent=2,sort_keys=True)+'\n')
print(json.dumps({k:result[k] for k in ('commutation_dependency_checked_cases','order_dependence_example','history_effectiveness_example')},sort_keys=True))
