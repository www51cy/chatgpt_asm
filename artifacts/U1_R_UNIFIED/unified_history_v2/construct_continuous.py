#!/usr/bin/env python3
"""Zero-transition prereg: machine-produced condition delta -> successor composition."""
if not __debug__: raise RuntimeError('assertions required')
import hashlib,importlib.util,json,pathlib,sys
HERE=pathlib.Path(__file__).resolve().parent; ROOT=HERE.parents[2]; SRC=ROOT/'bases/U1-R/src/u1r'
def loadmod(name,path):
    s=importlib.util.spec_from_file_location(name,path); m=importlib.util.module_from_spec(s); s.loader.exec_module(m); return m
def main():
    basec=loadmod('uh2c',HERE/'construct_candidate.py'); rbase=loadmod('uh2r',HERE/'run_uh2_validation_after_admission.py')
    sys.path.insert(0,str(ROOT/'bases/U1-R/src'))
    from u1r import state as st, transition as tr, unified_basis_v1 as ub, combination_v1 as clr, unified_history_v2 as uh
    basep=json.loads((HERE/'candidate_prereg.json').read_text())
    WRITE=[0,2,0,1]; WRITE_CHILD=[0,2,0,2]; FILTER=basec.FILTER
    def mk(rc):
        a=basec.active_row(st,p0=3,r0=1,window0=[2,1,0,0],window48=WRITE)
        b=basec.active_row(st,p0=3,r0=2,child=st.handle(0,1),window0=FILTER,window48=WRITE_CHILD)
        c=basec.active_row(st,p0=2,r0=rc,child=st.handle(0,1),window0=FILTER,window48=WRITE_CHILD)
        rows=[a,b,c]; hist=[list(r) for r in rows]; hist[2][st.P0]=1
        return rows,hist
    raw={'S_endogenous_cond_chain':mk(2),'S_endogenous_no_table_write':mk(0)}
    seeds={}; preds={}
    for sid,(rows,hist) in raw.items():
        rows=[[int(x) for x in r] for r in rows]; hist=[[int(x) for x in r] for r in hist]
        b=st.World('unified',tuple(tuple(r) for r in rows),0,(st.ABSENT,)*3,0,0); hw=st.HistoryWorld(b,tuple(tuple(r) for r in hist)); cw=uh.UH2World(hw)
        assert uh.restore_uh2(uh.checkpoint_uh2(cw))==cw
        seeds[sid]={'seed_id':sid,'profile':'unified','tick':0,'cursor':0,'credit':0,'tape':[st.ABSENT]*3,'rows':rows,'history_rows':hist,
                    'candidate_world_digest':cw.digest(),'legacy_inner_digest':hw.digest(),'planned_steps':2,
                    'control_note':('C.R0=2 changes table cell A.cell2 (slot2 for pair {1,2}) at step1' if 'cond_chain' in sid else 'matched single logical variable control C.R0=0 (both current and history_rows C.R0 synchronized from same base+intervention): writes same value 0, no table history delta')}
        preds[sid]={}
        for arm in ('candidate','legacy'):
            preds[sid][arm]=[]; cr=rows; ch=hist; tick=0; cur=0; cred=0
            for _ in range(2):
                p=basec.preview(st,tr,ub,clr,'unified',cr,ch,tick,[st.ABSENT]*3,cur,cred,arm)
                preds[sid][arm].append(p); cr=p['tokens_out']['rows']; ch=p['tokens_out']['history']; tick+=1; cur+=1; cred=p['credit_after']
    c=preds['S_endogenous_cond_chain']['candidate']; l=preds['S_endogenous_cond_chain']['legacy']
    cn=preds['S_endogenous_no_table_write']['candidate']; ln=preds['S_endogenous_no_table_write']['legacy']
    # Main: step1 C changes table slot2 cell A.cell2; step2 that delta activates A.cell3 conflict.
    assert c[0]['committed_count']==1 and c[0]['relation_changes']==[[[0,11],0,2]], c[0]['relation_changes']
    assert c[1]['relation_changes']==[[[0,12],0,2]] and c[1]['committed_count']==3, (c[1]['relation_changes'],c[1]['committed_count'])
    assert c[1]['composed_committed'] and c[1]['composed_committed'][0]['result']==2
    # Legacy cannot use table window history delta to activate A/B: target A.cell3 unchanged at step2.
    assert l[1]['relation_changes']==[], l[1]['relation_changes']
    # Single logical variable control C.R0=0 (rows/history_rows synchronized): step1 no material change -> no step2 delta -> no conflict output.
    assert cn[0]['relation_changes']==[] and cn[1]['relation_changes']==[] and ln[1]['relation_changes']==[]
    prereg={'schema':'u1r-uh2-continuous-endogenous-prereg-v1','candidate_id':uh.CANDIDATE_ID,
      'candidate_source':basep['candidate_source'],'prereg_parent':{'file':'candidate_prereg.json','sha256':hashlib.sha256((HERE/'candidate_prereg.json').read_bytes()).hexdigest()},
      'frozen_source_sha256':basep['frozen_source_sha256'],'dependency_source_sha256':basep['candidate_source']['deps'],'fixed_rom_sha256':basep['fixed_rom_sha256'],'law_spec':uh.law_spec(),'candidate_checkpoint_schema':uh.CANDIDATE_CHECKPOINT_SCHEMA,
      'status':'CONSTRUCTED_NO_TRANSITION_EXECUTED_PENDING_NEW_D_AND_USER','candidate_transition_calls_executed':0,'natural_transition_calls_executed':0,
      'seeds':seeds,'static_predictions':preds,'fixed_budget_calls':8,'budget_breakdown':'2 seeds x 2 steps x 2 arms = 8 calls on unchanged UH2 source; distinct from consumed prior 8-call budget',
      'claim':'Tests whether an ordinary step-1 machine write to a table window produces an endogenous history delta that activates the step-2 material conflict and changes A.cell3, versus a single logical variable C.R0 control (current and history_rows C.R0 synchronized). Not strict universal functional-consumption or common-base Phi proof.'}
    (HERE/'continuous_prereg.json').write_text(json.dumps(prereg,sort_keys=True,indent=2,ensure_ascii=False)+'\n')
    print(json.dumps({'prereg_sha256':hashlib.sha256((HERE/'continuous_prereg.json').read_bytes()).hexdigest(),'seeds':list(seeds),'budget':8},sort_keys=True))
if __name__=='__main__': main()
