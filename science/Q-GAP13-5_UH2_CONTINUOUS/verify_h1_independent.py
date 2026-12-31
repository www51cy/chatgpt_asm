#!/usr/bin/env python3
"""D H1: exact finite derive identity bound, scope counterexamples and reference gate negatives.
No machine step, advance or new natural trajectory.
"""
import collections, copy, gzip, hashlib, itertools, json, pathlib, sys, tempfile
ROOT=pathlib.Path(__file__).resolve().parents[2]
sys.path[:0]=[str(ROOT/'artifacts/H1_MINIMAL_UNIT_RELATION_CONSTRUCTION'),str(ROOT/'bases/U1-R/src')]
import h1_refutation_checker as h
from u1r import state as st
from u1r.relations import derive
def sha(b):return hashlib.sha256(b).hexdigest()
def main():
    raw=h.ARCHIVE.read_bytes(); logical=gzip.decompress(raw)
    assert (sha(raw),sha(logical))==(h.ARCHIVE_GZ_SHA,h.ARCHIVE_LOGICAL_SHA)
    rows=[json.loads(l) for l in logical.splitlines()]
    # Exact supported key count, not complete relation identity. Legal fixed
    # independent snapshots; no transition, just relation derive.
    keys=set(); rejected=collections.Counter(); kinds=collections.Counter()
    for j,k,word in itertools.product(range(3),range(0,92,4),itertools.product(range(3),repeat=4)):
        child=(j+1)%3
        rr=[st.free(1) for _ in range(3)]
        actor=[1,2,0,0,1,0,0,st.handle(child,1),0]+[0]*92+[0]
        actor[st.M+k:st.M+k+4]=word
        rr[j]=tuple(actor)
        rr[child]=(1,1,0,0,0,0,st.handle(j,1),0,0)+(0,)*92+(0,)
        rr=tuple(rr); assert st.legal(rr,0)
        audit={};r=derive(rr,j,k,0,(j,child),(j,),audit=audit)
        if r is None:rejected[audit['reason']]+=1
        else:
            keys.add((j,k,r.kind,r.word));kinds[r.kind]+=1
    assert len(keys)==3*23*63 and rejected=={'unsupported-control':3*23*18}
    groups=collections.defaultdict(set)
    examples=collections.defaultdict(list)
    accepted=0; offered=0; observed=set()
    for i,row in enumerate(rows):
        for rel in row['offered']:
            offered+=1
            key=(rel['actor'],rel['address'],rel['kind'],tuple(rel['word']))
            assert key in keys
            observed.add(key)
            payload=json.dumps([rel['reads'],rel['writes']],sort_keys=True)
            groups[key].add(payload)
            examples[key].append((i,row['tick'],rel))
        for rel in row['accepted']:
            accepted+=1
            assert (rel['actor'],rel['address'],rel['kind'],tuple(rel['word'])) in keys
            assert rel in row['offered']
    coll=[k for k,v in groups.items() if len(v)>1]
    write_example=None
    for key in coll:
        a=examples[key][0]
        b=next((x for x in examples[key][1:] if x[2]['writes']!=a[2]['writes']),None)
        if b is not None:
            write_example={'key':key,'first':{'index':a[0],'tick':a[1],'writes':a[2]['writes']},'second':{'index':b[0],'tick':b[1],'writes':b[2]['writes']}}
            break
    assert write_example
    # Strict reference checker compared against actual frozen state legal domain:
    # start from true authenticated archive postimage, priority identity.
    img=rows[0]['image']; b=img['base']
    def caps(rr):return tuple((tuple(r[:9]),tuple(r[9:101]),(r[101],)) for r in rr)
    s=dict(capsules=caps(b['rows']),history_capsules=caps(img['history']),profile=b['profile'],tick=b['tick'],tape=tuple(b['tape']),cursor=b['cursor'],credit=b['credit'],priority=(0,1,2))
    def old_legal(q):
        try:
            def join(cs):return tuple(tuple(a)+tuple(m)+tuple(t) for a,m,t in cs)
            st.HistoryWorld(st.World(q['profile'],join(q['capsules']),q['tick'],q['tape'],q['cursor'],q['credit']),join(q['history_capsules']))
            return True
        except (ValueError,TypeError):return False
    assert old_legal(s) and h.validate_reference_state_domain(s)[0]
    cases={}
    def test(name,fn):
        q=copy.deepcopy(s);fn(q);cases[name]={'reference_accepts':h.validate_reference_state_domain(q)[0],'frozen_accepts':old_legal(q)}
    def cell(q,part,slot,seg,index,val):
        cs=list(q[part]); c=list(cs[slot]);a=list(c[seg]);a[index]=val;c[seg]=tuple(a);cs[slot]=tuple(c);q[part]=tuple(cs)
    for name,k,v in [('negative_token','tape',(-1,)),('surrogate_token','tape',(0xd800,)),('out_of_range_token','tape',(0x110001,)),('cursor_after_EOF','cursor',len(s['tape'])+1),('excess_credit','credit',st.GRANT+1),('tick_overflow','tick',2**64)]:
        test(name,lambda q,k=k,v=v:q.__setitem__(k,v))
    test('illegal_status',lambda q:cell(q,'capsules',1,0,st.S,4))
    test('negative_birth',lambda q:cell(q,'capsules',1,2,0,-1))
    test('hole_in_live',lambda q:cell(q,'capsules',1,1,0,3))
    test('epoch_out_of_range',lambda q:cell(q,'capsules',1,0,st.E,2**32))
    test('free_row_nonhole',lambda q:cell(q,'capsules',0,1,0,0))
    assert all(v=={'reference_accepts':True,'frozen_accepts':False} for v in cases.values()),cases
    nonfinite={x: bool(h.strict_json_loads('{"a":'+x+'}')) for x in ('NaN','Infinity','-Infinity')}
    # Actual full checker accepts empty directories as M1–M8 evidence.
    with tempfile.TemporaryDirectory() as tmp:
        root=pathlib.Path(tmp)
        paths=['M1_MACHINE_SYNTHESIS','M2_STRUCTURAL_CONSTRUCTION','M3_UNIFIED_ACTIVE_INHERITANCE','M4_JOINT_PRODUCTION_COMPOSITION','M5_ACCEPTED_WRITE_VERSIONED_ORGANIZATION','M6_ENDOGENOUS_ENTRY_UNIFIED_SEMANTICS','M7_COMMON_STATE_IDENTITY_RESOURCE_LAW','M8_MINIMAL_UNIT_WHOLE_COMPOSITION']
        for p in paths:(root/'artifacts'/p).mkdir(parents=True)
        orig=(h.ROOT,h.D8_GZ)
        try:
            h.ROOT=root;h.D8_GZ=root/'not_present.gz'
            rr=h.run()
        finally:h.ROOT,h.D8_GZ=orig
    # Same fixed operation vocabulary can form different function compositions.
    # NAND alone realizes NOT, AND, OR; no extra primitive.
    nand=lambda a,b:1-(a&b)
    ins=list(itertools.product((0,1),repeat=2))
    functions={'NAND':[nand(a,b) for a,b in ins],'AND':[nand(nand(a,b),nand(a,b)) for a,b in ins],'OR':[nand(nand(a,a),nand(b,b)) for a,b in ins]}
    assert len({tuple(v) for v in functions.values()})==3
    print(json.dumps({'zero_machine_step':True,'derive_calls':3*23*81,'actual_schema_keys':len(keys),'unsupported_words':dict(rejected),'kind_counts':dict(kinds),'archive_offered':offered,'archive_accepted':accepted,'archive_distinct_schema_keys':len(observed),'schema_keys_multiple_payloads':len(coll),'same_schema_different_write_example':write_example,'reference_domain_counterexamples':cases,'strict_json_nonfinite_accepted':nonfinite,'empty_M1_M8_dirs_missing_D8':{'checker_status':rr['refutation_status'],'assets_present':rr['m1_m8_assets_present']},'fixed_primitive_composition_example':{'inputs':ins,'truth_tables':functions,'scope':'abstract mathematical counterexample, not ASM endogenous formation proof'}},indent=2,sort_keys=True))
if __name__=='__main__':main()
