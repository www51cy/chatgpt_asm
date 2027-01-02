"""Natural historical exact joint-source provision and consumption baseline, no transitions.
Distinct current effective versions from distinct writer identities, not necessarily distinct mechanisms."""
import collections as C,gzip,hashlib,itertools,json
from pathlib import Path
import organization_trace as o
import verify_natural_once as v
from verify_causal_comparison import effective,life
H=Path(__file__).resolve().parent;OUT=H/'g17_continuity_causal_13'
def load(p):return json.loads(p.read_text())
def baseline(folder,begin,end,roots,scope,release,children):
 r=load(folder/'result.json');c=load(folder/'start.json')['payload']['config'];versions=dict(roots);links={};born={};direct=[];final=[];consumers=[];last=begin;life_events=[]
 for seg in r['segments']:
  if seg['first_tick']+seg['count']<=begin or seg['first_tick']>=end:continue
  p=folder/seg['file'];assert v.sha_file(p)==seg['gzip_sha256'];h=hashlib.sha256();nn=0
  for line in gzip.open(p,'rb'):
   h.update(line);nn+=1;z=json.loads(line);t=z['tick']+1
   if not begin<t<=end:continue
   assert t==last+1;last=t;e=z['event'];pre=e['pre_rel'];post=z['after']['bodies']
   for j,i,x,y in e['input_changes']+e['gate_changes']:
    if x!=y:
     d=o.key(j,pre[j],i//5);versions.pop(d,None);links.pop(d,None)
   for j,ep in e['releases']:
    for d in list(versions):
     if d[:2]==(j,ep):versions.pop(d,None);links.pop(d,None)
   eff=effective(c,z);nv={};nl={}
   for d,w in eff.items():
    qs=w['accepted'];a={tuple(q['identity']) for q in qs};nv[d]=dict(tick=t,value=w['value'],before=w['before'],writers=sorted(a));nl[d]=[]
    rd={ad for q in qs for ad,_ in q['reads']};eligible=[]
    for ad in rd:
     s=o.key(ad//40,pre[ad//40],ad%40);vv=versions.get(s)
     if not vv:continue
     assert all(ad!=x or vv['value']==y for q in qs for x,y in q['reads'])
     if pre[d[0]]['status']==1 and d[:2] in children and len(a)==1 and vv['before'] is not None and len(vv['writers'])==1:
      alt=o.common_alt(qs,ad,vv['before'],w['value'])
      if alt is not None:eligible.append((ad,s,vv,alt))
     bv=born.get(s)
     if bv and vv['tick']==bv['version']['tick'] and s[:2] in a:
      for rec in bv['links']:
       aa=o.common_alt(qs,ad,rec['alt_a'],w['value']);bb=o.common_alt(qs,ad,rec['alt_b'],w['value']);ab=o.common_alt(qs,ad,rec['alt_both'],w['value'])
       if aa is not None and bb is not None:
        consumers.append(dict(tick=t,target=d,source=s,actual=w['value'],alternative_a=aa,alternative_b=bb,alternative_both=ab,accepted=qs,link=rec))
    for (ad,s,x,aa),(bd,u,y,bb) in itertools.combinations(sorted(eligible),2):
     if x['writers']==y['writers'] or ad==bd:continue
     alt=[o.calc(q,[[k,x['before'] if k==ad else y['before'] if k==bd else val] for k,val in q['reads']]) for q in qs]
     if len(set(alt))!=1:continue
     rec=dict(tick=t,target=d,actual=w['value'],source_a=s,source_b=u,version_a=x,version_b=y,alt_a=aa,alt_b=bb,alt_both=alt[0],accepted=qs,
      writer_pair_fresh_after_release=t>release and x['tick']>release and y['tick']>release and {tuple(x['writers'][0]),tuple(y['writers'][0])}==scope)
     direct.append(rec);nl[d].append(rec)
   versions.update(nv);links.update(nl)
   for ev in life(z):
    life_events.append(ev)
    if ev['kind']!='SEAL' or tuple(ev['handle']) not in children:continue
    for i,x in enumerate(ev['material']):
     d=(*ev['handle'],i);vv=versions.get(d);assert vv and vv['value']==x
     ls=links.get(d,[])
     if ls:born[d]=dict(version=vv,links=ls);final.append(dict(tick=t,target=d,links=ls))
  assert nn==seg['count'] and h.hexdigest()==seg['logical_sha256']
 assert last==end
 return dict(scope=sorted(scope),release=release,begin=begin,end=end,lifecycle=life_events,joint_pending=direct,joint_final=final,joint_own_consumers=consumers,
  counts=dict(pending_pairs=len(direct),final_fields=len(final),own_consumers=len(consumers),fresh_pending_pairs=sum(q['writer_pair_fresh_after_release'] for q in direct),fresh_final_fields=sum(any(q['writer_pair_fresh_after_release'] for q in x['links']) for x in final),fresh_own_consumers=sum(q['link']['writer_pair_fresh_after_release'] for q in consumers)))
def main():
 f=H/'g14_parent_exit_11';a=load(f/'audit_result.json');roots={}
 for x in a['exit_all_versions']:
  q=x['version'];roots[tuple(x['target'])]=dict(tick=q['tick']+1,value=q['value'],before=q['before'],writers=[tuple(x['sole_writer'])])
 b16=baseline(f,283556,287652,roots,{(1,8),(2,9)},283556,{(0,8)})
 g=H/'g16_double_exit_12';s=load(f/'next_g16_double_contributor_turnover_seed.json');roots={}
 for w in s['exact_sole_producer_versions_alive_at_cut']:
  roots[tuple(w['target'])]=dict(tick=w['tick'],value=w['value'],before=w['before'],writers=sorted({tuple(q['identity']) for q in w['accepted']}))
 b17=baseline(g,287652,295490,roots,{(0,8),(1,9)},291394,{(1,9),(2,10)})
 out=dict(status='EXACT_DISTINCT_WRITER_TWO_OPERAND_NATURAL_BASELINES',additional_native_calls=0,G16=b16,G17=b17,
 boundary='Both source versions must be actual effective writes by different sole writer identities, different addresses, prior values available, and all accepted writes must agree locally on replacing either operand while actual words and other reads are fixed. Source provenance distinct is not proof of distinct independent mechanisms. Fresh two-writer scope requires both source writes after the specified release. Conditional alternative is not a whole-trajectory intervention.')
 (OUT/'joint_source_natural_baselines.json').write_text(json.dumps(out,indent=2,sort_keys=True)+'\n')
 print('G16',b16['counts'],'G17',b17['counts'])
if __name__=='__main__':main()
