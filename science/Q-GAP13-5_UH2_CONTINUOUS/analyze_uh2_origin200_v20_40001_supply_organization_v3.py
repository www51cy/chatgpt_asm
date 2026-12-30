#!/usr/bin/env python3
"""A supplementary read-only analysis (zero native) of archived origin200 events.

Consumes the strict v2 causal ledger and committed production archive events to:
1. separate latest same-value R0 supply from effective R0 value formation
   (trace the 21 same-value-firstfill cases back to effective origin);
2. prove fixed-accepted-set local writer coverage properties of the 273 child
   WRITE relation occurrences (not future causal necessity / re-competition);
3. reconstruct the 7 hole-visit events with upstream P0/R0 competition decisions
   and their accepted/rejected control/supply outcomes;
4. independently recompute actual GET/old_only for all 162 referenced supply
   relations and cross-check D sidecar.
No physics/native transition; archive files are verified against local CLOSE.
"""
import argparse, collections, gzip, hashlib, json, sys
from pathlib import Path
HERE=Path(__file__).resolve().parent
ROOT=HERE.parents[1]
sys.path.insert(0,str(ROOT/'bases/U1-R/src'))
sys.path.insert(0,str(HERE))
from u1r import state as st
from u1r import relations as rel
ARCHIVE_DEFAULT=Path('/root/uh2_origin200_run_20261228_03/archive')
V2_SHA='ceea29cecdeb0d6882d3762ffcdd9cc938dddf7d090460978ad13fe43915ff67'
D_SIDECAR_SHA='38dbe04b60ec9cdb883e66d21c95cb0048f50cc23edfbd3ca756b09010ad25c1'
M,BORN,HOLE=st.M,st.BORN,st.HOLE
NATIVE=[]
def sha(b): return hashlib.sha256(b).hexdigest()
def canon(x): return json.dumps(x,sort_keys=True,separators=(',',':'),allow_nan=False).encode()
def guard(fr,event,arg):
    if event=='call' and '/u1r/' in fr.f_code.co_filename.replace('\\','/'):
        n=fr.f_code.co_name
        if n.startswith(('step','advance','evolve','_evolve','prepare')) or n in ('_successor','physical','_physical','step_uh2','advance_uh2'):
            NATIVE.append(n); raise RuntimeError('native entry forbidden '+n)

def event_loader(archive):
    cache_m={}; cache={}
    def load(t):
        if t in cache: return cache[t]
        n=(t-1)//128+1; d=archive/f'segment_{n:05d}'; nm=f'event_{t:05d}.json.gz'
        if n not in cache_m:
            cp=d/'CLOSE.json'
            if not cp.is_file() or cp.is_symlink(): raise RuntimeError('missing CLOSE '+str(n))
            cb=cp.read_bytes(); c=json.loads(cb)
            if cb!=canon(c) or c.get('schema')!='UH2_RAW_SEGMENTS_V1' or c.get('segment')!=n: raise RuntimeError('bad CLOSE '+str(n))
            cache_m[n]=c
        ent=cache_m[n].get('files',{}).get(nm)
        if type(ent) is not dict: raise RuntimeError('event not listed '+str(t))
        p=d/nm
        if not p.is_file() or p.is_symlink(): raise RuntimeError('missing event '+str(t))
        gz=p.read_bytes()
        if len(gz)!=ent.get('bytes') or sha(gz)!=ent.get('sha256'): raise RuntimeError('event bytes/sha mismatch '+str(t))
        raw=gzip.decompress(gz)
        if sha(raw)!=ent.get('raw_sha256'): raise RuntimeError('event raw sha mismatch '+str(t))
        e=json.loads(raw)
        if e.get('tick')!=t-1: raise RuntimeError('event tick mismatch '+str(t))
        cache[t]=e
        return e
    return load

def relation_actual(e,r):
    X=tuple(map(tuple,e['pre_rel']))
    occ=tuple(j for j,row in enumerate(X) if row[st.S])
    active=tuple(j for j,row in enumerate(X) if row[st.S] in (2,3))
    audit={}
    derived=rel.derive(X,r['actor'],r['address'],e['tick'],occ,active,audit=audit)
    if derived is None or derived.kind!=r['kind'] or list(derived.word)!=r['word']:
        raise RuntimeError(f'derive mismatch t={e["tick"]+1} addr={r["address"]}')
    if [[list(k),v] for k,v in derived.reads]!=r['reads'] or [[list(k),v] for k,v in derived.writes]!=r['writes']:
        raise RuntimeError(f'derive read/write mismatch t={e["tick"]+1} addr={r["address"]}')
    hist_before=e['history_before']
    dm={(j,k) for j in range(st.C) for k in range(st.BORN+1) if hist_before[j][k]!=X[j][k]}
    consumed=[[list(k),v] for k,v in audit['consumed']]
    old_only=[[list(k),v] for k,v in audit['old_only']]
    return dict(actual_GET=consumed,old_only=old_only,
                effective_support=[list(k) for k,v in audit['consumed'] if k in dm],
                actual_GET_support=[list(k) for k in sorted(dm) if any(k==tuple(kk) for kk,_ in audit['consumed'])])

def main():
    ap=argparse.ArgumentParser()
    ap.add_argument('--v2-result',type=Path,default=HERE/'a_uh2_origin200_v20_40001_cell_causality_v2_result.json')
    ap.add_argument('--d-sidecar',type=Path,default=HERE/'d_v20_40001_v2_strict_increment_result.json.gz')
    ap.add_argument('--archive',type=Path,default=ARCHIVE_DEFAULT)
    ap.add_argument('--out',type=Path,required=True)
    args=ap.parse_args()
    sys.setprofile(guard)
    try:
        if sha(args.v2_result.read_bytes())!=V2_SHA: raise RuntimeError('v2 result hash mismatch')
        V=json.loads(args.v2_result.read_bytes())
        load=event_loader(args.archive)
        # ---------- 1. R0 supply timeline / effective origin ----------
        groups=sorted(V['child']['supply_step_groups'],key=lambda g:g['step'])
        if len({g['step'] for g in groups})!=len(groups): raise RuntimeError('duplicate supply step group')
        r0=V['founder']['initial_r0']; eff_origin={r0:dict(step=0,value=r0,kind='ROOT',suppliers=[])}
        timeline={}; eff_steps=same_steps=0
        for g in groups:
            before=r0; after=g['value']; eff=before!=after
            if eff:
                eff_steps+=1; eff_origin[after]=dict(step=g['step'],value=after,kind='PAYLOAD_SUPPLY',suppliers=g['co_suppliers'])
            else: same_steps+=1
            timeline[g['step']]=dict(before=before,after=after,effective=eff,value=after,
                                     co_suppliers=g['co_suppliers'],effective_origin=dict(eff_origin[after]))
            r0=after
        ff=V['firstfill_relations']; referred=sorted({f['r0_supply_step'] for f in ff})
        if any(s not in timeline for s in referred): raise RuntimeError('referenced supply step missing')
        ref_eff=sum(1 for s in referred if timeline[s]['effective'])
        ref_same=len(referred)-ref_eff
        trace_rows=[]
        for f in ff:
            s=f['r0_supply_step']; tl=timeline[s]
            if tl['after']!=f['r0_supply_value'] or tl['after']!=f['value']:
                raise RuntimeError(f'firstfill value mismatch at {f["step"]}')
            orig=tl['effective_origin']
            trace_rows.append(dict(cell=f['cell'],firstfill_step=f['step'],value=f['value'],
                latest_supply_step=s,latest_supply_before=tl['before'],latest_supply_after=tl['after'],
                latest_supply_effective=tl['effective'],latest_supply_supplier_count=len(tl['co_suppliers']),
                latest_supply_suppliers=[dict(kind=x['kind'],address=x['address'],word=x['word'],value=x['value']) for x in tl['co_suppliers']],
                effective_origin_step=orig['step'],effective_origin_kind=orig['kind'],
                effective_origin_supplier_count=len(orig['suppliers']),
                effective_origin_suppliers=[dict(kind=x['kind'],address=x['address'],word=x['word'],value=x['value']) for x in orig['suppliers']],
                traced_back=not tl['effective'],gap_steps=f['step']-orig['step']))
        same_ff=[r for r in trace_rows if not r['latest_supply_effective']]
        same_origin_steps=sorted({r['effective_origin_step'] for r in same_ff})
        origin_kinds=collections.Counter(r['effective_origin_kind'] for r in same_ff)
        # ---------- 2. actual GET/old_only for 162 referenced supply relations ----------
        supply_witness=[]; supply_old_only=0; supply_rel_count=0
        for s in referred:
            e=load(s); tl=timeline[s]; pre=e['pre_rel'][0]; post=e['image']['world']['base']['rows'][0]
            if pre[st.R0]!=tl['before'] or post[st.R0]!=tl['after']:
                raise RuntimeError(f'R0 before/after mismatch step {s}')
            acc=[r for r in e['accepted'] if r['actor']==0 and r['kind'] in ('READ','LOAD') and any(f==[0,st.R0] for f,v in r['writes'])]
            if [[x['kind'],x['address'],x['word'],x['value']] for x in tl['co_suppliers']] != [[r['kind'],r['address'],r['word'],next(v for f,v in r['writes'] if f==[0,st.R0])] for r in acc]:
                raise RuntimeError(f'supply group mismatch step {s}')
            gg=[]
            for r in acc:
                ar=relation_actual(e,r)
                supply_old_only+=len(ar['old_only']); supply_rel_count+=1
                gg.append(dict(kind=r['kind'],address=r['address'],word=r['word'],**ar))
            supply_witness.append(dict(step=s,before=tl['before'],after=tl['after'],effective=tl['effective'],
                group=gg,distinct_actual_get_footprints=len({canon(x['actual_GET']) for x in gg})))
        if supply_rel_count!=162 or supply_old_only!=162: raise RuntimeError(f'supply relation/old_only counts {supply_rel_count}/{supply_old_only}')
        # child writer actual GET verification (273 relations, old_only expected 0)
        child_writer_old_only=0; child_writer_count=0
        for ch in V['child']['change_writer_census']:
            e=load(ch['step'])
            for w in ch['writers']:
                acc=[r for r in e['accepted'] if r['actor']==0 and r['kind']=='WRITE' and r['address']==w['address'] and r['word']==w['word'] and any(f==[1,M+ch['cell']] and v==ch['new'] for f,v in r['writes'])]
                if len(acc)!=1: raise RuntimeError(f'child writer unique mismatch {ch["step"]} {w["address"]}')
                ar=relation_actual(e,acc[0])
                child_writer_count+=1; child_writer_old_only+=len(ar['old_only'])
        if child_writer_count!=273 or child_writer_old_only!=0: raise RuntimeError(f'child writer counts {child_writer_count}/{child_writer_old_only}')
        # ---------- 3. fixed accepted-set local writer coverage math ----------
        ff_key={(f['step'],f['cell']):f for f in V['firstfill_relations']}
        dist=collections.Counter(); ff_dist=collections.Counter(); ov_dist=collections.Counter()
        participating=0; locally_removable=0; local_essential=0; total_minimal_choices=0
        change_rows=[]
        for ch in V['child']['change_writer_census']:
            k=len(ch['writers']); cell=ch['cell']; step=ch['step']; isff=(step,cell) in ff_key
            dist[k]+=1; (ff_dist if isff else ov_dist)[k]+=1
            participating+=k
            if k==1: local_essential+=1; total_minimal_choices+=1
            else:
                locally_removable+=k; total_minimal_choices+=k
            # every realizing writer must be even-child WRITE word and write same field/value
            for w in ch['writers']:
                wd=w['word']
                if w['kind']!='WRITE' or 3*wd[0]+wd[1]!=2 or (3*wd[2]+wd[3])%2!=0:
                    raise RuntimeError(f'non-child realizing writer at {step} cell {cell}')
            change_rows.append(dict(step=step,cell=cell,old=ch['old'],new=ch['new'],firstfill=isff,
                writer_count=k,writer_addresses=[w['address'] for w in ch['writers']],
                locally_removable_writers=[w['address'] for w in ch['writers']] if k>1 else [],
                single_writer_sufficient_for_cell=True,
                minimal_cover_size_for_cell=1,minimal_single_writer_choices=k,
                fixed_accepted_set_only=True,recompetition_evaluated=False,future_necessity_evaluated=False))
        if participating!=273 or len(change_rows)!=163: raise RuntimeError('coverage totals')
        if sum(ff_dist.values())!=60 or sum(ov_dist.values())!=103: raise RuntimeError('fill/overwrite split')
        # ---------- 4. 7 upstream-control hole events timeline ----------
        control=[]; hole_events=V['child']['hole_pre_p0_events']
        comps=[h for h in hole_events if h.get('rejected_pointer') or h.get('rejected_supply')]
        if len(comps)!=7: raise RuntimeError('expected 7 control competition events')
        for h in sorted(comps,key=lambda x:x['step']):
            t=h['step']; e=load(t); pre=e['pre_rel'][0]; post=e['image']['world']['base']['rows'][0]
            acc_ptr=[r for r in e['accepted'] if r['kind'] in ('NEXT0','SET0','ZERO0') and any(f==[0,st.P0] for f,v in r['writes'])]
            acc_sup=[r for r in e['accepted'] if r['kind'] in ('READ','LOAD') and any(f==[0,st.R0] for f,v in r['writes'])]
            if acc_sup: raise RuntimeError(f'accepted supply at control event {t} (expected none)')
            acc_ptr_rows=[dict(address=r['address'],kind=r['kind'],word=r['word'],new_p0=next(v for f,v in r['writes'] if f==[0,st.P0])) for r in acc_ptr]
            rej_ptr=h['rejected_pointer']; rej_sup=h['rejected_supply']
            control.append(dict(step=t,pre_p0=pre[st.P0],post_p0=post[st.P0],pointer_moved=pre[st.P0]!=post[st.P0],
                pre_r0=pre[st.R0],post_r0=post[st.R0],r0_changed=pre[st.R0]!=post[st.R0],
                gate=e['gate'],accepted_pointer=acc_ptr_rows,rejected_pointer=rej_ptr,
                accepted_supply=[],rejected_supply=rej_sup,
                accepted_pointer_count=len(acc_ptr_rows),rejected_pointer_count=len(rej_ptr),rejected_supply_count=len(rej_sup),
                even_child_write_offers=h['even_child_write_offers'],odd_self_write_offers=h['odd_self_write_offers'],
                conflict_fields=h['conflict_fields']))
        # ---------- 5. D sidecar cross-check ----------
        if args.d_sidecar.is_file():
            if sha(args.d_sidecar.read_bytes())!=D_SIDECAR_SHA: raise RuntimeError('D sidecar hash mismatch')
            D=json.loads(gzip.decompress(args.d_sidecar.read_bytes()))
            if D['group_counters']['effective_supply_group']!=ref_eff or D['group_counters']['same_value_supply_group']!=ref_same:
                raise RuntimeError('D supply classification mismatch')
            if D['group_counters']['firstfills_latest_supply_same_value']!=len(same_ff):
                raise RuntimeError('D same-value firstfill mismatch')
            if D['group_counters']['change_writers']!=participating or D['group_counters']['multi_writer_firstfills']!=sum(v for k,v in ff_dist.items() if k>1):
                raise RuntimeError('D co-writer counter mismatch')
            if D['group_counters']['supplier_old_only_fields']!=supply_old_only:
                raise RuntimeError('D supplier old_only mismatch')
            # compare D supplier witness before/after/actual_GET shapes/values
            dmap={x['step']:x for x in D['supplier_witness']}
            if set(dmap)!=set(referred): raise RuntimeError('D supplier step set mismatch')
            for w in supply_witness:
                d=dmap[w['step']]
                if d['before']!=w['before'] or d['after']!=w['after'] or (d['before']!=d['after'])!=w['effective']: raise RuntimeError('D supply value mismatch')
                if len(d['group'])!=len(w['group']): raise RuntimeError('D supply group len mismatch')
                for ga,gd in zip(w['group'],d['group']):
                    if ga['kind']!=gd['kind'] or ga['address']!=gd['address'] or ga['word']!=gd['word']: raise RuntimeError('D supplier relation mismatch')
                    if ga['actual_GET']!=gd['actual_GET'] or ga['old_only']!=gd['old_only']: raise RuntimeError('D supplier GET/old_only mismatch')
            dff={(x['cell']):x for x in D['firstfill_supply_witness']}
            for r in trace_rows:
                x=dff[r['cell']]
                if x['step']!=r['firstfill_step'] or x['supply_step']!=r['latest_supply_step'] or x['supply_old']!=r['latest_supply_before'] or x['supply_new']!=r['latest_supply_after']:
                    raise RuntimeError('D firstfill supply witness mismatch')
            cross=dict(sidecar_sha256=D_SIDECAR_SHA,supply_steps=len(referred),effective_supply_steps=ref_eff,
                       same_value_supply_steps=ref_same,firstfill_latest_same=len(same_ff),
                       change_writers=participating,multi_writer_firstfills=sum(v for k,v in ff_dist.items() if k>1),
                       supplier_old_only_fields=supply_old_only,all_checks_equal=True)
        else:
            cross=dict(sidecar_present=False)
        result=dict(
            schema='UH2_ORIGIN200_V20_40001_SUPPLY_ORGANIZATION_V3',
            role='A read-only supplementary analysis of archived events; zero native transitions',
            inputs=dict(v2_result_sha256=V2_SHA,archive_root=str(args.archive),d_sidecar_crosscheck=cross),
            native_calls=list(NATIVE),
            supply_provenance=dict(
                referenced_supply_steps=len(referred),effective_supply_steps=ref_eff,same_value_supply_steps=ref_same,
                firstfills_total=len(ff),firstfill_latest_supply_effective=len(ff)-len(same_ff),
                firstfill_latest_supply_same_value=len(same_ff),
                same_value_firstfill_origin_steps=same_origin_steps,
                same_value_firstfill_origin_kinds=dict(origin_kinds),
                same_value_firstfill_trace=[x for x in trace_rows if not x['latest_supply_effective']],
                all_firstfill_trace=trace_rows,
                supply_step_classification=[dict(step=g['step'],before=timeline[g['step']]['before'],after=timeline[g['step']]['after'],
                    effective=timeline[g['step']]['effective'],co_supplier_count=len(g['co_suppliers'])) for g in groups if g['step'] in set(referred)],
                supply_witness_with_actual_get=supply_witness,
                supply_relations_with_old_only=supply_old_only,
                child_change_writer_relations_actual_get_verified=child_writer_count,
                child_change_writer_old_only_fields=child_writer_old_only,
                root_r0_initial=V['founder']['initial_r0']),
            co_production_fixed_set=dict(
                changes_total=len(change_rows),firstfill_changes=sum(ff_dist.values()),overwrite_changes=sum(ov_dist.values()),
                writer_group_size_distribution=dict(dist),firstfill_group_distribution=dict(ff_dist),overwrite_group_distribution=dict(ov_dist),
                participating_writer_relations=participating,relation_excess_participants_minus_changes=participating-len(change_rows),
                single_writer_changes=dist[1],multi_writer_changes=sum(v for k,v in dist.items() if k>1),
                firstfill_single_writer=ff_dist[1],firstfill_multi_writer=sum(v for k,v in ff_dist.items() if k>1),
                overwrite_single_writer=ov_dist[1],overwrite_multi_writer=sum(v for k,v in ov_dist.items() if k>1),
                locally_removable_writer_occurrences_under_fixed_accepted_set=locally_removable,
                single_writer_essential_occurrences_under_fixed_accepted_set=local_essential,
                minimal_cover_size_per_changed_cell=1,
                total_minimal_single_writer_choices=total_minimal_choices,
                per_change=change_rows,
                scope='Fixed accepted set at archive snapshot only; does NOT re-evaluate conflict/rejection candidates or future native necessity.'),
            upstream_control_events=dict(total=len(control),pointer_moved_events=sum(1 for c in control if c['pointer_moved']),
                pointer_stayed_events=sum(1 for c in control if not c['pointer_moved']),
                accepted_pointer_events=sum(1 for c in control if c['accepted_pointer']),
                all_have_accepted_supply=False,events=control),
            construction_inputs=dict(
                required_preserved_production_changes=len(change_rows),firstfills=60,
                multi_writer_firstfills=sum(v for k,v in ff_dist.items() if k>1),
                required_supply_distinction=dict(effective_supply_steps=ref_eff,same_value_supply_steps=ref_same,
                    firstfill_latest_same=len(same_ff),effective_origin_steps=len({r['effective_origin_step'] for r in trace_rows})),
                upstream_control_events=7,
                fixed_event_validation_inputs=['child.change_writer_census','child.supply_step_groups','firstfill_relations','hole_pre_p0_events'],
                prohibited_claims=['same-value writer is functionally invalid','latest same-value supply is causal origin','fixed-step local coverage implies future necessity','upstream competition can be ignored']))
        if NATIVE: raise RuntimeError('native calls occurred')
        args.out.parent.mkdir(parents=True,exist_ok=True)
        args.out.write_text(json.dumps(result,sort_keys=True,indent=2)+'\n')
        print(json.dumps(dict(schema=result['schema'],status='PASS',native_calls=len(NATIVE),
            ref_eff=ref_eff,ref_same=ref_same,same_value_firstfills=len(same_ff),
            same_origin_steps=len(same_origin_steps),supply_rels=supply_rel_count,supply_old_only=supply_old_only,
            co_changes=len(change_rows),participating=participating,locally_removable=locally_removable,
            control_events=len(control),pointer_moved=sum(1 for c in control if c['pointer_moved'])),sort_keys=True))
    finally:
        sys.setprofile(None)
if __name__=='__main__': main()
