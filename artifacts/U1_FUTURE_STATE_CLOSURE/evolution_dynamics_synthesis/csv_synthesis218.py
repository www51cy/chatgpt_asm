"""Inventory every CSV at the pinned input commit; recompute older recorded
factorial truth tables and distinguish numeric conditional response from actual
execution and retained downstream contribution. No machine dynamics executed.
"""
import argparse,csv,hashlib,itertools,json
from collections import Counter,defaultdict
from pathlib import Path
H=lambda b:hashlib.sha256(b).hexdigest()
C=lambda x:json.dumps(x,ensure_ascii=False,sort_keys=True,separators=(',',':'))
def save(out,name,head,rows):
    with (out/name).open('w',newline='',encoding='utf-8') as f:w=csv.writer(f,lineterminator='\n');w.writerow(head);w.writerows(rows)
def rows(p):
    with p.open(encoding='utf-8-sig',newline='') as f:return list(csv.DictReader(f))
def main(root,out):
    out.mkdir(exist_ok=True,parents=True);catalog=[];schemas=defaultdict(list)
    for p in sorted(root.rglob('*.csv')):
        raw=p.read_bytes();rel=str(p.relative_to(root))
        with p.open(encoding='utf-8-sig',newline='') as f:
            r=csv.reader(f,strict=True);head=tuple(next(r));n=bad=0
            for row in r:n+=1;bad+=len(row)!=len(head)
        hs=H(C(head).encode());catalog.append([rel,H(raw),hashlib.sha1(b'blob '+str(len(raw)).encode()+b'\0'+raw).hexdigest(),len(raw),n,len(head),bad,hs]);schemas[head].append((rel,n,bad))
    assert len(catalog)==294
    save(out,'csv_catalog218.csv',['path','sha256','git_blob','bytes','data_rows','columns','ragged_rows','header_sha256'],catalog)
    save(out,'csv_schemas218.csv',['header_sha256','file_count','data_rows','ragged_rows','columns_json','first_path'],[[H(C(k).encode()),len(v),sum(x[1] for x in v),sum(x[2] for x in v),C(k),v[0][0]] for k,v in sorted(schemas.items(),key=lambda x:(-len(x[1]),x[0]))])
    d=root/'bases/U1/G14J/source/asm_core/tests';p='nl22_nl19_joint_causality_';A=rows(d/(p+'assignments.csv'));old_counts=rows(d/(p+'counts.csv'));old_subs=rows(d/(p+'subsets.csv'));run=rows(d/(p+'runs.csv'));assert len(A)==486 and len(old_subs)==128
    assert len({x['checkpoint_sha'] for x in run})==len({x['tape_sha'] for x in run})==1
    table=[];subset=[];minimal=[];details=[]
    for g in ('product','matched'):
        batch=[x for x in A if x['group']==g];assert len(batch)==243 and {x['assignment'] for x in batch}=={''.join(v) for v in itertools.product('012',repeat=5)}
        addresses=batch[0]['addresses'].split('|');assert all(x['addresses'].split('|')==addresses for x in batch)
        actual=[x for x in batch if x['actual_read_event']=='True'];assert all(bool(x['actual_value'])==(x['actual_read_event']=='True') for x in batch)
        assert all(int(x['retained_fanout'])==0 or (x['actual_read_event']=='True' and bool(x['seal'])) for x in batch)
        nat=next(x for x in batch if x['assignment']=='22222');assert nat['actual_value']==nat['conditional_value']=='1' and int(nat['retained_fanout'])==17
        for m in ('conditional_value','actual_value'):
            ct=Counter(x[m] for x in batch);old=next(x for x in old_counts if x['run_id']==g and x['model']==m);assert [ct[v] for v in ('0','1','2','')]==[int(old[k]) for k in ('zero','one','two','absent')]
            assert int(old['seals'])==sum(bool(x['seal']) for x in batch) and int(old['retained_from_read'])==sum(int(x['retained_fanout'])>0 for x in batch)
        table.append([g,len(batch),sum(x['conditional_value']=='1' for x in batch),len(actual),sum(x['actual_value']=='1' for x in batch),sum(x['actual_value']==x['conditional_value'] for x in actual),sum(bool(x['seal']) for x in batch),sum(int(x['retained_fanout'])>0 for x in batch),sum(int(x['retained_fanout'])>1 for x in batch),sum(x['conditional_value']=='1' and bool(x['seal']) for x in batch)])
        for x in actual:details.append([g,x['assignment'],x['conditional_value'],x['actual_value'],x['seal'],x['retained_fanout'],x['retained_destinations']])
        tests={'conditional_value':lambda x:x['conditional_value']=='1','actual_value':lambda x:x['actual_value']=='1','actual_read':lambda x:x['actual_read_event']=='True','seal':lambda x:bool(x['seal']),'retained_any':lambda x:int(x['retained_fanout'])>0,'retained_multiple':lambda x:int(x['retained_fanout'])>1,'retained_natural_17':lambda x:int(x['retained_fanout'])>=17}
        for m,test in tests.items():
            suff=[]
            for k in range(6):
                for inds in itertools.combinations(range(5),k):
                    matched=[x for x in batch if all(x['assignment'][i]=='2' for i in inds)];assert len(matched)==3**(5-k)
                    successes=sum(test(x) for x in matched);ok=successes==len(matched);ismin=ok and not any(s<=set(inds) for s in suff)
                    if ok:suff.append(set(inds))
                    names='|'.join(addresses[i] for i in inds)
                    if m in ('conditional_value','actual_value'):
                        orig=next(x for x in old_subs if x['group']==g and x['model']==m and x['held_addresses']==names);assert (len(matched),successes,str(ok),str(ismin))==(int(orig['assignments']),int(orig['success']),orig['sufficient'],orig['minimal'])
                    row=[g,m,names,k,len(matched),successes,int(ok),int(ismin)];subset.append(row)
                    if ismin:minimal.append(row)
    save(out,'legacy_execution_mask218.csv',['group','assignments','conditional_value1','actual_read','actual_value1','actual_equals_conditional_when_read','seal','retained_any','retained_multiple','conditional1_and_seal'],table)
    save(out,'legacy_actual_reads218.csv',['group','assignment','conditional_value','actual_value','seal','retained_fanout','retained_destinations'],details)
    fields=['group','criterion','held_addresses','held_count','assignments','success','sufficient','minimal']
    save(out,'legacy_subsets218.csv',fields,subset);save(out,'legacy_minimal218.csv',fields,minimal)
    # Combine the previously validated §217 factorial with the new event-only
    # recomputation of earlier §182/183. Comparisons are different outcomes/cuts.
    old=rows(root/'artifacts/U1_FUTURE_STATE_CLOSURE/causal_production_synthesis/factorial217.csv');new=rows(out/'factorial218.csv');combined=[]
    for r in new+old:
        if r['outcome']!='birth':continue
        y=[int(r[k]) for k in ('y11','y10','y01','y00')];inter=y[0]-y[1]-y[2]+y[3];assert inter==int(r['interaction']);combined.append([r['section'],*y,inter,int(y[0]>0 and not any(y[1:])),int(y[0]==y[2] and y[1]==y[3]==0)])
    save(out,'cross_history_birth_interaction218.csv',['section','y11','y10','y01','y00','mixed_difference','both_required_in_table','only_factor_b_in_table'],combined)
    s={'csv_files':len(catalog),'csv_rows':sum(x[4] for x in catalog),'csv_bytes':sum(x[3] for x in catalog),'schemas':len(schemas),'ragged_rows':sum(x[6] for x in catalog),'legacy_assignments':len(A),'old_subset_rows_verified':len(old_subs),'new_subset_rows':len(subset),'legacy_table':table,'minimal_sets':minimal,'cross_history_birth_interaction':combined,'scope':'existing CSV snapshot at pinned input; exact tables recomputed, legacy complete raw dynamical forks not rerun/audited; shared checkpoint and controls, not independent random sample'}
    (out/'verified_csv218.json').write_text(C(s)+'\n');print(json.dumps(s,indent=2,ensure_ascii=False))
if __name__=='__main__':
    a=argparse.ArgumentParser();a.add_argument('csv_root',type=Path);a.add_argument('out',type=Path);n=a.parse_args();main(n.csv_root,n.out)
