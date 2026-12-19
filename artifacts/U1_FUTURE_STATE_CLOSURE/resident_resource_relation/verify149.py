"""Zero-step verification of resident relation, original reference and actual transfers."""
import collections,csv,gzip,hashlib,json
from pathlib import Path
import run149 as q
from asm_core.state import unpack,flat,candidate_step
from engineering.candidates.u1_resource_succession import demand_triplet
P=Path(__file__).resolve().parent
EXPECTED={'attempts.jsonl':'2c6c48a8e582a220013046d356c7bb49dcc309215dc6bd1e03f3c3d64132fe4b','end.json':'ac89ef132b10db29b518a3990457d8c2a0e4599c8adc9d42a46b743717b21d14','events.json.gz':'6cbcb0875f1fd546881545bcedc82319ac81fe14cc338f3ca46c53a68f5ad652','start.json':'2606d045890fe24e0f2393f8df93aa43af5da18744b713d0872315b7efb67e5b','states.jsonl.gz':'bb83f68b2b0b0f741c6ec9a32c283c4dcf579f1e1cf4e3150c562cef7e073864'}

def H(p):return hashlib.sha256(p.read_bytes()).hexdigest()
def load(p):
    with gzip.open(p/'states.jsonl.gz','rt') as h:s=dict(map(json.loads,h))
    with gzip.open(p/'events.json.gz','rt') as h:e=json.load(h)
    assert list(s)==list(range(q.CUT+1,q.END+1))
    with (p/'attempts.jsonl').open() as h:
        for t in s:assert json.loads(next(h))==['attempt',t] and json.loads(next(h))==['done',t]
        assert not h.read()
    return s,e

def node(s,t,u):return next(n for n in s[t] if n[0]==u)
def main():
    for name,h in EXPECTED.items():assert H(q.SOURCE/name)==h,name
    for line in (q.OUT/'SHA256SUMS').read_text().splitlines():
        h,name=line.split();assert H(q.OUT/name)==h,name
    a,e=load(q.SOURCE);b,f=load(q.OUT)
    assert e['events']==f['events'] and e['organization_events']==f['organization_events'] and e['copy_checks']==f['copy_checks']
    for t in a:
        assert [n[0] for n in a[t]]==[n[0] for n in b[t]] and len(b[t])<=3
        assert all(x[:3]+[x[4],x[5],x[9]]==y[:3]+[y[4],y[5],y[9]] for x,y in zip(a[t],b[t]))
        assert [n for n in a[t] if n[0]!=5]==[n for n in b[t] if n[0]!=5]
    grant,*transfers,release=f['reuse_events']
    assert (grant['kind'],grant['tick'],grant['source'],grant['partner'],grant['parent'],grant['occupancy'])==('grant',25800,9,5,8,3)
    assert release==dict(tick=26017,kind='release',source=9,partner=5) and node(b,26017,9)[10]
    assert len(transfers)==57 and all(x['kind']=='transfer' for x in transfers)
    soft={(x['tick'],x['uid'],x['pc']) for x in f['soft_events']}
    assert demand_triplet(grant['demand'],soft,grant['refusal'],grant['reg_source'])==0 and all(x in f['trace'] and x in e['trace'] for x in grant['demand'])
    assert grant['partner_last'] in f['trace'] and grant['partner_last'] in e['trace'] and (25800,5,6) in soft and ['RECLAIM',23854,6] in f['events']
    assert [n[0] for n in b[25800]]==[5,8,9] and node(b,25800,5)[1]==4 and node(b,25800,5)[9]==6
    assert node(b,25800,9)[1]==8 and node(b,25800,8)[9]==9
    cp=q.r.read_checkpoint(q.OUT/'start.json'); fields=dict(cp['payload']['pool_state']['items']);tape=fields['_input_tape']
    assert fields['capacity']==3 and fields['scheduler']==dict(q.r.read_checkpoint(q.SOURCE/'start.json')['payload']['pool_state']['items'])['scheduler']
    rows=[];by_tick={x['tick']:x for x in transfers};assert len(by_tick)==len(transfers)
    # UID5's incoming native genealogy is absent. Verify complete receiver material recurrence
    # on both arms: existing content update, committed gate write, then optional transfer.
    for s,ev,lookup in [(a,e,{}),(b,f,by_tick)]:
        assert not any(x['uid']!=5 and x['op']==2 and x['arg']==0 and x['child']==5 and x['tick']>25800 for x in ev['trace'])
        assert not any(x['writer']==5 and x['tick']>25800 for x in ev['selfwrites_all'])
        for key in ('joint_events','composition_events','active_reentry_events','content_bootstrap_events','source_continuation_events'):
            assert not any(x.get('tick',0)>25800 for x in ev[key]),key
        assert not any(x[0]>25800 for x in ev['rule_carries'])
        gates=collections.defaultdict(list)
        for z in ev['generic_writes']:
            if z['uid']==5 and z['tick']>25800:gates[z['tick']].append(z)
        for t in range(25801,q.END+1):
            prev=node(s,t-1,5)[3];native=list(flat(candidate_step(unpack(prev[:48]),tape[t])))+prev[48:]
            for z in gates[t]:
                j=z['address'];assert native[j]==z['old'];native[j]=z['new']
            x=lookup.get(t)
            if x:
                j=x['address'];src=x['source_trace'];cons=x['consumer_trace'];receipt=x['reg_source']
                assert x['source']==9 and x['partner']==5 and 25800<t<26017 and 0<=j<48
                assert native[j]==x['before'] and x['after']==cons['reg']==receipt['value']
                assert src in f['trace'] and cons in f['trace'] and src['op']==receipt['op']==6 and src['tick']==receipt['tick'] and src['pc']==receipt['pc']
                addr=src['ptr'] if src['arg']==8 else src['arg'];assert node(b,src['tick'],9)[8]==receipt['value']
                assert cons['tick']==t and cons['child']==-1 and cons['arg']==0 and cons['op']==2 and cons['ptr']==j and (t,9,cons['pc']) in soft
                assert not any(z['writer']==9 and z['tick']==t for z in f['copy_checks'])
                native[j]=x['after'];rows.append(dict(tick=t,source=9,partner=5,address=j,before=x['before'],after=x['after'],source_tick=src['tick'],source_op=src['op'],source_address=addr,same_address=addr==j,changed=x['before']!=x['after']))
            assert native==node(s,t,5)[3],('receiver recurrence',t)
    assert len(rows)==57 and sum(z['changed'] for z in rows)==39 and sum(z['same_address'] for z in rows)==8
    assert set(z['address'] for z in rows)==set(range(18))
    diff=[t for t in a if a[t]!=b[t]];assert diff==list(range(25808,q.END+1))
    assert [j for j in range(92) if node(a,25808,5)[3][j]!=node(b,25808,5)[3][j]]==[0]
    assert node(a,25808,5)[3][0]==2 and node(b,25808,5)[3][0]==0
    first_reg=next(t for t in diff if node(a,t,5)[8]!=node(b,t,5)[8]);assert first_reg==25816
    first_program=next(t for t in diff if node(a,t,5)[3][48:]!=node(b,t,5)[3][48:]);assert first_program==25834
    first_pc=next(t for t in diff if node(a,t,5)[6]!=node(b,t,5)[6]);assert first_pc==25958
    orig,new=({z['tick']:z for z in w['trace'] if z['uid']==5 and z['tick']>25800} for w in (e,f))
    first_trace=next(t for t in sorted(orig.keys()|new.keys()) if orig.get(t)!=new.get(t));assert first_trace==25817
    first_op=next(t for t in sorted(orig.keys()&new.keys()) if tuple(orig[t][k] for k in ('pc','op','arg'))!=tuple(new[t][k] for k in ('pc','op','arg')));assert first_op==25959
    assert orig[first_trace]['op']==new[first_trace]['op']==2 and (orig[first_trace]['reg'],new[first_trace]['reg'])==(2,0)
    assert [z for z in e['trace'] if z['uid']==8 and z['tick']>25800]==[z for z in f['trace'] if z['uid']==8 and z['tick']>25800]
    assert len([z for z in f['trace'] if z['uid']==8 and z['tick']>25800 and z['op']==2 and z['child']==9])==2
    summary=lambda s,ev:dict(slots=sum(z['uid']==5 and z['tick']>25800 for z in ev['trace']),refusals=sum(z['uid']==5 and z['tick']>25800 for z in ev['refusal_events']),changed_gate_writes=sum(z['uid']==5 and z['tick']>25800 and z['changed'] for z in ev['generic_writes']),read_slots=sum(z['uid']==5 and z['tick']>25800 and z['op']==1 for z in ev['trace']))
    old_stats,new_stats=summary(a,e),summary(b,f)
    end=node(a,q.END,5)[3];end_new=node(b,q.END,5)[3]
    equal_ledgers=sorted(k for k in e if e[k]==f[k]);different_ledgers=sorted(set(e)-set(equal_ledgers))
    with (P/'transfers149.csv').open('w',newline='') as h:
        w=csv.DictWriter(h,fieldnames=list(rows[0]));w.writeheader();w.writerows(rows)
    result=dict(new_steps=len(b),attempt_rows=2*len(b),equal_prefix_rows=diff[0]-q.CUT-1,differing_rows=len(diff),grant=grant,release=release,transfers=len(rows),changed_transfers=sum(z['changed'] for z in rows),same_address_transfers=sum(z['same_address'] for z in rows),unique_addresses=len(set(z['address'] for z in rows)),source_ops={'6':len(rows)},receiver_recurrence_rows=2*(q.END-25800),first_diff=diff[0],first_reg_diff=first_reg,first_trace_diff=dict(tick=first_trace,original=orig[first_trace],candidate=new[first_trace]),first_program_diff=first_program,first_pc_diff=first_pc,first_opcode_trace_diff=dict(tick=first_op,original=orig[first_op],candidate=new[first_op]),end_content_diff=sum(x!=y for x,y in zip(end[:48],end_new[:48])),end_program_diff=sum(x!=y for x,y in zip(end[48:],end_new[48:])),original_receiver=old_stats,candidate_receiver=new_stats,birth_ticks=[z[1] for z in f['events'] if z[0]=='BIRTH'],native_events_equal=True,other_nodes_equal=True,lineage_equal=True,max_occupancy=max(map(len,b.values())),equal_ledgers=equal_ledgers,different_ledgers=different_ledgers,retained_parent_write_ticks=[z['tick'] for z in f['trace'] if z['uid']==8 and z['tick']>25800 and z['op']==2 and z['child']==9],new_births=0,new_allocations=0,verdict='RESIDENT_RELATION_CAUSAL_EFFECT_NOT_PRODUCTIVE_RECURSION')
    print(json.dumps(result,sort_keys=True,indent=2))
if __name__=='__main__':main()
