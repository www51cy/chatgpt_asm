from audit import D,T,trace,birth,bm,last,writes,origin,sem,trsem
import json,collections as C
from pathlib import Path
source=next(w for w in D['selfwrites'] if w['writer']==9 and w['tick']==118322 and w['ptr']==81);assert (source['old'],source['new'])==(0,2)
e=trace[9,118322];assert (e['op'],e['arg'],e['ptr'],e['reg'])==(2,1,81,2)
key=('self',9,118322,81)
def value(u,a,t):
 v=[r for r in writes[u,a] if birth[u][1]<r[0]<=t]
 if v and (v[-1][0]==t or (len(v)>1 and v[-2][0]==v[-1][0])):return None
 return v[-1][2] if v else bm[u][a]
rows=[];summary={}
for u in (10,11,12):
 fs=[]
 for e in T:
  if e['uid']!=u or e['pc']!=8 or (e['op'],e['arg'])!=(2,0):continue
  t=e['tick'];c=[value(u,a,t) for a in range(80,84)]
  if None in c or origin(u,81,t,c[1])!=key:continue
  assert sem(c)==trsem(e);cf=c[:];cf[1]=source['old'];assert sem(cf)[0]==0
  fs.append(dict(tick=t,uid=u,code=c,cf_code=cf,ptr=e['ptr'],reg=e['reg'],child=e['child']))
 f={z['tick']:z for z in fs};actual=[w for w in D['copy_writes'] if w['writer']==u and w['pc']==8 and w['tick'] in f];final=[w for v,ws in last.items() for w in ws.values() if w['writer']==u and w['pc']==8 and w['tick'] in f];own=[w for w in final if w['address']==81 and w['actual_read'] and origin(u,81,w['source_tick'],w['source_value'])==key];summary[str(u)]=dict(fetch=len(fs),writes=len(actual),final_birth_writes=len(final),self_material_retained=len(own),first_fetch=fs[0] if fs else None,own=own);rows.append(dict(uid=u,fetches=fs,writes=actual,final_birth_writes=final))
print('RECURSIVE',json.dumps(summary,indent=2));Path('recursive.json').write_text(json.dumps(dict(source=source,summary=summary,rows=rows),indent=2))
