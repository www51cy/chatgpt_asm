"""D R11 independent structural checks on prior authenticated R10 sidecars.
No native machine call or new natural history. Run from prior D workspace root.
"""
import collections, gzip, hashlib, json, pathlib
W=pathlib.Path('.')
A=W/'audit_r10'
def sha(b):return hashlib.sha256(b).hexdigest()
raw=gzip.decompress((A/'d_r10_mechanism_result.json.gz').read_bytes())
assert sha(raw)=='614060757af2b4e32ad02e02d3601210a1fca33c7f3f40f3d92ac0848839312c'
d=json.loads(raw)
g=json.loads((A/'d_r10_guard_probe_result.json').read_bytes())
assert sha((A/'d_r10_guard_probe_result.json').read_bytes())=='e0ef9a82984a91239b94db18effc624bf0656d9c316504d92d5333b176bbab71'
assert not d['native_calls'] and not g['native_calls']
pairs=d['pairs'];ts=[(p['fixture'],p['branch'],i) for p in pairs for i in p['timeline']]
assert len(pairs)==18 and len(ts)==108 and all(i['child_status']==[1,1,1] for _,_,i in ts)
seals=collections.Counter(b for _,b,i in ts for s in i['seal_failed'])
writers=collections.Counter(); changes=set(); changed_targets=set();failed=collections.Counter();postchange=0;windows={}
for t in d['targets']:
 f=t['fixture'];k=tuple(t['key'])
 for b,z in t['branches'].items():
  for w in z['writers']:
   writers[b,'total']+=1
   writers[b,'visible' if w['R0_effective_origin_in_fixture'] is not None else 'unknown']+=1
   if w['pre']!=w['post']:
    assert w['changed'];changes.add((f,b,k,w['step']));changed_targets.add((f,b,k))
  failed[b]+=len(z['failed_attempt_GET'])
  postchange+=sum(x['prior_effective_target_write'] for x in z['failed_attempt_GET'])
  for w in z['windows']:
   if w['step']==f+3:
    ident=(f,b,w['word_start']);v=tuple(w['word'])
    assert ident not in windows or windows[ident]==v
    windows[ident]=v
opnames={0:'ALLOC',1:'READ',2:'WRITE',3:'P0_CONTROL',4:'SEAL',5:'HALT',6:'LOAD',7:'UNSUPPORTED',8:'UNSUPPORTED'}
complete=[{'fixture':f,'branch':b,'word_start':a,'word':v,'op':3*v[0]+v[1],'arg':3*v[2]+v[3],'frozen_decode':opnames[3*v[0]+v[1]]} for (f,b,a),v in sorted(windows.items()) if 3 not in v]
new=[x for x in complete if x['branch']=='C' and 3 in windows[x['fixture'],'F',x['word_start']]]
assert len(new)==1 and new[0]['frozen_decode']=='ALLOC'
# Guard prefix occupancy-invariance vs value-sensitive hash/token.
paths=[tuple(tuple(k) for k,v in c['consumed']) for c in g['cases']]
vals=[tuple(v for k,v in c['consumed']) for c in g['cases']]
assert paths[0]==paths[1]==paths[2]!=paths[3] and len(set(vals[:3]))==3 and not any(c['offered'] for c in g['cases'])
assert len(changes)==16 and len(changed_targets)==13 and sum(writers[b,'total'] for b in ('F','C'))==40 and postchange==7
# Frozen decode is a syntax classification, not execution or a candidate semantics.
out={'audited_commit':'6fbcd5b7e642907989f5d774ef8b374a23e61f3d','source':'prior D authenticated R10 sidecars; no new transition','branch_steps':len(ts),'all_pre_prerel_post_S1':True,'seals':dict(seals),'writers':{b:{k:writers[b,k] for k in ('total','visible','unknown')} for b in ('F','C')},'effective_change_key_steps':len(changes),'changed_targets':dict(collections.Counter(b for _,b,_ in changed_targets)),'guard_target_reads':dict(failed),'guard_target_reads_after_change':postchange,'target_word_windows_t3':len(windows),'complete_target_word_windows':complete,'new_candidate_complete_window':new,'guard_distinct_filled_value_payloads':len(set(vals[:3])),'guard_distinct_filled_value_paths':len(set(paths[:3])),'guard_offered':sum(c['offered'] for c in g['cases']),'native_calls':[]}
print(json.dumps(out,ensure_ascii=False,indent=2,sort_keys=True))
