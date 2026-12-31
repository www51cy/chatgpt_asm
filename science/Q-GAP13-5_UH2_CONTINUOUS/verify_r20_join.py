"""D causal probes for productive multi-input joins in the existing 4-step trajectories."""
import verify_r20_independent as V
from pathlib import Path
import collections,json,concurrent.futures
P,C,st=V.P,V.C,V.st
def iid(e,s):return (e[s+'_step'],str(e[s]))
def relid(e,s):
 a,ep,b,w,k=e[s];return (a,b,tuple(w),k)
def groups():
 d=json.loads((V.A/'d_r20_independent_result.json').read_bytes());out=[];multi=0
 for b in d['branches']:
  ee=b['edges'];gr=collections.defaultdict(list)
  for e in ee:
   if e['reader_productive_unique']:gr[iid(e,'reader')].append(e)
  for k,es in gr.items():
   if len({str(e['key']) for e in es})<2:continue
   multi+=1
   new=[e for e in es if e['writer_new_vs_start'] and any(iid(p,'reader')==iid(e,'writer') for p in ee)]
   if len({str(e['key']) for e in new})<2:continue
   assert len(new)==2
   parents=[[p for p in ee if iid(p,'reader')==iid(e,'writer')] for e in new]
   nxt=[p for p in ee if iid(p,'writer')==k and p['reader_productive_unique']]
   out.append({'fixture':b['fixture'],'branch':b['branch'],'edges':new,'antecedents':parents,'outgoing':nxt,'right_censored':k[0]==4})
 return multi,out
def task(g):
 e1,e2=g['edges'];t=e1['writer_step'];s=P.candidate_start(g['fixture'],g['branch'],V.arc)
 for _ in range(t-1):s,_=P.model_step(s)
 p,i=P.model_step(s);n,j=P.model_step(p);target=tuple(e1['target']);read=relid(e1,'reader');ids=[relid(e,'writer') for e in (e1,e2)];keys=[tuple(e['key']) for e in (e1,e2)]
 assert V.find(j,read) and V.val(n,target)!=V.val(p,target)
 cases={}
 for lab,indices in [('drop1',[0]),('drop2',[1]),('dropboth',[0,1])]:
  rem,di=P.model_step(s,'SMC',{ids[a] for a in indices});nr,ri=P.model_step(rem)
  cases[lab]={'reader':V.find(ri,read) is not None,'target':V.val(nr,target),'material_diff':C.diff(rem['rows'],p['rows']),'new_accepted':len(ri['accepted_token_obj'])}
  if lab=='dropboth':
   for name,sel in [('restore1',[0]),('restore2',[1]),('restoreboth',[0,1])]:
    z=rem
    for u in sel:z=V.patch(z,keys[u],V.val(p,keys[u]))
    assert C.is_legal_state(z);nz,zi=P.model_step(z)
    cases[name]={'reader':V.find(zi,read) is not None,'target':V.val(nz,target)}
 assert not C.NATIVE_GUARD
 return {**g,'baseline_target':V.val(n,target),'cases':cases}
if __name__=='__main__':
 multi,gs=groups()
 with concurrent.futures.ProcessPoolExecutor(max_workers=8,initializer=P.init_worker,initargs=(str(V.arc),)) as ex:out=list(ex.map(task,gs))
 data={'multi_input_groups':multi,'new_parent_join_groups':len(out),'records':out,'native_calls':[]}
 (V.A/'d_r20_join_result.json').write_text(json.dumps(data,sort_keys=True,indent=2)+'\n')
 for r in out: print(r['fixture'],r['branch'],r['edges'][0]['reader_step'],r['edges'][0]['reader'],r['baseline_target'],{k:[v['reader'],v['target']] for k,v in r['cases'].items()})
