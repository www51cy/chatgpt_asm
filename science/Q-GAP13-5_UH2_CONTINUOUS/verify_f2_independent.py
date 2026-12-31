#!/usr/bin/env python3
"""F2 independent finite models and frozen relation reconstruction; no step/advance/physical."""
import sys, gzip, hashlib, json, itertools, importlib.util, types, tempfile, copy
from pathlib import Path
root=Path(sys.argv[1]).resolve();P=root/'science/Q-GAP13-5_UH2_CONTINUOUS'
sys.path.insert(0,str(root/'artifacts/F2_INHERITANCE_EQUIVALENCE_SEMANTICS_FOUNDATION'))
import f2_formal_checker as f
def canon(x):return json.dumps(x,sort_keys=True,separators=(',',':'),ensure_ascii=False).encode()
def sha(x):return hashlib.sha256(x).hexdigest()
D8=P/'d_m8_independent_result.json.gz';raw=D8.read_bytes();plain=gzip.decompress(raw)
assert sha(raw)==f.D8_GZ_SHA and sha(plain)==f.D8_LOGICAL_SHA
d8=json.loads(plain)
d1raw=(P/'d_f1_independent_result.json.gz').read_bytes();d1plain=gzip.decompress(d1raw)
assert sha(d1raw)=='81a63901047bde76d1aa468e10587ed214e0959c983efcd2cfb6142639742672'
assert sha(d1plain)=='a44f823f56488b147b3bd7b73eeeb35f99385a986cfb96a60a789c84d6116ad0'
d1=json.loads(d1plain)
# Correct abstract equality: alpha(sigma X) versus sigma(alpha X).
perms=list(itertools.permutations(range(3)))
def alloc(occ,priority=(0,1,2)):return next((j for j in priority if not occ[j]),None)
def permute_occ(occ,p):
    return tuple(occ[p.index(j)] for j in range(3))
def rename(x,p):return None if x is None else p[x]
occs=list(itertools.product((False,True),repeat=3)); abstract=[]
for p in perms:
    for occ in occs:
        a=alloc(occ);other=permute_occ(occ,p);b=alloc(other);expect=rename(a,p)
        mapped_priority=alloc(other,p)
        assert mapped_priority==expect
        abstract.append({'p':p,'occupied':occ,'old':a,'new_fixed_priority':b,'expected_sigma':expect,'equivariant':b==expect,'mapped_priority_result':mapped_priority})
aut=[p for p in perms if all(x['equivariant'] for x in abstract if x['p']==p)]
assert aut==[(0,1,2)]
single=[x for x in abstract if x['occupied'].count(False)==1]
assert len(single)==18 and all(x['equivariant'] for x in single)
w=f.abstract_checks()['E1_ALLOC_automorphism'];assert w['witness_alloc_permuted_state']==w['witness_sigma_of_original_alloc']==2 and w['E1_equivariance_fails_for_transposition']
# Frozen actual archive, independent compositional reconstruction across all six renamed snapshots.
core=root/'bases/U1-R/src/u1r';pkg=types.ModuleType('frozen_formal');pkg.__path__=[str(core)];sys.modules[pkg.__name__]=pkg
def load(name):
    spec=importlib.util.spec_from_file_location('frozen_formal.'+name,core/(name+'.py'))
    mod=importlib.util.module_from_spec(spec);sys.modules[spec.name]=mod;spec.loader.exec_module(mod);return mod
st=load('state');rel=load('relations')
archive=(root/'artifacts/U1_R_G1/world.jsonl.gz').read_bytes();data=gzip.decompress(archive)
assert sha(archive)=='4b938e583df5334783964badc241ccb0b234dada79842f7012c4936964fab04c'
assert sha(data)=='519b0ad2ba027f3aaaaa5a7f233427808ce6cf781aeae931a89763293747fa80'
records=[json.loads(x) for x in data.splitlines()]
idx=next(i for i,x in enumerate(records) if x['profile']=='unified' and x['tick']==40881)
r=records[idx];assert idx%8==0 and r['allocation']==[0] and r['active']==r['occupied']==[1] and r['age_releases']==r['gate']==[]
H=tuple(map(tuple,r['history']));X=tuple(map(tuple,r['pre_rel']));t=r['tick'];tape=tuple(x['token'] for x in records[idx:idx+8])
assert st.HistoryWorld.from_base(st.World('unified',H,t,tape)).digest()==r['before']
assert st.HistoryWorld.restore(st._checkpoint(r['image'])).digest()==r['after']
assert H[0]==H[2] and X[0]==X[2] and H[1][st.CHILD]==X[1][st.CHILD]==0
def sigma(rr,p):
    out=[None]*3
    for j,row in enumerate(rr):
        row=list(row)
        for field in (st.PARENT,st.CHILD):
            h=row[field]
            if h:row[field]=st.handle(p[(h>>1)&255],h>>9)
        out[p[j]]=tuple(row)
    return tuple(out)
def encoding(rels):return [{'actor':q.actor,'address':q.address,'kind':q.kind,'reads':q.reads,'word':q.word,'writes':q.writes} for q in rels]
def relation_algebra(h,x,actor):
    assert st.legal(h,t) and st.legal(x,t)
    offered=[q for k in range(0,92,4) if (q:=rel.derive(x,actor,k,t,(actor,),(actor,))) is not None]
    delta={(j,k) for j in range(3) for k in range(102) if h[j][k]!=x[j][k]}
    eligible=[q for q in offered if q.writes and (({key for key,v in q.reads}|{(q.actor,st.E)})&delta)]
    vals={}
    for q in eligible:
        for key,v in q.writes:vals.setdefault(key,set()).add(v)
    conflicts={k for k,v in vals.items() if len(v)>1}
    accepted=[q for q in eligible if not any(k in conflicts for k,v in q.writes)]
    writes={k:v for q in accepted for k,v in q.writes}
    out=[list(row) for row in x]
    for (j,k),v in writes.items():out[j][k]=v
    out=tuple(map(tuple,out));assert st.legal(out,t)
    return offered,accepted,out,sorted(conflicts)
orbit={}
for p in perms:
    h,x=sigma(H,p),sigma(X,p);actor=p[1]
    before=st.HistoryWorld.from_base(st.World('unified',h,t,tape))
    o,a,z,co=relation_algebra(h,x,actor)
    allocs=[i for i in range(3) if z[i][st.S]==1 and x[i][st.S]==0]
    assert len(a)==2 and all(q.kind=='ALLOC' for q in a) and allocs==[min(j for j in range(3) if j!=actor)]
    orbit[p]={'p':p,'actor':actor,'before':before.image(),'pre_rel':x,'offered':encoding(o),'accepted':encoding(a),'after_rows':z,'conflict':co,'allocated':allocs}
a=orbit[(0,1,2)]
assert canon(a['offered'])==canon(r['offered']) and canon(a['accepted'])==canon(r['accepted']) and canon(a['after_rows'])==canon(r['image']['base']['rows']) and canon(a['conflict'])==canon(r['conflict'])
comparisons=[]
for p in perms:
    for q in perms:
        qp=tuple(q[j] for j in p)
        src=orbit[p];dst=orbit[qp]
        expected=sigma(src['after_rows'],q)
        assert sigma(src['pre_rel'],q)==dst['pre_rel']
        comparisons.append({'source_p':p,'test_sigma':q,'sigma_p':qp,'actual':dst['allocated'],'expected':[q[j] for j in src['allocated']],'equivariant':dst['after_rows']==expected})
actual_aut=[q for q in perms if all(x['equivariant'] for x in comparisons if x['test_sigma']==q)]
assert actual_aut==[(0,1,2)]
# F2 original checker true hash negative controls at full boundary and new gzip-only corruption.
neg=[]
with tempfile.TemporaryDirectory() as td:
    p=Path(td)/'test.gz'
    alt=bytearray(raw);alt[4]^=1;alt=bytes(alt)
    assert gzip.decompress(alt)==plain and sha(alt)!=sha(raw)
    p.write_bytes(alt);res=f.main(p)
    assert res['status']=='F2_FORMAL_CHECKS_PASS'
    neg.append({'case':'gzip_header_changed_same_logical','gzip_sha':sha(alt),'logical_sha':sha(plain),'status':res['status'],'evidence_ok':res['evidence_gate']['ok']})
    for name,mut in [
        ('duplicate_supply_same_cell',lambda d:d['marker_loss'].__setitem__(1, copy.deepcopy(d['marker_loss'][0]))),
        ('duplicate_weight_intervention_same_group',lambda d:d['weighted_material_interventions'].__setitem__(1,copy.deepcopy(d['weighted_material_interventions'][0]))),
    ]:
        d=copy.deepcopy(d8);mut(d)
        res=f.evidence_gate(d,f.D8_LOGICAL_SHA) # isolate semantic gate, not authenticated file entry
        modified=canon(d);p.write_bytes(gzip.compress(modified,mtime=0));full=f.main(p)
        assert res['ok'] is True and full['status']=='F2_FORMAL_CHECKS_FAIL'
        neg.append({'case':name,'semantic_gate_with_given_digest':res['ok'],'actual_file_status':full['status'],'actual_logical_sha':sha(modified)})
    p.write_bytes(b'not a gzip stream')
    try: res=f.main(p);out=res['status']
    except Exception as e: out=type(e).__name__
    assert out in ('F2_FORMAL_CHECKS_FAIL','UnboundLocalError')
    neg.append({'case':'malformed_gzip','status_or_exception':out})
# History relation needs same legal-suffix domain, not intersection-only.
# Empty suffix always emits 0; future 'a' legal in hA,hC but observes distinct values; only b legal in hB.
beh={'hA':{'':0,'a':0},'hB':{'':0,'b':0},'hC':{'':0,'a':1}}
def intersection_eq(a,b):return all(beh[a][z]==beh[b][z] for z in beh[a].keys()&beh[b].keys())
def totalized_eq(a,b):return all(beh[a].get(z,'REJECT')==beh[b].get(z,'REJECT') for z in beh[a].keys()|beh[b].keys())
tri=(intersection_eq('hA','hB'),intersection_eq('hB','hC'),intersection_eq('hA','hC'));assert tri==(True,True,False)
# E1/E2 one-step embed checks can silently fail later unless simulation all reachable lifts.
# Old T(0)=1,T(1)=1; canonical n=(q,0); extra bit changes on first transition.
T=lambda x:1
embed=lambda x:(x,0)
project=lambda n:n[0]
def L(n): return (1,1) if n[1]==0 else (0,1)
assert all(project(L(embed(q)))==T(q) for q in (0,1))
trajectory=[embed(0)]
for _ in range(2):trajectory.append(L(trajectory[-1]))
assert list(map(project,trajectory))==[0,1,0]
# Counterexample E1 unperturbed equal yet differing causal intervention; can claim implication only under commuting intervention lift.
# Input normal always x=0; an independent intervention sets x=1.
ordinary={'old':0,'new':0};intervened={'old':1,'new':0}
result={'reviewed':'5091f9e042cbffa343d26bcc6a1c9484c3201c6a','native_steps':0,'abstract':{'permutations':len(perms),'occupancies':len(occs),'comparisons':abstract,'aut':aut,'singleton_all_equivariant':len(single),'non_equivariant_fixed':sum(not x['equivariant'] for x in abstract),'original_witness':w},'frozen_alloc_orbit':{'archive_index':idx,'tick':t,'before':r['before'],'after':r['after'],'relation_derivations':138,'arms':list(orbit.values()),'comparisons':comparisons,'automorphisms':actual_aut,'non_equivariant':sum(not x['equivariant'] for x in comparisons)},'checker_negative_controls':neg,'history_partial_domain':{'beh':beh,'intersection_equal_AB_BC_AC':tri,'totalized_equal_AB_BC_AC':[totalized_eq('hA','hB'),totalized_eq('hB','hC'),totalized_eq('hA','hC')]},'one_step_vs_iterated':{'old':[0,1,1],'new':trajectory,'new_projection':list(map(project,trajectory)),'canonical_one_step_all':True},'causal_intervention_scope':{'ordinary':ordinary,'intervention':intervened}}
print(json.dumps(result,sort_keys=True,separators=(',',':')))
