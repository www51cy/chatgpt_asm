"""Locate actual overwrites of tagged first-fill material before complete birth; scan only relevant natural intervals."""
import collections as C,gzip,json
from pathlib import Path
import verify_natural_once as v
import verify_continuation as a
HERE=Path(__file__).resolve().parent;OUT=HERE/'natural_continue_02'
r=a.load(OUT/'audit_result.json');x=a.load(OUT/'birth_dataflow.json');res=a.load(OUT/'result.json')
life={tuple(b['handle']):b for b in r['all_individuals']}
targets=C.defaultdict(list)
for p in x['roots']:
 for k in p['pending_firstfills']:targets[tuple(k)].append(dict(source=tuple(p['handle'])+(p['field'],),mode=p['mode'],source_birth_tick=p['birth_tick']))
assert all(life[k[:2]]['birth_tick'] is not None for k in targets)
records={k:dict(target=k,source_roots=rt,parent=life[k[:2]]['parent'],generation=life[k[:2]]['generation'],birth_tick=life[k[:2]]['birth_tick'],writes=[]) for k,rt in targets.items()}
lo=min(life[k[:2]]['allocation_tick'] for k in targets);hi=max(life[k[:2]]['birth_tick'] for k in targets)
for seg in res['segments']:
 if seg['first_tick']+seg['count']<lo or seg['first_tick']>=hi:continue
 fp=OUT/seg['file'];assert v.sha_file(fp)==seg['gzip_sha256']
 for line in gzip.open(fp,'rt'):
  z=json.loads(line);t=z['tick']+1;e=z['event'];pre=e['pre_rel'];groups=C.defaultdict(list)
  for q in e['accepted']:
   if q['kind']=='WRITE':
    j,f=divmod(q['target'],40);k=(j,pre[j]['epoch'],f)
    if k in records and pre[j]['status']==1:groups[k].append(q)
  for k,qs in groups.items():
   j,ep,f=k;old=v.val(pre[j]['trits'][f*5:f*5+5]);val=qs[0]['value']
   if old!=val:records[k]['writes'].append(dict(tick=t,before=old,value=val,producers=[dict(actor=(q['actor'],pre[q['actor']]['epoch']),raw=q['raw'],reads=q['reads']) for q in qs]))
by_birth={tuple(q['handle']):q for q in r['new_births']}
for k,q in records.items():
 w=q['writes'];assert w and w[0]['before'] is None
 final=by_birth[k[:2]]['final_birth_versions'][str(k[2])]
 assert w[-1]['value']==final['value'] and w[-1]['tick']==final['tick']+1
 q['firstfill_tick']=w[0]['tick'];q['firstfill_value']=w[0]['value'];q['first_overwrite']=w[1] if len(w)>1 else None;q['last_write']=w[-1];q['effective_writes']=len(w)
 # Compare actual value/overwrite, not assume that first overwrite necessarily destroys the propagated tag.
out=dict(status='EXACT_TAGGED_FIRSTFILL_OVERWRITE_HISTORY',records=list(records.values()),unique_target_fields=len(records),overwritten_before_birth=sum(len(q['writes'])>1 for q in records.values()),same_generation_targets=sum(all(life[tuple(x['source'][:2])]['generation']==q['generation'] for x in q['source_roots']) for q in records.values()),strict_descendant_targets=sum(any(life[tuple(x['source'][:2])]['generation']<q['generation'] for x in q['source_roots']) for q in records.values()),native_calls=0,boundary='actual target-version overwrites; local conditional dataflow source relation from birth_dataflow.json, not full trajectory intervention')
a.dump(OUT/'transfer_breaks.json',out)
print(json.dumps({k:z for k,z in out.items() if k!='records'},sort_keys=True))
for q in out['records']:
 if q['generation']==9:
  print('G9',q['target'],q['firstfill_tick'],q['firstfill_value'],'first overwrite',q['first_overwrite']['tick'],q['first_overwrite']['value'],'birth',q['last_write']['value'],'write changes',q['effective_writes'])
