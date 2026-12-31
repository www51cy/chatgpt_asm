"""D R22 strict committed maps, late writes, delayed consumption and pulse material rescues.
Uses inherited R20 model only, never native transition; no step beyond 6."""
import argparse,sys,json,gzip,hashlib,collections,concurrent.futures,itertools
from pathlib import Path
def setup(repo,archive):
 global P,C,st,arc
 sys.path.insert(0,str(repo));import c_uh2_r20_smc_consumed_reformation as P
 C=P.C;st=C.st;arc=archive;P.init_worker(str(arc))
def ident(r):return (r.actor,r.address-st.M,tuple(r.word),r.kind)
def short(i):return (i[0],i[2],tuple(i[3]),i[4])
def value(s,k):return s['rows'][k[0]][k[1]]
def word(s,u,b):return tuple(s['rows'][u][st.M+b:st.M+b+4])
def step(s,ex=()):
 n,i=P.model_step(s,'SMC',set(ex));assert C.is_legal_state(n) and i['status']=='COMMIT';return n,i
def patch(s,k,v,field='rows'):
 rows=list(map(list,s[field]));rows[k[0]][k[1]]=v;return dict(s,**{field:tuple(map(tuple,rows))})
def find(i,r):return next((x for x in i['accepted_token_obj'] if ident(x)==r),None)
def writers(i,k):return [x for x in i['accepted_obj'] if k in dict(x.writes)]
def get(i,k,v):return [r for r in i['accepted_token_obj'] if k in i['gets'][r] and dict(r.reads).get(k)==v]
def details(n,i,r,k):
 q,raw=r.writes[0];return {'id':ident(r),'word_read':r.actor==k[0] and r.address<=k[1]<r.address+4,'old_target_read':q==k,'epoch':i['X'][r.actor][st.E],'target':q,'proposal':raw,'committed':value(n,q),'old':i['X'][q[0]][q[1]],'unique':len(writers(i,q))==1,'writer_count':len(writers(i,q))}
def trajectory(s,ex=()):
 a=[s];b=[]
 for _ in range(6):
  n,i=step(a[-1],ex);a.append(n);b.append(i)
 return a,b
def sig(i,u,b):
 return sorted((ident(r),tuple(r.writes)) for r in i['accepted_token_obj'] if r.actor==u and r.address-st.M==b)

def fmap(n,i,k,v,writer,strict=False):
 fs=[]
 for r in get(i,k,v):
  d=details(n,i,r,k)
  if d['word_read'] and (not strict or r.address!=writer.address) and d['old']!=d['committed'] and d['unique'] and d['proposal']==d['committed']:
   fs.append(d)
 return fs,{tuple(f['target']):f['committed'] for f in fs}
def pairs(m):return [[list(k),v] for k,v in sorted(m.items())]
def job(pair):
 g,o=pair;fx,sb,t=o['fixture'],o['branch'],o['reader_step'];ri=short(o['reader'])
 s=P.candidate_start(fx,sb,arc);a,b=trajectory(s);r=find(b[t-1],ri);assert r
 k,raw=r.writes[0];new=value(a[t],k);assert raw==new!=b[t-1]['X'][k[0]][k[1]] and len(writers(b[t-1],k))==1
 baseline,base=fmap(a[t+1],b[t],k,new,r)
 _,strictbase=fmap(a[t+1],b[t],k,new,r,strict=True)
 sources={short(e['writer']) for grp in g['antecedents'] for e in grp};pos={(u,b) for u,b,w,kind in sources}
 broad={(u,b,w,'SMC') for u,b in pos for w in itertools.product(range(3),repeat=4)}
 arms={}
 for name,ex in [('identity',sources),('position',broad)]:
  sa,si=trajectory(s,ex);rows=[]
  for j in range(t-1,6):
   stepno=j+1;old=si[j]['X'][k[0]][k[1]];comm=value(sa[j+1],k)
   allw=writers(si[j],k);rw=[z for z in allw if z.kind=='SMC']
   for z in rw:
    prop=dict(z.writes)[k];valid=old!=comm==new==prop and len(allw)==1
    row={'step':stepno,'id':ident(z),'old':old,'new':comm,'proposal':prop,'unique':len(allw)==1,'baseline_value_changed_unique':valid,'right_censored':stepno==6}
    if valid and stepno<6:
     fs,m=fmap(sa[j+2],si[j+1],k,new,z)
     _,strictmap=fmap(sa[j+2],si[j+1],k,new,z,strict=True)
     drop,di=step(sa[j],ex|{ident(z)});dn,dj=step(drop,ex);sx=patch(drop,k,new);xn,xi=step(sx,ex)
     hn,hi=step(dict(drop,history=sa[j+1]['history']),ex)
     df,dm=fmap(dn,dj,k,new,z);xf,xm=fmap(xn,xi,k,new,z);hf,hm=fmap(hn,hi,k,new,z)
     row.update({'followers':fs,'map':pairs(m),'distinct_position_map':pairs(strictmap),'distinct_position_full_map':bool(strictbase) and strictbase==strictmap,'shared_keys':len(base.keys()&m.keys()),'matched_values':sum(base[q]==m[q] for q in base.keys()&m.keys()),'full_map':bool(base) and base==m,'drop_map':pairs(dm),'X_rescue_map':pairs(xm),'H_rescue_map':pairs(hm),'X_rescue_exact_map':xm==m,'X_rescue_exact_followers':{tuple([f['id'][0],f['id'][1],tuple(f['id'][2]),f['id'][3]]) for f in xf}=={tuple([f['id'][0],f['id'][1],tuple(f['id'][2]),f['id'][3]]) for f in fs},'feedback_into_writer_word':[f for f in fs if f['target'][0]==z.actor and z.address<=f['target'][1]<z.address+4]})
    rows.append(row)
  # Compare all material-writing paths, separately from output-mediated paths.
  # Accepted writers of baseline downstream target keys need not consume k.
  nonmediated=[]
  for q,bv in sorted(base.items()):
   js=si[t];nw=value(sa[t+1],q)
   nonmediated.append({'key':q,'baseline_value':bv,'observed_value':nw,'writers':[{'id':ident(z),'actual_get_of_output':k in js['gets'][z] and dict(z.reads).get(k)==new,'proposal':dict(z.writes)[q]} for z in writers(js,q)]})
  arms[name]={'writes':rows,'source_position_count':sum((z.actor,z.address-st.M) in pos for j in si for z in j['accepted_token_obj']),'baseline_target_snapshot':nonmediated}
 assert not C.NATIVE_GUARD
 return {'fixture':fx,'branch':sb,'step':t,'reader':ri,'key':k,'value':new,'baseline_map':pairs(base),'distinct_position_baseline_map':pairs(strictbase),'baseline_followers':baseline,'arms':arms}

def main():
 p=argparse.ArgumentParser();p.add_argument('--repo',type=Path,required=True);p.add_argument('--archive',type=Path,required=True);p.add_argument('--out',type=Path,required=True);a=p.parse_args()
 j=json.loads(gzip.decompress((a.repo/'d_r20_join_result.json.gz').read_bytes()));o=json.loads(gzip.decompress((a.repo/'d_r20_origins_result.json.gz').read_bytes()))
 # discover exact matching D cases by reader occurrence, not C result
 gs=j['groups'] if 'groups' in j else j['records']
 pairs=[]
 for r in o['records']:
  hits=[g for g in gs if g['fixture']==r['fixture'] and g['branch']==r['branch'] and any(e['reader']==r['reader'] and e['reader_step']==r['reader_step'] for e in g['edges'])]
  assert len(hits)==1;pairs.append((hits[0],r))
 with concurrent.futures.ProcessPoolExecutor(max_workers=8,initializer=setup,initargs=(a.repo,a.archive)) as ex:out=list(ex.map(job,pairs))
 a.out.write_text(json.dumps({'reviewed':'c8146c4f877138fa781d90de08cfc386fb56906b','records':out,'native_calls':[]},sort_keys=True,indent=2)+'\n')
if __name__=='__main__':main()
