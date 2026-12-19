"""Zero-step verification of committed segments and separately state-confirmed interrupted segment."""
import collections as co,csv,gzip,json,sys
from pathlib import Path
from run207 import T,F,R,O,A,V,H,load,C,exact,load_end,_decode,_canonical_bytes,verify
from asm_core._bootstrap.isa import decode_code

def enc(x): return json.loads(json.dumps(x))
def write_csv(path,fields,rows):
    with path.open('w',newline='') as f:
        w=csv.writer(f,lineterminator='\n');w.writerow(fields);w.writerows(rows)
def read_states(d,a,b):
    with gzip.open(d/'states.jsonl.gz','rt') as s,gzip.open(d/'attempts.jsonl.gz','rt') as log:
        for t in range(a,b):
            tt,r=json.loads(next(s));assert tt==t and json.loads(next(log))==['attempt',t] and json.loads(next(log))==['done',t];yield t,r
        assert not s.read() and not log.read()
def main(out):
    out.mkdir(parents=True,exist_ok=True)
    spec=json.loads((T/'protocol207.json').read_text());assert verify(A)==spec['control']; assert all(H((V/k).read_bytes())==v for k,v in spec['projection'].items());assert all(H((R/k).read_bytes())==v for k,v in spec['dependencies'].items());assert H((T/'run207.py').read_bytes())==spec['runner_sha256']
    bounds=spec['bounds']; cp=load(O/'start.json.gz');assert cp['sha256']==spec['start'];exact(cp,C);prev=cp
    committed=[]
    for i in range(7):
        d=O/f'seg{i:02d}';assert _canonical_bytes(load(d/'start.json.gz'))==_canonical_bytes(prev);prev=load_end(d);assert prev['payload']['next_tick']==bounds[i+1];committed.append(prev['sha256'])
    exact(prev,C);assert prev['payload']['next_tick']==57344
    bad=O/'seg07';assert _canonical_bytes(load(bad/'start.json.gz'))==_canonical_bytes(prev);assert not (bad/'status.json').exists() and not (bad/'end.json.gz').exists() and not (bad/'events.json.gz').exists();assert not (O/'seg08').exists()
    s=_decode(prev['payload']['pool_state']); E=load(A/'events.json.gz'); births=[enc(z) for z in s['events'] if z[0]=='BIRTH']; ctrl=[z for z in E['events'] if z[0]=='BIRTH' and z[1]<57344];assert [z[:5] for z in births]==[z[:5] for z in ctrl] and len(births)==12
    bybirth={z[1]:z[3] for z in births}; u=11; bt=next(z[1] for z in births if z[3]==u);base=76; sourceword=[2,0,0,0];routes=s['generated_supplier_events'];assert len(routes)==3
    rt=[]
    for z in routes:
        t=z['tick'];p,c=z['pair'];addr=z['address'];v=z['value'];source=z['source'];origin=z['origin'];pc=z['source_pc'];word=z['word']
        assert (p,c,pc,word)==(9,11,7,sourceword) and addr not in z['protected'] and word[addr-base]==v and origin in s['selfwrites_all'] and origin['tick']<source['tick']<t
        reads=[i for i,x in enumerate(s['trace']) if (x['uid'],x['tick'],x['pc'],x['op'],x['ptr'])==(p,source['tick'],pc,source['op'],source['ptr'])]
        writes=[i for i,x in enumerate(s['trace']) if (x['uid'],x['tick'],x['op'],x['arg'],x['ptr'],x['reg'],x['child'])==(p,t,2,0,addr,v,c)]
        prov=[i for i,x in enumerate(s['provenance']) if (x['writer'],x['recipient'],x['tick'],x['ptr'],x['old'],x['new'],x['changed'])==(p,c,t,addr,z['old'],v,1)]
        checks=[i for i,x in enumerate(s['copy_checks']) if (x['writer'],x['recipient'],x['tick'],x['ptr'])==(p,c,t,addr) and x['source']==source];assert all(len(a)==1 for a in (reads,writes,prov,checks));rt.append([t,p,c,origin['tick'],source['tick'],pc,addr,z['old'],v,*(f'{k}:{a[0]}' for k,a in zip(('trace','trace','provenance','copy_checks'),(reads,writes,prov,checks)))])
    write_csv(out/'routes207.csv',['tick','parent','child','origin_tick','source_tick','pc','address','old','new','source_ref','write_ref','provenance_ref','copy_check_ref'],rt)
    first=None;last=None;first_equal=None;diff=co.Counter();field=co.Counter();regdiff=[];rows=[];birthdiff=[];first_word_change=None;first_word_equal=None;first_live={};samples={};memchanges=co.Counter();before=0
    sampleticks={32624,34219,34381,34382,34383,34384,34385,34386,35155,37105,37478,37931,44690,57343,64964,65535}
    with gzip.open(A/'states.jsonl.gz','rt') as ref:
        for i in range(8):
            for t,rr in read_states(O/f'seg{i:02d}',bounds[i],bounds[i+1]):
                tt,old=json.loads(next(ref));assert tt==t;a={r[0]:r for r in old};b={r[0]:r for r in rr};assert a.keys()==b.keys();assert len(b)<=3
                if a!=b:
                    if first is None:first=t
                    last=t
                    for uid in a:
                        if a[uid]!=b[uid]:
                            diff[uid]+=1;field.update((uid,j) for j,(x,y) in enumerate(zip(a[uid],b[uid])) if x!=y)
                elif first is not None and first_equal is None:first_equal=t
                if i==7:assert a==b
                if t in bybirth:
                    uid=bybirth[t];x,y=a[uid][3],b[uid][3];assert None not in y;changes=[j for j,(v,w) in enumerate(zip(x,y)) if v!=w];birthdiff.append([t,uid,changes]);rows.extend([t,uid,j,'content' if j<48 else 'program',v,w,int(v==w)] for j,(v,w) in enumerate(zip(x,y)))
                if t>=bt and u in b:
                    x,y=a[u][3][base:base+4],b[u][3][base:base+4];memchanges[sum(v!=w for v,w in zip(a[u][3],b[u][3]))]+=1
                    if y!=sourceword and first_word_change is None:first_word_change=(t,y)
                    if x==y and first_word_equal is None:first_word_equal=t
                    if a[u][8]!=b[u][8]:regdiff.append([t,a[u][8],b[u][8]])
                    if t in sampleticks:samples[t]=dict(control_word=x,candidate_word=y,control_pc=a[u][6],candidate_pc=b[u][6],control_reg=a[u][8],candidate_reg=b[u][8],mem_diff=sum(v!=w for v,w in zip(a[u][3],b[u][3])),phase='post_tick',evidence='committed' if i<7 else 'state_attempt_only')
                for uid,r in b.items():
                    if r[5] and uid not in first_live:first_live[uid]=t
    assert first==29138 and last==37104 and first_equal==37105 and diff=={11:7967} and first_word_change==(35155,[2,0,1,0]) and first_word_equal==37105 and len(regdiff)==4
    assert [z for z in birthdiff if z[2]]==[[32624,11,[77,78,79]]] and first_live[13]==64964
    write_csv(out/'birth_matrix207.csv',['tick','uid','address','band','control','candidate','equal'],rows)
    changes=[]
    for label,e in [('candidate',s),('control',E)]:
        trace=sorted([(f'{k}:{i}',z) for k in ('trace','flow_events') for i,z in enumerate(e[k]) if z['uid']==u and bt<z['tick']<57344],key=lambda q:q[1]['tick'])
        pc7=[(r,z) for r,z in trace if z['pc']==7];assert len(pc7)==509 and pc7[0][1]['tick']==37478 and not any(z['op']==6 and z['arg']==0 for _,z in pc7)
        rd=next((r,z) for r,z in trace if z['tick']==34382 and z['op']==1 and z['ptr']==78);assert not any(z['writer']==u and 34382<=z['tick']<=34386 for z in e['provenance'])
        selfw=[z for z in e['selfwrites_all'] if z['writer']==u and z['changed'] and z['band']=='program' and bt<z['tick']<57344];assert [z['tick'] for z in selfw]==[44690]
        assert not any(z[0] in ('ALLOC','BIRTH') and z[2]==u and bt<z[1]<57344 for z in e['events'])
        gates=[(f'generic_writes:{i}',z) for i,z in enumerate(e['generic_writes']) if z['uid']==u and z['changed'] and base<=z['address']<base+4 and bt<z['tick']<57344]
        changes.append(dict(arm=label,fetch_records=len(trace),pc7_records=len(pc7),first_pc7=pc7[0],pc7_load0_records=0,read_material=rd,first_word_gate=gates[0],selfwrites=selfw,child_allocations=0))
    assert changes[0]['first_word_gate'][1]['tick']==35155
    write_csv(out/'recipient_matrix207.csv',['tick','evidence','control_word','candidate_word','control_pc','candidate_pc','control_reg','candidate_reg','mem_diff'],([t,v['evidence'],''.join(map(str,v['control_word'])),''.join(map(str,v['candidate_word'])),v['control_pc'],v['candidate_pc'],v['control_reg'],v['candidate_reg'],v['mem_diff']] for t,v in sorted(samples.items())))
    result=dict(input=spec['input_head'],budget=68488,committed_ticks=57344,state_attempt_ticks=65536,committed_segments=7,state_only_segment=[57344,65536],missing_budget=68488-57344,missing_state_attempts=68488-65536,committed_end=prev['sha256'],committed_checkpoints=committed,complete_native_births=len(births),complete_equal_birth_records=sum(a==b for a,b in zip(births,ctrl)),birth_identities_equal=True,first_live_state=first_live,birth_memory_differences=birthdiff,first_node_difference=first,last_node_difference=last,node_rows_rejoined=first_equal,diff_node_rows=dict(diff),diff_fields={f'{a}:{b}':v for (a,b),v in field.items()},reg_diff=regdiff,first_word_change=first_word_change,first_word_equality=first_word_equal,recipient=changes,actual_native_routes=len(rt),source_profiles=spec['mro'],verdict='INTERRUPTED; MATERIAL COEXISTENCE REPRODUCED; DIRECT FUNCTIONAL INHERITANCE NEGATIVE WITHIN CONFIRMED NATIVE PREFIX',boundary='node equality is not full future-effective-state equality; actual data READ changes reg temporarily; no direct inherited LOAD0 execution before its overwrite; state-only tail not native event/complete checkpoint evidence; no retry or extension')
    (out/'verified207.json').write_text(json.dumps(result,sort_keys=True,indent=2)+'\n');print(json.dumps({k:v for k,v in result.items() if k not in ('source_profiles','recipient','committed_checkpoints','birth_memory_differences')},sort_keys=True),flush=True)
if __name__=='__main__':main(Path(sys.argv[1]) if len(sys.argv)>1 else T)
