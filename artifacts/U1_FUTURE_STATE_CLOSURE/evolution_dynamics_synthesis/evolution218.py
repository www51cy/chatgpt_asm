"""Read-only cross-history analysis. Does not instantiate or step a machine.
Coordinates, source IDs, physical versions and coverage are archive-local.
A complete event hash is not a complete checkpoint audit. Offset ledgers are
suffixes; missing initial records/ambiguous joins are not negative evidence.
"""
import argparse,csv,gzip,hashlib,json
from collections import Counter,defaultdict
from pathlib import Path

H=lambda b:hashlib.sha256(b).hexdigest()
C=lambda x:json.dumps(x,sort_keys=True,separators=(',',':'),ensure_ascii=False)

def load(p): return json.loads(gzip.decompress(p.read_bytes()) if p.suffix=='.gz' else p.read_bytes())
def save(out,name,fields,rows):
    with (out/name).open('w',newline='',encoding='utf-8') as f:
        w=csv.writer(f,lineterminator='\n');w.writerow(fields);w.writerows(rows)
def rec(E,key):
    v=E.get(key,[])
    if isinstance(v,dict):
        if 'offset' not in v or 'records' not in v:raise ValueError((key,'unknown dict schema'))
        return int(v['offset']),v['records']
    if not isinstance(v,list):raise ValueError((key,'unknown schema'))
    return 0,v

def event_manifest(root,p,raw):
    matches=[]
    for pp in p.parents:
        if not pp.is_relative_to(root):break
        q=pp/'SHA256SUMS'
        if q.exists():
            for l in q.read_text().splitlines():
                z=l.split(None,1)
                if len(z)==2:
                    name=z[1].lstrip('*');rel=str(p.relative_to(pp))
                    if name in (rel,rel.removesuffix('.gz')):
                        digest=H(p.read_bytes()) if name.endswith('.gz') else H(raw)
                        matches.append((str(q.relative_to(root)),name,z[0],digest==z[0]))
    if not matches:return 'NO_EVENT_MANIFEST',''
    if not all(x[3] for x in matches):return 'MISMATCH',C(matches)
    return 'PASS',C(matches)

def birth_program(b):
    if len(b)>=6 and isinstance(b[5],list) and len(b[5])==44 and all(v in (0,1,2) for v in b[5]):return tuple(b[5])
    return None

def roles(word):
    ops=[(3*a+b,3*c+d) for a,b,c,d in zip(word[::4],word[1::4],word[2::4],word[3::4])]
    return (any(o==0 for o,a in ops),any(o in (1,6) for o,a in ops),any(o==2 and a%2==0 for o,a in ops),any(o==4 for o,a in ops))

def analyze(root,out):
    inventory=[];observations=[];transactions=[];pairs=[];summaries={};history_keys={};byrun={};input_hashes={}
    files=sorted(root.rglob('events.json.gz'))
    for p in files:
        raw=gzip.decompress(p.read_bytes()); sha=H(raw);run=str(p.parent.relative_to(root)); E=json.loads(raw);st,manifest=event_manifest(root,p,raw)
        off={k:rec(E,k)[0] for k in ('trace','events','provenance','copy_checks','generic_writes','selfwrites_all')}
        T=rec(E,'trace')[1];V=rec(E,'events')[1];P=rec(E,'provenance')[1];Q=rec(E,'copy_checks')[1];G=rec(E,'generic_writes')[1];S=rec(E,'selfwrites_all')[1]
        if not all(isinstance(t,dict) and {'uid','tick','pc','op','arg','ptr','reg','child'}<=t.keys() for t in T):raise ValueError((run,'trace format'))
        births=[b for b in V if isinstance(b,list) and b[0]=='BIRTH'];allocs=[a for a in V if isinstance(a,list) and a[0]=='ALLOC']
        low=min((t['tick'] for t in T),default=None);hi=max((t['tick'] for t in T),default=None)
        trace_hash=H(C(T).encode()); prod_hash=H(C([V,P,Q]).encode()); core_hash=H(C([T,V,P,Q,G,S]).encode());hist=history_keys.setdefault(core_hash,run) if st=='PASS' else run
        inventory.append([run,sha,H(p.read_bytes()),st,manifest,off['trace'],off['events'],low,hi,len(T),len(births),len(allocs),len(P),len(Q),core_hash,hist,trace_hash,prod_hash]);input_hashes[str(p.relative_to(root))]=H(p.read_bytes())
        if st!='PASS':continue
        # All archive paths remain indexed; identical projected event histories are not new observations.
        byrun[run]=(births,allocs,P,T,hi,sha)
        if hist!=run:continue
        assert len({b[3] for b in births})==len(births),(run,'birth identity reused')
        B={b[3]:b for b in births};A={a[3]:a for a in allocs}
        if len(A)!=len(allocs):raise ValueError((run,'allocation identity reused'))
        # Conservative horizon: require trace evidence to reach at least t+4096.  This
        # is a bounded event-archive comparison, not a fully confirmed tick count.
        for b in births:
            w=birth_program(b)
            if w is None or hi is None:continue
            u=b[3];t=b[1];future=[c for c in births if c[2]==u and c[1]>t]
            y=int(any(c[1]<=t+4096 for c in future));eligible=hi>=t+4096
            r=roles(w);obs=[run,sha,u,b[2],t,b[4],''.join(map(str,w)),*map(int,r),int(eligible),y,min((c[1]-t for c in future),default=None),hi]
            observations.append(obs)
        # Reconstruct the changed-program write receipts and birth-version usage.
        if not all(k in E for k in ('generic_writes','selfwrites_all','copy_checks','provenance')):continue
        aligned=(off['provenance']==off['copy_checks'] and len(P)==len(Q) and all(tuple(p.get(k) for k in ('writer','recipient','tick','ptr','instruction_pc'))==tuple(q.get(k) for k in ('writer','recipient','tick','ptr','pc')) for p,q in zip(P,Q)))
        if not aligned:continue
        tr=defaultdict(list);p_by=defaultdict(list);firstchange={};birth_tick_change=set()
        for i,z in enumerate(T):tr[tuple(z[k] for k in ('uid','tick','pc','op','ptr'))].append((off['trace']+i,z))
        def change(uid,a,t):
            b=B.get(uid)
            if b and 48<=a<92 and t>=b[1]:
                k=(uid,(a-48)//4)
                if t==b[1]:birth_tick_change.add(k)
                else:firstchange[k]=min(firstchange.get(k,t),t)
        for z in G:
            if z.get('changed'):change(z['uid'],z['address'],z['tick'])
        for z in S:
            if z.get('changed'):change(z['writer'],z['ptr'],z['tick'])
        for i,pv in enumerate(P):
            if pv.get('changed'):change(pv['recipient'],pv['ptr'],pv['tick'])
            if pv.get('changed') and not pv.get('selfwrite') and pv['ptr']>=48:p_by[pv['writer'],pv['recipient']].append((i,pv,Q[i]))
        def version(u,z):
            b=B.get(u);pc=z['pc'];t=z['tick']
            if b is None or not 0<=pc<11 or t<=b[1] or birth_program(b) is None:return '?'
            stop=firstchange.get((u,pc),float('inf'))
            if t==stop:return '?'
            if t>stop:return 'C' # recorded change since birth, not necessarily causal or new function
            if (u,pc) in birth_tick_change:return '?'
            a,b0,c,d=b[5][4*pc:4*pc+4];o=3*a+b0;arg=3*c+d
            # Some revisions normalize WRITE and STEP. Only classify exact or known
            # normalized matches; this is conservative, not a statement of full semantics.
            if z['op']!=o or z['arg'] not in {arg, arg%2 if o==2 else (0,2,3)[arg%3] if o==3 else arg}:return '?'
            return 'B' # no recorded post-birth word change; compatible decoded slot, not exact semantics
        for child,b in B.items():
            u=b[2];w=birth_program(b);a=A.get(child);parent_birth=B.get(u)
            if w is None or a is None or a[2]!=u or not a[1]<b[1]:continue
            if low is None or low>a[1]:continue
            W=[(i,pv,q) for i,pv,q in p_by[u,child] if a[1]<=pv['tick']<b[1]]
            last={pv['ptr']:(i,pv,q) for i,pv,q in W}
            # Some physics writes through other channels. Only use transactions
            # whose whole program is actually reconstructed by native changed writes.
            full=set(last)==set(range(48,92)) and all(pv['new']==w[k-48] for k,(_,pv,q) in last.items())
            if not full:
                transactions.append([run,u,child,a[1],b[1],len(last),0,0,'','','','','','','','','','','']);continue
            group=Counter();classes=Counter();sourcepcs=set();writerpcs=set();joined=0;path_signature=[]
            for addr,(i,pv,q) in sorted(last.items()):
                s=q.get('source')
                if not isinstance(s,dict) or not {'tick','pc','op','ptr','value'}<=s.keys():continue
                if s['op'] not in (1,6) or s['value']!=pv['new'] or pv.get('source_value')!=pv['new']:continue
                sk=(u,s['tick'],s['pc'],s['op'],s['ptr']);src=tr[sk]
                dest=[(j,z) for j,z in tr[(u,pv['tick'],pv['instruction_pc'],2,pv['ptr'])] if z['arg']==0 and z['child']==child and z['reg']==pv['new']]
                if len(src)!=1 or len(dest)!=1 or src[0][0]>=dest[0][0]:continue
                joined+=1;group[sk]+=1;sourcepcs.add(s['pc']);writerpcs.add(pv['instruction_pc']);sv=version(u,src[0][1]);wv=version(u,dest[0][1]);classes[sv+wv]+=1
                path_signature.append([addr,pv['new'],s,src[0][1],dest[0][1],sv,wv])
                pairs.append([run,u,child,b[1],addr,pv['new'],off['provenance']+i,src[0][0],dest[0][0],s['tick'],s['pc'],s['op'],s['ptr'],src[0][1]['arg'],pv['tick'],pv['instruction_pc'],sv,wv])
            transactions.append([run,u,child,a[1],b[1],44,1,joined,len(group),max(group.values(),default=0),len(sourcepcs),len(writerpcs),int(parent_birth is not None),classes['BB'],classes['BC'],classes['CB'],classes['CC'],sum(n for k,n in classes.items() if '?' in k),H(C([parent_birth,b,a,path_signature]).encode())])
    # Collapse identical observable birth-to-outcome records; retain source path witnesses.
    # Exact same birth identity/time/program with different outcomes is an observational
    # counterexample to a universal material-only deterministic predictor. Not a causal effect.
    D=defaultdict(dict);M=defaultdict(dict)
    for z in observations:
        if not z[11]:continue
        key=(z[2],z[3],z[4],z[5],z[6]);y=z[12];D[key].setdefault(y,z)
        M[z[6]].setdefault(y,z)
    conflicts=[]
    for key,v in sorted(D.items()):
        if len(v)>1:conflicts.append([*key,v[0][0],v[1][0],v[0][14],v[1][14],v[1][13]])
    # Derive simple material-only rules on §200. Then falsify on other histories;
    # do not count correlated branches as independent holdout replicates.
    # Rule: presence of all four static role types -> direct birth within H.
    train=[z for z in observations if z[0]=='coexisting_branch_condition/run200' and z[11]]
    rules=[]
    for label,subset in [('§200',train),('other', [z for z in observations if z[0]!='coexisting_branch_condition/run200' and z[11]])]:
        unique={tuple(z[2:13]):z for z in subset};ct=Counter((int(all(z[7:11])),z[12]) for z in unique.values())
        rules.append([label,len(subset),len(unique),ct[0,0],ct[0,1],ct[1,0],ct[1,1]])
    # Counterexample from the same material and allocation time but different physical
    # versions. Compare exactly the same post-allocation time window in both histories.
    case=[];bb=[];proposals=[];alloc_identity=[]
    for run in ('inherited_seal_continuity/run130/opening','coexisting_branch_condition/run200'):
        E=load(root/run/'events.json.gz'); B0=[x for x in rec(E,'events')[1] if x[0]=='BIRTH' and x[3]==4][0];bb.append(B0)
        a=[x for x in rec(E,'events')[1] if x[0]=='ALLOC' and x[2:4]==[4,5]][0];alloc_identity.append(a)
        g=[x for x in rec(E,'generic_writes')[1] if x['uid']==4 and x['tick']==20739 and x['address']==69][0];proposals.append({k:v for k,v in g.items() if k not in ('changed','program_after')})
        trace=[x for x in rec(E,'trace')[1] if x['uid']==4 and 21541<=x['tick']<22132]
        v=[x for x in rec(E,'provenance')[1] if x['writer']==4 and x['recipient']==5 and 21541<=x['tick']<22132 and not x['selfwrite']]
        blocked=[x for x in rec(E,'organization_events')[1] if x.get('kind')=='block' and x.get('tick')==20739 and x.get('uid')==4 and x.get('address')==69]
        births=[x for x in rec(E,'events')[1] if x[0]=='BIRTH' and x[2:4]==[4,5] and 21541<=x[1]<22132]
        case.append([run,B0[1],a[1],g['tick'],g['address'],g['old'],g['new'],g['state_sha256'],g['changed'],len(blocked),len(trace),sum(x['op'] in (1,6) for x in trace),sum(x['op']==2 and x['arg']==0 and x['child']==5 for x in trace),len(v),sum(x['changed'] and x['ptr']>=48 for x in v),len(births)])
    assert bb[0]==bb[1] and alloc_identity[0]==alloc_identity[1] and proposals[0]==proposals[1]
    assert [r[8] for r in case]==[1,0] and [r[9] for r in case]==[0,1] and [r[-1] for r in case]==[0,1]
    save(out,'matched_material_context218.csv',['archive','birth_tick','alloc_tick','gate_tick','gate_cell','proposal_old','proposal_new','gate_input_sha256','proposal_committed','organization_block','parent_native_slots','parent_native_read_load','parent_child_write_slots','parent_child_provenance','changed_program_provenance','birth'],case)
    # Compute old factorial responses from raw suffixes, not narrative summaries.
    factorial=[]
    for sec,prefix,cut,end in [(182,'content_organization_factorial/run182',25370,26183),(183,'content_relation_joint/run183',64435,68488)]:
        vals={}
        for arm in ('11','10','01','00'):
            births,allocs,P,T,hi,sha=byrun[prefix+'/'+arm]
            assert all(cut<=b[1]<end for b in births) and all(cut<=a[1]<end for a in allocs)
            vals[arm]=[len(births),len(allocs),sum(cut<=p['tick']<end and not p['selfwrite'] for p in P),sum(cut<=p['tick']<end and not p['selfwrite'] and p['ptr']>=48 and p['changed'] for p in P)]
        for i,name in enumerate(('birth','alloc','nonself_provenance','changed_child_program_provenance')):
            y=[vals[a][i] for a in ('11','10','01','00')];factorial.append([sec,name,*y,y[0]-y[1]-y[2]+y[3]])
    save(out,'archives218.csv',['archive','logical_event_sha256','gzip_sha256','event_manifest','manifest_witness','trace_offset','event_offset','first_trace_tick','last_trace_tick','trace_count','births','allocs','provenance_count','copy_checks_count','projected_history_sha256','first_same_projected_history','trace_sha256','production_receipt_sha256'],inventory)
    save(out,'births218.csv',['archive','event_sha','uid','parent','birth_tick','generation','program','has_alloc','has_read_load','has_child_write','has_seal','eligible_4096','direct_birth_4096','observed_first_direct_birth_delay','last_trace_tick'],observations)
    save(out,'birth_context_counterexamples218.csv',['uid','parent','birth_tick','generation','program','no_birth_archive','birth_archive','no_birth_last_trace','birth_last_trace','positive_delay'],conflicts)
    save(out,'material_role_test218.csv',['cohort','rows','distinct_observable_rows','pred0_actual0','pred0_actual1','pred1_actual0','pred1_actual1'],rules)
    save(out,'transactions218.csv',['archive','parent','child','alloc_tick','birth_tick','last_change_cells','full_native_program_reconstructed','joined_cells','source_groups','max_fanout','source_pcs','writer_pcs','parent_birth_observed','BB','BC','CB','CC','unknown','transaction_projection_sha256'],transactions)
    save(out,'productive_word_versions218.csv',['archive','parent','child','birth_tick','cell','value','provenance_index','source_trace_index','write_trace_index','source_tick','source_pc','source_op','source_ptr','source_trace_arg','write_tick','writer_pc','source_version','writer_version'],pairs)
    save(out,'factorial218.csv',['section','outcome','y11','y10','y01','y00','interaction'],factorial)
    valid=[x for x in transactions if x[6] and x[7]==44];pbo=[x for x in valid if x[12]==1];classified=[x for x in pbo if x[17]==0]
    unique={x[18]:x for x in reversed(valid)};uclass=[x for x in unique.values() if x[12]==1 and x[17]==0]
    save(out,'distinct_transactions218.csv',['archive','parent','child','alloc_tick','birth_tick','last_change_cells','full_native_program_reconstructed','joined_cells','source_groups','max_fanout','source_pcs','writer_pcs','parent_birth_observed','BB','BC','CB','CC','unknown','transaction_projection_sha256'],sorted(unique.values(),key=lambda x:(x[4],x[0])))
    summary={'event_files':len(inventory),'event_manifest_status':dict(Counter(x[3] for x in inventory)),'unique_logical_events':len({x[1] for x in inventory}),'unique_verified_projected_histories':len({x[14] for x in inventory if x[3]=='PASS'}),'birth_observations':len(observations),'eligible_4096':sum(x[11] for x in observations),'distinct_exact_birth_contexts':len(D),'exact_birth_context_conflicts':len(conflicts),'distinct_material_only':len(M),'material_only_conflicts':sum(len(v)>1 for v in M.values()),'role_test':rules,'transactions':len(transactions),'full_reconstructed':sum(x[6] for x in transactions),'full_joined':len(valid),'parent_birth_observed_full_joined':len(pbo),'full_classified_parent_observed':len(classified),'distinct_transaction_projections':len(unique),'distinct_classified_transactions':len(uclass),'distinct_classified_types':dict(Counter('+'.join(k for k,n in zip(('BB','BC','CB','CC'),x[13:17]) if n) for x in uclass)),'distinct_classified_cells':dict(zip(('BB','BC','CB','CC'),[sum(x[i] for x in uclass) for i in range(13,17)])),'classified_transaction_types':dict(Counter('+'.join(k for k,n in zip(('BB','BC','CB','CC'),x[13:17]) if n) for x in classified)),'classified_cells':dict(zip(('BB','BC','CB','CC'),[sum(x[i] for x in classified) for i in range(13,17)])),'factorials':factorial,'matched_material_context':case,'input_event_gzip_sha256':input_hashes,'limits':'event-only projected histories, no new machine steps; no independent cohort or causal attribution from archive comparison; earlier intervention or new physics may alter word without native record; B/C classification requires documented complete change logs; first change at birth or same tick not inferred; observed horizon not confirmed tick ledger'}
    (out/'verified218.json').write_text(C(summary)+'\n',encoding='utf-8');print(json.dumps({k:v for k,v in summary.items() if k!='input_event_gzip_sha256'},indent=2,ensure_ascii=False))
if __name__=='__main__':
    ap=argparse.ArgumentParser();ap.add_argument('root',type=Path);ap.add_argument('out',type=Path);args=ap.parse_args();args.out.mkdir(parents=True,exist_ok=True);analyze(args.root,args.out)
