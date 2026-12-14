"""Zero-step comparison of sealed original-opening §216 with §200 and §215."""
import csv, gzip, json
from collections import Counter
from run216 import T,F,A,O,C,Base,H,exact,load,load_end,row,_canonical_bytes,_decode,capture_checkpoint
from asm_core._bootstrap.isa import decode_code
END=32625

def states(paths):
    out={}
    for p in paths:
        for t,r in map(json.loads,gzip.open(p,'rt')):
            assert t not in out;out[t]=r
    return out

def save(name,head,rows):
    with (T/name).open('w',newline='') as f:
        w=csv.writer(f,lineterminator='\n');w.writerow(head);w.writerows(rows)

def main():
    protocol=json.loads((T/'PREREG216.json').read_text());bounds=protocol['bounds'];prev=load(O/'start.json.gz');assert prev['sha256']==protocol['start_checkpoint']
    initial=exact(load(A/'start.json.gz'),Base);initial.__class__=C;initial.product_selfwrite_events=[]
    assert _canonical_bytes(capture_checkpoint(initial,run_id=prev['payload']['run_id']))==_canonical_bytes(prev)
    seg=[];paths=[]
    for i,(a,b) in enumerate(zip(bounds,bounds[1:])):
        d=O/f'seg{i:02d}';start=load(d/'start.json.gz');assert _canonical_bytes(start)==_canonical_bytes(prev);exact(start,C);end=load_end(d);p=exact(end,C);assert p._next_tick==b
        path=d/'states.jsonl.gz';assert list(states([path]))==list(range(a,b));assert states([path])[b-1]==row(p)
        seg.append([i,a,b,start['sha256'],end['sha256']]);paths.append(path);prev=end
    cand=states(paths);assert list(cand)==list(range(END))
    base={t:r for t,r in map(json.loads,gzip.open(A/'states.jsonl.gz','rt')) if t<END};assert list(base)==list(cand)
    previous=F/'production_product_selfwrite/run215';suffix=states(sorted(previous.glob('seg*/states.jsonl.gz')));assert list(suffix)==list(range(27422,END))
    dif=Counter();exe=Counter();content=Counter();rcomp=[]
    for t,b in base.items():
        c=cand[t];bm={x[0]:x for x in b};cm={x[0]:x for x in c}
        for u in bm.keys()|cm.keys():
            v,w=bm.get(u),cm.get(u);dif[u]+=v!=w;exe[u]+=(v[4:] if v else None)!=(w[4:] if w else None);content[u]+=(v[3][:48] if v else None)!=(w[3][:48] if w else None)
        rcomp.append([t,int(b==c),int(t in suffix and c==suffix[t]) if t in suffix else '',len(b),len(c)])
    events0=load(A/'events.json.gz');events1={k:json.loads(json.dumps(v)) for k,v in vars(p).items() if isinstance(v,list)}
    old=load_end(previous/'seg02');pold=exact(old,C);old_events={k:json.loads(json.dumps(v)) for k,v in vars(pold).items() if isinstance(v,list)}
    def win(E,key):return [x for x in E[key] if 0<=(x['tick'] if isinstance(x,dict) and 'tick' in x else x[1] if key=='events' else -1)<END]
    def births(E):return [e for e in win(E,'events') if e[0]=='BIRTH']
    def changed(E):return [x for x in win(E,'provenance') if x['changed'] and not x['selfwrite']]
    def metrics(E):
        writes=[x for x in win(E,'trace') if x['op']==2 and x['arg']==0]
        return {'births':len(births(E)),'allocations':sum(x[0]=='ALLOC' for x in win(E,'events')),'native_child_write_traces':len(writes),'changed_child_program_writes':sum(x['ptr']>=48 for x in changed(E)),'changed_child_content_writes':sum(x['ptr']<48 for x in changed(E)),'changed_program_selfwrites':sum(x['ptr']>=48 and x['changed'] for x in win(E,'selfwrites_all'))}
    b0,b1=births(events0),births(events1);assert b0==b1 and len(b1)==11
    assert all(cand[t]==suffix[t] for t in suffix)
    # Full end payload except run identity: includes future-effective state and all event lists.
    a,b=prev['payload'].copy(),old['payload'].copy();a.pop('run_id');b.pop('run_id');assert a==b
    routes=events1['product_selfwrite_events'];assert routes==old_events['product_selfwrite_events']
    assert all(cand[t]==base[t] for t in range(27640));assert len(routes)==4
    matrix=[[arm,x[0],i,'content' if i<48 else 'program',v] for arm,z in [('control',base[END-1]),('candidate',cand[END-1])] for x in z for i,v in enumerate(x[3])]
    changes0,changes1=changed(events0),changed(events1)
    program_equal=[x for x in changes0 if x['ptr']>=48]==[x for x in changes1 if x['ptr']>=48]
    content_equal=[x for x in changes0 if x['ptr']<48]==[x for x in changes1 if x['ptr']<48]
    save('row_comparison216.csv',['tick','all_nodes_equal_control','equal_215_suffix','control_nodes','candidate_nodes'],rcomp)
    save('births216.csv',['tick','parent','child','generation','same_native_event','same_birth_state'],[[x[1],x[2],x[3],x[4],1,int(next(n for n in base[x[1]] if n[0]==x[3])==next(n for n in cand[x[1]] if n[0]==x[3]))] for x in b1])
    save('routes216.csv',['tick','uid','child','ptr','product_tick','native','product_value','result','word_before','word_after'],[[x['tick'],x['uid'],x['child'],x['ptr'],x['product']['tick'],x['native'],x['product']['new'],x['result'],''.join(map(str,x['word_before'])),''.join(map(str,x['word_after']))] for x in routes])
    save('matrix216.csv',['arm','uid','address','band','value'],matrix)
    save('segments216.csv',['segment','start','end','start_sha256','end_sha256'],seg)
    result={'section':216,'steps':END,'attempt_done_rows':2*END,'segments':len(seg),'complete_checkpoints_restored':2*len(seg),'ledger_classes':len(events1),'first_node_difference':next(r[0] for r in rcomp if not r[1]),'equal_control_ticks':sum(r[1] for r in rcomp),'uid_node_diff_rows':dict(dif),'uid_execution_diff_rows':dict(exe),'uid_content_diff_rows':dict(content),'equal_215_suffix_rows':sum(r[2]==1 for r in rcomp),'equal_215_complete_end_payload_except_run_id':True,'native_birth_events_equal':True,'births':[[x[1],x[2],x[3],x[4]] for x in b1],'birth_states_equal':all(next(n for n in base[x[1]] if n[0]==x[3])==next(n for n in cand[x[1]] if n[0]==x[3]) for x in b1),'changed_child_program_events_equal':program_equal,'changed_child_content_events_equal':content_equal,'compound_slots':len(routes),'metrics':{'control':metrics(events0),'candidate':metrics(events1)},'matrix_rows':len(matrix),'derived_sha256':{n:H((T/n).read_bytes()) for n in ['row_comparison216.csv','births216.csv','routes216.csv','matrix216.csv','segments216.csv']}}
    (T/'verified216.json').write_text(json.dumps(result,indent=2,sort_keys=True)+'\n');print(json.dumps(result,ensure_ascii=False))
if __name__=='__main__':main()
