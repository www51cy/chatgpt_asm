"""D R21 fixed D12: exact GET/unique writer, X/H matched rescues, source-position control.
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
def job(pair):
 g,o=pair;fx,sb,t=o['fixture'],o['branch'],o['reader_step'];ri=short(o['reader'])
 s=P.candidate_start(fx,sb,arc);a,b=trajectory(s);r=find(b[t-1],ri);assert r
 k,raw=r.writes[0];old=b[t-1]['X'][k[0]][k[1]];new=value(a[t],k)
 assert raw==new!=old and len(writers(b[t-1],k))==1 and b[t]['X'][k[0]][k[1]]==new
 fs=get(b[t],k,new);assert all(b[t]['X'][f.actor][st.E]==o['reader'][1] for f in fs)
 fdata=[details(a[t+1],b[t],f,k) for f in fs]
 d,di=step(a[t-1],{ri});dn,dj=step(d)
 assert value(d,k)!=new
 # X-only single-key rescue, H-only and matched full-history control without credit changes.
 x=patch(d,k,new);xn,xi=step(x)
 h=dict(d,H=a[t]['H']) if 'H' in d else dict(d,history=a[t]['history'])
 hn,hi=step(h)
 orig={ident(f) for f in fs}
 def match(i):return len(orig & {ident(f) for f in i['accepted_token_obj']})
 def output_matches(n,i):
  return sum(find(i,ident(f)) is not None and value(n,f.writes[0][0])==value(a[t+1],f.writes[0][0]) and dict(find(i,ident(f)).reads).get(k)==new for f in fs)
 rem=[]
 for f in fs:
  z,zi=step(a[t],{ident(f)});q=f.writes[0][0]
  rem.append({'id':ident(f),'target_changed':value(z,q)!=value(a[t+1],q)})
 # independent source span collection including epoch, actual surviving vs historical exact word
 ups=set()
 for grp in g['antecedents']:
  for e in grp:
   ups.update((e[x][0],e[x][1],e[x][2],tuple(e[x][3])) for x in ('writer','reader'))
 for e in g['edges']:
  ups.update((e[x][0],e[x][1],e[x][2],tuple(e[x][3])) for x in ('writer','reader'))
 fb=[]
 for f in fs:
  q=f.writes[0][0];z,zi=step(a[t],{ident(f)});zz,zj=step(z)
  sx=patch(z,q,value(a[t+1],q));xx,xj=step(sx)
  for u,e,off,w in sorted(ups):
   if q[0]!=u or not st.M+off<=q[1]<st.M+off+4:continue
   base=sig(b[t+1],u,off);drop=sig(zj,u,off);rescue=sig(xj,u,off)
   fb.append({'follower':ident(f),'upstream':[u,e,off,w],'prior_word':word(a[t],u,off),'post_word':word(a[t+1],u,off),'removed_word':word(z,u,off),'changed':word(a[t+1],u,off)!=word(z,u,off),'processing_changed':base!=drop,'single_key_rescue':base==rescue,'baseline_processing':base,'removed_processing':drop,'rescued_processing':rescue,'row_diff':C.diff(a[t+1]['rows'],z['rows'])})
 sources={short(e['writer']) for grp in g['antecedents'] for e in grp}
 pos={(u,b) for u,b,w,kind in sources}
 broad={(u,b,w,'SMC') for u,b in pos for w in itertools.product(range(3),repeat=4)}
 arms={}
 for name,ex in [('exact',sources),('position',broad)]:
  sa,si=trajectory(s,ex);reps=[]
  for z in si[t-1]['accepted_token_obj']:
   if k in dict(z.writes) and si[t-1]['X'][k[0]][k[1]]!=value(sa[t],k)==new:
    reps.append(ident(z))
  followers=get(si[t],k,new)
  cuts=[]
  for rr in reps:
   zd,zd_i=step(sa[t-1],ex|{rr});zdn,zdj=step(zd,ex)
   zx=patch(zd,k,new);zxn,zxj=step(zx,ex)
   cuts.append({'id':rr,'unique':len(writers(si[t-1],k))==1,'removed_value':value(zd,k),'remaining_followers':len(get(zdj,k,new)),'single_key_rescued_followers':len(get(zxj,k,new))})
  arms[name]={'replacements':reps,'followers':[details(sa[t+1],si[t],f,k) for f in followers],'cuts':cuts,'same_consumer':find(si[t-1],ri) is not None,'later_original_consumer_steps':[j+1 for j in range(t,6) if find(si[j],ri) is not None],'direct_feedback_to_replacement':[[ident(f),rr] for f in followers for rr in reps if any(q[0]==rr[0] and st.M+rr[1]<=q[1]<st.M+rr[1]+4 for q,v in f.writes)],'reappearing_source_positions':[[j+1,ident(z)] for j,i in enumerate(si) for z in i['accepted_token_obj'] if (z.actor,z.address-st.M) in pos],'later_key_writers':[[j+1,ident(z)] for j in range(t,6) for z in writers(si[j],k) if z.kind=='SMC'],'later_key_values':[value(sa[j],k) for j in range(t,7)]}
 assert not C.NATIVE_GUARD
 return {'fixture':fx,'branch':sb,'step':t,'reader':ri,'key':k,'old':old,'new':new,'followers':fdata,'removal_row_diff':C.diff(a[t]['rows'],d['rows']),'removal_match':match(dj),'removed_exact_value_and_output_matches':output_matches(dn,dj),'single_key_X_rescue_output_matches':output_matches(xn,xi),'H_restore_output_matches':output_matches(hn,hi),'single_key_X_rescue_match':match(xi),'H_restore_match':match(hi),'follower_removals':rem,'feedback':fb,'suppression':arms}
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
 a.out.write_text(json.dumps({'reviewed':'fd2845fc885707a42c2ca33230de92b6312b09dd','records':out,'native_calls':[]},sort_keys=True,indent=2)+'\n')
if __name__=='__main__':main()
