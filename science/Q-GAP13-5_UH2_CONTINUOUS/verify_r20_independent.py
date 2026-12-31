"""D R20 fixed-model edge census and causal reformation negative controls.
Run from audit workspace; prior authenticated archive, no native."""
import sys,pathlib,json,collections,concurrent.futures
W=pathlib.Path('.').resolve();A=W/'audit_r22';sys.path.insert(0,str(W/'audit_r20/replay_repo/science/Q-GAP13-5_UH2_CONTINUOUS'))
import c_uh2_r20_smc_consumed_reformation as P
C=P.C;st=C.st;arc=W/'audit_r9/verified_archive'
def val(s,k):return s['rows'][k[0]][k[1]]
def ident(r,X):return (r.actor,X[r.actor][st.E],r.address-st.M,tuple(r.word),r.kind)
def rid(r):return (r.actor,r.address-st.M,tuple(r.word),r.kind)
def find(res,i):return next((r for r in res['accepted_token_obj'] if rid(r)==i),None)
def unique(res,r,k):return sum(k in dict(z.writes) for z in res['accepted_obj'])==1
def patch(s,k,v):
 rows=[list(r) for r in s['rows']];rows[k[0]][k[1]]=v;return dict(s,rows=tuple(map(tuple,rows)))
def branch(arg):
 f,sb=arg;s=P.candidate_start(f,sb,arc);ss=[s];ii=[]
 initial={(u,s['rows'][u][st.E],b,tuple(s['rows'][u][st.M+b:st.M+b+4]),'SMC') for u in range(st.C) if s['rows'][u][st.S]==1 for b in range(89) if 3 not in s['rows'][u][st.M+b:st.M+b+4]}
 counts=collections.Counter();newids=set();edges=[]
 for off in range(4):
  n,i=P.model_step(s);ss.append(n);ii.append(i);counts.update(steps=1,offered=len(i['token_relations']),accepted=len(i['accepted_token_obj']))
  for r in i['accepted_token_obj']:
   k=ident(r,i['X'])
   if k not in initial:counts['new_occurrences']+=1;newids.add(k)
  s=n
 for off in range(3):
  i,j=ii[off:off+2];p,n=ss[off+1:off+3]
  for w in i['accepted_token_obj']:
   k,raw=w.writes[0];old=i['X'][k[0]][k[1]];new=val(p,k)
   if old==new or not unique(i,w,k) or raw!=new:continue
   for r in j['accepted_token_obj']:
    if r.actor!=w.actor or j['X'][r.actor][st.E]!=i['X'][w.actor][st.E]:continue
    if not (r.address<=k[1]<r.address+4 and k in j['gets'][r] and dict(r.reads).get(k)==new):continue
    # distinct word location, exact consumed current key and actual output
    if r.address==w.address:continue
    q,rv=r.writes[0];productive=j['X'][q[0]][q[1]]!=val(n,q) and unique(j,r,q) and rv==val(n,q)
    wi=ident(w,i['X']);ri=ident(r,j['X'])
    edges.append({'writer_step':off+1,'reader_step':off+2,'writer':wi,'reader':ri,'key':k,'target':q,'old':old,'new':new,'reader_productive_unique':productive,'reader_new_vs_start':ri not in initial,'writer_new_vs_start':wi not in initial})
 # actual path joins by occurrence, not same event or version across branches
 paths=[(a,b) for a in edges for b in edges if a['reader_step']==b['writer_step'] and a['reader']==b['writer'] and a['reader_productive_unique'] and b['reader_productive_unique']]
 assert not C.NATIVE_GUARD
 return {'fixture':f,'branch':sb,'counts':dict(counts),'new_unique_versions':len(newids),'edges':edges,'productive_paths':paths}
def control(cfg):
 s=P.build_chain_state(cfg)
 ids=[(1,cfg[b],tuple(cfg[w]),'SMC') for b,w in [('bP1','w1'),('bP2','w2'),('b3','w3new'),('b4','w4new')]]
 ks=[(1,st.M+cfg[k]) for k in ('x1','x2','y','z')]
 ss=[s];ii=[]
 for _ in range(8):
  n,i=P.model_step(ss[-1]);ss.append(n);ii.append(i)
 for k,ridx,step in [(ks[0],0,0),(ks[1],1,0),(ks[2],2,1),(ks[3],3,2)]:
  r=find(ii[step],ids[ridx]);assert r and unique(ii[step],r,k) and dict(r.writes)[k]==val(ss[step+1],k)!=ii[step]['X'][k[0]][k[1]]
 for parent,child,key in [(0,2,ks[0]),(1,2,ks[1]),(2,3,ks[2])]:
  j=ii[1 if child==2 else 2];r=find(j,ids[child]);assert key in j['gets'][r] and dict(r.reads)[key]==val(ss[1 if child==2 else 2],key)
 rem,di=P.model_step(ss[1],'SMC',{ids[2]});diff=C.diff(rem['rows'],ss[2]['rows'])
 x=patch(rem,ks[2],val(ss[2],ks[2]));assert C.is_legal_state(x);nx,xi=P.model_step(x)
 assert find(xi,ids[3]) and val(nx,ks[3])==val(ss[3],ks[3])
 # after one S1 deletion compare future continuation vs suppress original seed relations from step 3 onward
 arms={}
 for name,exclude in [('free',set()),('no_P1',{ids[0]}),('no_P2',{ids[1]}),('no_both',set(ids[:2]))]:
  cur=rem;rows=[]
  for t in range(3,11):
   n,i=P.model_step(cur,'SMC',exclude)
   rows.append({'step':t,'accepted_seed1':find(i,ids[0]) is not None,'accepted_seed2':find(i,ids[1]) is not None,'S1':find(i,ids[2]) is not None,'S2':find(i,ids[3]) is not None,'values':[val(n,k) for k in ks],'writes':[(rid(r),[(k,v) for k,v in r.writes]) for r in i['accepted_token_obj']]})
   cur=n
  arms[name]=rows
 # provenance: seed words at original positions retained through baseline; do not equate z->S1 or seed generation
 seed_immutable=all(tuple(ss[t]['rows'][1][st.M+ids[p][1]:st.M+ids[p][1]+4])==ids[p][2] for t in range(9) for p in (0,1))
 assert not C.NATIVE_GUARD
 return {'cfg':P.chain_cfg_json(cfg),'unique_actual_changed_writers':4,'actual_input_read_arcs':3,'X_delta':diff,'single_y_rescue':True,'baseline_seed_words_unchanged':seed_immutable,'arms':arms}
def main():
 # same trusted historical objects as D R19, reauthenticate 9 source events.
 src=(W/'audit_recomp/verify_conflict_increment.py').read_text().split('sys.setprofile(guard)\ntry:')[0].replace('(A,D,M,P,F)','(A,D,M,P,F,W/"audit_r8v",W/"audit_r9")')
 ns={'__name__':'__audit_archive__'};exec(src,ns)
 for f in P.FIXTURES:assert C.canon(C.load_event(f,arc))==C.canon(ns['event'](f))
 with concurrent.futures.ProcessPoolExecutor(max_workers=9,initializer=P.init_worker,initargs=(str(arc),)) as ex:
  branches=list(ex.map(branch,[(f,sb) for f in P.FIXTURES for sb in ('F','C')]))
  controls=list(ex.map(control,P.chain_configs()))
 counts=collections.Counter()
 for b in branches:
  counts.update(b['counts']);counts['new_unique_branch_versions']+=b['new_unique_versions'];counts['actual_distinct_word_edges']+=len(b['edges']);counts['productive_edges']+=sum(e['reader_productive_unique'] for e in b['edges']);counts['productive_three_relation_paths']+=len(b['productive_paths'])
 out={'reviewed':'a388e250015e3596f9c4cba747f3743fba6d6dcb','authenticated_starts':list(P.FIXTURES),'counts':dict(counts),'branches':branches,'controls':controls,'native_calls':[]}
 (A/'d_r20_independent_result.json').write_text(json.dumps(out,sort_keys=True,indent=2)+'\n');print(dict(counts),flush=True)
 for c in controls:
  print(c['cfg']['positions'],c['X_delta'],{k:[(x['step'],x['S1'],x['S2'],x['values'][-1]) for x in v] for k,v in c['arms'].items()},flush=True)
if __name__=='__main__':main()
