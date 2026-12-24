#!/usr/bin/env python3
"""Zero-transition prereg: wide-character content changes relation organization on existing UH2 source."""
if not __debug__: raise RuntimeError('assertions required')
import hashlib,importlib.util,json,pathlib,sys
HERE=pathlib.Path(__file__).resolve().parent; ROOT=HERE.parents[2]; SRC=ROOT/'bases/U1-R/src/u1r'
def loadmod(n,p):
 s=importlib.util.spec_from_file_location(n,p); m=importlib.util.module_from_spec(s); s.loader.exec_module(m); return m
def main():
 basec=loadmod('uh2c_w',HERE/'construct_candidate.py')
 sys.path.insert(0,str(ROOT/'bases/U1-R/src'))
 from u1r import state as st, transition as tr, unified_basis_v1 as ub, combination_v1 as clr, unified_history_v2 as uh
 FILTER=basec.FILTER
 a=basec.active_row(st,p0=1,r0=2,window0=FILTER,window48=FILTER)
 rows=[list(a),list(st.free(0)),list(st.free(0))]
 hist=[list(r) for r in rows]
 tokens={'S_wide_absent_control':st.ABSENT,'S_wide_ascii_A':ord('A'),'S_wide_unicode_ming':ord('明')}
 seeds={}; preds={}
 basep=json.loads((HERE/'candidate_prereg.json').read_text())
 for sid,tok in tokens.items():
  b=st.World('unified',tuple(tuple(r) for r in rows),0,(tok,st.ABSENT,st.ABSENT),0,0)
  hwrap=st.HistoryWorld(b,tuple(tuple(r) for r in hist)); cw=uh.UH2World(hwrap)
  assert uh.restore_uh2(uh.checkpoint_uh2(cw))==cw
  seeds[sid]={'seed_id':sid,'profile':'unified','tick':0,'cursor':0,'credit':0,'tape':[tok,st.ABSENT,st.ABSENT],
    'token_label':('ABSENT' if tok==st.ABSENT else chr(tok)),'rows':rows,'history_rows':hist,
    'candidate_world_digest':cw.digest(),'legacy_inner_digest':hwrap.digest(),'planned_steps':1}
  preds[sid]={}
  for arm in ('candidate','legacy'):
   p=basec.preview(st,tr,ub,clr,'unified',rows,hist,0,[tok,st.ABSENT,st.ABSENT],0,0,arm)
   preds[sid][arm]=[p]
 absent=preds['S_wide_absent_control']['candidate'][0]
 A=preds['S_wide_ascii_A']['candidate'][0]
 M=preds['S_wide_unicode_ming']['candidate'][0]
 assert absent['offered']==[] and absent['committed_count']==0 and absent['relation_changes']==[]
 assert [x['kind'] for x in A['offered']]==['ALLOC','LOAD','LOAD'] and A['committed_count']==3 and A['relation_changes']
 assert [x['kind'] for x in M['offered']]==['ALLOC','WRITE'] and M['committed_count']==2 and M['relation_changes']
 assert A['relation_changes']!=M['relation_changes'] and [ (x['actor'],x['address'],x['kind']) for x in A['offered']] != [ (x['actor'],x['address'],x['kind']) for x in M['offered']]
 prereg={'schema':'u1r-uh2-widechar-content-prereg-v1','candidate_id':uh.CANDIDATE_ID,
  'candidate_source':basep['candidate_source'],'frozen_source_sha256':basep['frozen_source_sha256'],'dependency_source_sha256':basep['candidate_source']['deps'],'fixed_rom_sha256':basep['fixed_rom_sha256'],'law_spec':uh.law_spec(),'candidate_checkpoint_schema':uh.CANDIDATE_CHECKPOINT_SCHEMA,
  'status':'CONSTRUCTED_NO_TRANSITION_EXECUTED_PENDING_NEW_D_AND_USER','candidate_transition_calls_executed':0,'natural_transition_calls_executed':0,
  'seeds':seeds,'static_predictions':preds,'fixed_budget_calls':6,'budget_breakdown':'3 tokens(ABSENT,A,明) x 1 step x 2 arms = 6 calls on unchanged UH2 source; new distinct budget',
  'token_selection_disclosure':{
    'survey_domain_utf8_codepoints':[ord(ch) for ch in 'ABCxyz0123456789']+[ord(ch) for ch in '中明Ω😀'],
    'survey_scope':'zero-transition pure preview only, single active A slot with FILTER content base; 20 single-codepoint tokens including ABSENT control; non-ABSENT tokens may change all active rows and input work',
    'selection':'engineering fixed illustrative selection after preview: ABSENT (no input/no relations), A (ALLOC+LOAD+LOAD), 明 (ALLOC+WRITE, different relation organization/material delta); not blind random, not exhaustive over Unicode, not claiming negative outside tested tokens',
    'negative_cases':'ABSENT has offered0/no changes; A and 明 differ in offered relation sets/changes; no token claims universal functional/organizational result'},
  'input_cost_note':'All predictions include frozen input/compare/latent/table cost accounting; ABSENT vs non-ABSENT also differs in input work and touched rows, so not a single-variable physical intervention',
  'claim':'Tests whether ordinary wide-character tape content, processed by frozen input law before derive, changes relation organization and actual accepted processing under fixed unified profile versus ABSENT control. Does not force novel scalar values, next-tick consumption or claim common base Phi.'}
 (HERE/'widechar_prereg.json').write_text(json.dumps(prereg,sort_keys=True,indent=2,ensure_ascii=False)+'\n')
 print(json.dumps({'prereg_sha256':hashlib.sha256((HERE/'widechar_prereg.json').read_bytes()).hexdigest(),'seeds':list(seeds),'budget':6},sort_keys=True))
if __name__=='__main__': main()
