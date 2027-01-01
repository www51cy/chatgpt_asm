"""D P1-v3 zero-native independent identity, existing regressions and result-write failure."""
import sys,pathlib,json,tempfile,hashlib
ROOT=pathlib.Path(__file__).resolve().parents[2]
P=ROOT/'artifacts/P1V3_EXACT_FROZEN_IDENTITY_AND_FAILURE_EVIDENCE_CLOSURE'
sys.path.insert(0,str(P))
import p1v3_executor as ex
import p1v3_test_harness as h
import test_p1v3_correction as tests
import p1v3_correction_checker as ck
import u1r
HEAD='edb61fdaf3b502fa6458747573f9936d173ca812'
def main():
    actual=u1r.step
    oldhead=ex.current_git_head
    real_calls=0
    def forbidden(*a,**k):
        nonlocal real_calls
        real_calls+=1
        raise AssertionError('native forbidden')
    u1r.step=forbidden
    result={}
    try:
        # Verify 106 runtime manifest entries and 20 frozen files on exact fetched bytes;
        # compare imported nine pins to external expected.
        state,raw,info=ex.verify_pins_and_prestate_single_buffer()
        assert info['ok'] and info['pin_count']==106 and info['frozen_expected_files']==20
        manifest=json.loads(ex.PIN_MANIFEST_PATH.read_bytes())
        exp=json.loads(ex.FROZEN_EXPECTED_PATH.read_bytes())
        sha=lambda b:hashlib.sha256(b).hexdigest()
        assert all(sha((ROOT/p).read_bytes())==v for p,v in manifest['files'].items())
        assert all(sha((ROOT/p).read_bytes())==v for p,v in exp['all_frozen_files'].items())
        assert dict(u1r._LOADED_CORE_PINS)==exp['u1r_loaded_core_pins']
        result['identities']=info
        result['actual_git_head_in_mirror']=oldhead()
        # API object identity pinned to HEAD; scratch is not a git worktree.
        # Override HEAD getter ONLY for isolated nonphysical mock suite.
        ex.current_git_head=lambda:HEAD
        # The submitted suite also replaces real step with its own trap.
        import contextlib,io
        with contextlib.redirect_stdout(io.StringIO()) as buf:tests.main()
        result['submitted_test_mock_head']=buf.getvalue().strip()
        assert result['submitted_test_mock_head']=='P1V3_TESTS_PASS'
        full=ck.main()
        result['checker_status']=full['status']
        result['checker_pin_count']=full['evidence_gate']['pins']['file_count']
        result['checker_forbidden_calls']=full['real_u1r_step_forbidden_calls']
        ctl=full['mock_fault_and_regression_controls']
        result['accepted_named_controls']={k:ctl[k] for k in ('step_exception','post_step_overlay_exception','legacy_checkpoint_export_fail','final_receipt_append_failure','loaded_core_pin_mismatch','identity_violations')}
        # Independent last-artifact fault: record_write catches _write_file_fsync
        # failure internally AFTER final receipt is persisted. No native call.
        with tempfile.TemporaryDirectory() as td:
            root=h.prepare_claim_root(pathlib.Path(td)/'mock-result-write-fail')
            stub,c=h.make_identity_stub()
            old=ex._write_file_fsync
            def fail_result(path,data):
                if pathlib.Path(path).name=='result.json':
                    raise OSError('D injected result.json write failure')
                return old(path,data)
            ex._write_file_fsync=fail_result
            try:r=h.run_mock(root,stub)
            finally:ex._write_file_fsync=old
            rec=[json.loads(x) for x in (root/'receipt_b.jsonl').read_text().splitlines()]
            repeat=h.run_mock(root,stub)
            exists=(pathlib.Path(r['evidence_dir'])/'result.json').exists()
            result['result_write_failure']={
               'status':r['status'],'result_evidence_persisted':r.get('result_evidence_persisted'),
               'result_json_exists':exists,'reported_evidence_files':sorted(r['evidence_files']),
               'final_receipt_status':rec[-1]['status'],'final_receipt_errors':rec[-1]['evidence_export_errors'],
               'final_receipt_persisted':r.get('final_receipt_persisted'),'stub_calls':c['count'],'repeat_status':repeat['status']}
            assert r['status']=='P1V3_COMPLETED' and rec[-1]['status']=='P1V3_COMPLETED' and not exists
            assert c['count']==1 and repeat['status']=='P1V3_ALREADY_CONSUMED'
        result['native_calls']=real_calls
        result['scope']='Only isolated mock/stub faults; exact remote bytes audited; HEAD getter override in mirror solely for mock controls; live sentinel absent; no native authorization'
        assert real_calls==0
    finally:
        u1r.step=actual
        ex.current_git_head=oldhead
    print(json.dumps(result,indent=2,sort_keys=True))
if __name__=='__main__':main()
