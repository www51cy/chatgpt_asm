#!/usr/bin/env python3
"""D: source-bound, zero-step finite computation of M8 two-source algebra.
No new candidate, no machine trajectory. Evidence gate negative on temporary root.
"""
import ast, collections, gzip, hashlib, itertools, json, pathlib, sys, tempfile
ROOT=pathlib.Path(__file__).resolve().parents[2]
sys.path.insert(0,str(ROOT/'artifacts/J1_SPECIFIC_RELATION_REACHABILITY'))
import j1_refutation_checker as j
SRC=ROOT/'artifacts/M8_MINIMAL_UNIT_WHOLE_COMPOSITION/m8_candidate.py'
V=list(itertools.product(range(3),repeat=3))
def main():
    raw=SRC.read_bytes()
    assert hashlib.sha1(b'blob '+str(len(raw)).encode()+b'\0'+raw).hexdigest()=='65b4558367ee412b437b9eff155e55bcaafaf2e1'
    tree=ast.parse(raw)
    ev=next(n for n in tree.body if isinstance(n,ast.FunctionDef) and n.name=='eval_rule')
    ns={};exec(compile(ast.Module(body=[ev],type_ignores=[]),str(SRC),'exec'),ns)
    rule=ns['eval_rule']
    # extract actual first formation algebra assignments (no stage/step or state transition).
    targets={}
    for n in ast.walk(tree):
        if isinstance(n,ast.Assign) and len(n.targets)==1 and isinstance(n.targets[0],ast.Name):
            k=n.targets[0].id
            if k in ('ysum','pb','coeff_sum','new_p') and 580<=n.lineno<=592:targets[k]=n
    assert set(targets)=={'ysum','pb','coeff_sum','new_p'}
    code=compile(ast.Module(body=[targets[k] for k in ('ysum','pb','coeff_sum','new_p')],type_ignores=[]),str(SRC),'exec')
    def form(a,b,R,x,y):
        e={'eff':[{'base':0,'output_map':x},{'base':12,'output_map':y}],
           'units':[{'base':0,'p':(1,)+a},{'base':12,'p':(1,)+b}],
           'R':R,'TOKEN_READY':1}
        exec(code,e);return e['new_p'][1:]
    per=[]; total=0
    for R in V:
        outputs={p:rule((1,)+p,R) for p in V}
        rev=collections.defaultdict(set);product_pairs=set();coeffpairs=collections.defaultdict(int)
        for a,b in itertools.product(V,repeat=2):
            x,y=outputs[a],outputs[b];P=form(a,b,R,x,y);total+=1
            product_pairs.add((x,y));rev[P].add((x,y));coeffpairs[P]+=1
        k=len(set(outputs.values()))
        per.append({'R':R,'single_product_states':k,'distinct_product_pairs':len(product_pairs),
                    'formed_coeff_states':len(rev),'max_distinct_product_pairs_per_formed_coeff':max(map(len,rev.values())),
                    'min_distinct_product_pairs_per_formed_coeff':min(map(len,rev.values())),
                    'all_product_pairs_recoverable_from_formed_coeff':all(len(s)==1 for s in rev.values()),
                    'max_coeff_pair_preimage':max(coeffpairs.values())})
    # Actual M8 coefficient-plus-product terms can cancel one source entirely
    # even where both product weights are nonzero. Witness fixed R values.
    cancellation=[]
    for R,which in [((2,0,0),0),((1,0,0),1)]:
        zero=(0,0,0);other=(1,1,1);baseline=None;product_set=set();formed_set=set()
        for p in V:
            a,b=(p,other) if which==0 else (other,p)
            x=rule((1,)+a,R);y=rule((1,)+b,R)
            product_set.add((x,y)[which]);formed_set.add(form(a,b,R,x,y))
        assert len(product_set)==27 and len(formed_set)==1
        cancellation.append({'R':R,'source_index_0based':which,'distinct_source_products':len(product_set),'distinct_formed_coeffs':len(formed_set),'formed_coeff':next(iter(formed_set))})
    hist=collections.Counter((r['single_product_states'],r['distinct_product_pairs'],r['formed_coeff_states'],r['max_distinct_product_pairs_per_formed_coeff'],r['all_product_pairs_recoverable_from_formed_coeff']) for r in per)
    # F2 already established equal 27 fibres. New controls distinguish weighted product contribution from complete source identity.
    def weighted(x,y):return tuple((a+2*b)%3 for a,b in zip(x,y))
    def recover_y(P,x):return tuple((2*(p-a))%3 for p,a in zip(P,x))
    changed=0; total_interventions=0;decode_ok=0;fib=collections.Counter()
    for x,y in itertools.product(V,repeat=2):
        P=weighted(x,y);fib[P]+=1;decode_ok+=recover_y(P,x)==y
        for s in (0,1):
            for k in range(3):
                for delta in (1,2):
                    u,v=list(x),list(y); w=(u,v)[s];w[k]=(w[k]+delta)%3
                    total_interventions+=1;changed+=weighted(u,v)!=P
    assert changed==total_interventions==8748 and decode_ok==729 and set(fib.values())=={27}
    # J1 evidence can still be replaced with arbitrary one-file dirs when pins preserved;
    # exact 11 PINS copy is intentional, all M1-M7 independent original audit files absent.
    with tempfile.TemporaryDirectory() as tmp:
        root=pathlib.Path(tmp)
        for rel in j.PINS:
            p=root/rel;p.parent.mkdir(parents=True,exist_ok=True);p.write_bytes((ROOT/rel).read_bytes())
        arch=root/'artifacts/U1_R_G1/world.jsonl.gz';arch.parent.mkdir(parents=True);arch.write_bytes(j.ARCHIVE.read_bytes())
        for r in j.check_archive_and_evidence()['m1_m8_dirs']:
            d=root/'artifacts'/r['dir'];d.mkdir(parents=True);(d/'unrelated.txt').write_text('not scientific evidence')
        old=(j.ROOT,j.SCI,j.ARCHIVE)
        try:
            j.ROOT=root;j.SCI=root/'science/Q-GAP13-5_UH2_CONTINUOUS';j.ARCHIVE=arch
            fake=j.main()
            arch.unlink()
            try:j.main();missing='returned'
            except Exception as e:missing=type(e).__name__
        finally:j.ROOT,j.SCI,j.ARCHIVE=old
    raw_d8=(ROOT/'science/Q-GAP13-5_UH2_CONTINUOUS/d_m8_independent_result.json.gz').read_bytes()
    assert hashlib.sha256(raw_d8).hexdigest()==j.PINS['science/Q-GAP13-5_UH2_CONTINUOUS/d_m8_independent_result.json.gz']
    found=[]
    def walk(v,path):
        if isinstance(v,dict):
            if isinstance(v.get('events'),list):
                pro=[e for e in v['events'] if e.get('kind')=='M8_PRODUCE']
                for e in v['events']:
                    if e.get('kind') in ('M8_FORM','M8_FORM_REPLACE') and len(e.get('reads_effective_products',[]))==2:
                        found.append({'record_path':path,'producers':len(pro),'runtime_operands':sorted({tuple(a['runtime_operand']) for a in pro}),'new_p':e.get('new_p')})
            for k,w in v.items():walk(w,path+'/'+k)
        elif isinstance(v,list):
            for i,w in enumerate(v):walk(w,path+'/'+str(i))
    walk(json.loads(gzip.decompress(raw_d8)),'')
    print(json.dumps({'native_step_calls':0,'archived_two_source_formation_events':found,'actual_M8_source_blob':'65b4558367ee412b437b9eff155e55bcaafaf2e1','fixed_R_coefficient_pairs_evaluated':total,
        'conditional_cases':per,'actual_formation_cancellation':cancellation,'conditional_summary':[{'single_product_states':k[0],'product_pairs':k[1],'formed_coeff_states':k[2],'max_product_pairs_per_P':k[3],'recoverable':k[4],'R_count':v} for k,v in sorted(hist.items())],
        'weighted_product_only':{'interventions':total_interventions,'changed':changed,'outputs':len(fib),'fiber_sizes':sorted(set(fib.values())),'recover_y_given_P_and_x':decode_ok,'scope':'fixed source coefficients and runtime offset; pure algebra, not certified physical formation/consumer/cost'},
        'prior_evidence_substitution':{'full_checker_status':fake['status'],'pinned_11_originals':fake['archive_evidence']['all_pins_ok'],'arbitrary_file_m1_m8':fake['archive_evidence']['m1_m8_dirs_nonempty'],'missing_archive_result':missing}},indent=2,sort_keys=True))
if __name__=='__main__':main()
