"""All 191 certified conflict-start cases, one paired successor only, no native."""
from pathlib import Path
exec(Path('audit_r8v/verify_r8_validation.py').read_text().split('\nsys.setprofile(guard)\ntry:')[0])
res=[];agg={k:collections.Counter() for k in ('selected_frozen','selected_mcl1','excluded_frozen','excluded_mcl1')}
sys.setprofile(guard)
try:
 for t in Dchoices:
  e=event(t);f=state_from_event_post(e);c,_,_=candidate_post_state(e)
  f,fi=model_step(f,'frozen');c,ci=model_step(c,'mcl1')
  arch=state_from_event_post(event(t+1));assert f==arch
  q='selected' if event(t+1)['accepted'] else 'excluded'
  agg[q+'_frozen'].update(fi['metrics']);agg[q+'_mcl1'].update(ci['metrics'])
  d={k:ci['metrics'][k]-v for k,v in fi['metrics'].items()}
  res.append({'step':t,'cohort':q,'frozen':fi['metrics'],'candidate':ci['metrics'],'delta':d,'status':[fi['status'],ci['status']]})
finally:sys.setprofile(None)
assert not native
out={'native':len(native),'frozen_archive_matches':len(res),'aggregate':{k:dict(v) for k,v in agg.items()},'per_event':res}
(V8/'independent_r8_selection_sensitivity_result.json').write_bytes(canon(out))
print(out['aggregate']);print('negative metric counts',collections.Counter(k for x in res for k,v in x['delta'].items() if v<0));print('negative material',[(x['step'],x['cohort'],x['delta']) for x in res if x['delta']['child_material_cells_changed']<0 or x['delta']['filled_cells']<0])
