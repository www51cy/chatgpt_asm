"""Independent reconstruction, exact convergence output and birth/consumer audit. No advance calls."""
import collections as C,gzip,hashlib,json
from pathlib import Path
import verify_natural_once as v
import verify_exit_causal as old
import organization_trace as o
from verify_causal_comparison import effective,life
H=Path(__file__).resolve().parent;F=H/'last_producer_turnover_06';A=H/'pending_factorial_08'
def load(p):return json.loads(p.read_text())
def sha(b):return hashlib.sha256(b).hexdigest()
seed=load(H/'exit_causal_07/next_pending_factorial_seed.json')
START=seed['start'];END=seed['end'];N=END-START
ARMS=('factual','root17_derived_only','root4_derived_only','both_derived')
c=seed['arms']['factual']['checkpoint']['payload']['config'];CHILD=(0,7);TARGET=(*CHILD,24)
old.START=START;old.END=END
def read(arm):
    initial=seed['arms'][arm];s=initial['checkpoint']['payload']['state'];folder=F if arm=='factual' else A/arm
    assert v.checkpoint_sha(c,s)==initial['sha256']
    r=load(folder/'result.json');out=[];dh=hashlib.sha256()
    for seg in r['segments']:
        if seg['first_tick']+seg['count']<START or seg['first_tick']>=END:continue
        fp=folder/seg['file'];assert v.sha_file(fp)==seg['gzip_sha256'];h=hashlib.sha256();n=0
        for line in gzip.open(fp,'rb'):
            h.update(line);n+=1;z=json.loads(line)
            if z['tick']+1==START:assert z['after']==s and z['after_sha']==initial['sha256']
            if not START<=z['tick']<END:continue
            assert z['tick']==s['tick'] and z['event']['status']=='COMMIT'
            v.verify(dict(z,config=c,before=s));out.append(dict(z,before=s));s=z['after'];dh.update(line)
        assert n==seg['count'] and h.hexdigest()==seg['logical_sha256']
        if START<seg['first_tick']+seg['count']<=END:assert v.checkpoint_sha(c,s)==seg['end_checkpoint_sha256']
    assert len(out)==N and s['tick']==END
    expected=seed['factual_end_sha256'] if arm=='factual' else r['terminal_sha256']
    assert v.checkpoint_sha(c,s)==expected
    assert sha(''.join(chr(z['event']['token']) for z in out).encode())==seed['tape_utf8_sha256']
    if arm=='factual':assert dh.hexdigest()==seed['factual_suffix_sha256']
    else:
        assert v.sha_file(folder/'end.json')==expected and v.sha_file(folder/'start.json')==initial['sha256']
        assert r['reason']=='BUDGET' and r['attempted']==r['committed']==r['counterfactual_calls']==N and r['natural_calls']==r['remaining_budget']==0
        raw=(folder/'attempts.jsonl.gz').read_bytes();id=load(folder/'attempts_identity.json')
        assert sha(raw)==id['gzip_sha256'] and sha(gzip.decompress(raw))==id['logical_sha256']
        receipts=[]
        for z in out:receipts.extend([dict(phase='attempt',tick=z['tick'],token=z['event']['token'],before_sha=z['before_sha']),dict(phase='return',tick=z['tick'],status='COMMIT',after_sha=z['after_sha'])])
        assert [json.loads(l) for l in gzip.decompress(raw).splitlines()]==receipts
    print(arm,'independent',N,flush=True)
    return out
def trace(rows,arm):
    first=rows[0];e=first['event'];pre=e['pre_rel'];post=first['after']['bodies']
    qs=[q for q in e['offers'] if q['kind']=='WRITE' and q['target']==24]
    assert len(qs)==1 and qs[0] in e['accepted'];q=qs[0];first_q=q
    expected=dict(seed['first_actual_proposal'],reads=[[6,seed['arms'][arm]['field6']],[25,seed['arms'][arm]['field25']]],value=seed['arms'][arm]['expected_first_output'])
    assert q==expected and pre[0]['status']==1 and pre[0]['epoch']==7 and pre[2]['epoch']==8
    p=v.fs(c,pre[0])[24];n=v.fs(c,post[0])[24];assert n==expected['value']
    # The exact first output is tagged only if this was an effective committed change.
    live=p!=n;born=None;overwrite=None;consumers=[];conditional=[];word_uses=[];other_consumers=[];direct_birth_retained=False;direct_end=False
    # A separate conservative conditional DAG with other realized first-output values, not new trajectories.
    labels={TARGET:{alt:(alt,(START+1,*TARGET,alt)) for alt in sorted({seed['arms'][a]['expected_first_output'] for a in ARMS}-{n})}} if live else {}
    nodes={lab[1]:dict(tick=START+1,target=TARGET,actual=n,alternative=alt,parents=[],proposals=[q]) for alt,lab in labels.get(TARGET,{}).items()}
    birth_nodes=set();bridges=[];own=[];counts=C.Counter();last_signal=START+1 if labels else None
    for z in rows[1:]:
        t=z['tick']+1;e=z['event'];pre=e['pre_rel'];eff=effective(c,z)
        changed=set()
        for j,f,a,b in e['input_changes']+e['gate_changes']:
            if a!=b:changed.add(o.key(j,pre[j],f//5))
        for j,ep in e['releases']:
            changed|={d for d in labels if d[:2]==(j,ep)}
            if (j,ep)==CHILD:changed.add(TARGET)
        if live and TARGET in changed:
            live=False;overwrite=dict(tick=t,phase='input_gate_or_release')
        for d in changed:labels.pop(d,None)
        updates={}
        for dst,w in eff.items():
            qs=w['accepted'];actual=w['value'];reads={ad for q in qs for ad,_ in q['reads']}
            if live and 24 in reads:
                assert all(val==n for q in qs for ad,val in q['reads'] if ad==24)
                record=dict(tick=t,target=dst,before=w['before'],actual=actual,accepted=qs)
                if born and any(tuple(q['identity'])==CHILD and any(ad==24 for ad,_ in q['reads']) for q in qs):
                    consumers.append(record)
                    alts={str(a):o.common_alt(qs,24,a,actual) for a in sorted({seed['arms'][a]['expected_first_output'] for a in ARMS}-{n})}
                    if any(a is not None for a in alts.values()):conditional.append(dict(record,alternatives=alts))
                else:other_consumers.append(record)
            if live and born and any(tuple(q['identity'])==CHILD and q['window']<=24<q['window']+5 for q in qs):word_uses.append(dict(tick=t,target=dst,value=actual,accepted=qs))
            if dst in labels:updates[dst]={}
            roots={root for ad in reads for root in labels.get(o.key(ad//40,pre[ad//40],ad%40),{})}
            for root in roots:
                changed_reads={ad:labels[o.key(ad//40,pre[ad//40],ad%40)][root] for ad in reads if root in labels.get(o.key(ad//40,pre[ad//40],ad%40),{})}
                if any(root in labels.get(o.key(q['actor'],pre[q['actor']],g),{}) for q in qs for g in range(q['window'],q['window']+5)):
                    counts['word_overlap_excluded']+=1;continue
                vals=[]
                for q in qs:
                    assert o.calc(q,q['reads'])==actual
                    vals.append(o.calc(q,[[ad,changed_reads[ad][0] if ad in changed_reads else x] for ad,x in q['reads']]))
                if len(set(vals))!=1 or vals[0]==actual:continue
                key=(t,*dst,root);assert key not in nodes
                nodes[key]=dict(tick=t,target=dst,actual=actual,alternative=vals[0],parents=sorted({lab[1] for lab in changed_reads.values()}),proposals=qs)
                updates.setdefault(dst,{})[root]=(vals[0],key);counts['conditional_target_root_pairs']+=1
                if born:
                    for ad,lab in changed_reads.items():
                        if lab[1] in birth_nodes and ad//40==0 and any(tuple(q['identity'])==CHILD and any(a==ad for a,_ in q['reads']) for q in qs):
                            own.append(dict(tick=t,target=dst,source_field=ad%40,root=root,actual=actual,alternative=vals[0],node=key))
        if live and TARGET in eff:live=False;overwrite=dict(tick=t,phase='write',record=eff[TARGET])
        for d,labels0 in updates.items():
            if labels0:labels[d]=labels0
            else:labels.pop(d,None)
        for x in life(z):
            if x['kind']=='SEAL' and tuple(x['handle'])==CHILD:
                assert born is None;born=x;direct_birth_retained=live
                if live:assert born['material'][24]==n
                for d,labs in labels.items():
                    if d[:2]!=CHILD:continue
                    for root,lab in labs.items():
                        assert nodes[lab[1]]['actual']==born['material'][d[2]]
                        birth_nodes.add(lab[1]);bridges.append(dict(field=d[2],root=root,actual=born['material'][d[2]],alternative=lab[0],node=lab[1]))
        if labels:last_signal=t
    direct_end=live
    keep=set();todo=[x['node'] for x in bridges+own]
    while todo:
        node=todo.pop()
        if node in keep:continue
        keep.add(node);todo.extend(nodes[node]['parents'])
    return dict(first=dict(tick=START+1,before=p,after=n,proposal=first_q,effective=p!=n),birth=born,direct_birth_retained=direct_birth_retained,first_overwrite=overwrite,direct_end=direct_end,own_exact_output_effective_reads=consumers,own_exact_output_conditional_reads=conditional,own_exact_output_word_uses=word_uses,other_exact_output_effective_reads=other_consumers,conditional_counts=counts,conditional_birth_bridges=bridges,conditional_birth_own_consumers=own,conditional_last_signal=last_signal,conditional_witness_dag={':'.join(map(str,node)):nodes[node] for node in sorted(keep)})
def main():
    pr=load(A/'pair_result.json');assert pr['complete'] and pr['attempted']==pr['committed']==3771 and pr['remaining_budget']==pr['fact_replay']==pr['natural_calls']==0
    data={a:read(a) for a in ARMS};traces={a:trace(data[a],a) for a in ARMS}
    b=[traces[a]['birth'] for a in ARMS];common=max(x['tick'] for x in b) if all(b) else END
    sums={a:old.summarize(data[a],common) for a in ARMS}
    comparisons={}
    for a in ARMS[1:]:
        r=data[a];f=data['factual'];m=C.Counter()
        for y,z in zip(f,r):
            assert y['tick']==z['tick'] and y['event']['token']==z['event']['token']
            fy=effective(c,y);az=effective(c,z);d={k for k in set(fy)|set(az) if fy.get(k,{}).get('before')!=az.get(k,{}).get('before') or fy.get(k,{}).get('value')!=az.get(k,{}).get('value')}
            m['different_after_ticks']+=y['after']!=z['after'];m['differing_effective_ticks']+=bool(d);m['different_effective_target_records']+=len(d)
        m['terminal_field_diffs']=sum(x!=z for aa,bb in zip(f[-1]['after']['bodies'],r[-1]['after']['bodies']) for x,z in zip(v.fs(c,aa),v.fs(c,bb)))
        comparisons[a]=dict(m,birth_field_diffs=sum(x!=y for x,y in zip(b[0]['material'],traces[a]['birth']['material'])) if b[0] and traces[a]['birth'] else None)
    def interaction(nums):return nums[3]-nums[2]-nums[1]+nums[0] if None not in nums else None
    values=[traces[a]['first']['after'] for a in ARMS];birthvalues=[x['material'][24] if x else None for x in b]
    result=dict(status='FULL_FOUR_ARM_PENDING_FACTORIAL_RECONSTRUCTED',new_native_calls=3771,factual_replay=0,verified_ticks=4*N,common_birth_window_start=common,arms=ARMS,first_values=values,first_numeric_interaction=interaction(values),birth_field24_values=birthvalues,birth_numeric_interaction=interaction(birthvalues),traces=traces,organization=sums,comparisons=comparisons,boundary='Direct actual four-arm material intervention. Conditional propagation DAG holds other actual reads and words fixed, not a separate trajectory. Neither material manipulation nor numeric interaction alone establishes independent functional mechanisms.')
    (A/'comparison.json').write_text(json.dumps(result,indent=2,sort_keys=True)+'\n')
    for a in ARMS:
        t=traces[a];s=sums[a]
        print(a,'first',t['first']['before'],t['first']['after'],'birth',t['birth']['tick'] if t['birth'] else None,'retained',t['direct_birth_retained'],'overwritten',None if t['first_overwrite'] is None else t['first_overwrite']['tick'],'own exact effective',len(t['own_exact_output_effective_reads']),'own conditional',len(t['own_exact_output_conditional_reads']),'other',len(t['other_exact_output_effective_reads']),'word',len(t['own_exact_output_word_uses']),'bridge fields',sorted({b['field'] for b in t['conditional_birth_bridges']}),'own bridge',len(t['conditional_birth_own_consumers']),'common production',s['common_window_child'],flush=True)
    print('interaction',values,interaction(values),'birth',birthvalues,interaction(birthvalues),flush=True)
if __name__=='__main__':main()
