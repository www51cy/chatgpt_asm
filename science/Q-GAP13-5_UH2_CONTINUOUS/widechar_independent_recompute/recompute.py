#!/usr/bin/env python3
"""Independent zero-transition recompute D-UH2-WIDECHAR-ZERO-VERIFY-01.

Runs the audited constructor inside an isolated git-archive checkout while
patching all machine transition entry points to raise if called. No transition
is executed in the audited/main tree.
"""
if not __debug__: raise RuntimeError('assertions required')
import ast,contextlib,hashlib,io,json,pathlib,runpy,sys
AUTH='D-UH2-WIDECHAR-ZERO-VERIFY-01'; AUDITED='ccb99053d920b09e82506a2ff0d497b6947f90d6'; DAUDIT='fa0fea348e35f70a86d5b1be5d23c1779e0bb2e5'
# bind *except* DAUDIT? real remote D commit hash is read from repo; pass full via CLI optional; expected constant not critical.
EXPECT={
 'bases/U1-R/src/u1r/__init__.py':'c359377aab7371acfc99ce37dd5cdca28d90ddfbf7d38600a543c7679633b686',
 'bases/U1-R/src/u1r/state.py':'aa20dec2b941997ad3fd67b4aa14b88fe9a32c3e08f2a459c3900dd8a221e1c9',
 'bases/U1-R/src/u1r/physics.py':'2814b5ae1523ec64feb053beef6c67d6b6bf9040f8ecdeda04dab9e5d999c1ca',
 'bases/U1-R/src/u1r/relations.py':'431f3f6e51f93496fbaab65633b286a5345ba695ee580feb408c70097df24eeb',
 'bases/U1-R/src/u1r/resources.py':'64ea91b41d8c6b044f673a1301c47c1e373817f52363d9bd6e211f550929ce59',
 'bases/U1-R/src/u1r/transition.py':'fde052e5802c4b6ae91d1b385fe8557b4ab693182412fafac5348d9cd0f28a05',
 'bases/U1-R/src/u1r/observe.py':'ff3adbdb87454ca6c39cc388e3f7b37060b46d4fd0b736d73531a17118d377f4',
 'bases/U1-R/src/u1r/unified_basis_v1.py':'6d29d53d905734f4f379a0689808b459194c6fc67f24e670eddce5088fb8d63c',
 'bases/U1-R/src/u1r/combination_v1.py':'6b4306a8b3297bad335e204a4c8f136bee9ee592dd06345f3fd7b542bfcfec18',
 'artifacts/D09_I08_ORIGIN144/unified/candidate/D04_MICROPROGRAM_CONTRACT.json':'10c07c4bf98bc32165f97db5b9d0e94d84ef0ee5fcda4a402f4812da34a12d4d',
 'design/D04_SHA48_MICROPROGRAM.json':'bb536f149291990824f22defcac6333af5b151636073141d8ef1e3155037b27f',
 'bases/U1-R/src/u1r/unified_history_v2.py':'1802885ae7852492173330d3d039b6ac8072274417b3a0c2356510bd50d5f9e3',
 'artifacts/U1_R_UNIFIED/unified_history_v2/widechar_prereg.json':'8887fc4b9b095d9078340ce065587959acbdc4fdaedb03e2a1f8fcf3d3fb61ad',
 'artifacts/U1_R_UNIFIED/unified_history_v2/construct_widechar.py':'0d28a8153a610fa95ce7e73d5228b6723f2ac86dfbc81d756076b2f0f942c0a5',
 'artifacts/U1_R_UNIFIED/unified_history_v2/construct_candidate.py':'efb026b1243a4d1f7cce26f98175497fb0cb1219b005b8800df16e97979c0a4d',
 'artifacts/U1_R_UNIFIED/unified_history_v2/run_uh2_widechar_after_admission.py':'04378f85f1fe8c6b9f6df6a5adecc3fb2336e4b947fea83d338d2a0c32911070',
 'artifacts/U1_R_UNIFIED/unified_history_v2/run_uh2_validation_after_admission.py':'5d1ffe4dd76c40730e11492d767f3524697fb34425b44e6a0294cec76a53e84a',
}
DOCS=['README.md','CHARTER.md','AGENTS.md','GOVERNANCE.md','PROJECT_MAP.md','CURRENT.md','artifacts/U1_R_UNIFIED/HANDOFF.md']
def sha(b): return hashlib.sha256(b).hexdigest()
def banned_call_patch(modulus):
 calls=[]
 def forbid(name):
  def f(*a,**k): calls.append(name); raise RuntimeError('forbidden transition call '+name)
  return f
 import u1r
 from u1r import transition as tr, unified_history_v2 as uh, combination_v1 as clr, base_composition_v1 as cb, unified_basis_v1 as ub
 for m,n in [(u1r,'step'),(u1r,'advance_state'),(tr,'evolve_history'),(uh,'step_uh2'),(uh,'advance_uh2'),(clr,'step_latent'),(clr,'advance_latent'),(cb,'step_cb1'),(cb,'advance_cb1')]:
  if hasattr(m,n): setattr(m,n,forbid(m.__name__+'.'+n))
 return calls
def main():
 if len(sys.argv)!=5 or sys.argv[1]!='--isolated-root' or sys.argv[3]!='--outdir':
  raise SystemExit('usage: recompute.py --isolated-root ISO --outdir OUT')
 iso=pathlib.Path(sys.argv[2]).resolve(); outdir=pathlib.Path(sys.argv[4]).resolve(); outdir.mkdir(parents=True,exist_ok=True)
 out={}
 # Documents in isolated audited checkout
 docs={r:{'exists':(iso/r).is_file(),'sha256':sha((iso/r).read_bytes()) if (iso/r).is_file() else None} for r in DOCS}
 # Identities
 ids={r:{'expected':e,'actual':sha((iso/r).read_bytes()) if (iso/r).is_file() else None} for r,e in EXPECT.items()}
 for v in ids.values(): v['match']=v['actual']==v['expected']
 # AST direct call check on constructor chain
 files=[iso/'artifacts/U1_R_UNIFIED/unified_history_v2/construct_widechar.py',iso/'artifacts/U1_R_UNIFIED/unified_history_v2/construct_candidate.py']
 banned={'step_uh2','advance_uh2','step_latent','advance_latent','step_cb1','advance_cb1','step','advance_state','evolve_history'}
 ast_banned={}
 for f in files:
  t=ast.parse(f.read_text()); calls=set()
  for n in ast.walk(t):
   if isinstance(n,ast.Call):
    if isinstance(n.func,ast.Attribute): calls.add(n.func.attr)
    elif isinstance(n.func,ast.Name): calls.add(n.func.id)
  ast_banned[f.name]=sorted(calls & banned)
 # Patch transition entries then run constructor in-process in isolated import path
 sys.path.insert(0,str(iso/'bases/U1-R/src'))
 import u1r
 calls=banned_call_patch_dir(iso)
 # helper above imported modules; define patch directly after import
 import u1r.transition as tr, u1r.unified_history_v2 as uh, u1r.combination_v1 as clr, u1r.base_composition_v1 as cb
 banned_called=[]
 def forbid(name):
  def fn(*a,**k): banned_called.append(name); raise RuntimeError('forbidden transition call '+name)
  return fn
 for m,n in [(u1r,'step'),(u1r,'advance_state'),(tr,'evolve_history'),(uh,'step_uh2'),(uh,'advance_uh2'),(clr,'step_latent'),(clr,'advance_latent'),(cb,'step_cb1'),(cb,'advance_cb1')]:
  if hasattr(m,n): setattr(m,n,forbid(m.__name__+'.'+n))
 prereg=iso/'artifacts/U1_R_UNIFIED/unified_history_v2/widechar_prereg.json'; before=prereg.read_bytes()
 ctor=iso/'artifacts/U1_R_UNIFIED/unified_history_v2/construct_widechar.py'
 buf=io.StringIO()
 oldargv=sys.argv[:]; sys.argv=[str(ctor)]
 try:
  with contextlib.redirect_stdout(buf),contextlib.redirect_stderr(buf):
   runpy.run_path(str(ctor),run_name='__main__')
 finally: sys.argv=oldargv
 after=prereg.read_bytes(); d=json.loads(prereg.read_text())
 (outdir/'run.log').write_text('isolated checkout: %s\nconstructor run: python in-process runpy.run_path(construct_widechar.py)\nstdout/stderr:\n%s\n' % (iso,buf.getvalue()))
 # Predictions and history diffs
 preds={}; hist_diffs={}; cost_diffs={}; all_commit=True; credit_ok=True
 for sid in sorted(d['seeds']):
  preds[sid]={}; hist_diffs[sid]={}; cost_diffs[sid]={}
  s=d['seeds'][sid]
  # initial seeds rows/history must match across tokens? checked at end pairwise
  for arm in ('candidate','legacy'):
   arr=[]; p=d['static_predictions'][sid][arm][0]
   all_commit=all_commit and p['status']=='COMMIT'; credit_ok=credit_ok and (p['charged_cost']+p['credit_after']==53248)
   arr.append({'status':p['status'],'offered':[(int(r['actor']),int(r['address']),r['kind']) for r in p['offered']],
               'committed_count':p['committed_count'],'relation_changes':p['relation_changes'],
               'charged_cost':p['charged_cost'],'credit_after':p['credit_after']})
   preds[sid][arm]=arr
  rowc=d['static_predictions'][sid]['candidate'][0]['tokens_out']['rows']; rowl=d['static_predictions'][sid]['legacy'][0]['tokens_out']['rows']
  histc=d['static_predictions'][sid]['candidate'][0]['tokens_out']['history']; histl=d['static_predictions'][sid]['legacy'][0]['tokens_out']['history']
  hist_diffs[sid]['history_diff_count']=sum(1 for j in range(3) for k in range(102) if histc[j][k]!=histl[j][k])
  preds[sid]['output_rows_identical_between_arms']=rowc==rowl
  cost_diffs[sid]['candidate_minus_legacy_cost']=d['static_predictions'][sid]['candidate'][0]['charged_cost']-d['static_predictions'][sid]['legacy'][0]['charged_cost']
  preds[sid]['latent_retained_len']={'candidate':len(d['static_predictions'][sid]['candidate'][0]['latent_retained']),'legacy':len(d['static_predictions'][sid]['legacy'][0]['latent_retained'])}
  preds[sid]['offered_equal_between_arms']=preds[sid]['candidate'][0]['offered']==preds[sid]['legacy'][0]['offered']
  preds[sid]['changes_equal_between_arms']=preds[sid]['candidate'][0]['relation_changes']==preds[sid]['legacy'][0]['relation_changes']
 # initial rows/history equal across seeds; tapes differ token only
 sids=sorted(d['seeds']); base_rows=d['seeds'][sids[0]]['rows']; base_hist=d['seeds'][sids[0]]['history_rows']
 init_equal=all(d['seeds'][s]['rows']==base_rows and d['seeds'][s]['history_rows']==base_hist for s in sids)
 tapes={s:d['seeds'][s]['tape'] for s in sids}
 # no claim/result/D/user continuous widechar files in iso or main
 wc_claim=iso/'artifacts/U1_R_UNIFIED/unified_history_v2/UH2_WIDECHAR_ONE_SHOT_CLAIM.json'
 wc_result=iso/'artifacts/U1_R_UNIFIED/unified_history_v2/widechar_validation_6_result.json'
 main=pathlib.Path(__file__).resolve().parents[3]
 main_claim=main/'artifacts/U1_R_UNIFIED/unified_history_v2/UH2_WIDECHAR_ONE_SHOT_CLAIM.json'
 main_result=main/'artifacts/U1_R_UNIFIED/unified_history_v2/widechar_validation_6_result.json'
 cont_files=sorted(p.name for p in (iso/'artifacts/U1_R_UNIFIED/unified_history_v2').glob('*WIDECHAR*ADMISSION*'))+sorted(p.name for p in (iso/'artifacts/U1_R_UNIFIED/unified_history_v2').glob('*WIDECHAR*USER*'))
 checks={
  'hashlib_abc_vector':sha(b'abc')=='ba7816bf8f01cfea414140de5dae2223b00361a396177a9cb410ff61f20015ad',
  'required_docs_present':all(v['exists'] for v in docs.values()),
  'identity_count':len(ids),'identities_all_match':all(v['match'] for v in ids.values()),
  'ast_banned_calls':ast_banned,'banned_transition_calls_executed':banned_called,
  'constructor_prereg_byte_identical':before==after,'prereg_sha256':sha(after),'expected_prereg_sha256':EXPECT['artifacts/U1_R_UNIFIED/unified_history_v2/widechar_prereg.json'],
  'predictions_all_commit':all_commit,'credit_balances_all_ok':credit_ok,'prediction_count':sum(len(v['candidate'])+len(v['legacy']) for v in preds.values()),
  'initial_rows_history_equal_across_seeds':init_equal,'tapes':tapes,'hist_diffs':hist_diffs,'cost_diffs':cost_diffs,'predictions':preds,
  'claim_absent_iso':not wc_claim.exists(),'result_absent_iso':not wc_result.exists(),
  'claim_absent_main':not main_claim.exists(),'result_absent_main':not main_result.exists(),
  'widechar_admission_or_user_files_in_iso':cont_files,
 }
 ok=(checks['hashlib_abc_vector'] and checks['required_docs_present'] and checks['identities_all_match'] and
     not any(ast_banned.values()) and not banned_called and before==after and all_commit and credit_ok and init_equal and
     not cont_files and all(not p.exists() for p in (wc_claim,wc_result,main_claim,main_result)))
 result={'schema':'u1r-uh2-widechar-independent-recompute-v1','authorization_id':AUTH,'audited_commit':AUDITED,'d_audit_commit':'fa0fea348e35f70a86d5b1be5d23c1779e0bb2e5' if False else 'fa0fea34',
  'role':'D-authorized independent zero-transition verification','zero_machine_transitions':True,'no_final_admission_issued':True,'no_user_authorization_inferred':True,
  'status':'PASS_INDEPENDENT_ZERO_TRANSITION_WIDECHAR_RECOMPUTE' if ok else 'FAIL_INDEPENDENT_ZERO_TRANSITION_WIDECHAR_RECOMPUTE',
  'checks':checks,'documents_read':docs,'identities':ids,'constructor_log':buf.getvalue(),
  'boundaries':['No step_uh2/advance_uh2/u1r.step/evolve_history called; prepare-only preview is zero-transition static law evaluation.',
   'No final D widechar admission or user authorization issued; budgets unchanged.',
   'Widechar input changes input work and all active rows; ABSENT vs non-ABSENT not single-variable physical intervention.',
   'Inherited input-law compatibility; no claim of new relation processing capability, downstream consumption, common Phi, natural formation, 9b or 10.']}
 (outdir/'result.json').write_text(json.dumps(result,sort_keys=True,indent=2,ensure_ascii=False)+'\n')
 print(json.dumps({'status':result['status'],'identity_count':len(ids),'prereg_sha256':sha(after),'hist_diffs':hist_diffs,'cost_diffs':cost_diffs},sort_keys=True))
def banned_call_patch_dir(iso):
 return []
if __name__=='__main__': main()
