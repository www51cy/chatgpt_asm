"""§162: source-fixed address factorization of the actual §161 transaction.
No machine construction, step, or counterfactual source generation.
"""
import csv, gzip, hashlib, json
from collections import Counter
from math import gcd
from pathlib import Path
from asm_core._bootstrap.isa import decode_instruction
from engineering.candidates.u1_effective_source_inheritance import effective_source_address
from engineering.candidates.u1_witnessed_writer_handoff import handoff_destination
P = Path(__file__).resolve().parent
A = P.parent/'integrated_opening'/'run161'/'opening'
N = 92
H = lambda b: hashlib.sha256(b).hexdigest()

def replay(values, native_ptrs, stride, first, base, word, mode):
    mem = [None]*N; cursor = first; rows = []
    for i, (v, native) in enumerate(zip(values, native_ptrs, strict=True)):
        d = native if mode=='native' else cursor if mode=='stride' or i==0 else handoff_destination(mem,cursor,stride,v,base,word)
        assert d is not None and 0<=d<N
        before = mem[d]; mem[d] = v; cursor = (d+stride)%N
        rows.append((d,before,sum(x is not None for x in mem[:48]),sum(x is not None for x in mem[48:])))
    return mem,rows

def run():
    # Verify input raw identity before consuming it.
    expected = {'events.json.gz':'219a3c938963b828b8303385200e7a5219c0b8e9c92f76e0c182cb9eee73764e',
                'states.jsonl.gz':'01e3c2de72d380f470f266be84f753f8f13c8dba62029ca80a6173594bbd3236'}
    for k,h in expected.items(): assert H((A/k).read_bytes())==h,k
    e=json.loads(gzip.decompress((A/'events.json.gz').read_bytes()))
    with gzip.open(A/'states.jsonl.gz','rt') as f: states=dict(map(json.loads,f))
    grants=[x for x in e['delivery_events'] if x['kind']=='grant']; assert len(grants)==2
    old,new=grants; uid=old['uid']; child=new['uid']; pair=[uid,child]
    assert new['producer']==uid
    for g in grants:
        last={x['ptr']:x for x in e['copy_checks'] if x['writer']==g['producer'] and x['recipient']==g['uid'] and x['tick']<=g['tick'] and x['ptr']>=48}
        assert len(last)==44
        eligible=[]
        for dst,x in last.items():
            src=effective_source_address(x,e['trace'])
            if src is not None and gcd((dst-src)%N,N)==1: eligible.append((x['tick'],dst,src,(dst-src)%N))
        assert max(eligible)==(g['relation_tick'],g['destination'],g['source'],g['stride'])
    a=[x for x in e['delivery_events'] if x['kind']=='advance' and x['pair']==pair]
    c=[x for x in e['cursor_scope_events'] if x['pair']==pair]
    witness,=[x for x in e['writer_handoff_events'] if x['kind']=='witness' and x['pair']==pair]
    base=witness['base']; word=witness['word']; stride=old['stride']; first=a[0]['address']
    assert len(a)==len(c)==N and gcd(stride,N)==1 and first not in range(base,base+len(word))
    assert witness['tick']==a[0]['tick']
    alloc,=[x for x in e['events'] if x[0]=='ALLOC' and x[2:4]==pair]
    birth,=[x for x in e['events'] if x[0]=='BIRTH' and x[2:4]==pair]
    node=lambda t,u: next(n for n in states[t] if n[0]==u)
    assert node(alloc[1],child)[3]==[None]*N
    actual=node(birth[1],child)[3]
    trace=[x for x in e['trace'] if x['uid']==uid]; writes=[x for x in trace if x['op']==2 and x['arg']==0 and x['child']==child]
    assert len(writes)==N
    values=[]; native=[]
    for x,y,z in zip(a,c,writes,strict=True):
        assert (x['tick'],x['address'],x['target'])==(y['tick'],y['address'],y['next_delivery_ptr'])
        assert x['stride']==stride and x['target']==(x['address']+stride)%N
        assert (x['tick'],x['address'],x['source']['value'])==(z['tick'],z['ptr'],z['reg'])
        i=trace.index(z); r=[q for q in trace[:i] if q['op'] in (1,6)][-1]; src=x['source']
        assert (r['tick'],r['pc'],r['op'],r['ptr'])==(src['tick'],src['pc'],src['op'],src['ptr'])
        assert node(x['tick'],child)[3][x['address']]==src['value']
        values.append(src['value']); native.append(y['native_ptr'])
    assert len(set(x['tick'] for x in a))==N
    arms={k:replay(values,native,stride,first,base,word,k) for k in ('native','stride','joint')}
    joint,rows=arms['joint']; m=[None]*N
    for x,v,row in zip(a,values,rows,strict=True):
        assert row[0]==x['address'] and row[1] is None
        m[row[0]]=v; assert node(x['tick'],child)[3]==m
    assert joint==actual and joint[base:base+len(word)]==word
    results={}
    for k,(m,rr) in arms.items():
        pcs=[i for i in range(11) if None not in m[48+4*i:52+4*i] and decode_instruction(m,i)[0]==2 and decode_instruction(m,i)[1]%2==0]
        results[k]=dict(unique_addresses=len({r[0] for r in rr}),content_filled=rr[-1][2],program_filled=rr[-1][3],writer_word=m[base:base+len(word)],child_write_pcs=pcs,birth_matrix_matches=sum(v==w for v,w in zip(m,actual)))
    assert results['native']['unique_addresses']==8 and results['stride']['unique_addresses']==92
    assert results['stride']['child_write_pcs']==[] and results['joint']['child_write_pcs']==[witness['writer_pc']]
    required=Counter(word); remaining=Counter(values[1:]); assert all(remaining[v]>=n for v,n in required.items())
    # Sufficient condition regression: same multiset, several exact permutations of
    # suffix supplies, including all reserved-value obligations delayed to the end.
    tail=list(word); rest=list(values[1:]);
    for v in tail: rest.remove(v)
    orders=[values,values[:1]+list(reversed(values[1:])),values[:1]+sorted(values[1:]),values[:1]+sorted(values[1:],reverse=True),values[:1]+rest+tail]
    for seq in orders:
        mm,rr=replay(seq,native,stride,first,base,word,'joint')
        assert len({x[0] for x in rr})==N and None not in mm and mm[base:base+len(word)]==word
    bad=[values[0]]+[1]*(N-1); mm,_=replay(bad,native,stride,first,base,word,'joint'); assert mm[base:base+len(word)]!=word and None in mm
    with (P/'relation162.csv').open('w',newline='') as f:
        w=csv.writer(f,lineterminator='\n');w.writerow(['tick','source_tick','value','native_ptr','stride_only_address','joint_address','joint_content_filled','joint_program_filled'])
        for i,x in enumerate(a): w.writerow([x['tick'],x['source']['tick'],values[i],native[i],arms['stride'][1][i][0],rows[i][0],rows[i][2],rows[i][3]])
    with (P/'matrix162.csv').open('w',newline='') as f:
        w=csv.writer(f,lineterminator='\n'); w.writerow(['case']+[f'cell_{i}' for i in range(N)]);w.writerow(['actual_birth']+actual)
        for k,(m,_) in arms.items(): w.writerow([k]+m)
    out=dict(machine_steps=0,source_fixed=True,old_grant=old,new_grant=new,allocation_tick=alloc[1],birth_tick=birth[1],witness=witness,actual_writes=N,actual_tick_end_matrices=N,arms=results,remaining_values=dict(sorted(remaining.items())),required=dict(sorted(required.items())),permutation_tests=len(orders),insufficient_value_negative=True,independent_writer_only_arm='not admissible: _scope requires delivery_stride and witness requires first advance',boundary='conditional address/material factorization; supply, execution, allocation and seal held factual, not a dynamic causal ablation')
    (P/'evidence162.json').write_text(json.dumps(out,sort_keys=True,indent=2)+'\n');print(json.dumps(out,sort_keys=True))
if __name__=='__main__': run()
