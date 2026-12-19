"""Archived source-to-production synthesis; no Pool.step or new physics.
All coordinates are run-local. Rank is conditional material sensitivity,
not number of independently manipulable variables or effective mechanisms.
"""
import csv, gzip, hashlib, json
from collections import Counter, defaultdict
from pathlib import Path
from checkpoint import _decode, _canonical_bytes

T=Path(__file__).resolve().parent
F=T.parent
H=lambda b:hashlib.sha256(b).hexdigest()

def load(p):
    return json.loads(gzip.decompress(p.read_bytes()) if p.suffix=='.gz' else p.read_bytes())

def manifest(d):
    rows=0
    for line in (d/'SHA256SUMS').read_text().splitlines():
        h,name=line.split(None,1);p=d/name
        raw=p.read_bytes() if p.exists() else gzip.decompress(Path(str(p)+'.gz').read_bytes())
        assert H(raw)==h,(d,name);rows+=1
    return rows

def checkpoint(p):
    x=load(p)
    assert H(_canonical_bytes(x['payload']))==x['sha256'],p
    return _decode(x['payload']['pool_state']),{z['uid']:z for z in map(_decode,x['payload']['nodes'])}

def save(name,head,rows):
    with (T/name).open('w',newline='') as f:
        w=csv.writer(f,lineterminator='\n');w.writerow(head);w.writerows(rows)

def csvrows(p):
    with p.open(encoding='utf-8-sig',newline='') as f:return list(csv.DictReader(f))

def source_key(q):
    s=q['source'];return (q['writer'],s['tick'],s['pc'],s['op'],s['ptr'])

def joined(E):
    trace=defaultdict(list)
    for i,x in enumerate(E['trace']):
        trace[tuple(x[k] for k in ('uid','tick','pc','op','ptr'))].append((i,x))
    assert len(E['provenance'])==len(E['copy_checks'])
    out=[]
    for i,(p,q) in enumerate(zip(E['provenance'],E['copy_checks'])):
        assert tuple(p[k] for k in ('writer','recipient','tick','ptr','instruction_pc'))==tuple(q[k] for k in ('writer','recipient','tick','ptr','pc'))
        if p['selfwrite'] or p['ptr']<48:continue
        s=q['source'];key=source_key(q);src=trace[key]
        assert len(src)==1 and s['op'] in (1,6) and s['value']==p['new']==p['source_value'],(i,p,q,src)
        idx,x=src[0]
        dest=[(j,y) for j,y in trace[(p['writer'],p['tick'],p['instruction_pc'],2,p['ptr'])] if y['arg']==0 and y['child']==p['recipient'] and y['reg']==p['new']]
        assert len(dest)==1 and idx<dest[0][0],(i,src,dest)
        a=x['arg'] if s['op']==6 and x['arg']!=8 else s['ptr']
        assert 0<=a<92
        out.append((i,p,q,key,a,idx,dest[0][0]))
    return out

def birth_maps(E,records):
    results={}
    for b in E['events']:
        if b[0]!='BIRTH':continue
        _,t,p,c,gen,word=b
        w=[x for x in records if x[1]['writer']==p and x[1]['recipient']==c and x[1]['tick']<=t]
        last={x[1]['ptr']:x for x in w}
        change={x[1]['ptr']:x for x in w if x[1]['changed']}
        assert set(last)==set(change)==set(range(48,92))
        assert all(last[a][1]['new']==change[a][1]['new']==word[a-48] for a in change)
        # For a fixed routing and last-changing-write assignment, A has a single 1 per row.
        keys=sorted({x[3] for x in change.values()});index={k:i for i,k in enumerate(keys)}
        A=[[int(j==index[change[a][3]]) for j in range(len(keys))] for a in range(48,92)]
        vals={x[3]:x[2]['source']['value'] for x in change.values()}
        assert all(vals[x[3]]==x[2]['source']['value'] for x in change.values())
        r=[vals[k] for k in keys]
        assert [sum(a*b for a,b in zip(row,r))%3 for row in A]==list(word)
        # disjoint nonempty column supports => GF(3) column rank equals number of columns.
        groups=Counter(x[3] for x in change.values());last_groups=Counter(x[3] for x in last.values())
        assert all(sum(row)==1 for row in A) and all(sum(col)>0 for col in zip(*A))
        results[c]=(b,change,last,groups,last_groups)
    return results

def signature(x):
    return (x[1]['tick'],x[1]['writer'],x[1]['recipient'],x[1]['ptr'],x[1]['instruction_pc'],x[3],x[4])

def compare_maps(base,cand):
    assert set(base)==set(cand)
    routing=sum(signature(base[a])==signature(cand[a]) for a in base)
    same_source=sum(base[a][3]==cand[a][3] and base[a][4]==cand[a][4] for a in base)
    same_value=sum(base[a][1]['new']==cand[a][1]['new'] for a in base)
    delta=[(a,(cand[a][1]['new']-base[a][1]['new'])%3) for a in sorted(base) if base[a][1]['new']!=cand[a][1]['new']]
    if routing==len(base):
        dr={}
        for a in base:
            k=base[a][3];d=(cand[a][2]['source']['value']-base[a][2]['source']['value'])%3
            assert k not in dr or dr[k]==d
            dr[k]=d
            assert (cand[a][1]['new']-base[a][1]['new'])%3==d
    return routing,same_source,same_value,delta

def window(E,cut,end,parent,child,nodes):
    P=[p for p in E['provenance'] if cut<=p['tick']<end and p['writer']==parent and p['recipient']==child and not p['selfwrite']]
    # Child identity alone is not sufficient: in §210 other parent may allocate same UID.
    n=nodes.get(child);belongs=n is not None and n['parent']==parent
    coverage=sum(v is not None for v in n['mem']) if belongs else 0
    allocations=sum(x[0]=='ALLOC' and cut<=x[1]<end and x[2]==parent for x in E['events'])
    birth=sum(x[0]=='BIRTH' and cut<=x[1]<end and x[2]==parent and x[3]==child for x in E['events'])
    selfchanges=sum(cut<=x['tick']<end and x['writer']==parent and x['ptr']>=48 and x['changed'] for x in E['selfwrites_all'])
    return [allocations,len(P),sum(p['changed'] and p['ptr']>=48 for p in P),coverage,birth,selfchanges]

def feasible_delta(groups, delta):
    """Fixed assignment: a desired trit delta must be constant on each source group."""
    return all(len({delta[a-48] for a in members})==1 for members in groups)

def main():
    dirs={200:F/'coexisting_branch_condition/run200',203:F/'native_generator_inheritance/run203',209:F/'productive_supplier_writer/run209',210:F/'productive_relation_reception/run210',213:F/'production_control_product/run213',215:F/'production_product_selfwrite/run215',216:F/'product_selfwrite_opening/run216'}
    manifest_counts={n:manifest(p) for n,p in dirs.items()}
    E=load(dirs[200]/'events.json.gz');base=joined(E);B=birth_maps(E,base)
    # Independently consume prior §205 birth-material projection, not the source labels.
    pr=F/'production_opportunity_closure/interface_v1/projection';pm=load(pr/'manifest.json')
    assert all(H((pr/n).read_bytes())==h for n,h in pm['output_sha256'].items())
    mat={(int(x['child_uid']),int(x['address'])):x for x in csvrows(pr/'production_material.csv') if x['band']=='program'}
    cells=[];summary=[];source_groups=[]
    for c,(b,ch,last,g,lg) in B.items():
        for a,x in sorted(ch.items()):
            i,p,q,k,sa,si,wi=x;m=mat[c,a]
            assert m['last_parent_changed_ref']==f'provenance:{i}' and int(m['value'])==p['new']
            cells.append([b[2],c,b[1],a,p['new'],i,p['tick'],q['source']['op'],q['source']['tick'],q['source']['pc'],q['source']['ptr'],sa,si,wi,last[a][0],last[a][2]['source']['tick'],int(last[a][3]!=k)])
        for k,size in sorted(g.items()):
            members=[a for a,x in sorted(ch.items()) if x[3]==k]
            source_groups.append([b[2],c,*k[1:],ch[members[0]][4],ch[members[0]][1]['new'],size,';'.join(map(str,members))])
        summary.append([b[2],c,b[1],44,len(g),max(g.values()),len(lg),max(lg.values()),sum(ch[a][3]!=last[a][3] for a in ch)])
    assert len(cells)==616
    # Constructive feasibility on the exact historical partition. This is algebra, not machine dynamics.
    feasibility=[]
    for child,(_,ch,_,g,_) in B.items():
        groups=[[a for a,x in ch.items() if x[3]==k] for k in g]
        for a in range(48,92):
            flags=[]
            for v in (1,2):
                delta=[0]*44;delta[a-48]=v;flags.append(int(feasible_delta(groups,delta)))
            assert flags==[int(g[ch[a][3]]==1)]*2
            feasibility.append([child,a,g[ch[a][3]],*flags])
        for members in groups:
            for v in (1,2):
                delta=[v if a in members else 0 for a in range(48,92)]
                assert feasible_delta(groups,delta)
    save('isolated_delta217.csv',['child','address','source_group_size','delta1_feasible','delta2_feasible'],feasibility)
    save('birth_source_cells217.csv',['parent','child','birth_tick','address','value','last_change_provenance_index','last_change_tick','source_op','source_tick','source_pc','source_ptr','effective_source_address','source_trace_index','write_trace_index','last_write_provenance_index','last_write_source_tick','source_changed_without_material_change'],cells)
    save('birth_source_rank217.csv',['parent','child','birth_tick','program_cells','last_change_rank','last_change_max_fanout','last_write_rank','last_write_max_fanout','source_changed_cells'],summary)
    save('source_groups217.csv',['parent','child','source_tick','source_pc','source_op','source_ptr','effective_source_address','value','fanout','addresses'],source_groups)
    # Actual §215 and §216 complete endpoint ledgers. Predict material under fixed source assignment.
    comparisons=[];source_event_counts={}
    for n,path in [(215,dirs[215]/'seg02/end.json.gz'),(216,dirs[216]/'seg07/end.json.gz')]:
        e,_=checkpoint(path);c=joined(e);b=birth_maps(e,c)
        original=[x for x in base if x[1]['tick']<32625 and x[1]['changed']]
        new=[x for x in c if x[1]['tick']<32625 and x[1]['changed']]
        assert len(original)==len(new)==520
        assert all(x[1:3]==y[1:3] for x,y in zip(original,new)) # actual provenance AND source receipt
        source_event_counts[n]=len(new)
        assert set(b)==set(range(1,12))
        for uid,(_,ch,_,_,_) in b.items():
            a=B[uid][1];r,s,v,d=compare_maps(a,ch);assert (r,s,v,d)==(44,44,44,[])
            comparisons.append([n,'candidate',uid,r,s,v,json.dumps(d,separators=(',',':'))])
    # Existing §209/210 factorial and §203/213 matched contrasts, computed from full checkpoints.
    arm_rows=[];arm_results={};maps210={}
    cfg=[(209,17289,20008,2,3,[('both',1,1,'both/seg01/end.json.gz'),('supplier_revert',0,1,'supplier_revert/seg01/end.json.gz'),('writer_revert',1,0,'writer_revert/seg01/end.json.gz'),('both_revert',0,0,'both_revert/seg01/end.json.gz')]),(210,20008,20556,3,4,[('keep',1,1,'keep/seg00/end.json.gz'),('restore54',0,1,'restore54/seg00/end.json.gz'),('restore61',1,0,'restore61/seg00/end.json.gz'),('restore_both',0,0,'restore_both/seg00/end.json.gz')]),(213,20556,22132,4,5,[('keep',1,None,'keep/end.json.gz'),('restore',0,None,'restore/end.json.gz')]),(203,27422,32625,9,11,[('natural',1,None,None),('withdrawal',0,None,'end.json.gz')])]
    # §203 natural endpoint is archived node row, not a separate full checkpoint.
    for sec,cut,end,parent,child,arms in cfg:
        for arm,a,b,rel in arms:
            if rel is None:
                e=E
                with gzip.open(dirs[200]/'states.jsonl.gz','rt') as f:
                    row=next(r for t,r in map(json.loads,f) if t==end-1)
                nodes={x[0]:{'parent':x[1],'mem':x[3]} for x in row}
                assert child in B and B[child][0][1]==end-1 and nodes[child]['mem'][48:]==B[child][0][5]
            else:e,nodes=checkpoint(dirs[sec]/rel)
            vals=window(e,cut,end,parent,child,nodes)
            arm_rows.append([sec,arm,a,b,cut,end,parent,child,*vals]);arm_results[sec,arm]=vals
            if sec==210 and a+b>=1 and b==1:maps210[arm]=birth_maps(e,joined(e))[4][1]
    # §209 joint control/supply contribution, §210 lost interaction after transfer.
    effects=[]
    for sec,names in [(209,['both','supplier_revert','writer_revert','both_revert']),(210,['keep','restore54','restore61','restore_both'])]:
        vals=[arm_results[sec,a] for a in names]
        for j,label in [(1,'native_child_writes'),(2,'changed_program_writes'),(3,'parent_specific_coverage'),(4,'birth')]:
            y=[v[j] for v in vals];effects.append([sec,label,*y,y[0]-y[1]-y[2]+y[3]])
    r,s,v,d=compare_maps(maps210['keep'],maps210['restore54']);assert (r,s,v,d)==(44,44,43,[(54,1)])
    comparisons.append([210,'restore54',4,r,s,v,json.dumps(d,separators=(',',':'))])
    # Same natural supply path at the next actual historical cut; no cross-world mediation claim.
    c3=B[3][1]
    assert c3[54][1]['new']==c3[61][1]['new']==0
    assert c3[54][1]['tick']==17730 and c3[61][1]['tick']==18378
    assert c3[54][2]['source']['tick']==17729 and c3[61][2]['source']['tick']==18377
    assert B[4][1][56][1]['tick']==20294 and B[4][1][56][2]['source']['tick']==20292
    # Verify §214's actual gate proposal and selection are separately witnessed in existing CSV.
    gate=csvrows(F/'production_generation_boundary/arms214.csv')
    assert len(gate)==4 and len({x['jump_input_sha256'] for x in gate})==1
    assert [int(x['birth']) for x in gate]==[1,1,0,0] and [int(x['jump_delivery']) for x in gate]==[1,1,0,0]
    save('matched_arms217.csv',['section','arm','factor_a','factor_b','start','end_exclusive','parent','child','parent_allocations','native_child_writes','changed_program_writes','parent_specific_coverage','birth','changed_program_selfwrites'],arm_rows)
    save('factorial217.csv',['section','outcome','y11','y01','y10','y00','interaction'],effects)
    save('conditional_prediction217.csv',['section','arm','child','same_route_cells','same_source_cells','same_value_cells','observed_delta_gf3'],comparisons)
    out={'machine_steps':0,'isolated_delta_tests':2*len(feasibility),'isolated_delta_infeasible':2*sum(not x[3] for x in feasibility),'whole_group_delta_tests':2*sum(x[4] for x in summary),'manifest_counts':manifest_counts,'projection_files':len(pm['output_sha256']),'births':len(B),'program_cells':len(cells),'base_changed_program_sources':sum(x[1]['changed'] for x in base),'base_program_write_receipts':len(base),'sum_last_change_ranks':sum(x[4] for x in summary),'sum_last_write_ranks':sum(x[6] for x in summary),'source_changed_cells':sum(x[8] for x in summary),'exact_520_source_receipts':source_event_counts,'factorial_interactions':{f'{s}:{label}':i for s,label,*y,i in effects},'conditional_predictions':len(comparisons),'birth_source_rank':summary,'matched_arms':arm_rows,'outputs':{p.name:H(p.read_bytes()) for p in sorted(T.glob('*217.csv'))}}
    (T/'verified217.json').write_text(json.dumps(out,indent=2,sort_keys=True)+'\n');print(json.dumps(out,ensure_ascii=False))

if __name__=='__main__':main()
