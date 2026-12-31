#!/usr/bin/env python3
"""F1 independent formal checks: archived fixed snapshots and pure relations, NO machine step."""
import sys, gzip, hashlib, json, itertools, importlib.util, types, tempfile, copy, contextlib, io, math
from pathlib import Path
root=Path(sys.argv[1]).resolve()
F=root/'artifacts/F1_MINIMAL_UNIT_UNIFIED_PHYSICS_COMPOSITION_FOUNDATION'
P=root/'science/Q-GAP13-5_UH2_CONTINUOUS'
sys.path.insert(0,str(F))
import f1_formal_checker as checker
import test_f1_formal_checker as tester
def canon(x):return json.dumps(x,sort_keys=True,separators=(',',':'),ensure_ascii=False).encode()
def sha(x):return hashlib.sha256(x).hexdigest()
d8raw=gzip.decompress((P/'d_m8_independent_result.json.gz').read_bytes())
assert sha(d8raw)=='9bc2877ffe026e681154e0d19ac58b8a227aae5164a505d413c377b1e8a41624'
d8=json.loads(d8raw)
assert len(d8['marker_loss'])==12 and len(d8['weighted_material_interventions'])==30 and len(d8['replacement_full_maps'])==2
# Independent exact arithmetic: evaluate matrix as linear columns and use output cardinality for rank.
V=list(itertools.product(range(3),repeat=3)); ranks={1:0,2:0,3:0}; maps=set()
for a,b,c in V:
    cols=((a+1,b,c),(b,c+1,a),(c,a,b+1))
    linear=[tuple(sum(col[j]*x for col,x in zip(cols,r))%3 for j in range(3)) for r in V]
    ranks[{3:1,9:2,27:3}[len(set(linear))]]+=1
    maps.add(tuple(tuple((v+k)%3 for v,k in zip(y,(1,2,1))) for y in linear))
assert ranks=={1:3,2:15,3:9} and len(maps)==27
marker_counts=[]
for base in range(3):
    markers=set()
    for a,b,c in V:
        digits=(base,a,b,c,1,(2*a+b+1)%3,(b+2*c+2)%3)
        A=sum((i+1)*v for i,v in enumerate(digits))%3
        B=(sum(digits)+1)%3
        assert B==(base+2)%3
        markers.add(tuple((A+k*B)%3 for k in range(6)))
    marker_counts.append(len(markers))
assert marker_counts==[3,3,3]
# All 5-bit states with disjoint supports and an independent bit.
local_checks=0; global_kills=0
for s in itertools.product((0,1),repeat=5):
    pre=(s[0]==s[1],s[2]==s[3])
    t=s[:4]+(1-s[4],)
    post=(t[0]==t[1],t[2]==t[3])
    assert pre==post
    local_checks+=2
    if s[4] and all(pre):global_kills+=1
assert global_kills==4
# Pure checker/test negative controls; corruption in temp, authentic archive never modified.
mutations=[]
with tempfile.TemporaryDirectory() as tmp:
    saved=checker.D8_GZ
    for name,change in [
        ('empty_marker_cases',lambda d:d.__setitem__('marker_loss',[])),
        ('one_replacement_case',lambda d:d.__setitem__('replacement_full_maps',d['replacement_full_maps'][:1])),
        ('wrong_weight_pattern', lambda d:next(x for x in d['weighted_material_interventions'] if x['changes_formation']).__setitem__('source_base',12)),
    ]:
        d=copy.deepcopy(d8);change(d)
        q=Path(tmp)/'mutated.json.gz';q.write_bytes(gzip.compress(canon(d),mtime=0));checker.D8_GZ=q
        rr=checker.main()
        try:
            with contextlib.redirect_stdout(io.StringIO()):tester.main()
            accepted=True
        except AssertionError:accepted=False
        assert rr['status']=='F1_FORMAL_CHECKS_PASS' and accepted
        mutations.append({'case':name,'changed_hash':rr['checks']['d8_counterexample_verification']['d8_logical_sha256'],'checker_status':rr['status'],'test_accepted':accepted,'data_checks':rr['checks']['d8_counterexample_verification']})
    checker.D8_GZ=saved
# Load only exact frozen state and relation decoder, never import u1r.__init__, physical, transition, or call step/advance.
core=root/'bases/U1-R/src/u1r'
pkg=types.ModuleType('frozen_formal');pkg.__path__=[str(core)];sys.modules[pkg.__name__]=pkg
def load(name):
    spec=importlib.util.spec_from_file_location('frozen_formal.'+name,core/(name+'.py'))
    mod=importlib.util.module_from_spec(spec);sys.modules[spec.name]=mod;spec.loader.exec_module(mod);return mod
st=load('state');rel=load('relations')
archive=root/'artifacts/U1_R_G1/world.jsonl.gz'
raw=archive.read_bytes();plain=gzip.decompress(raw)
assert sha(raw)=='4b938e583df5334783964badc241ccb0b234dada79842f7012c4936964fab04c'
assert sha(plain)=='519b0ad2ba027f3aaaaa5a7f233427808ce6cf781aeae931a89763293747fa80'
records=[json.loads(x) for x in plain.splitlines()]
idx=next(i for i,x in enumerate(records) if x['profile']=='unified' and x['tick']==40881)
r=records[idx];assert idx%8==0 and r['allocation']==[0] and r['active']==[1] and r['occupied']==[1] and r['age_releases']==r['gate']==[]
H=tuple(map(tuple,r['history']));X=tuple(map(tuple,r['pre_rel']));t=r['tick']
tape=tuple(x['token'] for x in records[idx:idx+8])
before=st.HistoryWorld.from_base(st.World('unified',H,t,tape))
assert before.digest()==r['before'] and st.HistoryWorld.restore(st._checkpoint(r['image'])).digest()==r['after']
assert H[0]==H[2] and X[0]==X[2] and H[1][st.CHILD]==X[1][st.CHILD]==0
perm={0:2,1:1,2:0}
def sigma(rr):
    out=[None]*3
    for j,row in enumerate(rr):
        row=list(row)
        for field in (st.PARENT,st.CHILD):
            h=row[field]
            if h:row[field]=st.handle(perm[(h>>1)&255],h>>9)
        out[perm[j]]=tuple(row)
    return tuple(out)
def encoding(relations):
    return [{'actor':q.actor,'address':q.address,'kind':q.kind,'reads':q.reads,'word':q.word,'writes':q.writes} for q in relations]
# Same relation derivation as archived but independently implement activation, conflict & write merge as pure finite algebra.
# No old transition function, AGE, INPUT or GATE is executed.
def algebra(h,x):
    assert st.legal(h,t) and st.legal(x,t)
    offered=[q for k in range(0,92,4) if (q:=rel.derive(x,1,k,t,(1,),(1,))) is not None]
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
o,a,z,co=algebra(H,X)
assert canon(encoding(o))==canon(r['offered']) and canon(encoding(a))==canon(r['accepted'])
assert canon(co)==canon(r['conflict']) and canon(z)==canon(r['image']['base']['rows'])
H2,X2=sigma(H),sigma(X)
assert st.legal(H2,t) and st.legal(X2,t)
o2,a2,z2,co2=algebra(H2,X2)
assert [(q.actor,q.address,q.kind) for q in a2]==[(q.actor,q.address,q.kind) for q in a]
assert z2[0][st.S]==1 and z2[2][st.S]==0 and sigma(z)[0][st.S]==0 and sigma(z)[2][st.S]==1 and z2!=sigma(z)
# Full base input is legal, profile and same tape/resource preserved. Physical pre-stage commutes here by source:
# single active row1, identical content/control except stale parent handle renaming, no releases/gates.
pre2=st.HistoryWorld.from_base(st.World('unified',H2,t,tape))
assert pre2.base.rows==H2
equiv={'tick':t,'profile':r['profile'],'archive_index':idx,'archive_before':r['before'],'archive_after':r['after'],'original_before':before.image(),'permuted_before':pre2.image(),'original_pre_rel':X,'permuted_pre_rel':X2,'original_offered':encoding(o),'permuted_offered':encoding(o2),'original_accepted':encoding(a),'permuted_accepted':encoding(a2),'original_after_rows':z,'permuted_after_rows':z2,'expected_sigma_after_rows':sigma(z),'original_allocated':[0],'permuted_allocated':[0],'equivariance_expected':[2],'equivariant':False,'relation_derivations':46}
# Cardinality and representational corrections.
Q=0x110000-0x800+1
bounds=[{'L':L,'packed_information_lower_bits':(Q**L-1).bit_length(),'fixed_21bit_tokens':21*L} for L in (1,64,1024)]
assert Q==1112065 and bounds[-1]['packed_information_lower_bits']<bounds[-1]['fixed_21bit_tokens']
# Independent X and H for 3 legal live rows: no handles, same epoch, all 92 ternary materials in each.
legal_material_pairs=3**(2*3*92); lower=(legal_material_pairs-1).bit_length();assert lower>676
sample=[list(st.free(1)) for _ in range(3)]
for j in range(3):sample[j][st.S]=2;sample[j][st.M:st.BORN]=[0]*92
sample=tuple(map(tuple,sample));assert st.legal(sample,0)
# Finite historical property need not distinguish full history; trusted transition, ever seen 1.
history_cases=0
for n in range(9):
    for h in itertools.product((0,1),repeat=n):
        state=0
        for e in h:state|=e
        assert state==int(1 in h)
        history_cases+=1
# Per-source injectivity vs joint recoverability; exact 729 pairs.
groups={}
for x,y in itertools.product(V,repeat=2):
    out=tuple((u+v)%3 for u,v in zip(x,y));groups.setdefault(out,[]).append((x,y))
assert len(groups)==27 and set(map(len,groups.values()))=={27}
result={'reviewed':'0e7e0fa3eece045f1a04fa96c9b141c5e3a8aa6d','native_steps':0,'independent_affine_maps':len(maps),'rank_distribution':ranks,'marker_classes_per_base':marker_counts,'outside_support_checks':local_checks,'global_kill_witnesses':global_kills,'checker_negative_controls':mutations,'frozen_alloc_permutation':equiv,'token_cardinality':Q,'tape_bounds':bounds,'material_history_only_lower_bits':lower,'finite_history_property_cases':history_cases,'per_source_injective_sum_joint_fibres':{'input_pairs':729,'outputs':len(groups),'preimages_each':27}}
print(json.dumps(result,sort_keys=True,separators=(',',':')))
