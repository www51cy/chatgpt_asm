"""Zero-step verification of actual §199 ledger, checkpoints and matched control."""
import csv,gzip,json
from itertools import zip_longest
import run199 as x
r=x.r; T=x.T; O=x.O; A=x.A
from engineering.candidates.u1_witnessed_production_roles import production_destination
from asm_core._bootstrap.isa import decode_code

def main():
    s=r.load(T/'protocol199.json'); status=r.load(O/'status.json'); assert x.check(O)==6
    start,spec=x.prepare();assert s==spec and start==r.load(O/'start.json.gz')
    q=x.restore(r.load(O/'end.json.gz')); z=x.restore(r.load(A/'seg01/end.json.gz'))
    assert q._next_tick==z._next_tick==s['end_exclusive']
    e=[r.load(p/'events.json.gz') for p in (A,O)];assert set(e[0])==set(e[1])
    for pool,ev in zip((z,q),e):
        assert all(json.loads(r.enc(getattr(pool,k)))==v for k,v in ev.items())
    t=s['start']; end=s['end_exclusive']; uid,child=s['pair']; pair=s['pair']; next_pair=[child,child+1]
    first=None; first_other=None; diff=0; matrix=[]; rows_at={}; count=0; last=None
    with gzip.open(O/'states.jsonl.gz','rt') as f,gzip.open(O/'attempts.jsonl.gz','rt') as log:
        refs=(a for a in x.refs() if a[0]>=t)
        for aa,bb in zip_longest(refs,f):
            assert aa is not None and bb is not None
            tick,a=aa; tt,b=json.loads(bb);assert tick==tt==t+count
            assert json.loads(next(log))==['attempt',tick] and json.loads(next(log))==['done',tick];count+=1
            if a!=b:
                diff+=1
                if first is None:first=tick
            u,v=json.loads(r.enc(a)),json.loads(r.enc(b)); um={k[0]:k for k in u};vm={k[0]:k for k in v}
            for i,addr,_,_ in s['edits']:
                if i in um and i in vm:um[i][3][addr]=vm[i][3][addr]
            if u!=v and first_other is None:first_other=tick
            if tick in (t,65134,65135,65598,65719,66769,end-1):
                rows_at[tick]=[a,b]; am={k[0]:k for k in a};bm={k[0]:k for k in b}
                for i in sorted(am.keys()|bm.keys()):
                    for addr in range(92):matrix.append([tick,i,addr,'content' if addr<48 else 'program',am[i][3][addr] if i in am else None,bm[i][3][addr] if i in bm else None,i in am,i in bm])
            last=(a,b)
        assert not log.read()
    assert count==s['steps']==status['steps'] and first==status['first_node_difference'] and first_other==status['first_noninjected_node_difference'] and diff==status['different_node_ticks'];assert last==(r.row(z),r.row(q))
    contracts=[];handoffs=[];writes=[];sources=[];first_next=[];summaries=[];births=[];first_slot=[];arms=[]
    for ev in e:
        co,=[v for v in ev['production_role_events'] if v['kind']=='contract' and v['pair']==pair and v['tick']==t];contracts.append(co)
        h,=[v for v in ev['writer_handoff_events'] if v['kind']=='witness' and v['pair']==pair];handoffs.append(h)
        traces=[v for v in ev['trace'] if v['tick']>=t];first_slot.append(next(v for v in traces if v['uid']==uid and v['pc']==s['writer_pc'] and v['op']==2))
        ds=[v for v in ev['delivery_events'] if v['kind']=='advance' and v['pair']==pair]; later=[v for v in ev['delivery_events'] if v['kind']=='advance' and v['pair']==next_pair]
        births.append([v for v in ev['events'] if v[0]=='BIRTH']); b=next(v for v in births[-1] if v[3]==child)
        idx=next(i for i,v in enumerate(ds) if v['tick']==first_other); d=ds[idx];sources.append(ds[idx-1]);writes.append(d)
        hit=[v for v in traces if (v['tick'],v['uid'],v['child'],v['op'],v['arg'],v['ptr'],v['reg'])==(d['tick'],uid,child,2,0,d['address'],d['source']['value'])];assert len(hit)==1
        br,=[v for v in ev['production_role_events'] if v['kind']=='birth' and v['pair']==pair];grant,=[v for v in ev['delivery_events'] if v['kind']=='grant' and v['uid']==child];
        flows=[v for v in ev['flow_events'] if v['uid']==child]; native=[v for v in traces if v['uid']==child]; first_next.append(min(flows+native,key=lambda v:v['tick']))
        alloc=[v for v in ev['events'] if v[0]=='ALLOC' and v[2]==child];
        arms.append(ds)
        summaries.append(dict(birth=b,deliveries=len(ds),distinct_addresses=len({v['address'] for v in ds}),matching_role_cells=len(br['matching_cells']),grant=grant,next_alloc=alloc,next_deliveries=len(later),next_births=[v for v in births[-1] if v[2:4]==next_pair],native_alloc_attempts=sum(v['op']==0 for v in native),handoff=[v for v in ev['native_handoff_events'] if v['uid']==child],first_execution=first_next[-1],write=hit[0]))
    assert births[0][:-1]==births[1][:-1];assert len(births[0])==len(births[1])==14
    assert first_slot[0]==first_slot[1] and first_slot[0]['arg']==0;assert contracts[0]['roles']==contracts[1]['roles'] and contracts[0]['tick']==contracts[1]['tick']
    assert [(i,v,w) for (i,v),(j,w) in zip(contracts[0]['cells'],contracts[1]['cells']) if v!=w]==[(i,v,w) for _,i,v,w in s['edits']]
    assert sources[0]==sources[1] and writes[0]['source']==writes[1]['source'];assert arms[0][:arms[0].index(writes[0])]==arms[1][:arms[1].index(writes[1])]
    mem=[next(v[3] for v in arm if v[0]==child) for arm in rows_at[first_other-1]];assert mem[0]==mem[1]
    pred=[production_destination(m,sources[i]['target'],d['stride'],d['source']['value'],contracts[i]['cells']) for i,(m,d) in enumerate(zip(mem,writes))];assert pred==[d['address'] for d in writes]
    # The preceding post-tick rows reconstruct the address rule; they are not a full pre-slot checkpoint.
    changed=[i+48 for i,(a,b) in enumerate(zip(births[0][-1][5],births[1][-1][5])) if a!=b]
    result=dict(steps=count,attempt_done_rows=count*2,first_node_difference=first,first_noninjected_node_difference=first_other,different_node_ticks=diff,control_prefix_ledgers=len(s['matched_ledger_prefixes']),initial_normalized_write=first_slot[0],contracts=contracts,writer_handoffs=handoffs,previous_delivery=sources[0],first_different_delivery=writes,address_rule_reconstruction=pred,first_changed_birth_program_addresses=changed,full_prior_births_equal=len(births[0])-1,control=summaries[0],replacement=summaries[1],matrix_rows=len(matrix),terminal_checkpoints=[r.load(A/'seg01/end.json.gz')['sha256'],status['end']],verified_raw=17,peak_slots=status['peak_slots'],peak_resident=status['peak_resident'])
    with (T/'matrix199.csv').open('w',newline='') as f:
        w=csv.writer(f,lineterminator='\n');w.writerow(['tick','uid','address','band','control','replacement','control_present','replacement_present']);w.writerows(matrix)
    with (T/'chain199.csv').open('w',newline='') as f:
        w=csv.writer(f,lineterminator='\n');w.writerow(['kind','control','replacement']);
        for name,a,b in [('writer_raw_word',s['old_word'],s['new_word']),('contract',contracts[0],contracts[1]),('first_normalized_write',first_slot[0],first_slot[1]),('first_different_delivery',writes[0],writes[1]),('birth',summaries[0]['birth'],summaries[1]['birth']),('first_execution',first_next[0],first_next[1]),('grant',summaries[0]['grant'],summaries[1]['grant']),('next_alloc',summaries[0]['next_alloc'],summaries[1]['next_alloc']),('next_deliveries',summaries[0]['next_deliveries'],summaries[1]['next_deliveries'])]:w.writerow([name,r.enc(a),r.enc(b)])
    r.write(T/'verified199.json',result);print(r.enc(result),flush=True)
if __name__=='__main__':main()
