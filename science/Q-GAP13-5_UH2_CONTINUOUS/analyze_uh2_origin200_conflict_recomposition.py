#!/usr/bin/env python3
"""A zero-native fixed-pre_rel conflict re-resolution analysis.

Uses frozen U1-R state/relations semantics on archived event snapshots:
- reconstruct offered/eligible/accepted/conflict/field outcome exactly;
- enumerate single-relation removals (accepted, rejected conflict, inactive);
- enumerate minimal conflict-resolution choices (surviving value per conflict field);
- report accepted-set/field/control/production changes and cost deltas.
No native transition; no new history; fixed archived pre_rel/history_before only.
"""
import argparse, collections, gzip, hashlib, json, sys
from pathlib import Path
HERE=Path(__file__).resolve().parent
ROOT=HERE.parents[1]
sys.path.insert(0,str(ROOT/'bases/U1-R/src'))
from u1r import state as st, relations as rel
ARCHIVE_DEFAULT=Path('/root/uh2_origin200_run_20261228_03/archive')
V2_SHA='ceea29cecdeb0d6882d3762ffcdd9cc938dddf7d090460978ad13fe43915ff67'
M,BORN=st.M,st.BORN
NATIVE=[]
def sha(b): return hashlib.sha256(b).hexdigest()
def canon(x): return json.dumps(x,sort_keys=True,separators=(',',':'),allow_nan=False).encode()
def guard(fr,event,arg):
    if event=='call' and '/u1r/' in fr.f_code.co_filename.replace('\\','/'):
        n=fr.f_code.co_name
        if n.startswith(('step','advance','evolve','_evolve','prepare')) or n in ('_successor','physical','_physical','step_uh2','advance_uh2'):
            NATIVE.append(n); raise RuntimeError('native entry forbidden '+n)

def effective_reads(r):
    reads={k for k,_ in r.reads}
    for k,_ in r.writes:
        if st.field_key(k) and M<=k[1]<BORN:
            base=((k[1]-M)//4)*4
            reads|={(k[0],M+base+i) for i in range(4)}
    reads.add((r.actor,st.E))
    return reads

def rel_key(r):
    return (r.actor,r.address,tuple(r.word),r.kind,
            tuple((tuple(k),v) for k,v in r.reads),tuple((tuple(k),v) for k,v in r.writes))
def rim(r):
    return dict(actor=r.actor,address=r.address,word=list(r.word),kind=r.kind,
                reads=[[list(k),v] for k,v in r.reads],writes=[[list(k),v] for k,v in r.writes])
def event_rim(x):
    return dict(actor=x['actor'],address=x['address'],word=x['word'],kind=x['kind'],
                reads=[[list(k),v] for k,v in x['reads']],writes=[[list(k),v] for k,v in x['writes']])
def analyze_event(e):
    X=tuple(map(tuple,e['pre_rel']))
    hist=tuple(map(tuple,e['history_before']))
    active=tuple(j for j,row in enumerate(X) if row[st.S] in (2,3))
    occ=tuple(j for j,row in enumerate(X) if row[st.S])
    t=e['tick']
    rels=[]
    for j in active:
        for k in range(0,92,4):
            r=rel.derive(X,j,k,t,occ,active)
            if r is not None: rels.append(r)
    rels=tuple(sorted(rels,key=lambda r:(r.actor,r.address)))
    offered_ev=sorted([event_rim(x) for x in e['offered']],key=lambda x:(x['actor'],x['address']))
    offered_calc=[rim(r) for r in rels]
    if offered_calc!=offered_ev:
        return dict(ok=False,error='offered mismatch',step=t+1,calc_n=len(offered_calc),ev_n=len(offered_ev))
    delta={(j,k) for j in range(st.C) for k in range(st.BORN+1) if hist[j][k]!=X[j][k]}
    decision=[]
    eligible=[]
    for r in rels:
        reads=effective_reads(r)
        keys=reads & delta
        d=bool(r.writes and keys)
        decision.append(d)
        if d: eligible.append(r)
    # compose eligible
    def compose(el):
        vals=collections.defaultdict(set)
        for r in el:
            for k,v in r.writes: vals[k].add(v)
        conflict=tuple(sorted(k for k,v in vals.items() if len(v)>1))
        acc=tuple(r for r in el if not any(k in conflict for k in {kk for kk,_ in r.writes}))
        union={}
        for r in acc:
            for k,v in r.writes:
                if k in union and union[k]!=v: raise RuntimeError('accepted write conflict')
                union[k]=v
        rows=st.patch(X,union)
        legal=st.legal(rows,t)
        return rows,acc,conflict,('COMMIT' if legal else 'Q_REJECT')
    rows,acc,conflict,status=compose(eligible)
    # compare accepted/conflict with event
    acc_ev=sorted([event_rim(x) for x in e['accepted']],key=lambda x:(x['actor'],x['address']))
    if [rim(r) for r in acc]!=acc_ev:
        return dict(ok=False,error='accepted mismatch',step=t+1,calc_n=len(acc),ev_n=len(acc_ev))
    conf_ev=tuple(sorted(tuple(k) for k in e.get('conflict',[])))
    if tuple(conflict)!=conf_ev:
        return dict(ok=False,error='conflict fields mismatch',step=t+1,calc=conflict,ev=conf_ev)
    rej_ev={(x['actor'],x['address']) for x in e.get('rejected_noncomposable_conflict',[])}
    rej_calc={(r.actor,r.address) for r in eligible if r not in acc}
    if rej_ev!=rej_calc:
        return dict(ok=False,error='rejected set mismatch',step=t+1,calc=len(rej_calc),ev=len(rej_ev))
    img=tuple(map(tuple,e['image']['world']['base']['rows']))
    if rows!=img:
        return dict(ok=False,error='row outcome mismatch',step=t+1)
    compare_ev=e.get('compare_cost')
    compare_calc=sum(1+len(effective_reads(r)) for r in rels)
    if compare_calc!=compare_ev:
        return dict(ok=False,error='compare_cost mismatch',step=t+1,calc=compare_calc,ev=compare_ev)
    if e['status']!='COMMIT':
        return dict(ok=False,error='noncommit event',step=t+1)
    return dict(ok=True,step=t+1,tick=t,X=X,hist=hist,rels=rels,decision=decision,eligible=eligible,
                original_accepted=acc,original_rows=rows,conflict=conflict,original_compare=compare_calc,
                base_cost=e['base_cost'],fixed_cost=e['history_fixed_cost'],latent_cost=e['latent_retention_cost'],
                legal=st.legal,compose=compose)

def diff_fields(a,b):
    out=[]
    for j in range(st.C):
        for k in range(st.BORN+1):
            if a[j][k]!=b[j][k]:
                out.append([j,k,a[j][k],b[j][k]])
    return out

def relation_brief(r):
    return dict(actor=r.actor,address=r.address,kind=r.kind,word=list(r.word),writes=[[list(k),v] for k,v in r.writes])

def main():
    ap=argparse.ArgumentParser()
    ap.add_argument('--v2-result',type=Path,default=HERE/'a_uh2_origin200_v20_40001_cell_causality_v2_result.json')
    ap.add_argument('--archive',type=Path,default=ARCHIVE_DEFAULT)
    ap.add_argument('--out',type=Path,required=True)
    args=ap.parse_args()
    sys.setprofile(guard)
    try:
        if sha(args.v2_result.read_bytes())!=V2_SHA: raise RuntimeError('v2 result hash mismatch')
        V=json.loads(args.v2_result.read_bytes())
        steps=set()
        for x in V['child']['change_writer_census']: steps.add(x['step'])
        for g in V['child']['supply_step_groups']: steps.add(g['step'])
        for f in V['firstfill_relations']: steps.add(f['step'])
        for h in V['child']['hole_pre_p0_events']: steps.add(h['step'])
        for x in V['child']['inactive_child_write_offers']: steps.add(x['step'])
        for x in V['p0']['upstream_control_competition'].get('pointer_rejected_events',[]): steps.add(x['step'])
        for x in V['p0']['upstream_control_competition'].get('supply_rejected_events',[]): steps.add(x['step'])
        steps=sorted(steps)
        # verified event loader
        caches={}; mm={}
        def load(t):
            if t in caches: return caches[t]
            n=(t-1)//128+1; d=args.archive/f'segment_{n:05d}'; nm=f'event_{t:05d}.json.gz'
            if n not in mm:
                cb=(d/'CLOSE.json').read_bytes(); c=json.loads(cb)
                if cb!=canon(c) or c.get('schema')!='UH2_RAW_SEGMENTS_V1' or c.get('segment')!=n: raise RuntimeError('bad CLOSE '+str(n))
                mm[n]=c
            ent=mm[n].get('files',{}).get(nm)
            if type(ent) is not dict or not (d/nm).is_file(): raise RuntimeError('missing event '+str(t))
            gz=(d/nm).read_bytes(); raw=gzip.decompress(gz)
            if len(gz)!=ent['bytes'] or sha(gz)!=ent['sha256'] or sha(raw)!=ent['raw_sha256']: raise RuntimeError('event hash '+str(t))
            e=json.loads(raw)
            if e.get('tick')!=t-1: raise RuntimeError('tick '+str(t))
            caches[t]=e; return e
        bad=[]; analyses={}
        for t in steps:
            e=load(t); a=analyze_event(e)
            if not a.get('ok'): bad.append(a); continue
            a['event']=e; analyses[t]=a
        if bad: raise RuntimeError('frozen reproduction failures: '+json.dumps(bad[:5],sort_keys=True))
        # -------- single relation removal census --------
        cats=collections.Counter(); field_cats=collections.Counter(); examples=[]
        single_total=0; accepted_removed_state_unchanged=0; accepted_removed_state_changed=0
        rejected_removal_conflict_relief=0; rejected_removal_state_changed=0; ineligible_removals=0
        accepted_keys_removed=0; accepted_keys_added=0; state_changes_with_child=0; state_changes_control_only=0
        for t in steps:
            A=analyses[t]; e=A['event']; X=A['X']; rels=A['rels']; eligible=A['eligible']
            accset={rel_key(r) for r in A['original_accepted']}; orig=A['original_rows']
            # map eligible membership by key
            for idx,r in enumerate(rels):
                single_total+=1
                if r not in eligible:
                    ineligible_removals+=1; cats['ineligible_single_removal_no_effect']+=1; continue
                el2=tuple(x for x in eligible if x is not r)
                rows2,acc2,conf2,status2=A['compose'](el2)
                acc2set={rel_key(x) for x in acc2}
                removed=len(accset-acc2set); added=len(acc2set-accset)
                state_changed=(rows2!=orig); dfs=diff_fields(orig,rows2) if state_changed else []
                was_acc=r in A['original_accepted']
                was_rej=r not in A['original_accepted']
                if was_acc:
                    if state_changed:
                        accepted_removed_state_changed+=1; cats['accepted_removal_state_changed']+=1
                    else:
                        accepted_removed_state_unchanged+=1; cats['accepted_removal_state_unchanged_local_covered']+=1
                elif was_rej:
                    if added>0:
                        rejected_removal_conflict_relief+=1; cats['rejected_removal_conflict_relieved']+=1
                        if state_changed:
                            rejected_removal_state_changed+=1; cats['rejected_removal_conflict_relieved_state_changed']+=1
                    else:
                        cats['rejected_removal_conflict_still_blocked']+=1
                if added: accepted_keys_added+=added
                if removed: accepted_keys_removed+=removed
                if state_changed:
                    child_ch=any(j==1 and M<=k<BORN for j,k,o,n in dfs)
                    ctrl_ch=any(j==0 and k<9 for j,k,o,n in dfs)
                    fmat=any(j==0 and M<=k<BORN for j,k,o,n in dfs)
                    if child_ch: state_changes_with_child+=1; field_cats['state_change_includes_child_material']+=1
                    if ctrl_ch:
                        field_cats['state_change_includes_control']+=1
                        if not child_ch: state_changes_control_only+=1
                    if fmat: field_cats['state_change_includes_founder_material']+=1
                    if len(examples)<12:
                        examples.append(dict(step=t,removed_relation=relation_brief(r),was_accepted=was_acc,was_rejected=was_rej,
                            accepted_added=added,accepted_removed=removed,changed_fields=dfs[:8],
                            compare_cost_saved=1+len(effective_reads(r)),status=status2))
        # -------- minimal conflict resolution choices --------
        conflict_events=[]; conflict_field_combo=collections.Counter(); choice_outcomes=collections.Counter()
        control7_steps={x['step'] for k in ('pointer_rejected_events','supply_rejected_events') for x in V['p0']['upstream_control_competition'].get(k,[])}
        all_choice_count=0; min_removed_sum=0
        for t in steps:
            A=analyses[t]
            if not A['conflict']: continue
            el=A['eligible']; orig=A['original_rows']; acc_orig={rel_key(r) for r in A['original_accepted']}
            fields=list(A['conflict']); groups={}
            for f in fields:
                gg=collections.defaultdict(list)
                for i,r in enumerate(el):
                    for k,v in r.writes:
                        if tuple(k)==tuple(f): gg[v].append(i)
                groups[tuple(f)]=gg
            # enumerate chosen values per conflict field (cartesian)
            import itertools
            field_vals=[list(groups[f].keys()) for f in fields]
            outcomes=[]
            for choice in itertools.product(*field_vals):
                chosen={tuple(fields[i]):choice[i] for i in range(len(fields))}
                removed_idx=set()
                for i,r in enumerate(el):
                    for k,v in r.writes:
                        kk=tuple(k)
                        if kk in chosen and v!=chosen[kk]:
                            removed_idx.add(i); break
                el2=tuple(r for i,r in enumerate(el) if i not in removed_idx)
                rows2,acc2,conf2,status2=A['compose'](el2)
                if conf2: raise RuntimeError(f'conflict remained in choice t={t} {conf2}')
                acc2set={rel_key(x) for x in acc2}
                dfs=diff_fields(orig,rows2)
                fields_changed=[list_ for list_ in dfs]
                child_changed=any(j==1 and M<=k<BORN for j,k,o,n in dfs)
                ctrl_changed=[dict(field=[j,k],old=o,new=n) for j,k,o,n in dfs if j==0 and k<9]
                mat_changed=[dict(slot=j,cell=k-M,old=o,new=n) for j,k,o,n in dfs if M<=k<BORN]
                removed_cost=sum(1+len(effective_reads(el[i])) for i in sorted(removed_idx))
                if status2!='COMMIT' or not st.legal(rows2,A['tick']): continue
                outcomes.append(dict(chosen_values={f'{f[0]}:{f[1]}':v for f,v in chosen.items()},
                    removed_count=len(removed_idx),removed_compare_cost=removed_cost,
                    removed_relations=[relation_brief(el[i]) for i in sorted(removed_idx)],
                    accepted_count=len(acc2),accepted_added=len(acc2set-acc_orig),accepted_removed=len(acc_orig-acc2set),
                    new_p0=rows2[0][st.P0],new_r0=rows2[0][st.R0],pre_p0=orig[0][st.P0],pre_r0=orig[0][st.R0],
                    control_changes=ctrl_changed,cell_material_changes=mat_changed,child_material_changed=child_changed,
                    state_changed=bool(dfs),legal=True))
            minrem=min((o['removed_count'] for o in outcomes),default=None)
            mins=[o for o in outcomes if o['removed_count']==minrem]
            conflict_field_combo[','.join(f'{f[0]}:{f[1]}' for f in fields)]+=1
            for o in mins: choice_outcomes[f"p0_changed={o['new_p0']!=o['pre_p0']},r0_changed={o['new_r0']!=o['pre_r0']},child_changed={o['child_material_changed']}"]+=1
            all_choice_count+=len(outcomes); min_removed_sum+=minrem if minrem is not None else 0
            conflict_events.append(dict(step=t,conflict_fields=[list(f) for f in fields],
                value_group_sizes={f'{f[0]}:{f[1]}':{str(v):len(ix) for v,ix in groups[f].items()} for f in fields},
                choices_total=len(outcomes),minimal_removed=minrem,minimal_choices=len(mins),minimal_outcomes=mins,
                is_upstream_control_hole_event=(t in control7_steps)))
        # aggregate minimal outcomes
        agg_control=collections.Counter(); agg_child=0; agg_legal=0; agg_removed=0; agg_cost=0
        for ce in conflict_events:
            for o in ce['minimal_outcomes']:
                agg_legal+=1; agg_removed+=o['removed_count']; agg_cost+=o['removed_compare_cost']
                if o['child_material_changed']: agg_child+=1
                if o['control_changes']: agg_control['changes_control']+=1
                if o['new_p0']!=o['pre_p0']: agg_control['changes_p0']+=1
                if o['new_r0']!=o['pre_r0']: agg_control['changes_r0']+=1
                if o['state_changed']: agg_control['changes_state']+=1
                else: agg_control['state_unchanged']+=1
        result=dict(
            schema='UH2_ORIGIN200_CONFLICT_RECOMPOSITION_V1',
            role='A zero-native fixed-pre_rel conflict recomposition analysis; no native transitions/new history',
            inputs=dict(v2_result_sha256=V2_SHA,archive_root=str(args.archive)),
            native_calls=list(NATIVE),
            validation=dict(events_checked=len(steps),frozen_reproduction_all_exact=True,
                offered_reproduced_events=len(steps),accepted_reproduced_events=len(steps),
                rejected_reproduced_events=len(steps),conflict_fields_reproduced_events=len(steps),
                row_outcomes_reproduced_events=len(steps),compare_cost_reproduced_events=len(steps),
                event_steps=steps),
            single_relation_removal=dict(
                events=len(steps),offered_relations_total=single_total,
                eligible_relations_total=sum(len(A['eligible']) for A in analyses.values()),
                accepted_relations_total=sum(len(A['original_accepted']) for A in analyses.values()),
                rejected_conflict_relations_total=sum(sum(1 for r in A['eligible'] if r not in A['original_accepted']) for A in analyses.values()),
                ineligible_single_removals=ineligible_removals,
                accepted_removal_state_unchanged_local_covered=accepted_removed_state_unchanged,
                accepted_removal_state_changed=accepted_removed_state_changed,
                rejected_removal_conflict_relieved=rejected_removal_conflict_relief,
                rejected_removal_conflict_relieved_state_changed=rejected_removal_state_changed,
                accepted_set_occurrences_removed=accepted_keys_removed,
                accepted_set_occurrences_added=accepted_keys_added,
                state_changes_with_child_material=state_changes_with_child,
                state_changes_control_only=state_changes_control_only,
                field_change_categories=dict(field_cats),categories=dict(cats),
                examples_state_changing=examples),
            minimal_conflict_resolution=dict(
                conflict_events=len(conflict_events),conflict_field_combos=dict(conflict_field_combo),
                total_value_choices=all_choice_count,minimal_outcomes_total=agg_legal,
                minimal_removed_total=agg_removed,minimal_compare_cost_saved_total=agg_cost,
                minimal_child_material_changed_outcomes=agg_child,
                minimal_outcome_aggregates=dict(agg_control),outcome_classes=dict(choice_outcomes),
                events=conflict_events,
                upstream_control_7=[ce for ce in conflict_events if ce['is_upstream_control_hole_event']]),
            conclusions=dict(
                conflict_rule='Current frozen composition rejects all eligible writers on any field with >1 distinct write value (value-level conflict), not a winner-takes-all conflict.',
                single_removal='Removing an accepted relation changes full fixed-event state iff its writes are not fully covered by other accepted relations; removing a conflict participant changes accepted set/state only when it makes a conflicted field single-valued.',
                conflict_resolution='For each conflict field, choosing one surviving value requires removing all eligible writers of other values; minimal choices can unblock control/supply relations and change P0/R0 while same-event child material results remain preserved in these snapshots.',
                production_boundary='Same-event child material preservation does not prove future production preservation or functional necessity; no future native/state trajectory is simulated here. Candidate composition laws must be tested on downstream/fixed fixtures separately.',
                construction_implication='A minimal composition law must specify conflict arbitration/selection at the field-value group level and account for upstream control supply/pointer outcomes; all-or-nothing conflict loss cannot simultaneously express alternate routes. Any proposed arbitration must be checked against 60-cell production preservation and independent counterexamples.'))
        if NATIVE: raise RuntimeError('native calls occurred')
        args.out.parent.mkdir(parents=True,exist_ok=True)
        args.out.write_text(json.dumps(result,sort_keys=True,indent=2)+'\n')
        print(json.dumps(dict(schema=result['schema'],status='PASS',native_calls=len(NATIVE),events=len(steps),
            offered=single_total,accepted_removed_unchanged=accepted_removed_state_unchanged,
            accepted_removed_changed=accepted_removed_state_changed,conflict_relief=rejected_removal_conflict_relief,
            conflict_events=len(conflict_events),minimal_outcomes=agg_legal),sort_keys=True))
    finally:
        sys.setprofile(None)
if __name__=='__main__': main()
