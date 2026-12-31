"""Independent D O1 checks: fixed-state material controls; no native transition."""
import sys, pathlib, json, itertools, hashlib, tempfile, collections
ROOT=pathlib.Path(__file__).resolve().parents[2]
sys.path.insert(0,str(ROOT/'artifacts/O1_JOINT_OLD_P_FUNCTION_AND_NEW_Q_CONTRIBUTION'))
import o1_joint_checker as o
V=list(itertools.product(range(3),repeat=3))
P=(0,2,2); q=(1,1,0); w=tuple((p+2*z)%3 for p,z in zip(P,q))
def eval_ind(p,r):
    return tuple((sum(p[j]*r[(j-i)%3] for j in range(3))+r[i]+(1,2,1)[i])%3 for i in range(3))
def outputs(d):
    return {e['base']:tuple(e['product']) for e in d['production'] if 'product' in e}
def replace_mat(la, mat):
    st=o.st
    rows=[list(x) for x in la.base.rows]
    rows[1][st.M:st.BORN]=mat
    b=st.World(la.base.profile,tuple(tuple(r) for r in rows),la.base.tick,la.base.tape,la.base.cursor,la.base.credit)
    return st.HistoryWorld(b,la.history)
def main():
    # Source-independent direct formula census, material fixtures through real submitted local code.
    hist=collections.Counter(); base=[]; release=[]
    for r in V:
        mat=o.make_rule_material([(0,P),(12,q)])
        s,la,_=o.n1c.make_synthetic_pair(r,mat)
        f=o.joint_consumer_form(s,la,mat)
        z=o.produce_feedback(s,la,f['mat'])
        assert f['ok'] and z['ok'] and tuple(f['w'])==w
        assert outputs(z)=={0:eval_ind(P,r),12:eval_ind(q,r),24:eval_ind(w,r)}
        assert o.legal_checkpoint(z['mat'],la)['checkpoint_roundtrip']
        # Recreate release exactly, but keep original state0/history/tick/cursor;
        # recompute R rather than fabricate another history sum to recover target R.
        rel=list(z['mat']);rel[12:24]=[3]*12
        for ix,val in zip(o.m8.ORG_MARKER_CELLS,o.m8.org_markers([(b,tuple(rel[b:b+4]),tuple(rel[b+4:b+8])) for b in (0,24)])):rel[ix]=val
        fixed_la=replace_mat(la,tuple(rel))
        actual=o.produce_feedback(s,fixed_la,tuple(rel))
        rr=tuple(actual['runtime_R'])
        assert outputs(actual)=={0:eval_ind(P,rr),24:eval_ind(w,rr)}
        re_s,re_la,_=o.n1c.make_synthetic_pair(r,tuple(rel))
        remade=o.produce_feedback(re_s,re_la,tuple(rel))
        assert outputs(remade)=={0:eval_ind(P,r),24:eval_ind(w,r)}
        release.append({'R':r,'fixed_H_R':rr,'oldP_same':outputs(actual)[0]==outputs(z)[0],
          'w_same':outputs(actual)[24]==outputs(z)[24],'oldP_before':outputs(z)[0],
          'oldP_after':outputs(actual)[0],'w_before':outputs(z)[24],'w_after':outputs(actual)[24],
          'history_changed_to_retarget':s.history!=re_s.history,'fixed_H_legal':o.legal_checkpoint(actual['mat'],fixed_la)['checkpoint_roundtrip']})
        base.append({'R':r,'output':outputs(z)})
        # Direct all q material input variations; independently compare each output
        ds=set()
        for qi in V:
            mi=o.make_rule_material([(0,P),(12,qi)])
            si,li,_=o.n1c.make_synthetic_pair(r,mi)
            fi=o.joint_consumer_form(si,li,mi)
            pi=o.produce_feedback(si,li,fi['mat'])
            wi=tuple((x+2*y)%3 for x,y in zip(P,qi))
            assert pi['ok'] and outputs(pi)=={0:eval_ind(P,r),12:eval_ind(qi,r),24:eval_ind(wi,r)}
            ds.add(outputs(pi)[24])
        hist[len(ds)]+=1
    # The submitted main calls gate but opens archive unconditionally; verify actual entry.
    old=o.ARCHIVE
    with tempfile.TemporaryDirectory() as td:
        o.ARCHIVE=pathlib.Path(td)/'missing.gz'
        gate=o.safe_archive_gate(o.ARCHIVE)
        try:o.main()
        except Exception as e: missing={'gate_error':gate.get('error'),'main_exception':type(e).__name__}
        else:missing={'gate_error':gate.get('error'),'main_exception':None}
        finally:o.ARCHIVE=old
    # Ready flags alone don't certify production: input products all HOLE, yet form succeeds.
    r=(2,1,1); mat=o.make_rule_material([(0,P),(12,q)]);s,la,_=o.n1c.make_synthetic_pair(r,mat)
    f=o.joint_consumer_form(s,la,mat)
    protected,*_=o.m8._old_footprint(s,la,{'accepted':[]})
    changed={i for i in range(92) if mat[i]!=f['mat'][i]}
    marker_assign=set(o.m8.ORG_MARKER_CELLS)
    # Actual runtime state and material argument need not agree.
    alt=o.make_rule_material([(0,P),(12,(0,0,0))])
    unbound=o.joint_consumer_form(s,la,alt)
    # mathematical relation P,w recovers q for all 729 pairs
    for p,qi in itertools.product(V,V):
        wi=tuple((x+2*y)%3 for x,y in zip(p,qi))
        assert tuple(2*(y-x)%3 for x,y in zip(p,wi))==qi
    # exact input result equality ignoring machine-local path.
    recorded=json.load(open(ROOT/'artifacts/O1_JOINT_OLD_P_FUNCTION_AND_NEW_Q_CONTRIBUTION/o1_result.json'))
    got=o.main(); recorded['evidence_gate']['actual_archive_gate'].pop('path');got['evidence_gate']['actual_archive_gate'].pop('path')
    assert json.loads(json.dumps(got))==recorded
    print(json.dumps({'reviewed':'57046318ff7750035ea4bfdc48fbc890c09db420','native_calls':0,
      'pins_verified':got['evidence_gate']['pins']['file_count'],'recomputed_equal_except_path':True,
      'local_material_checks':729,'consumer_distinct_outputs_distribution':dict(hist),'base27':base,
      'fixed_history_release':release,'fixed_H_R_changes':sum(tuple(z['R'])!=tuple(z['fixed_H_R']) for z in release),
      'fixed_H_oldP_changes':sum(not z['oldP_same'] for z in release),'fixed_H_w_changes':sum(not z['w_same'] for z in release),
      'retarget_history_changes':sum(z['history_changed_to_retarget'] for z in release),
      'q_recovery_pairs':729,'missing_archive_main':missing,
      'qualification':{'input_product_cells_all_HOLE':all(mat[i]==3 for i in (8,9,10,20,21,22)),
       'form_accepts':f['ok'],'unbound_material_argument_accepted':unbound['ok'],'unbound_q':unbound['q'],
       'protected_marker_assignments':sorted(protected&marker_assign),'protected_actual_changed_offsets':sorted(protected&changed)},
      'scope':'pure/synthetic tests, fixed-H release is counterfactual endpoint not lawful trajectory; old footprint derived from synthetic difference only; no actual accepted legacy ledger'},indent=2,sort_keys=True))
if __name__=='__main__':main()
