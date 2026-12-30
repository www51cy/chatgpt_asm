"""D R15 fixed-fixture independent version, action, provenance and causal audit.
Prior D authenticated archive, exact R15, no native transition. All interventions
use existing snapshots; no extra natural or fixed successor horizon.
"""
import pathlib,sys,json,collections
W=pathlib.Path('.').resolve();A=W/'audit_r15';sys.path.insert(0,str(A/'replay_repo/science/Q-GAP13-5_UH2_CONTINUOUS'))
import c_uh2_r15_rule_version_execution as P
R=P.R;C=P.C;st=C.st;arc=W/'audit_r9/verified_archive'
assert C.sha(pathlib.Path(P.__file__).read_bytes())=='1921c52bf59094dc8cdf0fc10c918815400fbb3a3a451c52b576acce048fc88c'
# Prior D external trusted anchor and object chain.
src=(W/'audit_recomp/verify_conflict_increment.py').read_text().split('sys.setprofile(guard)\ntry:')[0].replace('(A,D,M,P,F)','(A,D,M,P,F,W/"audit_r8v",W/"audit_r9")')
ns={'__name__':'__audit_archive__'};exec(src,ns)
d=json.loads((W/'audit_r9/d_r9_increment_result.json').read_bytes())
ts=sorted(set(P.FIXTURES)|{int(x[0]) for x in d['historical_firstfill_local']}|{f+k for f in P.FIXTURES for k in range(1,5)})
for t in ts:assert C.canon(C.load_event(t,arc))==C.canon(ns['event'](t))
C.install_guard()
def versions(rows):
 return {(u,rows[u][st.E],b,tuple(rows[u][st.M+b:st.M+b+4])) for u in range(st.C) if rows[u][st.S]==1 for b in range(89) if 3 not in rows[u][st.M+b:st.M+b+4]}
def ident(r,X):return (r.actor,X[r.actor][st.E],r.address-st.M,tuple(r.word))
def target(v,arm):
 u,ep,b,w=v;c=sum(x*3**i for i,x in enumerate(w));return (u,ep,st.M+((b+c)%92 if arm=='RWEL_ALL' else b+c%4))
def compose(pre,arm,drop):
 base,H,t,X,active,occ,base_rels,base_gets,base_cost=pre
 old=P.build_tokens_r15
 def build(X,H,a):
  toks,dt=old(X,H,a);return tuple(r for r in toks if r not in drop),dt
 P.build_tokens_r15=build
 try:return P.compose_r15(X,H,t,base_rels,base_gets,base_cost,arm)
 finally:P.build_tokens_r15=old
def stats_for(i,k):
 return {'pre':i['X'][k[0]][k[1]],'post':i['rows_out'][k[0]][k[1]],'writers':[[r.actor,r.address,r.kind,dict(r.writes)[k]] for r in i['accepted_obj'] if k in dict(r.writes)]}
counts={a:collections.Counter() for a in P.ARMS};events=[];formation=[];chains=[];archive_matches=0
for f in P.FIXTURES:
 e=C.load_event(f,arc)
 for b,s0 in [('F',C.state_from_event_post(e)),('C',C.candidate_post_state_from_event(e)[0])]:
  for a in P.ARMS:
   s=s0;initial=versions(s['rows']);seen=set(initial);first={v:0 for v in initial};last_formed={};prev_post=initial;prior={};accepted_ever=set();seen_action={target(v,a) for v in initial} if a!='frozen' else set();start_action=set(seen_action);initial_pos={v[:3]:v for v in initial}
   for off in range(1,5):
    n,i,pre=P.model_step_r15(s,a);X=i['X'];Y=i['rows_out'];vb=versions(X);va=versions(Y);new=va-vb;lost=vb-va;ac=i['accepted_token_obj'];tok=set(i['token_relations']);ct=counts[a]
    if a=='frozen' and b=='F':
     assert n==C.state_from_event_post(C.load_event(f+off,arc));archive_matches+=1
    ct.update(steps=1,accepted=len(ac),new_occurrences=len(new),lost_occurrences=len(lost),new_first_ever=len(new-seen),reappeared=len(new&seen),material_changed=len(i['material_changed']))
    posb={v[:3] for v in vb};posa={v[:3] for v in va};ct['new_positions']+=len(posa-posb);ct['lost_positions']+=len(posb-posa)
    all_off=compose(pre,a,tok) if tok else i;v_off=versions(all_off['rows_out'])
    ct['formation_requires_token_group']+=len(new-v_off)
    current_causal={}
    for r in ac:
     v=ident(r,X);k,val=r.writes[0];action=target(v,a)
     assert (k[0],k[1])==(action[0],action[2]) and val==(X[k[0]][k[1]]+1)%3
     if v in initial:continue
     assert v in first and first[v]<off
     ct['new_accepted']+=1;ct['new_accepted_unique_within_start']+=v not in accepted_ever;accepted_ever.add(v)
     ct['new_version_formed_prev_step']+=last_formed.get(v)==off-1
     ct['new_version_older']+=last_formed.get(v)!=off-1
     ct['new_accepted_action_target_in_start_unit']+=action in start_action
     ct['new_accepted_action_target_not_in_start_unit']+=action not in start_action
     if v[:3] in initial_pos:
      ct['new_accepted_same_position_target_unchanged']+=target(initial_pos[v[:3]],a)==action
      ct['new_accepted_same_position_target_changed']+=target(initial_pos[v[:3]],a)!=action
     else:ct['new_accepted_new_position']+=1
     ct['new_accepted_target_proposal_realized']+=Y[k[0]][k[1]]==val
     ct['new_accepted_target_changed']+=Y[k[0]][k[1]]!=X[k[0]][k[1]]
     ct['new_accepted_target_inside_own_word']+=r.address<=k[1]<r.address+4
     alt=compose(pre,a,{r});assert alt['status']=='COMMIT'
     rd=C.diff(alt['rows_out'],Y);hd=C.diff(alt['history_out'],i['history_out']);md=[z for z in rd if st.M<=z[1]<st.BORN]
     ct['new_single_remove_material_effect']+=bool(md);ct['new_single_remove_no_material_effect']+=not md
     ct['new_single_remove_history_only']+=not rd and bool(hd)
     ct['new_single_remove_full_XH_equal']+=not rd and not hd
     ct['new_single_remove_target_effect']+=any(tuple(z[:2])==k for z in md)
     ct['new_single_remove_other_material_effect']+=any(tuple(z[:2])!=k for z in md)
     ct['new_one_rule_causal_formation_occurrences']+=len(new-versions(alt['rows_out']))
     # Link exact causal prior formation to actual next accepted version, avoiding arbitrary identity counts.
     parents=prior.get(v,[])
     ct['accepted_with_prior_single_new_rule_causal_parent']+=bool(parents)
     if parents:chains.append({'fixture':f,'branch':b,'arm':a,'step':f+off,'accepted_version':v,'prior_causal_parents':parents,'child_removal_material_effect':md})
     made=sorted(new-versions(alt['rows_out']))
     for child in made:current_causal.setdefault(child,[]).append(v)
     events.append({'fixture':f,'branch':b,'arm':a,'step':f+off,'version':v,'first_seen':f+first[v],'last_created':f+last_formed[v],'target':k,'proposed':val,'actual':stats_for(i,k),'initial_same_pos_target':target(initial_pos[v[:3]],a) if v[:3] in initial_pos else None,'action_in_initial_unit':action in start_action,'single_remove_material_diff':md,'single_remove_history_diff':hd,'causally_formed_versions':made,'formed_with_prior_new_rule_parents':parents})
    # All rule-produced new version count vs initial and actual first formation; same origin if content observed before.
    for v in new:
     if v not in first:first[v]=off
     last_formed[v]=off
    for v in va:
     if v not in first:first[v]=off
    seen|=va;prev_post=va;prior=current_causal;s=n
assert archive_matches==36 and counts['RWEL_ALL']['new_accepted']==122 and counts['RWEL_OWN']['new_accepted']==379 and not C.NATIVE_GUARD
out={'audited':'5244b976792347c21fa0415001807bf6ede54e01','authenticated_events':len(ts),'frozen_archive_matches':archive_matches,'counts':{a:dict(c) for a,c in counts.items()},'version_events':events,'causal_version_links':chains,'native_calls':C.NATIVE_GUARD}
(A/'d_r15_version_causality_result.json').write_text(json.dumps(out,sort_keys=True,indent=2)+'\n')
print(json.dumps({'counts':out['counts'],'auth':len(ts),'frozen_matches':archive_matches,'links':len(chains),'examples':chains[:3]},indent=2))
