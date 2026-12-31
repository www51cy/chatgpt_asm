"""D independent P1 zero-native archive and isolated mock-executor audit."""
import ast, copy, gzip, hashlib, itertools, json, pathlib, sys, tempfile, types
ROOT=pathlib.Path(__file__).resolve().parents[2]
P=ROOT/'artifacts/P1_SINGLE_LEGAL_EDGE_JOINT_W_CONSUMER'
sys.path.insert(0,str(P))
import p1_edge_checker as checker
import p1_candidate_edge as cand
from u1r import state as st
import m8_candidate as m8

def main():
    result=checker.main()
    recorded=json.loads((P/'p1_result.json').read_text())
    for x in (result,recorded):
        x['evidence_gate']['archive_gate'].pop('path')
        x['evidence_gate']['archive_gate']['gate'].pop('path')
    assert json.loads(json.dumps(result))==recorded
    rows=[json.loads(x) for x in gzip.decompress(checker.ARCHIVE.read_bytes()).splitlines()]
    after=[]; before=[]; qualifying=[]; n=0
    for i,row in enumerate(rows):
        b=row['image']['base'];mat=tuple(b['rows'][1][st.M:st.BORN])
        us=m8.recognize_units(mat)
        if us:after.append({'index':i,'unit_bases':[u['base'] for u in us]})
        if len([u for u in us if u['token_ready'] and all(mat[k]!=3 for k in u['product'])])>=2:qualifying.append(i)
        if i%8:
            p=rows[i-1]['image']['base']
            w=st.HistoryWorld(st.World(p['profile'],tuple(map(tuple,p['rows'])),p['tick'],tuple(p['tape']),p['cursor'],p['credit']),tuple(map(tuple,row['history'])))
            n+=1
            us=m8.recognize_units(w.base.rows[1][st.M:st.BORN])
            if us:before.append({'index':i,'unit_bases':[u['base'] for u in us]})
    assert n==280 and len(after)==len(before)==1 and not qualifying
    d8=json.loads(gzip.decompress(checker.D_M8_GZ.read_bytes()))
    chain=d8['nine_step_chain']; assert len(chain)==9
    # Cross-check main entry's actual structured missing/corrupt/one-row rejection.
    with tempfile.TemporaryDirectory() as td:
        q=pathlib.Path(td)
        (q/'bad').write_bytes(b'invalid')
        (q/'first').write_bytes(gzip.compress(json.dumps(rows[0]).encode()+b'\n'))
        failures={p.name:checker.main_with_archive(p)['status'] for p in (q/'missing',q/'bad',q/'first')}
    assert set(failures.values())=={'P1_ARCHIVE_GATE_FAIL'}
    # Compile only candidate function AST in fresh mock namespace. No actual
    # candidate authorization function called; no actual u1r.step available.
    tree=ast.parse((P/'p1_candidate_edge.py').read_text())
    f=next(x for x in tree.body if isinstance(x,ast.FunctionDef) and x.name=='execute_one_authorized_edge')
    f.name='mock_execute'
    code=compile(ast.Module(body=[f],type_ignores=[]),'<isolated-mock-executor>','exec')
    pre,raw=cand.load_prestate()
    calls=[]
    def fake_step(state):
        calls.append(state.digest())
        # Deliberately fabricated NO-transition endpoint, not legal-edge evidence.
        return state,{'accepted':[]}
    ns=dict(vars(cand))
    ns['u1r']=types.SimpleNamespace(step=fake_step)
    ns['AUTH_TOKEN']='mock-only'
    exec(code,ns)
    x=ns['mock_execute']('mock-only')
    y=ns['mock_execute']('mock-only')
    assert len(calls)==2 and x==y and x['status']=='P1_ONE_EDGE_COMPLETED'
    assert not x['old_material_writes']
    # Force an insensitive R=0 only in the mock, checking status contract as code.
    m8mock=types.SimpleNamespace(**vars(m8))
    m8mock.runtime_operand=lambda s,l:((0,0,0),{'mock':True})
    ns['m8']=m8mock
    z=ns['mock_execute']('mock-only')
    assert z['status']=='P1_ONE_EDGE_COMPLETED' and not z['q_changes_consumer_product']
    # Protected same-value write from mock ledger should stop atomically.
    ns['m8']=m8
    def fake_conflict(state):
        return state,{'accepted':[{'actor':0,'address':0,'word':[0,0,0,0],'kind':'MOCK','writes':[[[1,st.M+84],state.base.rows[1][st.M+84]]]}]}
    ns['u1r']=types.SimpleNamespace(step=fake_conflict)
    conflict=ns['mock_execute']('mock-only')
    assert conflict['status']=='P1_STOP_PROTECTED_CONFLICT_ATOMIC' and 84 in conflict['protected_conflict_cells']
    print(json.dumps({'reviewed':'fcaa51e49c88915c9f8bf23eef50c62d90feff43','native_step_calls':0,
        'pins':result['evidence_gate']['pins']['file_count'],'result_reproduced_excluding_host_paths':True,
        'archive_scan':{'rows':len(rows),'reconstructed':n,'after':after,'before':before,'qualifying_after':qualifying,'chain_entry_keys':[sorted(r) for r in chain]},
        'main_failures':failures,'prestate_sha256':hashlib.sha256(raw).hexdigest(),
        'mock_only':{'repeated_calls':2,'same_start_digest':calls[0]==calls[1],'completed_without_accepted_ledger':x['status'],'old_material_writes':x['old_material_writes'],
          'unique_write_offsets':x['candidate_write_assignments'],'no_post_checkpoint_bytes':'post_checkpoint' not in x,'no_legacy_checkpoint_bytes':'legacy_checkpoint' not in x,
          'insensitive_control_status':z['status'],'insensitive_q_changes':z['q_changes_consumer_product'],'protected_conflict':conflict},
        'scope':'mock function AST only with stubbed step; never native, fixed prestate synthetic; mock outcomes test executor control flow, not physical reachability'},indent=2,sort_keys=True))
if __name__=='__main__':main()
