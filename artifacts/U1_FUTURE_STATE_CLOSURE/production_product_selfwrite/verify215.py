"""Zero-step verification of §215 fixed suffix and its archived §200 comparator."""
import csv, gzip, json
from run215 import A,O,T,Q,C,Base,check_inputs,exact,load,load_end,row,H,_canonical_bytes
from asm_core._bootstrap.isa import decode_code
from engineering.candidates.u1_source_continuation import read_continuation
from collections import Counter

START, END = 27422, 32625

def save(name, header, rows):
    with (T/name).open('w',newline='') as f:
        w=csv.writer(f,lineterminator='\n');w.writerow(header);w.writerows(rows)

def jsonable(x):return json.loads(json.dumps(x))
def uid(rows,u):return next(x for x in rows if x[0]==u)
def win(events,key):
    return [x for x in events[key] if START <= (x['tick'] if isinstance(x,dict) and 'tick' in x else x[1] if key=='events' else -1) < END]
def txt(word):return ''.join(map(str,word))
def eff(word):
    op,arg=decode_code(word)
    return op,arg%2 if op==2 else (0,2,3)[arg%3] if op==3 else None if op in (0,1,4,5) else arg

def main():
    start=check_inputs();assert _canonical_bytes(start)==_canonical_bytes(load(O/'start.json.gz'))
    bounds=[START,29470,31518,END];prev=start;rows={};segments=[]
    for i,(a,b) in enumerate(zip(bounds,bounds[1:])):
        d=O/f'seg{i:02d}';s=load(d/'start.json.gz');assert _canonical_bytes(s)==_canonical_bytes(prev)
        exact(s,C);e=load_end(d);p=exact(e,C);prev=e
        assert p._next_tick==b
        rs=dict(map(json.loads,gzip.open(d/'states.jsonl.gz','rt')));assert list(rs)==list(range(a,b)) and rs[b-1]==row(p)
        rows.update(rs);segments.append(dict(start=a,end=b,start_sha256=s['sha256'],end_sha256=e['sha256']))
    assert list(rows)==list(range(START,END))
    baseline={t:r for t,r in map(json.loads,gzip.open(A/'states.jsonl.gz','rt')) if START-1<=t<END}
    original=load(A/'events.json.gz');candidate={k:jsonable(v) for k,v in vars(p).items() if isinstance(v,list)}
    assert set(candidate)==set(original)|{'product_selfwrite_events'}
    receipts=candidate['product_selfwrite_events'];assert len(receipts)==4
    route_rows=[];consumption=[]
    for r in receipts:
        t,u,c,a=r['tick'],r['uid'],r['child'],r['ptr'];base=48+4*((a-48)//4);pc=(base-48)//4
        prod=r['product'];s=r['source'];ps=r['product_source']
        assert prod in candidate['provenance'] and prod['tick']<t and prod['ptr']==a and prod['recipient']==c and prod['writer']==u and prod['changed'] and not prod['selfwrite']
        assert ps['op']==s['op']==6 and ps['value']==prod['new'] and s['value']==r['native']
        assert r['result']==(r['native']+prod['new'])%3 and r['result']!=r['native']
        assert uid(rows[t-1],c)[3][a]==prod['new'] and uid(rows[t],c)==uid(baseline[t],c)
        assert not any(x['recipient']==c and x['ptr']==a and prod['tick']<x['tick']<t for x in candidate['provenance'])
        q=[x for x in candidate['copy_checks'] if x['writer']==u and x['recipient']==c and x['ptr']==a and x['tick']==prod['tick']];assert len(q)==1 and q[0]['source']==ps
        w=[x for x in candidate['selfwrites_all'] if x['writer']==u and x['tick']==t and x['ptr']==a];assert len(w)==1 and w[0]['new']==r['result'] and w[0]['old']==r['old']
        tr=[x for x in candidate['trace'] if x['uid']==u and x['tick']==t and x['pc']==r['pc'] and x['op']==2 and x['arg']==1 and x['ptr']==a];assert len(tr)==1 and tr[0]['reg']==r['result']
        q=[x for x in candidate['copy_checks'] if x['writer']==u and x['recipient']==u and x['ptr']==a and x['tick']==t];assert len(q)==1 and not q[0]['actual_read'] and q[0]['source']['feedback_product']=={k:v for k,v in r.items() if k!='word_after'}
        raw=r['word_after'];old=r['word_before'];assert uid(rows[t],u)[3][base:base+4]==raw
        local_native=old.copy();local_native[a-base]=r['native'];control=uid(baseline[t],u)[3][base:base+4]
        changes=[g['tick'] for g in candidate['generic_writes'] if g['uid']==u and g['changed'] and base<=g['address']<base+4 and t<g['tick']<END]+[g['tick'] for g in candidate['provenance'] if g['recipient']==u and g['changed'] and base<=g['ptr']<base+4 and t<g['tick']<END]
        limit=min(changes,default=END);assert all(uid(rows[z],u)[3][base:base+4]==raw for z in range(t,limit))
        fetch=sorted([x for k in ('trace','flow_events') for x in candidate[k] if x['uid']==u and x['pc']==pc and t<x['tick']<limit],key=lambda x:x['tick'])
        writes=[x for x in candidate['provenance'] if x['writer']==u and x['recipient']==c and x['instruction_pc']==pc and not x['selfwrite'] and x['changed'] and t<x['tick']<limit]
        route_rows.append([t,u,c,r['pc'],a,prod['tick'],ps['tick'],prod['new'],s['tick'],r['native'],r['old'],r['result'],int(r['old']!=r['result']),txt(old),txt(raw),txt(local_native),txt(control),int(eff(raw)!=eff(local_native))])
        consumption.append([t,pc,txt(raw),limit,len(fetch),fetch[0]['tick'] if fetch else '',len(writes),int(eff(raw)!=eff(control))])
    assert [r[0] for r in route_rows]==[27640,27694,27736,27793]
    assert [r[4] for r in consumption]==[3,32,0,261]
    assert [r[12] for r in route_rows]==[1,0,0,1]
    compare=[];diff=Counter();execdiff=Counter();contentdiff=Counter()
    for t in rows:
        b,c=baseline[t],rows[t];assert [x[0] for x in b]==[x[0] for x in c]==[9,10,11]
        for u in (9,10,11):
            v,w=uid(b,u),uid(c,u);diff[u]+=v!=w;execdiff[u]+=v[4:]!=w[4:];contentdiff[u]+=v[3][:48]!=w[3][:48]
        compare.append([t,int(b==c),int(uid(b,9)[4:]==uid(c,9)[4:]),int(uid(b,10)==uid(c,10)),int(uid(b,11)==uid(c,11)),sum(x is not None for x in uid(b,11)[3]),sum(x is not None for x in uid(c,11)[3])])
    assert diff==Counter({9:4985,10:0,11:0}) and execdiff==Counter({9:2975,10:0,11:0}) and not any(contentdiff.values())
    assert next(r[0] for r in compare if not r[1])==27640 and next(r[0] for r in compare if not r[2])==28393
    b0,b1=uid(baseline[28392],9),uid(rows[28392],9)
    sc=win(original,'source_continuation_events');assert len(sc)==1 and sc[0]['tick']==28393 and not win(candidate,'source_continuation_events')
    s=sc[0];assert read_continuation(b0[3],0,s['source'],s['ptr'],s['reg'])==9 and read_continuation(b1[3],0,s['source'],s['ptr'],s['reg']) is None
    assert b0[3][48:52]==[0,2,2,2] and b1[3][48:52]==[0,2,0,0]
    tr0=[x for x in win(original,'trace') if x['uid']==9 and x['tick']==28393];tr1=[x for x in win(candidate,'trace') if x['uid']==9 and x['tick']==28393];assert tr0==tr1 and len(tr0)==1
    assert uid(baseline[28393],9)[6]==9 and uid(rows[28393],9)[6]==1
    def metrics(E):
        b=[x for x in win(E,'events') if x[0]=='BIRTH'];alloc=[x for x in win(E,'events') if x[0]=='ALLOC']
        writes=[x for x in win(E,'trace') if x['uid']==9 and x['child']==11 and x['op']==2 and x['arg']==0]
        changed=[x for x in win(E,'provenance') if x['writer']==9 and x['recipient']==11 and not x['selfwrite'] and x['changed']]
        return dict(births=b,allocations=alloc,native_child_write_traces=len(writes),content_write_traces=sum(x['ptr']<48 for x in writes),program_write_traces=sum(x['ptr']>=48 for x in writes),changed_program_selfwrites=sum(x['ptr']>=48 and x['changed'] for x in win(E,'selfwrites_all')),changed_child_program_writes=len(changed),source_continuations=len(win(E,'source_continuation_events')),delivery_advances=sum(x['kind']=='advance' for x in win(E,'delivery_events')),trace_rows=len(win(E,'trace')),flow_rows=len(win(E,'flow_events'))),changed
    orig_m,orig_w=metrics(original);cand_m,cand_w=metrics(candidate);assert orig_w==cand_w and len(orig_w)==34
    assert orig_m['births']==cand_m['births'] and len(cand_m['births'])==1 and cand_m['births'][0][1:5]==[32624,9,11,10]
    assert orig_m['native_child_write_traces']==633 and cand_m['native_child_write_traces']==694
    def gate(E):return [(x['tick'],x['uid'],x['address'],x['new'],x['state_sha256']) for x in win(E,'generic_writes')]
    assert gate(original)==gate(candidate) and len(gate(original))==360
    matrix=[[arm,u,a,'content' if a<48 else 'program',v] for arm,z in [('control',baseline[END-1]),('candidate',rows[END-1])] for u in (9,10,11) for a,v in enumerate(uid(z,u)[3])]
    enddiff=[[u,a,v,w] for u in (9,10,11) for a,(v,w) in enumerate(zip(uid(baseline[END-1],u)[3],uid(rows[END-1],u)[3])) if v!=w];assert enddiff==[[9,70,2,1]]
    save('routes215.csv',['tick','parent','child','writer_pc','address','prior_child_write_tick','prior_load_tick','product_value','native_load_tick','native_value','old_self','result','changed_self','word_before','word_after','local_native_word','archived_control_word','primitive_effect_diff_vs_local_native'],route_rows)
    save('consumption215.csv',['origin_tick','affected_pc','word','next_changed_tick_or_end','actual_fetch_records','first_fetch','changed_child_program_writes','primitive_effect_diff_vs_control_word'],consumption)
    save('row_comparison215.csv',['tick','all_nodes_equal','uid9_execution_equal','uid10_equal','uid11_equal','control_child_coverage','candidate_child_coverage'],compare)
    save('matrix215.csv',['arm','uid','address','band','value'],matrix)
    save('continuation215.csv',['arm','tick','raw_word_before','native_WRITE_address','native_WRITE_value','native_next_pc','actual_next_pc','source_tick','source_op'],[['control',28393,txt(b0[3][48:52]),tr0[0]['ptr'],tr0[0]['reg'],1,9,s['source']['tick'],s['source']['op']],['candidate',28393,txt(b1[3][48:52]),tr1[0]['ptr'],tr1[0]['reg'],1,1,s['source']['tick'],s['source']['op']]])
    names=['routes215.csv','consumption215.csv','row_comparison215.csv','matrix215.csv','continuation215.csv']
    result=dict(section=215,steps=END-START,attempt_done_rows=2*(END-START),segments=segments,complete_checkpoints_restored=6,ledger_classes=len(candidate),compound_slots=4,compound_changed_selfwrites=2,compound_extra_reads=4,first_node_difference=27640,first_execution_difference=28393,uid_node_diff_rows=dict(diff),uid_execution_diff_rows=dict(execdiff),uid_content_diff_rows=dict(contentdiff),child_all_rows_equal=True,changed_child_program_writes_exact=True,gate_proposal_records_equal=360,end_material_diff=enddiff,matrix_rows=len(matrix),metrics={'control':orig_m,'candidate':cand_m},continuation={'control_raw':8,'candidate_raw':0,'control_next_pc':9,'candidate_next_pc':1},derived_sha256={n:H((T/n).read_bytes()) for n in names})
    (T/'verified215.json').write_text(json.dumps(result,indent=2,sort_keys=True)+'\n')
    print(json.dumps(result,ensure_ascii=False))
if __name__=='__main__':main()
