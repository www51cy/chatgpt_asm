"""D independent P1v2 controls; NO real native step or live claim."""
import sys,pathlib,json,tempfile,hashlib,itertools,collections,base64
ROOT=pathlib.Path(__file__).resolve().parents[2]
P=ROOT/'artifacts/P1V2_SINGLE_LEGAL_EDGE_EXECUTOR_CORRECTION'
sys.path.insert(0,str(P))
import p1v2_executor as ex
import p1v2_executor_core as core
import p1v2_test_harness as h
import p1v2_correction_checker as ck
import u1r
def main():
    actual=u1r.step
    real_count=0
    def forbidden(*a,**k):
        nonlocal real_count
        real_count+=1
        raise AssertionError('real step forbidden')
    u1r.step=forbidden
    results={}
    try:
        # independent pinned bytes and verified prestate
        st,pre,pinfo=ex.verify_pins_and_prestate_single_buffer()
        assert pinfo['ok']
        manifest=json.loads(ex.PIN_MANIFEST_PATH.read_bytes())
        assert all(hashlib.sha256((ROOT/p).read_bytes()).hexdigest()==v for p,v in manifest['files'].items())
        results['manifest_pins']=len(manifest['files'])
        results['frozen_core_pins']=[p for p in manifest['files'] if p.startswith('bases/U1-R/')]
        with tempfile.TemporaryDirectory() as tmp:
            td=pathlib.Path(tmp)
            root=h.prepare_claim_root(td/'normal')
            stub,c=h.make_identity_stub()
            first=h.run_mock(root,stub); second=h.run_mock(root,stub)
            assert first['status']=='P1V2_COMPLETED' and second['status']=='P1V2_ALREADY_CONSUMED' and c['count']==1
            ev=pathlib.Path(first['evidence_dir'])
            for name,rec in first['evidence_files'].items():
                b=(ev/name).read_bytes(); assert len(b)==rec['bytes'] and hashlib.sha256(b).hexdigest()==rec['sha256']
            for name in ('prestate.checkpoint','legacy_after.checkpoint','poststate.checkpoint'):
                raw=(ev/name).read_bytes(); assert core.st.HistoryWorld.restore(raw).checkpoint()==raw
            results['normal']={'status':first['status'],'repeat':second['status'],'stub_calls':c['count'],'files':sorted(first['evidence_files']),'assignments':first['explicit_assignment_count'],'unique':first['unique_material_cells'],'credit':first['resource_cost']}
            root=h.prepare_claim_root(td/'exception')
            stub,c=h.make_exception_stub()
            r=h.run_mock(root,stub)
            results['step_exception']={'status':r['status'],'reported_calls':r['step_function_calls'],'actual_stub_calls':c['count'],'repeat':h.run_mock(root,stub)['status'],'files':sorted(r['evidence_files'])}
            orig=core.run_staged_overlay
            def bad(*a,**k):raise RuntimeError('injected post-step overlay exception')
            core.run_staged_overlay=bad
            try:
                root=h.prepare_claim_root(td/'overlay_exception')
                stub,c=h.make_identity_stub()
                r=h.run_mock(root,stub)
                results['post_step_exception']={'status':r['status'],'calls':c['count'],'files':sorted(r['evidence_files']),'repeat':h.run_mock(root,stub)['status']}
            finally:core.run_staged_overlay=orig
            orig=ex._append_fsync
            def bad_receipt(*a,**k):raise OSError('injected receipt append failure')
            ex._append_fsync=bad_receipt
            try:
                root=h.prepare_claim_root(td/'receipt_exception')
                stub,c=h.make_identity_stub()
                r=h.run_mock(root,stub)
                results['receipt_append_failure']={'status':r['status'],'receipt_b_lines':len((root/'receipt_b.jsonl').read_text().splitlines()),'result_files':sorted(r['evidence_files'])}
            finally:ex._append_fsync=orig
        # Independent math: product sum is A_R W (affine constants cancel).
        P0=(0,2,2); Q=(1,1,0); W=tuple((p+2*q)%3 for p,q in zip(P0,Q))
        def A(r,p):return tuple(sum(p[j]*r[(j-i)%3] for j in range(3))%3 for i in range(3))
        def E(r,p):return tuple((a+b+c)%3 for a,b,c in zip(A(r,p),r,(1,2,1)))
        cases=[]
        for r in itertools.product(range(3),repeat=3):
            X=E(r,P0);Y=E(r,Q);V=tuple((x+2*y)%3 for x,y in zip(X,Y)); assert V==A(r,W)
            C=E(r,V); removed=E(r,X); Q0=E(r,(0,0,0)); V0=tuple((x+2*y)%3 for x,y in zip(X,Q0))
            cases.append({'R':r,'V':V,'W':W,'new_product':C,'old_W_product':E(r,W),'delete_product_changes':C!=removed,'change_Q_to_zero_changes':C!=E(r,V0)})
        results['relation']={'cases':cases,'V_eq_W_count':sum(c['V']==c['W'] for c in cases),'output_eq_W_count':sum(c['new_product']==c['old_W_product'] for c in cases),'delete_product_sensitive':sum(c['delete_product_changes'] for c in cases),'Q_coeff_sensitive':sum(c['change_Q_to_zero_changes'] for c in cases),'delete_sensitive_but_Q_coeff_insensitive_count':sum(c['delete_product_changes'] and not c['change_Q_to_zero_changes'] for c in cases)}
        # Scope: absence of native authorization/actual use confirmed in isolated test only.
        results['native_calls']=real_count
        assert real_count==0
    finally:u1r.step=actual
    print(json.dumps(results,indent=2,sort_keys=True))
if __name__=='__main__':main()
