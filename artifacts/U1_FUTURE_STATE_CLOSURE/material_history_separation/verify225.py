"""Zero-step verification of §225 fixed material restoration and historical controls."""
from run225 import *
from checkpoint import _decode,_canonical_bytes
from collections import Counter
from state_matrix import capture_node_tables,memory_rows_to_matrix

def normalized(x):return json.loads(json.dumps(x))
def write(name,header,rows):
    with (T/name).open('w',newline='') as f:w=csv.writer(f,lineterminator='\n');w.writerow(header);w.writerows(rows)

def verify():
    proto=json.loads((T/'PREREG225.json').read_text());assert H((T/'run225.py').read_bytes())==proto['runner_sha256'];assert H((R/'engineering/candidates/u1_cross_source_generator.py').read_bytes())==proto['candidate_sha256']
    base,control,diffs=baseline();assert base['sha256']==proto['base'];assert base['payload']['input_tape_sha256']==proto['tape']
    E=load(A/'events.json.gz'); R0={t:r for t,r in map(json.loads,gzip.open(A/'states.jsonl.gz','rt')) if CUT<=t<END};assert len(R0)==END-CUT
    birth0=[e for e in E['events'] if e[0]=='BIRTH' and CUT<=e[1]<END]; assert len(birth0)==3
    births=[];summary=[];contrasts=[];mat=[];parity=[];segments=[]; results={};cp224=load_end(S/'seg02'); orig=_decode(cp224['payload']['pool_state']);startstate=_decode(base['payload']['pool_state'])
    # exact actual comparator at an identical completed boundary, not a row-derived full checkpoint
    orig223=F/'ancestral_relation_composition/run223/seg04'; c223=load_end(orig223);assert c223['payload']['next_tick']==20480
    for a in ('keep',*ARMS):
        ds=[S/'seg01',S/'seg02'] if a=='keep' else [O/a/'seg00',O/a/'seg01']
        start=base if a=='keep' else start_for(a,base,diffs)[0]
        if a!='keep':assert start['sha256']==proto['starts'][a] and _canonical_bytes(start)==_canonical_bytes(load(O/a/'start.json.gz'))
        p=exact(start,C);prev=start
        rows={}
        for i,d in enumerate(ds):
            assert _canonical_bytes(load(d/'start.json.gz'))==_canonical_bytes(prev)
            cp=load_end(d);p=exact(cp,C);prev=cp
            rr=dict(map(json.loads,gzip.open(d/'states.jsonl.gz','rt')));assert list(rr)==list(range(BOUNDS[i],BOUNDS[i+1])) and rr[BOUNDS[i+1]-1]==row(p)
            rows.update(rr);segments.append([a,i,BOUNDS[i],BOUNDS[i+1],len(rr),cp['sha256']])
        x={k:normalized(v) for k,v in _decode(cp['payload']['pool_state']).items() if isinstance(v,list)};b=[z for z in x['events'] if z[0]=='BIRTH' and CUT<=z[1]<END]
        ar=[z for z in x['events'] if z[0]=='ALLOC' and CUT<=z[1]<END]; w=[z for z in x['provenance'] if z['tick']>=CUT and not z['selfwrite'] and z['ptr']>=48 and z['changed']]; sw=[z for z in x['selfwrites_all'] if z['tick']>=CUT and z['changed'] and z['ptr']>=48]
        for z in b:
            y=next((v for v in birth0 if v[2:4]==z[2:4]),None);births.append([a,*z[1:5],''.join(map(str,z[5])),int(z in birth0),sum(v!=q for v,q in zip(z[5],y[5])) if y else ''])
        delta=[t for t in rows if rows[t]!=R0[t]]; same=len(rows)-len(delta);full=sum(z in birth0 for z in b)
        n= row(p); r0=R0[END-1]; endpoint=n==r0
        for uid in sorted({z[0] for z in n+r0}):
            rr=next((z for z in r0 if z[0]==uid),None);aa=next((z for z in n if z[0]==uid),None)
            for i in range(92):mat.append([a,uid,i,rr[3][i] if rr else 'absent',aa[3][i] if aa else 'absent'])
        # Compare ordered event projections after node-state reconvergence. No full-state equivalence claim.
        keys=['trace','copy_checks','provenance','selfwrites_all','generic_writes','delivery_events','events']; suffix_equal=[]
        for k in keys:
            tick=lambda v:v[1] if k=='events' else v['tick']
            left=[v for v in E[k] if 18582<=tick(v)<END];right=[v for v in x[k] if 18582<=tick(v)<END];parity.append([a,k,len(left),len(right),int(left==right)])
            if left==right:suffix_equal.append(k)
        rr=dict(births=len(b),exact_births=full,allocations=len(ar),max_new_generation=max([z[4] for z in b],default=0),changed_child_program=len(w),changed_self_program=len(sw),node_diff_ticks=len(delta),node_equal_ticks=same,first_diff=delta[0] if delta else None,last_diff=delta[-1] if delta else None,endpoint_rows_equal=endpoint,endpoint=cp['sha256'],new_compositions=len(x['cross_source_events'])-len(startstate['cross_source_events']),suffix_event_equal=suffix_equal,producer_pairs=dict(Counter(f"{z[2]}->{z[3]}" for z in b)))
        results[a]=rr;summary.append([a,*[rr[k] for k in ('births','exact_births','allocations','max_new_generation','changed_child_program','changed_self_program','node_diff_ticks','node_equal_ticks','first_diff','last_diff','endpoint_rows_equal','new_compositions')]])
    both=load_end(O/'both/seg00');x,y=map(lambda cp:_decode(cp['payload']['pool_state']),(c223,both)); assert both['payload']['nodes']==c223['payload']['nodes'] and both['payload']['rng_state']==c223['payload']['rng_state'];common=[k for k in x if k in y and x[k]!=y[k]];diff_fields=[dict(field=k,kind=type(x[k]).__name__,control_len=len(x[k]) if isinstance(x[k],(list,dict)) else None,restored_len=len(y[k]) if isinstance(y[k],(list,dict)) else None) for k in common]
    for k in common:contrasts.append([k,type(x[k]).__name__,len(x[k]) if isinstance(x[k],(list,dict)) else '',len(y[k]) if isinstance(y[k],(list,dict)) else ''])
    for k in sorted(set(y)-set(x)):contrasts.append([k,'additional field','',len(y[k])])
    assert [results[a]['births'] for a in ('keep','parent','child','both')]==[2,2,2,3];assert results['both']['exact_births']==3 and results['both']['node_diff_ticks']==150 and results['both']['last_diff']==18581 and results['both']['endpoint_rows_equal'];assert x['relation_builders']!=y['relation_builders']
    write('arm_summary225.csv',['arm','births','exact_births','allocations','max_new_generation','changed_child_program','changed_self_program','node_diff_ticks','node_equal_ticks','first_diff','last_diff','endpoint_rows_equal','new_compositions'],summary)
    write('births225.csv',['arm','tick','parent','child','generation','program','exact_match','program_cell_diff_same_pair'],births)
    write('matrix225.csv',['arm','uid','addr','control','actual'],mat);write('suffix_event_parity225.csv',['arm','class','control_count','actual_count','equal'],parity)
    write('state_difference225.csv',['field','kind','control_len','restored_len'],contrasts);write('segments225.csv',['arm','segment','start','end','steps','checkpoint'],segments);write('edits225.csv',['uid','addr','old','new'],[[z[k] for k in ('uid','addr','old','new')] for z in diffs])
    data=dict(input_head=proto['input_head'],pre_registration='b28964be7a4d124d8ca75cfd0fd06f06debec9e5',scope='matched same §224 physics, three material-only arms, §200 reference and §224 keep reused; no candidate change',new_ticks=11100,attempt_done=22200,complete_segments=6,results=results,checkpoint20480=dict(nodes_equal=True,rng_equal=True,control=c223['sha256'],restored=both['sha256'],common_differing_fields=diff_fields,control_builder=repr(x['relation_builders']),restored_builder=repr(y['relation_builders']),extra=sorted(set(y)-set(x))),birth_interaction=results['both']['births']-results['parent']['births']-results['child']['births']+results['keep']['births'],exact_birth_interaction=results['both']['exact_births']-results['parent']['exact_births']-results['child']['exact_births']+results['keep']['exact_births'])
    (T/'verified225.json').write_text(json.dumps(data,indent=2,sort_keys=True)+'\n');print(json.dumps(data,sort_keys=True),flush=True)
if __name__=='__main__':verify()
