"""D R19: exact epoch-aware exchange, grouped causal dependencies and alternative
old-value grid. No native transitions; existing four-step fixtures and synthetic controls."""
import sys,pathlib,json,collections,itertools,concurrent.futures
W=pathlib.Path('.').resolve();A=W/'audit_r20';sys.path.insert(0,str(A/'replay_repo/science/Q-GAP13-5_UH2_CONTINUOUS'))
import c_uh2_r19_independent_roles_material_exchange as P
C=P.C;st=C.st;arc=W/'audit_r9/verified_archive'
d=json.loads((A/'replay_repo/science/Q-GAP13-5_UH2_CONTINUOUS/c_uh2_r19_independent_roles_material_exchange_result.json').read_bytes())
def ident(r,X):return (r.actor,X[r.actor][st.E],r.address-st.M,tuple(r.word),r.kind)
def desc(r,X):return list(ident(r,X))
def keyid(e):return (e['actor'],e['offset'],tuple(e['word']),e['kind'])
def rr(i,v):return next((r for r in i['accepted_token_obj'] if (r.actor,r.address-st.M,tuple(r.word),r.kind)==v),None)
def v(s,k):return s['rows'][k[0]][k[1]]
def patch(s,k,val):r=[list(row) for row in s['rows']];r[k[0]][k[1]]=val;return dict(s,rows=tuple(map(tuple,r)))
def target(r):return r.writes[0][0]
def grid_task(cfg):
 s=P._build_grid_state(cfg);assert C.is_legal_state(s)
 a,i=P.model_step(s);b,j=P.model_step(a);k=(1,st.M+cfg['key_off']);q=(1,st.M+cfg['tA'])
 wi=(1,cfg['bB'],cfg['wB'],'ICR_B');ri=(1,cfg['bA'],cfg['wnew'],'ICR_A')
 w=rr(i,wi);r=rr(j,ri)
 unique=sum(k in dict(x.writes) for x in i['accepted_obj'])==1
 good=bool(w and r and unique and i['X'][k[0]][k[1]]!=v(a,k) and dict(r.reads).get(k)==v(a,k))
 rem,di=P.model_step(s,'ICR',{wi});dr,dj=P.model_step(rem);x=patch(rem,k,v(a,k));assert C.is_legal_state(x);xn,xi=P.model_step(x)
 return {'cfg':cfg,'valid':good,'strong':bool(good and v(a,q)!=v(b,q)),'removed_reader_absent':rr(dj,ri) is None,'single_key_rescue':rr(xi,ri) is not None,'target_rescued':v(xn,q)==v(b,q),'removed_target_changed':v(dr,q)!=v(b,q),'single_key_diff_only':len(C.diff(rem['rows'],a['rows']))==1,'legal':C.is_legal_state(a) and C.is_legal_state(b) and C.is_legal_state(dr) and C.is_legal_state(xn)}
def main():
 # authenticate nine fixed starting events against trusted historical manifest and objects.
 src=(W/'audit_recomp/verify_conflict_increment.py').read_text().split('sys.setprofile(guard)\ntry:')[0].replace('(A,D,M,P,F)','(A,D,M,P,F,W/"audit_r8v",W/"audit_r9")')
 ns={'__name__':'__audit_archive__'};exec(src,ns)
 for f in P.FIXTURES:assert C.canon(C.load_event(f,arc))==C.canon(ns['event'](f))
 C.install_guard()
 edges=[];groups=collections.defaultdict(list);traj={};counts=collections.Counter()
 for f in P.FIXTURES:
  for sb in ('F','C'):
   s=P.candidate_start(f,sb,arc);ss=[s];ii=[]
   for off in range(4):
    n,i=P.model_step(s);ss.append(n);ii.append(i)
    counts.update(steps=1,offered=len(i['token_relations']),accepted=len(i['accepted_token_obj']))
    # same state generic label substitution including future-relevant state
    nf,fi=P.model_step(s,'ICR_F');assert nf==n and i['cleared']==fi['cleared'] and i['status']==fi['status']
    counts['generic_label_equal']+=1;s=n
   traj[f,sb]=(ss,ii)
 for f,sb in traj:
  ss,ii=traj[f,sb]
  for off in range(3):
   i,j=ii[off:off+2];p,n=ss[off+1:off+3]
   for w in i['accepted_token_obj']:
    k=target(w);old=i['X'][k[0]][k[1]];new=v(p,k)
    if old==new or sum(k in dict(r.writes) for r in i['accepted_obj'])!=1:continue
    for r in j['accepted_token_obj']:
     if r.kind==w.kind or k[0]!=r.actor or not r.address<=k[1]<r.address+4 or dict(r.reads).get(k)!=new:continue
     # epoch continuity, true committed output and exact consumption.
     assert i['X'][r.actor][st.E]==j['X'][r.actor][st.E]
     wi=ident(w,i['X']);ri=ident(r,j['X']);q=target(r)
     groups[f,sb,off,ri].append((wi,k,q))
     rem,di=P.model_step(ss[off],'ICR',{(wi[0],wi[2],wi[3],wi[4])});dr,dj=P.model_step(rem)
     x=patch(rem,k,new);assert C.is_legal_state(x);xn,xi=P.model_step(x)
     h=dict(rem,history=p['history']);hn,hi=P.model_step(h)
     ra=(ri[0],ri[2],ri[3],ri[4]);rd,rdi=P.model_step(p,'ICR',{ra})
     # new value -> exact baseline reader, and distinguish changed full output.
     alts=[]
     for nv in range(4):
      if nv==new:continue
      alt=patch(p,k,nv);assert C.is_legal_state(alt);an,ai=P.model_step(alt)
      ar=[desc(z,ai['X']) for z in ai['accepted_token_obj'] if z.actor==ri[0] and z.address-st.M==ri[2]]
      alts.append({'value':nv,'reader_at_offset':ar,'target_changed':v(an,q)!=v(n,q)})
     edges.append({'fixture':f,'branch':sb,'step':f+off+1,'writer':list(wi),'reader':list(ri),'key':list(k),'target':list(q),'key_old':old,'key_new':new,'target_old':j['X'][q[0]][q[1]],'target_new':v(n,q),'writer_removed_target':v(dr,q),'reader_removed_target':v(rd,q),'single_key_rescue_reader':rr(xi,ra) is not None,'single_key_rescue_target':v(xn,q)==v(n,q),'H_only_reader':rr(hi,ra) is not None,'X_diff':C.diff(rem['rows'],p['rows']),'H_diff':C.diff(rem['history'],p['history']),'alt':alts})
 assert len(edges)==10
 # Test two-writer joint deletion and restoration on the unique productive reader.
 joint=[]
 for (f,sb,off,ri),parents in groups.items():
  ss,ii=traj[f,sb];p,n=ss[off+1:off+3];q=parents[0][2]
  if v(p,q)==v(n,q):continue
  eks={(w[0],w[2],w[3],w[4]) for w,k,q in parents};rem,di=P.model_step(ss[off],'ICR',eks);ra=(ri[0],ri[2],ri[3],ri[4])
  cases=[]
  for num in range(len(parents)+1):
   for inds in itertools.combinations(range(len(parents)),num):
    x=rem
    for ix in inds:k=parents[ix][1];x=patch(x,k,v(p,k))
    xn,xi=P.model_step(x);cases.append({'restored_keys':[list(parents[ix][1]) for ix in inds],'reader_accepted':rr(xi,ra) is not None,'target':v(xn,q)})
  follow=[]
  if off+2<4:
   nxt=ii[off+2];follow=[desc(r,nxt['X']) for r in nxt['accepted_obj'] if q in dict(r.reads)]
  joint.append({'fixture':f,'branch':sb,'reader':list(ri),'parents':[list(w) for w,k,q in parents],'target':list(q),'baseline':v(n,q),'cases':cases,'next_declared_readers':follow})
 print('edges',len(edges),'unique_readers',len(groups),'joint',joint,flush=True)
 # original grid fixes old=first permissible, explicitly examine alternate old.
 cfgs=[]
 for c in P._grid_configs():
  for old in range(3):
   if old==c['old'] or old==c['wnew'][c['j']]:continue
   w=list(c['wnew']);w[c['j']]=old;w=tuple(w)
   if P.pred_A(w) or P.pred_B(w):continue
   cfgs.append(dict(c,old=old,wold=w))
 assert len(cfgs)==192
 with concurrent.futures.ProcessPoolExecutor(max_workers=6,initializer=P.init_worker,initargs=(str(arc),)) as ex:
  grid=list(ex.map(grid_task,cfgs,chunksize=2))
 assert not C.NATIVE_GUARD
 out={'authenticated_starts':P.FIXTURES,'trajectory':dict(counts),'edges':edges,'unique_writer_occurrences':len({(e['fixture'],e['branch'],e['step'],str(e['writer'])) for e in edges}),'unique_reader_occurrences':len(groups),'productive_reader_joint_tests':joint,'alternate_old_grid_records':grid,'alternate_grid_summary':{k:sum(bool(x[k]) for x in grid) for k in grid[0] if k!='cfg'},'native_calls':[]}
 (A/'d_r19_independent_result.json').write_text(json.dumps(out,sort_keys=True,indent=2)+'\n');print(out['alternate_grid_summary'],flush=True)
if __name__=='__main__':main()
