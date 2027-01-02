"""Independent full-trajectory comparison; no candidate advance, preserves factual original."""
import collections as C,gzip,hashlib,json,sys
from pathlib import Path
import verify_natural_once as v
HERE=Path(__file__).resolve().parent;F=HERE/'natural_continue_03';A=HERE/'causal_g12_04';START=202740;END=205464
def load(p):return json.loads(p.read_text())
def sha(b):return hashlib.sha256(b).hexdigest()
def canon(x):return v.canon(x)
def hid(j,b):return (j,b['epoch'])
def field(c,b,f):return v.val(b['trits'][f*c['width']:(f+1)*c['width']])
def read(folder,cut,start):
    r=load(folder/'result.json');s=start;out=[];h=hashlib.sha256();c=load(F/'start.json')['payload']['config']
    for seg in r['segments']:
        if seg['first_tick']+seg['count']<cut:continue
        fp=folder/seg['file'];assert v.sha_file(fp)==seg['gzip_sha256']
        lh=hashlib.sha256();n=0
        for line in gzip.open(fp,'rb'):
            lh.update(line);n+=1;z=json.loads(line)
            if z['tick']+1==cut:assert z['after']==s and z['after_sha']==v.checkpoint_sha(c,s)
            if z['tick']<cut:continue
            assert z['tick']==s['tick']
            v.verify(dict(z,config=c,before=s));out.append(dict(z,before=s));h.update(line);s=z['after']
        assert n==seg['count'] and lh.hexdigest()==seg['logical_sha256']
        if seg['first_tick']+seg['count']>cut:assert v.checkpoint_sha(c,s)==seg['end_checkpoint_sha256']
    assert v.checkpoint_sha(c,s)==r['terminal_sha256']==v.sha_file(folder/'end.json')
    return out,h.hexdigest(),s
def effective(c,row):
    e=row['event'];pre=e['pre_rel'];post=row['after']['bodies'];groups=C.defaultdict(list)
    for q in e['accepted']:
        if q['kind']=='WRITE':groups[q['target']].append(q)
    result={}
    for addr,qs in groups.items():
        j,f=divmod(addr,40);old=field(c,pre[j],f);new=field(c,post[j],f);assert all(q['value']==new for q in qs)
        if old==new:continue
        result[(*hid(j,pre[j]),f)]=dict(target=(*hid(j,pre[j]),f),before=old,value=new,accepted=[dict(q,identity=hid(q['actor'],pre[q['actor']])) for q in qs])
    return result
def modes(qs):return 'relative_only' if all(q['raw'][0]>=235 for q in qs) else 'legacy_only' if all(q['raw'][0]<235 for q in qs) else 'mixed'
def life(row):
    e=row['event'];out=[];seen=set()
    for j,ep in e['releases']:out.append(dict(kind='RELEASE',tick=row['tick']+1,handle=[j,ep]))
    for q in e['accepted']:
        if q['kind'] not in ('ALLOC','SEAL'):continue
        k=(q['kind'],q['target'])
        if k in seen:continue
        seen.add(k);j=q['target'];b=row['after']['bodies'][j]
        item=dict(kind=q['kind'],tick=row['tick']+1,handle=hid(j,b),parent=hid(q['actor'],e['pre_rel'][q['actor']]),raw=q['raw'])
        if q['kind']=='SEAL':item['material']=v.fs(dict(width=5),b)
        out.append(item)
    return out
def summarize(rows,c,start,common_start):
    metrics=C.Counter();lifecycle=[];birth=None;child=(0,6);per_child=C.Counter();common=C.Counter();forms=C.Counter();common_forms=C.Counter();initial_postbirth=[];own_versions={};own_reads=[];own_count=0
    root=(2,7,18);root_val=field(c,start['bodies'][2],18);root_changes=[];root_read=[];first_word_use=None;watched={};pending_versions={};birth_field_versions={}
    for z in rows:
        t=z['tick']+1;e=z['event'];pre=e['pre_rel'];post=z['after']['bodies'];before=z['before']['bodies'];eff=effective(c,z)
        metrics['effective_targets']+=len(eff)
        for dst,w in eff.items():
            metrics['effective_'+modes(w['accepted'])]+=1
            if pre[dst[0]]['status']==1:
                metrics['pending_effective']+=1
                if w['before'] is None:metrics['pending_firstfill']+=1;metrics['firstfill_'+modes(w['accepted'])]+=1
                if dst[:2]==child:pending_versions[dst[2]]=dict(tick=t,**w)
        # Field version change at input/gate and actual effective write. For root, distinguish trit phase overwrites.
        for name,key0 in [('INPUT','input_changes'),('GATE','gate_changes')]:
            ch=[q for q in e[key0] if q[0]==2 and q[1]//5==18 and q[2]!=q[3]]
            if ch:root_changes.append(dict(tick=t,phase=name,changes=ch,pre_value=field(c,pre[2],18)))
        if root in eff:root_changes.append(dict(tick=t,phase='WRITE',record=eff[root]))
        # Find actual effective reads and decoded word use of the originally edited location.
        for dst,w in eff.items():
            for q in w['accepted']:
                if any(ad==98 for ad,zv in q['reads']):
                    rr=dict(tick=t,source_value=next(zv for ad,zv in q['reads'] if ad==98),target=dst,write=w['value'],reader=q)
                    if len(root_read)<30:root_read.append(rr)
                if first_word_use is None and tuple(q['identity'])==root[:2] and q['window']<=18<q['window']+5:
                    first_word_use=dict(tick=t,target=dst,write=w['value'],producer=q)
        for x in life(z):
            lifecycle.append(x)
            if tuple(x['handle'])==child and x['kind']=='SEAL':
                assert birth is None;birth=x;birth_field_versions=pending_versions.copy();own_versions={f:w['value'] for f,w in pending_versions.items()}
                # All remaining fields were filled before cut; mark separately as birth material (no claim precise prior source).
                for f,value in enumerate(x['material']):own_versions.setdefault(f,value)
        # Count only after actual completion state; same tick as seal no own live operation before birth.
        if birth and t>birth['tick']:
            for j,f,u,n in e['input_changes']+e['gate_changes']:
                if j==child[0] and u!=n:own_versions.pop(f//5,None)
            for dst,w in eff.items():
                qs=[q for q in w['accepted'] if tuple(q['identity'])==child]
                if not qs:continue
                per_child['effective_target_changes']+=1;role='self' if dst[:2]==child else 'other';per_child[role]+=1
                per_child['mode_'+modes(qs)]+=1
                if t>common_start:
                    common['effective_target_changes']+=1;common[role]+=1;common['mode_'+modes(qs)]+=1
                for q in qs:
                    sig=canon([q['word'][0],role,'relative' if q['raw'][0]>=235 else 'legacy',q['target']%40,tuple(q['reads'])])
                    # Distinct coarse actual operation/target-role shape and full actual input-output records separately.
                    coarse=canon([q['word'][0],role,'relative' if q['raw'][0]>=235 else 'legacy'])
                    forms[coarse]+=1
                    if t>common_start:common_forms[coarse]+=1
                    for ad,val in q['reads']:
                        j,f=divmod(ad,40)
                        if j==child[0] and own_versions.get(f)==val:
                            own_count+=1
                            if len(own_reads)<20:own_reads.append(dict(tick=t,field=f,value=val,target=dst,actual=w['value'],proposal=q))
                if len(initial_postbirth)<15:initial_postbirth.append(dict(tick=t,**w))
            for dst,w in eff.items():
                if dst[:2]==child:own_versions.pop(dst[2],None)
        if t in (202741,202760,202836,203034):
            watch=loop_watch(c,z,eff)
            watched[str(t)]=watch
    return dict(metrics=metrics,lifecycle=lifecycle,birth=birth,birth_field_versions=birth_field_versions,child_postbirth=per_child,
                common_window_child=common,child_shape_counts=forms,common_window_shape_counts=common_forms,first_own_outputs=initial_postbirth,
                birth_exact_version_read_occurrences=own_count,birth_exact_version_read_examples=own_reads,root_first_overwrite=root_changes[0] if root_changes else None,root_first_effective_read=root_read[0] if root_read else None,
                root_read_examples=root_read,root_first_word_use=first_word_use,watched=watched)
def loop_watch(c,z,eff):
    e=z['event'];tar=[(1,6,16),(2,7,18),(2,7,29),(0,6,19)]
    actual={str(k):dict(pre=field(c,e['pre_rel'][k[0]],k[2]),post=field(c,z['after']['bodies'][k[0]],k[2]),effective=eff.get(k)) for k in tar}
    return dict(fields=actual,accepted=[dict(q,identity=hid(q['actor'],e['pre_rel'][q['actor']])) for q in e['accepted'] if q['kind']=='WRITE' and q['target'] in (98,109,19)])
def main():
    seed=load(F/'next_causal_seed.json');c=seed['factual_checkpoint']['payload']['config'];fs=seed['factual_checkpoint']['payload']['state'];as_=seed['alternative_checkpoint']['payload']['state']
    r=load(A/'result.json');identity=load(A/'identity.json')
    assert r['run_id']=='M1R-CAUSAL-G12-04-2724' and r['attempted']==r['committed']==2724 and r['reason']=='BUDGET' and r['remaining_budget']==0 and r['natural_calls']==0
    for name,h in identity['pins']['sources'].items():assert v.sha_file(HERE.parents[4]/name)==h,name
    assert v.sha_file(A/'start.json')==seed['alternative_checkpoint_sha256'] and load(A/'start.json')==seed['alternative_checkpoint']
    f,fh,fe=read(F,START,fs);a,ah,ae=read(A,START,as_)
    assert len(f)==len(a)==2724 and fh==seed['factual_suffix_logical_sha256']
    assert v.sha_file(F/'end.json')==seed['factual_terminal_sha256']
    ar=(A/'attempts.jsonl.gz').read_bytes();ai=load(A/'attempts_identity.json')
    assert sha(ar)==ai['gzip_sha256'] and sha(gzip.decompress(ar))==ai['logical_sha256']
    receipts=[]
    for y,z in zip(f,a):
        assert y['tick']==z['tick'] and y['event']['token']==z['event']['token']
        receipts.extend([dict(phase='attempt',tick=z['tick'],token=z['event']['token'],before_sha=z['before_sha']),dict(phase='return',tick=z['tick'],status='COMMIT',after_sha=z['after_sha'])])
    assert [json.loads(l) for l in gzip.decompress(ar).splitlines()]==receipts
    assert sha(''.join(chr(z['event']['token']) for z in a).encode())==seed['fixed_token_utf8_sha256']
    f_birth=next((x for z in f for x in life(z) if x['kind']=='SEAL' and tuple(x['handle'])==(0,6)),None)
    a_birth=next((x for z in a for x in life(z) if x['kind']=='SEAL' and tuple(x['handle'])==(0,6)),None)
    assert f_birth and f_birth['tick']==seed['factual_birth_tick']
    common_start=max(f_birth['tick'],a_birth['tick']) if a_birth else END
    smf=summarize(f,c,fs,common_start);sma=summarize(a,c,as_,common_start)
    assert smf['child_postbirth']['effective_target_changes']==seed['factual_postbirth']['G12_effective_target_changes']
    metr=C.Counter();first_diff=None;first_proposal=None;first_life=None;first_root_derived=None;rejoin=[];daily=[];detail=[]
    for y,z in zip(f,a):
        t=y['tick']+1;yf=effective(c,y);za=effective(c,z)
        fy={k:(p['before'],p['value']) for k,p in yf.items()};az={k:(p['before'],p['value']) for k,p in za.items()}
        diff_keys={k for k in set(fy)|set(az) if fy.get(k)!=az.get(k)}
        changed_field_count=sum(field(c,b,i)!=field(c,b2,i) for b,b2 in zip(y['after']['bodies'],z['after']['bodies']) for i in range(40))
        changed_trits=sum(x!=q for b,b2 in zip(y['after']['bodies'],z['after']['bodies']) for x,q in zip(b['trits'],b2['trits']))
        metr['different_after_ticks']+=y['after']!=z['after'];metr['differing_effective_ticks']+=bool(diff_keys)
        metr['same_effective_target_value_before_after']+=sum(fy[k]==az[k] for k in set(fy)&set(az))
        metr['different_effective_target_records']+=len(diff_keys)
        metr['fact_only_target_changes']+=len(set(fy)-set(az));metr['alt_only_target_changes']+=len(set(az)-set(fy))
        metr['common_target_different_value']+=sum(fy[k][1]!=az[k][1] for k in set(fy)&set(az))
        if first_diff is None and diff_keys:
            first_diff=dict(tick=t,records=[dict(target=k,factual=yf.get(k),alternative=za.get(k)) for k in sorted(diff_keys)])
        if first_proposal is None and y['event']['accepted']!=z['event']['accepted']:
            first_proposal=dict(tick=t,factual=y['event']['accepted'],alternative=z['event']['accepted'])
        yl=life(y);zl=life(z)
        if first_life is None and [(x['kind'],x['handle']) for x in yl]!=[(x['kind'],x['handle']) for x in zl]:first_life=dict(tick=t,factual=yl,alternative=zl)
        if y['after']==z['after']:rejoin.append(t)
        detail.append(dict(tick=t,field_diffs=changed_field_count,trit_diffs=changed_trits,effective_targets_factual=len(yf),effective_targets_alternative=len(za),different_effective_records=len(diff_keys),same_state=y['after']==z['after'],factual_status=[b['status'] for b in y['after']['bodies']],alternative_status=[b['status'] for b in z['after']['bodies']]))
    birth_diffs=None if not a_birth else [i for i,(x,y) in enumerate(zip(f_birth['material'],a_birth['material'])) if x!=y]
    result=dict(status='FULL_MATCHED_CAUSAL_TRAJECTORY_RECONSTRUCTED',verified_factual=len(f),verified_counterfactual=len(a),counterfactual_native_calls=2724,additional_candidate_calls=0,natural_calls=0,shared_rom=True,
                factual=smf,alternative=sma,common_window_start=common_start,comparison=metr,first_effective_difference=first_diff,first_accepted_difference=first_proposal,first_lifecycle_difference=first_life,rejoined_ticks=rejoin,birth_differing_fields=birth_diffs,
                terminal=dict(factual=fe,alternative=ae,factual_sha256=seed['factual_terminal_sha256'],alternative_sha256=r['terminal_sha256'],same=fe==ae,field_differences=detail[-1]['field_diffs'],trit_differences=detail[-1]['trit_diffs']),
                boundary='Exact matched intervention, legal alternate state not a natural history. Same fixed input and physical rules, conditional causal trajectory dependence only; changed output/count/role is not proof of a unique mechanism, functional identity, or recursive accumulation.')
    (A/'comparison.json').write_text(json.dumps(result,indent=2,sort_keys=True)+'\n')
    with (A/'tick_comparison.jsonl').open('w') as o:
        for z in detail:o.write(canon(z)+'\n')
    print(json.dumps({k:x for k,x in result.items() if k not in ('factual','alternative','first_accepted_difference','first_effective_difference','terminal','rejoined_ticks')},sort_keys=True))
    for name,q in [('factual',smf),('alternative',sma)]:print(name,'birth',q['birth'],'postbirth',q['child_postbirth'],'common',q['common_window_child'],'root first overwrite',q['root_first_overwrite'],'shapes',dict(q['child_shape_counts']))
if __name__=='__main__':main()
