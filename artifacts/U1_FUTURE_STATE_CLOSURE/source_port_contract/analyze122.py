"""Consume actual §121 records, reconstruct observed program versions and sources.
No new whole-machine steps, no candidate installation, no input search.
"""
import collections,csv,gzip,json,sys
from pathlib import Path
P=Path(__file__).resolve().parent
sys.path.insert(0,str(P.parent/'source_continuation'))
import run121 as inherited
from engineering.candidates.u1_source_port_contract import decode_program,normalized,ports,matching_read,gate_program,after_selfwrite
from state_matrix import capture_node_tables,memory_rows_to_matrix,read_memory_csv
r=inherited.r; OUT=inherited.OUT;START=7080;END=26245

def unique(rows,key):
    out={}
    for x in rows:
        k=key(x);assert k not in out,k;out[k]=x
    return out

def main():
    _,start,make=inherited.prepare();assert start==r.read_checkpoint(OUT/'start.json')
    for line in (OUT/'SHA256SUMS').read_text().splitlines():
        h,name=line.split(maxsplit=1);assert r.H(OUT/name)==h,name
    s=dict(map(json.loads,gzip.open(OUT/'states.jsonl.gz','rt'))); e=json.load(gzip.open(OUT/'events.json.gz'))
    assert list(s)==list(range(3352,END+1)); assert ['ALLOC',START,3,4] in e['events'] and ['RECLAIM',6671,2] in e['events']
    node=lambda t,u:next(n for n in s[t] if n[0]==u)
    for t in range(START,END+1):
        p,c=node(t,3),node(t,4);assert p[5] and p[9]==4 and not c[5] and c[1]==3 and all(n[0]!=2 for n in s[t])
    assert not any(x['recipient']==3 and x['writer']!=3 and x['tick']>START for x in e['provenance'])
    cp=r.read_checkpoint(OUT/'end.json');q=r.restore_exact(make,cp);assert q.normalize_operands and q.relative_flow and q.local_next and not q.boundary_flag
    assert q.profile_record()['profile']=='U1/G14-J/source-continuation-v1'
    for name in ['first.json','end.json']:
        chk=r.read_checkpoint(OUT/name);p=r.restore_exact(make,chk);t=chk['payload']['last_completed_tick'];rid=chk['payload']['run_id']
        m,_=capture_node_tables(p,run_id=rid,tick=t);ids,mat=memory_rows_to_matrix(m)
        assert tuple(tuple(n[3]) for n in s[t])==mat and r.capture_checkpoint(p,run_id=rid)==chk
        if name=='end.json':assert read_memory_csv(P.parent/'source_continuation/terminal121.csv')==(ids,mat)
    tr=unique([x for x in e['trace'] if x['uid']==3],lambda x:x['tick']);fl=unique([x for x in e['flow_events'] if x['uid']==3],lambda x:x['tick'])
    assert not set(tr)&set(fl)
    gates=unique([x for x in e['generic_writes'] if x['uid']==3 and x['tick']>START],lambda x:x['tick'])
    selfw=unique([x for x in e['selfwrites_all'] if x['writer']==3 and x['tick']>START],lambda x:x['tick'])
    checks=unique([x for x in e['copy_checks'] if x['writer']==3 and x['tick']>START],lambda x:x['tick'])
    prov=unique([x for x in e['provenance'] if x['writer']==3 and x['tick']>START],lambda x:x['tick'])
    assert set(checks)==set(prov)
    # The source record may survive a change of program version. Track actual producers,
    # not mere presence of READ, and do not infer source from the provenance label.
    source=None
    def new_source(x):return dict(tick=x['tick'],op=x['op'],pc=x['pc'],ptr=x['ptr'],value=node(x['tick'],3)[8])
    for t in sorted(tr):
        if t>START:break
        if tr[t]['op'] in (1,6):source=new_source(tr[t])
    count=collections.Counter();windows=[];rows=[];versions=set();read_rows=[];actual=0;changed_gates=0
    for t in range(START+1,END+1):
        before=tuple(node(t-1,3)[3][48:]);after=tuple(node(t,3)[3][48:]);pre=gate_program(before,gates.get(t));versions.add(pre)
        if t in gates and gates[t]['address']>=48:changed_gates+=gates[t]['changed']
        assert after_selfwrite(pre,selfw.get(t))==after,(t,pre,after)
        R,W=ports(pre);key=f'{int(bool(R))}{int(bool(W))}';count[key]+=1
        if not windows or windows[-1]['ports']!=key:windows.append(dict(start=t,end=t,ports=key))
        else:windows[-1]['end']=t
        x=tr.get(t) or fl.get(t)
        if x:
            actual+=1;assert normalized(*decode_program(pre)[x['pc']])==(x['op'],x['arg']),(t,x,pre)
        if t in checks:
            c=checks[t];v=prov[t];assert x and x['op']==2 and c['source']==source and c['actual_read']==matching_read(source,x['ptr'],x['reg']) and v['new']==x['reg']
        if x and x['op']==1:
            assert node(t,3)[8]==node(t,3)[3][x['ptr']]
            read_rows.append(dict(tick=t,ptr=x['ptr'],pc=x['pc'],both=bool(R and W)))
        if x and x['op']==2 and x['arg']==0 and x['child']==4:
            a=x['ptr'];old=node(t-1,4)[3][a];new=node(t,4)[3][a];assert new==x['reg']
            assert all(node(t,4)[3][i]==node(t-1,4)[3][i] for i in range(92) if i!=a)
            if a>=48:assert t in checks and checks[t]['recipient']==4
            else:assert t not in checks
            rows.append(dict(tick=t,pc=x['pc'],ptr=a,raw=decode_program(pre)[x['pc']][1],program=''.join(map(str,pre)),read_pcs=';'.join(map(str,R)),child_write_pcs=';'.join(map(str,W)),source_tick=source['tick'],source_op=source['op'],source_ptr=source['ptr'],source_value=source['value'],reg=x['reg'],old=old,new=new,native_source_match=matching_read(source,a,x['reg']),program_check=checks[t]['actual_read'] if t in checks else None))
        if x and x['op'] in (1,6):source=new_source(x)
    assert source==q.reg_source[3]
    assert [a['tick'] for a in rows]==[13424,13427,21454]
    assert rows[-1]['read_pcs']=='' and rows[-1]['source_op']==6 and rows[-1]['program_check'] is False
    assert rows[1]['native_source_match'] and rows[1]['program_check'] is None
    assert sum(count.values())==END-START
    # Distinguish an old matching address from the actual current producer.
    w=rows[-1]; wt=w['tick']; addr=w['ptr']
    previous=max((x for x in tr.values() if x['op']==1 and x['ptr']==addr and x['tick']<wt),key=lambda x:x['tick'])
    pt=previous['tick'];overwrites=sorted((x for x in tr.values() if pt<x['tick']<wt and x['op'] in (1,6)),key=lambda x:x['tick'])
    ptr_changes=sorted((x for x in fl.values() if pt<x['tick']<wt and x['op']==3 and x['ptr']!=x['next_ptr']),key=lambda x:x['tick'])
    material_changes=[x for x in gates.values() if pt<x['tick']<wt and x['address']==addr and x['changed']]
    last_program_read=max(x['tick'] for x in read_rows if x['tick']<wt and x['ptr']>=48)
    next_program_read=min(x['tick'] for x in read_rows if x['tick']>wt and x['ptr']>=48)
    source_lifetime=dict(previous_same_address_read=pt,previous_read_value=node(pt,3)[8],first_source_replacement=overwrites[0]['tick'],first_replacement_op=overwrites[0]['op'],producer_replacements=len(overwrites),pointer_changes=len(ptr_changes),source_at_write=w['source_tick'],source_op_at_write=w['source_op'],source_address_value_at_write=node(wt,3)[3][addr],gate_changes_of_source=[[x['tick'],x['old'],x['new']] for x in material_changes],last_program_read_before=last_program_read,next_program_read_after=next_program_read,write_gate_address=gates[wt]['address'],write_gate_before_word=gates[wt]['program_before'][4*w['pc']:4*w['pc']+4],write_gate_after_word=gates[wt]['program_after'][4*w['pc']:4*w['pc']+4])
    assert source_lifetime==dict(previous_same_address_read=19583,previous_read_value=1,first_source_replacement=19587,first_replacement_op=6,producer_replacements=153,pointer_changes=134,source_at_write=20336,source_op_at_write=6,source_address_value_at_write=2,gate_changes_of_source=[[21427,1,2]],last_program_read_before=19794,next_program_read_after=25143,write_gate_address=64,write_gate_before_word='1222',write_gate_after_word='0222')
    for name,records in [('ports122.csv',rows),('windows122.csv',windows),('reads122.csv',read_rows)]:
        with (P/name).open('w',newline='') as z:
            w=csv.DictWriter(z,fieldnames=list(records[0]),lineterminator='\n');w.writeheader();w.writerows(records)
    res=dict(input_head='5467ba7cf30c0aa3165910926e3de477c1ec0a19',uid=3,child=4,start=START+1,end=END,program_rows=END-START,distinct_preslot_versions=len(versions),gate_records=len(gates),changed_program_gates=changed_gates,program_selfwrites=sum(x['ptr']>=48 for x in selfw.values()),actual_dispatches=actual,port_counts=dict(count),windows=len(windows),read_dispatches=len(read_rows),program_reads=sum(x['ptr']>=48 for x in read_rows),program_reads_with_both=sum(x['ptr']>=48 and x['both'] for x in read_rows),program_source_checks=len(checks),child_writes=rows,source_lifetime=source_lifetime,endpoint_source_exact=True,checkpoint_matrix_exact=2,steps=0)
    print(r.enc(res))
if __name__=='__main__':main()
