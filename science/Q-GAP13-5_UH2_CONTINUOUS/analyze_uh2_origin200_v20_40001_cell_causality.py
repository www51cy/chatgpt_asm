#!/usr/bin/env python3
"""A read-only causal analysis of archived UH2 origin200 events 1..40001.

Zero native transitions; no new machine run, no physics modification, no
writes to archive. Reads existing event/checkpoint bytes from the completed
v20 production evidence and emits a reproducible JSON causal ledger.
"""
import argparse, collections, gzip, json, sys, time
from concurrent.futures import ProcessPoolExecutor
from pathlib import Path

HERE=Path(__file__).resolve().parent
ROOT=HERE.parents[1]
sys.path.insert(0,str(ROOT/'bases/U1-R/src'))
from u1r import state as st  # constants only; no step/advance/evolve import

ARCHIVE_DEFAULT=Path('/root/uh2_origin200_run_20261228_03/archive')
STEPS=40001
TTL=40000
WINDOWS=list(range(0,92,4))
M, BORN, HOLE = st.M, st.BORN, st.HOLE
NATIVE=[]

def guard(frame,event,arg):
    if event=='call' and '/u1r/' in frame.f_code.co_filename.replace('\\','/'):
        n=frame.f_code.co_name
        if n.startswith(('step','advance','evolve','_evolve','prepare')) or n in ('_successor','physical','_physical','step_uh2','advance_uh2'):
            NATIVE.append(n); raise RuntimeError('native entry forbidden '+n)

def relation_kind(word):
    w0,w1,w2,w3=word
    if HOLE in word: return 'HOLE_WORD'
    op,arg=3*w0+w1,3*w2+w3
    if op==0: return 'ALLOC'
    if op==1: return 'READ'
    if op==2: return 'WRITE_EVEN_CHILD' if arg%2==0 else 'WRITE_ODD_SELF'
    if op==3:
        a=(0,2,3)[arg%3]
        return {0:'NEXT0',2:'SET0',3:'ZERO0'}[a]
    if op==4: return 'SEAL'
    if op==5: return 'HALT'
    if op==6: return 'LOAD'
    return 'UNSUPPORTED_OP_%d'%op

def work_segment(args):
    seg_dir,start,end=args
    seg_dir=Path(seg_dir)
    local=dict(status=collections.Counter(),quiet=0,active=0,active_events=[],
               offered_kind=collections.Counter(),accepted_kind=collections.Counter(),
               rejected_kind=collections.Counter(),inactive_kind=collections.Counter(),
               activation_true=0,activation_false=0,rejected_total=0,nonmaterial=0,nonternary=0,invalid=0,conflict=0,
               credit_reject=0,material_lookups=0,composed_attempted=0,composed_committed=0,
               encoded_kind=collections.Counter(),encoded_slots=0,hole_word_slots=0,seal_ticks=[],
               gate_entries=0,gate_cells=collections.Counter(),gate_stats=collections.Counter(),
               offers_no_accept=0,accept_no_offers=0,active_times=[])
    for t in range(start,end+1):
        p=seg_dir/f'event_{t:05d}.json.gz'
        if not p.is_file(): continue
        e=json.loads(gzip.decompress(p.read_bytes()))
        local['status'][e['status']]+=1
        child_changes=[]
        for w in e.get('committed_writes',[]):
            f=w['field']
            if f[0]==1 and M<=f[1]<BORN: child_changes.append([f[1]-M,w['value']])
        gate=e.get('gate',[])
        age=e.get('age_releases',[])
        active=bool(e['offered'] or e['accepted'] or child_changes or gate or age or e['status']!='COMMIT')
        if not active:
            local['quiet']+=1; continue
        local['active']+=1; local['active_times'].append(t)
        if e['offered'] and not e['accepted']: local['offers_no_accept']+=1
        if e['accepted'] and not e['offered']: local['accept_no_offers']+=1
        base_rows=e['image']['world']['base']['rows']
        r0,r1=base_rows[0],base_rows[1]
        meta0=list(r0[:9]); meta1=list(r1[:9])
        # activation decisions align with event offered sorted (actor,address)
        offs=sorted(e['offered'],key=lambda o:(o['actor'],o['address']))
        acts=list(e.get('activation',[]))
        if len(offs)!=len(acts):
            raise RuntimeError(f'activation/offered length mismatch at {t}')
        dec=[bool(a[-1]) for a in acts]
        accset={(x['actor'],x['address']) for x in e['accepted']}
        rejset={(x['actor'],x['address']) for x in e.get('rejected_noncomposable_conflict',[])}
        acc=[]
        for r in e['accepted']:
            has_child=any(f[0]==1 and M<=f[1]<BORN for f,_ in r['writes'])
            rec=dict(actor=r['actor'],address=r['address'],kind=r['kind'],word=list(r['word']),
                     writes=[[f[0],f[1],v] for f,v in r['writes']])
            if has_child: rec['reads']=[[f[0],f[1],v] for f,v in r['reads']]
            acc.append(rec)
        child_offers=[]
        off_we=off_wo=acc_we=acc_wo=0
        for o,d in zip(offs,dec):
            k=o['kind']; local['offered_kind'][k]+=1
            if d: local['activation_true']+=1
            else: local['activation_false']+=1
            key=(o['actor'],o['address'])
            if key in accset: local['accepted_kind'][k]+=1
            elif key in rejset: local['rejected_kind'][k]+=1; local['rejected_total']+=1
            elif not d: local['inactive_kind'][k]+=1
            else: raise RuntimeError(f'unclassified offer at {t} {key}')
            ws=[(f[0],f[1],v) for f,v in o['writes']]
            cws=[[f1-M,v] for f0,f1,v in ws if f0==1 and M<=f1<BORN]
            if cws:
                child_offers.append(dict(t=t,actor=o['actor'],address=o['address'],kind=k,word=list(o['word']),
                    writes=cws,decision=d,accepted=key in accset,rejected=key in rejset))
            if k=='WRITE':
                arg=3*o['word'][2]+o['word'][3]
                if arg%2==0:
                    off_we+=1
                    if key in accset: acc_we+=1
                else:
                    off_wo+=1
                    if key in accset: acc_wo+=1
        # relation words encoded in pre_rel founder material at live (offered) ticks
        if e['offered']:
            pre=e['pre_rel']
            if pre[0][st.S]!=2: raise RuntimeError(f'offered event pre_rel S!=2 at {t}')
            mat=pre[0][M:BORN]
            if any(x not in (0,1,2) for x in mat): raise RuntimeError(f'founder material hole at live tick {t}')
            seal_here=False
            for k0 in WINDOWS:
                w=mat[k0:k0+4]; local['encoded_slots']+=1
                kd=relation_kind(w); local['encoded_kind'][kd]+=1
                if kd=='SEAL': seal_here=True
            if seal_here: local['seal_ticks'].append(t)
        # gates
        for g in gate:
            j,k,old,new=g; local['gate_entries']+=1; local['gate_cells'][str(k)]+=1
            local['gate_stats'][f"{'content' if k<48 else 'program'}:{'changed' if old!=new else 'equal'}"]+=1
        # material effective changes from relation_changes
        child_mat=[]; founder_mat=[]; other_changes=[]
        for ch in e.get('relation_changes',[]):
            f,old,new=ch
            if f[0]==1 and M<=f[1]<BORN: child_mat.append([f[1]-M,old,new])
            elif f[0]==0 and M<=f[1]<BORN: founder_mat.append([f[1]-M,old,new])
            else: other_changes.append([f[0],f[1],old,new])
        local['active_events'].append(dict(t=t,pre_tick=e['tick'],status=e['status'],offered=len(offs),accepted=len(acc),
            post_meta0=meta0,post_born0=r0[st.BORN],post_meta1=meta1,post_born1=r1[st.BORN],
            child_filled=sum(x!=3 for x in r1[M:BORN]),child_changes=child_changes,
            accepted_relations=acc,child_offers=child_offers,gate=gate,age_releases=age,
            child_material_changes=child_mat,founder_material_changes=founder_mat,other_changes=other_changes,
            nonmaterial_conflict=len(e.get('nonmaterial_conflict',[])),nonternary_material_conflict=len(e.get('nonternary_material_conflict',[])),
            invalid_table_conflict=len(e.get('invalid_table_conflict',[])),conflict=len(e.get('conflict',[])),
            composed_attempted=len(e.get('composed_conflicts_attempted',[])),composed_committed=len(e.get('composed_conflicts_committed',[])),
            material_lookups=len(e.get('material_table_lookups',[])),
            activation_true=sum(dec),activation_false=len(dec)-sum(dec),
            offered_write_even=off_we,offered_write_odd=off_wo,accepted_write_even=acc_we,accepted_write_odd=acc_wo))
        if e['status']=='CREDIT_REJECT': local['credit_reject']+=1
        local['nonmaterial']+=len(e.get('nonmaterial_conflict',[]))
        local['nonternary']+=len(e.get('nonternary_material_conflict',[]))
        local['invalid']+=len(e.get('invalid_table_conflict',[]))
        local['conflict']+=len(e.get('conflict',[]))
        local['material_lookups']+=len(e.get('material_table_lookups',[]))
        local['composed_attempted']+=len(e.get('composed_conflicts_attempted',[]))
        local['composed_committed']+=len(e.get('composed_conflicts_committed',[]))
    return local

def main():
    ap=argparse.ArgumentParser()
    ap.add_argument('--archive',type=Path,default=ARCHIVE_DEFAULT)
    ap.add_argument('--out',type=Path,required=True)
    ap.add_argument('--workers',type=int,default=12)
    args=ap.parse_args()
    sys.setprofile(guard)
    try:
        start_time=time.time()
        archive=args.archive
        segs=[]
        for p in sorted(archive.glob('segment_*'),key=lambda p:int(p.name.split('_')[1])):
            n=int(p.name.split('_')[1]); s=(n-1)*128+1
            if s<=STEPS and p.is_dir():
                segs.append((str(p),s,min(n*128,STEPS)))
        jobs=[(s,e) for _,s,e in segs]
        # package path per segment
        jobs=[(str(archive/f'segment_{n:05d}'),(n-1)*128+1,min(n*128,STEPS)) for n in sorted(int(p.name.split('_')[1]) for p in archive.glob('segment_*') if int(p.name.split('_')[1])*128-127<=STEPS)]
        agg=dict(status=collections.Counter(),quiet=0,active=0,active_events=[],
               offered_kind=collections.Counter(),accepted_kind=collections.Counter(),
               rejected_kind=collections.Counter(),inactive_kind=collections.Counter(),
               activation_true=0,activation_false=0,rejected_total=0,nonmaterial=0,nonternary=0,invalid=0,conflict=0,
               credit_reject=0,material_lookups=0,composed_attempted=0,composed_committed=0,
               encoded_kind=collections.Counter(),encoded_slots=0,hole_word_slots=0,seal_ticks=[],
               gate_entries=0,gate_cells=collections.Counter(),gate_stats=collections.Counter(),
               offers_no_accept=0,accept_no_offers=0,active_times=[])
        with ProcessPoolExecutor(max_workers=args.workers) as ex:
            parts=list(ex.map(work_segment,jobs))
        for p in parts:
            agg['status'].update(p['status']); agg['quiet']+=p['quiet']; agg['active']+=p['active']
            agg['active_events'].extend(p['active_events']); agg['active_times'].extend(p['active_times'])
            for k in ('offered_kind','accepted_kind','rejected_kind','inactive_kind','encoded_kind','gate_cells','gate_stats'):
                agg[k].update(p[k])
            for k in ('activation_true','activation_false','rejected_total','nonmaterial','nonternary','invalid','conflict','credit_reject','material_lookups','composed_attempted','composed_committed','encoded_slots','hole_word_slots','gate_entries','offers_no_accept','accept_no_offers'):
                agg[k]+=p[k]
            agg['seal_ticks'].extend(p['seal_ticks'])
        A=sorted(agg['active_events'],key=lambda x:x['t'])
        if not A or A[-1]['t']!=STEPS: raise RuntimeError('missing final event')
        # root rows for child initial values and initial P0/R0
        root_doc=json.loads(gzip.decompress((archive/'boundary_00000.json.gz').read_bytes()))
        root_rows=root_doc['image']['world']['base']['rows']
        root_meta0=root_rows[0][:9]; root_child_meta=root_rows[1][:9]
        root_child_vals=[root_rows[1][M+i] for i in range(92)]
        # sequential causal ledger over active events
        child_vals=list(root_child_vals)
        p0_vals=[0]*92; p0_pre_counts=collections.Counter(); p0_post_counts=collections.Counter()
        firstfill={}; changes=collections.defaultdict(list); accepted_child_writes=collections.Counter()
        offered_child_writes=collections.Counter(); child_write_vals=collections.Counter()
        accepted_self_writes=collections.Counter(); self_changes=0
        accepted_by_kind=collections.Counter(); accepted_by_addr=collections.Counter()
        accepted_read_r0=collections.Counter(); accepted_load_r0=collections.Counter()
        accepted_p0_writes=collections.Counter(); accepted_s_writes=collections.Counter(); accepted_alloc=0
        r0=root_rows[0][st.R0]; r0_last_supply=dict(value=r0,kind='ROOT',step=0,address=None)
        r0_changes=[]
        p0=root_rows[0][st.P0]
        min_firstfill={}; max_step_seen=0
        hole_arrivals={}
        prev_s=root_meta0[st.S]; prev_p0=p0
        pre_s_counts=collections.Counter(); post_s_counts=collections.Counter()
        gate_revive_events=0; pre_p0_hole_events=[]
        p0_visit_events=collections.Counter(); r0_at_holes=collections.Counter()
        accepted_child_relation_details={}
        inactive_child_write_offers=[]
        for a in A:
            t=a['t']; pre_p0=prev_p0; pre_r0=r0; pre_last_r0=r0_last_supply
            # quick consistency against post image of previous active event
            if t==1: pass
            if pre_p0!=p0: raise RuntimeError(f'P0 carry mismatch at {t}')
            if pre_r0!=r0: raise RuntimeError(f'R0 carry mismatch at {t}')
            pre_s_counts[prev_s]+=1
            # gate revival can happen before derive; if event had offered, pre_rel S==2; check gate stats:
            rev=any(g[1]>=48 and g[2]!=g[3] for g in a['gate'])
            if rev: gate_revive_events+=1
            # relation words parity for child writes at this event
            if a['t']>1:
                for o in a['child_offers']:
                    if o['kind']!='WRITE': continue
                    for addr,val in o['writes']:
                        offered_child_writes[addr]+=1
                        if o['accepted']:
                            accepted_child_writes[addr]+=1
                            child_write_vals[val]+=1
                            accepted_child_relation_details.setdefault((addr,t),o)
                        else:
                            inactive_child_write_offers.append(dict(step=a['t'],address=o['address'],
                                word=o['word'],target=addr,value=val,decision=o['decision'],rejected=o['rejected']))
            # effective child writes from relation_changes
            for addr,old,new in a['child_material_changes']:
                prev=child_vals[addr]
                if prev!=old: raise RuntimeError(f'child old mismatch at {t} addr {addr}: {prev}!={old}')
                child_vals[addr]=new
                changes[addr].append([t,old,new])
                if prev==HOLE and new!=HOLE:
                    if addr in firstfill: raise RuntimeError('duplicate firstfill')
                    # find accepted writer relation writing this cell/value
                    writer=None; writer_offer=None
                    for o in a['child_offers']:
                        if o['accepted'] and any(x==addr and y==new for x,y in o['writes']):
                            writer_offer=o; break
                    if writer_offer is None: raise RuntimeError(f'firstfill writer missing t{t} addr{addr}')
                    # accepted detail reads
                    accepted_relation=None
                    for r in a['accepted_relations']:
                        if r['kind']=='WRITE' and [1,M+addr,new] in r['writes']:
                            accepted_relation=r; break
                    firstfill[addr]=dict(step=t,event_pre_tick=a['pre_tick'],value=new,
                        p0_before=pre_p0,r0_before=pre_r0,r0_last_supply=pre_last_r0,
                        relation_address=writer_offer['address'],relation_word=writer_offer['word'],
                        relation_reads=(accepted_relation.get('reads') if accepted_relation else None),
                        gate=a['gate'],region='content' if addr<48 else 'program')
            # child offered parity when preP0 is hole
            p0_visit_events[pre_p0]+=1
            # accepted relations aggregates
            for r in a['accepted_relations']:
                accepted_by_kind[r['kind']]+=1
                accepted_by_addr[(r['address'],r['kind'])]+=1
                if r['kind']=='READ':
                    for f0,f1,v in r['writes']:
                        if f0==0 and f1==st.R0:
                            accepted_read_r0[v]+=1
                            if v!=r0:
                                r0_changes.append([t,'READ',r['address'],r0,v])
                            r0=v; r0_last_supply=dict(value=v,kind='READ',step=t,address=r['address'])
                elif r['kind']=='LOAD':
                    for f0,f1,v in r['writes']:
                        if f0==0 and f1==st.R0:
                            accepted_load_r0[v]+=1
                            if v!=r0:
                                r0_changes.append([t,'LOAD',r['address'],r0,v])
                            r0=v; r0_last_supply=dict(value=v,kind='LOAD',step=t,address=r['address'])
                elif r['kind'] in ('NEXT0','SET0','ZERO0'):
                    accepted_p0_writes[r['kind']]+=1
                elif r['kind']=='HALT':
                    accepted_s_writes[('HALT',3)]+=1
                elif r['kind']=='ALLOC': accepted_alloc+=1
                elif r['kind']=='WRITE':
                    for f0,f1,v in r['writes']:
                        if f0==0 and M<=f1<BORN:
                            accepted_self_writes['program' if f1-M>=48 else 'content']+=1
            # effective material changes founder self
            for addr,old,new in a['founder_material_changes']:
                self_changes+=1
            # post meta
            post_p0=a['post_meta0'][2]; post_s=a['post_meta0'][1]
            p0_post_counts[post_p0]+=1; post_s_counts[post_s]+=1
            if pre_p0 not in firstfill and pre_p0 not in hole_arrivals:
                pass
            # track P0 arrivals to future holes later determine; record all transitions
            if post_p0 in (7,9,10,11,12,18,21,24,25,28,29,49,58,59,60,65,67,68,73,74,76,77,79,81,82,83,85,87,88,89,90,91) and post_p0 not in hole_arrivals and post_p0 not in firstfill:
                arr=[]
                for r in a['accepted_relations']:
                    for f0,f1,v in r['writes']:
                        if f0==0 and f1==st.P0 and v==post_p0:
                            arr.append(dict(kind=r['kind'],address=r['address'],word=r['word']))
                hole_arrivals[post_p0]=dict(step=t,from_p0=pre_p0,writers=arr)
            p0=post_p0; prev_p0=post_p0; prev_s=post_s
            if t==STEPS:
                pass
        # After scan validation
        holes=set(i for i in range(92) if child_vals[i]==HOLE)
        filled=set(range(92))-holes
        d_holes={7,9,10,11,12,18,21,24,25,28,29,49,58,59,60,65,67,68,73,74,76,77,79,81,82,83,85,87,88,89,90,91}
        if holes!=d_holes: raise RuntimeError(f'final holes mismatch {sorted(holes)}')
        if len(firstfill)!=60: raise RuntimeError('firstfill count !=60')
        p0_visited=set(k for k,v in p0_post_counts.items() if v)
        p0_visited.add(0) # initial root P0
        if not filled <= p0_visited: raise RuntimeError('filled cell never visited by P0')
        visited_holes=sorted(holes & p0_visited)
        never_holes=sorted(holes - p0_visited)
        # P0 hole event analysis uses preP0; need reconstruct preP0 counts accurately from active events sequence
        preP0=0; prevS2=root_meta0[st.S]
        hole_pre_events=[]; p0_pre_counts=collections.Counter(); p0_pre_transitions=collections.defaultdict(collections.Counter)
        for a in A:
            pre_p0=preP0
            p0_pre_counts[pre_p0]+=1
            if pre_p0 in holes:
                hole_pre_events.append(dict(step=a['t'],p0=pre_p0,offered=a['offered'],accepted=a['accepted'],
                    even_child_write_offers=a['offered_write_even'],odd_self_write_offers=a['offered_write_odd'],
                    even_child_write_accepted=a['accepted_write_even'],odd_self_accepted=a['accepted_write_odd'],
                    gate=a['gate']))
            # P0 control writes transitions
            for r in a['accepted_relations']:
                if r['kind'] in ('NEXT0','SET0','ZERO0'):
                    for f0,f1,v in r['writes']:
                        if f0==0 and f1==st.P0 and v!=pre_p0:
                            p0_pre_transitions[pre_p0][v]+=1
            preP0=a['post_meta0'][2]
        # Check all filled target writes have even child offers etc
        if any(h in firstfill for h in holes): raise RuntimeError('hole firstfilled')
        # per-cell table
        def cell_payload(i):
            c=dict(index=i,region='content' if i<48 else 'program',final_value=child_vals[i],
                   filled=child_vals[i]!=HOLE,effective_change_count=len(changes[i]),
                   changes=changes.get(i,[]),offered_child_writes=offered_child_writes[i],
                   accepted_child_writes=accepted_child_writes[i],p0_pre_event_count=p0_pre_counts[i],
                   p0_post_event_count=p0_post_counts[i])
            if i in firstfill: c['firstfill']=firstfill[i]
            if i in hole_arrivals: c['p0_arrival']=hole_arrivals[i]
            return c
        cells=[cell_payload(i) for i in range(92)]
        # child offered/accepted/effective totals
        total_child_offers=sum(offered_child_writes.values())
        total_child_accepted=sum(accepted_child_writes.values())
        total_child_eff=sum(len(v) for v in changes.values())
        # relation words opcounts encoded (agg from workers)
        encoded=dict(agg['encoded_kind'])
        # milestone snapshots load few events
        def milestone(t):
            if t==0:
                return dict(step=0,founder_meta=root_meta0,child_meta=root_child_meta,child_filled=sum(x!=HOLE for x in root_child_vals),child_values=list(root_child_vals),age_releases=[])
            p=archive/f'segment_{(t-1)//128+1:05d}'/f'event_{t:05d}.json.gz'
            e=json.loads(gzip.decompress(p.read_bytes()))
            rows=e['image']['world']['base']['rows']
            return dict(step=t,pre_tick=e['tick'],founder_meta=list(rows[0][:9]),child_meta=list(rows[1][:9]),
                child_filled=sum(x!=HOLE for x in rows[1][M:BORN]),child_values=list(rows[1][M:BORN]),
                age_releases=e.get('age_releases',[]),gate=e.get('gate',[]),offered=len(e['offered']),accepted=len(e['accepted']))
        milestones={str(t):milestone(t) for t in [0,1,32,32128,39999,40000,40001]}
        result=dict(
            schema='UH2_ORIGIN200_V20_40001_CELL_CAUSALITY_V1',
            role='A read-only causal analysis of archived events 1..40001; zero native transitions',
            archive_root=str(archive),steps_examined=STEPS,
            timing_seconds=round(time.time()-start_time,2),native_calls=list(NATIVE),
            status_counts=dict(agg['status']),
            event_counts=dict(total=STEPS,quiet=agg['quiet'],active=agg['active'],
                offered_events=sum(1 for a in A if a['offered']),gate_events=sum(1 for a in A if a['gate']),
                age_events=sum(1 for a in A if a['age_releases']),offered_without_accepted=agg['offers_no_accept'],
                accepted_without_offered=agg['accept_no_offers']),
            founder=dict(root_meta=root_meta0,born=root_rows[0][st.BORN],ttl=TTL,
                initial_p0=root_rows[0][st.P0],initial_r0=root_rows[0][st.R0],
                live_derivation_ticks=sum(1 for a in A if a['offered']),
                non_live_ticks=TTL-sum(1 for a in A if a['offered']),
                gate_revival_events=gate_revive_events,
                pre_live_states=dict(pre_s_counts),post_states=dict(post_s_counts),
                gate=dict(entries=agg['gate_entries'],events=sum(1 for a in A if a['gate']),
                    stats=dict(agg['gate_stats']),cells_touched=len(agg['gate_cells']),
                    revival_rule='k>=48 and old!=new while S=3'),
                expiry=dict(step=STEPS,pre_tick=STEPS-1,age_releases=A[-1]['age_releases'],
                    post_founder_meta=A[-1]['post_meta0'],post_child_meta=A[-1]['post_meta1'])),
            relation_offers=dict(offered_total=sum(agg['offered_kind'].values()),
                accepted_total=sum(agg['accepted_kind'].values()),
                activation_true=agg['activation_true'],activation_false=agg['activation_false'],
                rejected_noncomposable=agg['rejected_total'],nonmaterial_conflict_fields=agg['nonmaterial'],
                nonternary_material_conflict=agg['nonternary'],invalid_table_conflict=agg['invalid'],
                conflict_fields=agg['conflict'],credit_reject_events=agg['credit_reject'],
                material_table_lookups=agg['material_lookups'],composed_conflicts_attempted=agg['composed_attempted'],
                composed_conflicts_committed=agg['composed_committed'],
                offered_by_kind=dict(agg['offered_kind']),accepted_by_kind=dict(agg['accepted_kind']),
                rejected_by_kind=dict(agg['rejected_kind']),inactive_by_kind=dict(agg['inactive_kind']),
                accepted_content_slot_relations=sum(c for (addr,k),c in accepted_by_addr.items() if addr<48),
                accepted_program_slot_relations=sum(c for (addr,k),c in accepted_by_addr.items() if addr>=48),
                encoded_slots_at_live_ticks=agg['encoded_slots'],encoded_by_decoded_kind=encoded,
                seal=dict(encoded_slots=sum(1 for k,c in encoded.items() if k=='SEAL') if False else encoded.get('SEAL',0),
                    encoded_live_ticks=len(set(agg['seal_ticks'])),offered=agg['offered_kind'].get('SEAL',0),
                    accepted=agg['accepted_kind'].get('SEAL',0),
                    guard='derive returns none (seal-guard) whenever child has any hole; child never full in 1..40001')),
            child=dict(final_filled=len(filled),final_holes=len(holes),
                content_filled=sum(1 for i in filled if i<48),program_filled=sum(1 for i in filled if i>=48),
                holes=sorted(holes),holes_content=sorted(h for h in holes if h<48),holes_program=sorted(h for h in holes if h>=48),
                firstfill_count=len(firstfill),accepted_child_writes=total_child_accepted,
                accepted_child_write_noops=total_child_accepted-total_child_eff,
                effective_child_changes=total_child_eff,overwrites=total_child_eff-len(firstfill),
                offered_child_write_relations=total_child_offers,
                accepted_write_value_counts=dict(child_write_vals),
                p0_visited=sorted(p0_visited),p0_visited_count=len(p0_visited),
                holes_visited_p0=visited_holes,holes_never_p0=never_holes,
                hole_pre_p0_events=hole_pre_events,
                hole_arrivals=hole_arrivals,
                inactive_child_write_offers=inactive_child_write_offers,
                cells=cells),
            p0=dict(pre_event_history=dict(p0_pre_counts),post_event_history=dict(p0_post_counts),
                distinct_pre_values=len(p0_pre_counts),distinct_post_values=len(p0_post_counts),
                accepted_pointer_updates=dict(accepted_p0_writes),
                pre_hole_writes=dict(even_child_write_offers=sum(e['even_child_write_offers'] for e in hole_pre_events),
                    odd_self_write_offers=sum(e['odd_self_write_offers'] for e in hole_pre_events),
                    odd_self_accepted=sum(e['odd_self_accepted'] for e in hole_pre_events))),
            supplies=dict(read_accepted=sum(accepted_read_r0.values()),load_accepted=sum(accepted_load_r0.values()),
                read_r0_values=dict(accepted_read_r0),load_r0_values=dict(accepted_load_r0),
                r0_effective_changes=len(r0_changes),accepted_halt=sum(v for (k,_),v in accepted_s_writes.items()),
                accepted_alloc=accepted_alloc),
            self_writes=dict(accepted_self_writes=sum(accepted_self_writes.values()),
                accepted_self_write_targets=dict(accepted_self_writes),effective_founder_material_changes=self_changes),
            milestones=milestones,
            firstfill_relations=[dict(cell=i,**firstfill[i]) for i in sorted(firstfill)])
        if NATIVE: raise RuntimeError('native calls occurred')
        args.out.parent.mkdir(parents=True,exist_ok=True)
        args.out.write_text(json.dumps(result,sort_keys=True,indent=2)+'\n')
        print(json.dumps(dict(schema=result['schema'],status='PASS',native_calls=len(NATIVE),steps=STEPS,
            filled=len(filled),holes=len(holes),holes_visited_p0=len(visited_holes),holes_never_p0=len(never_holes),
            firstfills=len(firstfill),offered=result['relation_offers']['offered_total'],
            accepted=result['relation_offers']['accepted_total'],seal_encoded=result['relation_offers']['seal']['encoded_slots'],
            seal_offered=result['relation_offers']['seal']['offered'],timing_seconds=result['timing_seconds']),sort_keys=True))
    finally:
        sys.setprofile(None)

if __name__=='__main__': main()
