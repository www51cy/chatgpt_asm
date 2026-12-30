"""Independent D R17: exact epoch-aware edge identity, matched field interventions,
correct temporal join, and dynamic matched alias controls. Uses prior D certified
archive, no native transition and no extension beyond R15 fixed horizon."""
import pathlib,sys,json,gzip,hashlib,collections
W=pathlib.Path('.').resolve(); A=W/'audit_r17'
sys.path.insert(0,str(A/'replay_repo/science/Q-GAP13-5_UH2_CONTINUOUS'))
import c_uh2_r15_rule_version_execution as P
C=P.C;st=C.st;arc=W/'audit_r9/verified_archive'
def sha(p):return hashlib.sha256(p.read_bytes()).hexdigest()
p=W/'audit_r16/d_r16_independent_result.json.gz';q=W/'audit_r15/d_r15_version_causality_result.json.gz'
assert sha(p)=='e7dfe50ebbc8b4f26eb2ca111fdf11dd7b05cab933639ff51fe4891bd67b3881'
assert sha(q)=='4980f2c1f0d6da9496f4cbe729a9acfd537e0cf009bf35528e995c4096318a45'
D=json.loads(gzip.decompress(p.read_bytes()));V=json.loads(gzip.decompress(q.read_bytes()))
links=[z for z in V['causal_version_links'] if z['arm']=='RWEL_ALL']
src=(W/'audit_recomp/verify_conflict_increment.py').read_text().split('sys.setprofile(guard)\ntry:')[0].replace('(A,D,M,P,F)','(A,D,M,P,F,W/"audit_r8v",W/"audit_r9")')
ns={'__name__':'__audit_archive__'};exec(src,ns)
events={}
for f in P.FIXTURES:
 e=C.load_event(f,arc);assert C.canon(e)==C.canon(ns['event'](f));events[f]=e
C.install_guard()
def identity(r,x):return [r.actor,x[r.actor][st.E],r.address-st.M,list(r.word)]
def rel(i,v):return next((r for r in i['accepted_token_obj'] if identity(r,i['X'])==v),None)
def present_in_rows(s,v):
 u,ep,b,w=v;return s['rows'][u][st.E]==ep and list(s['rows'][u][st.M+b:st.M+b+4])==w
def drop(s,v,arm='RWEL_ALL'):
 old=P.build_tokens_r15
 def f(x,h,a):
  tokens,dt=old(x,h,a);return tuple(r for r in tokens if identity(r,x)!=v),dt
 P.build_tokens_r15=f
 try:return P.model_step_r15(s,arm)
 finally:P.build_tokens_r15=old
def patch(s,name,d):
 j,k,old,new=d;rr=[list(r) for r in s[name]];assert rr[j][k]==old;rr[j][k]=new
 return dict(s,**{name:tuple(map(tuple,rr))})
def current(s,k):return s['rows'][k[0]][k[1]]
traj={}
for fx,b in sorted({(x['fixture'],x['branch']) for x in D['ALL_link_records']}):
 e=events[fx];s=C.state_from_event_post(e) if b=='F' else C.candidate_post_state_from_event(e)[0]
 ss=[s];ii=[]
 for n in range(4):
  s,i,_=P.model_step_r15(s,'RWEL_ALL');ss.append(s);ii.append(i)
 traj[fx,b]=ss,ii
stats=collections.Counter();records=[];triples=[]
for x in D['ALL_link_records']:
 f,b,t=x['fixture'],x['branch'],x['step'];v,w=x['parent'],x['child'];k=x['target']
 ss,ii=traj[f,b];j=t-f-2;start=ss[j];base=ss[j+1];bi=ii[j];end=ss[j+2];ci=ii[j+1]
 pr=rel(bi,v);cr=rel(ci,w);assert pr and cr and present_in_rows(base,w)
 rem,ri,pre=drop(start,v);rn,rni,_=P.model_step_r15(rem,'RWEL_ALL')
 rd=C.diff(rem['rows'],base['rows']);hd=C.diff(rem['history'],base['history'])
 assert len(rd)==1 and list(pr.writes[0][0])==rd[0][:2] and st.M<=rd[0][1]<st.BORN
 assert not rel(rni,w) and not present_in_rows(rem,w)
 pk=list(pr.writes[0][0]);assert pk!=k and list(cr.writes[0][0])==k
 assert {key for key in base if base[key]!=rem[key]}<= {'rows','history','credit'}
 to,det=P.build_tokens_r15(pre[3],pre[1],'RWEL_ALL')
 alt=[r for r in to if identity(r,pre[3])!=v and any(list(kk)==pk for kk,val in r.writes)]
 assert not alt
 xonly=patch(rem,'rows',rd[0]);assert xonly['rows']==base['rows']
 honly=dict(rem,history=base['history']);xh=dict(xonly,history=base['history'])
 vv={}
 outs={}
 for name,s in [('removed',rem),('X_only',xonly),('H_only',honly),('XH_credit_matched',xh)]:
  assert C.is_legal_state(s)
  n,i,_=P.model_step_r15(s,'RWEL_ALL');outs[name]=(n,i)
  vv[name]={'accepted_exact_epoch':bool(rel(i,w)),'formed_before_step':present_in_rows(s,w),'target':current(n,k),'matches_target':current(n,k)==current(end,k),'full_next_rows_match':n['rows']==end['rows'],'full_next_H_match':n['history']==end['history'],'credit_input':s['credit'],'credit_output':n['credit']}
 stats.update(edges=1,history_diff_1=len(hd)==1,history_diff_0=not hd,credit_changed=base['credit']!=rem['credit'],X_rescued=vv['X_only']['accepted_exact_epoch'],H_rescued=vv['H_only']['accepted_exact_epoch'],XH_rescued=vv['XH_credit_matched']['accepted_exact_epoch'],X_target=vv['X_only']['matches_target'],H_target=vv['H_only']['matches_target'],XH_target=vv['XH_credit_matched']['matches_target'],X_full_rows=vv['X_only']['full_next_rows_match'],X_full_H=vv['X_only']['full_next_H_match'],XH_full_rows=vv['XH_credit_matched']['full_next_rows_match'],XH_full_H=vv['XH_credit_matched']['full_next_H_match'])
 following=[z for z in links if z['fixture']==f and z['branch']==b and z['step']==t+1 and w in z['prior_causal_parents']]
 stats['edges_with_next']+=bool(following);stats['temporal_join_edges']+=len(following)
 records.append({'fixture':f,'branch':b,'step':t,'parent':v,'child':w,'parent_target':pk,'child_target':k,'rowdiff':rd,'historydiff':hd,'baseline_credit':base['credit'],'removed_credit':rem['credit'],'baseline_target':current(end,k),'aliases':len(alt),'rescues':vv,'true_next_children':[z['accepted_version'] for z in following]})
 for z in following:
  g=z['accepted_version'];gend=ss[j+3];gi=ii[j+2];gr=rel(gi,g);assert gr;gk=list(gr.writes[0][0])
  cases={}
  for name,(n,_) in outs.items():
   nn,ni,_=P.model_step_r15(n,'RWEL_ALL');cases[name]={'grandchild_accepted':bool(rel(ni,g)),'grandchild_target':current(nn,gk),'target_matches_baseline':current(nn,gk)==current(gend,gk)}
  # direct removal of child on baseline; tests distinct causal edge
  cd,cdi,_=drop(base,w);gd,gdi,_=P.model_step_r15(cd,'RWEL_ALL')
  cases['drop_child']={'grandchild_accepted':bool(rel(gdi,g)),'grandchild_target':current(gd,gk),'target_matches_baseline':current(gd,gk)==current(gend,gk)}
  triples.append({'fixture':f,'branch':b,'parent':v,'child':w,'grandchild':g,'grandchild_target_key':gk,'baseline_target':current(gend,gk),'cases':cases})
 # line per edge optional
print('rescue',dict(stats),flush=True)
# Correct the arm mislabeled as OWN in C; actual matched activation and action execution.
base=C.candidate_post_state_from_event(events[5448])[0]
controls=[]
for arm in ('RWEL_OWN','RWEL_ALL'):
 for code in (0,12,1):
  word=[code//(3**i)%3 for i in range(4)]
  rows=[list(r) for r in base['rows']];hist=[list(r) for r in base['history']]
  for b in range(92):rows[1][st.M+b]=hist[1][st.M+b]=3
  for i,val in enumerate(word):rows[1][st.M+10+i]=hist[1][st.M+10+i]=val
  # fixed H at both potential targets: matched activation context.
  hist[1][st.M+10]=hist[1][st.M+11]=1
  s=dict(base,rows=tuple(map(tuple,rows)),history=tuple(map(tuple,hist)));assert C.is_legal_state(s)
  nn,i,_=P.model_step_r15(s,arm);v=[1,s['rows'][1][st.E],10,word];r=rel(i,v)
  controls.append({'arm':arm,'code':code,'word':word,'accepted':bool(r),'target':list(r.writes[0][0]) if r else None,'old':i['X'][r.writes[0][0][0]][r.writes[0][0][1]] if r else None,'output':current(nn,r.writes[0][0]) if r else None,'status':i['status']})
assert not C.NATIVE_GUARD
out={'authenticated_fixed_starts':sorted(events),'stats':dict(stats),'records':records,'true_triples':triples,'matched_dynamic_alias_tests':controls,'native_calls':C.NATIVE_GUARD}
(A/'d_r17_independent_result.json').write_text(json.dumps(out,sort_keys=True,indent=2)+'\n')
print('triples',json.dumps(triples),flush=True);print('controls',json.dumps(controls),flush=True)
