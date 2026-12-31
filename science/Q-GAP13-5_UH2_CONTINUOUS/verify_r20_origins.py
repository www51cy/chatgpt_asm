"""D check separation of immediate source groups for the 12 archived joins."""
import verify_r20_join as J
from verify_r20_independent import *
def origin(g):
 e1,e2=g['edges'];t=e1['writer_step'];s=P.candidate_start(g['fixture'],g['branch'],arc)
 for _ in range(t-2):s,_=P.model_step(s)
 p,i=P.model_step(s);n,j=P.model_step(p)
 ids=[J.relid(e,'writer') for e in (e1,e2)];assert all(find(j,x) for x in ids)
 groups=[{J.relid(p,'writer') for p in pp} for pp in g['antecedents']];assert groups[0].isdisjoint(groups[1])
 out=[]
 for gg in groups:
  z,zi=P.model_step(s,'SMC',gg);zz,zj=P.model_step(z)
  out.append({'removed':sorted(gg),'writers_accepted':[find(zj,x) is not None for x in ids],'diff':C.diff(z['rows'],p['rows'])})
 follow=None
 if not g['right_censored']:
  z,zi=P.model_step(n);zz,zj=P.model_step(z);q=tuple(e1['target']);follow=[{'identity':rid(r),'value':dict(r.reads).get(q),'writes':r.writes} for r in zj['accepted_obj'] if q in zj['gets'][r]]
 assert not C.NATIVE_GUARD
 return {'following_actual_GET':follow,'fixture':g['fixture'],'branch':g['branch'],'reader_step':e1['reader_step'],'reader':e1['reader'],'writer_ids':ids,'origin_tests':out}
if __name__=='__main__':
 _,gs=J.groups()
 with concurrent.futures.ProcessPoolExecutor(max_workers=8,initializer=P.init_worker,initargs=(str(arc),)) as ex:r=list(ex.map(origin,gs))
 out={'records':r,'native_calls':[]}
 (A/'d_r20_origins_result.json').write_text(json.dumps(out,sort_keys=True,indent=2)+'\n')
 for z in r:print(z['fixture'],z['branch'],z['reader_step'],z['reader'],[v['writers_accepted'] for v in z['origin_tests']])
