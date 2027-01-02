"""Test first offspring's own inherited birth products reaching the second via actual intermediate writes.
Conservative conditional arithmetic along exact effective versions, no native transitions."""
import collections as C,gzip,hashlib,json
from pathlib import Path
import organization_trace as o
import verify_natural_once as v
from verify_causal_comparison import effective
H=Path(__file__).resolve().parent;A=H/'g16_double_exit_12';F=(1,9);S=(2,10);P=(0,8);CUT=291141;BIRTH=292091
def load(p):return json.loads(p.read_text())
def main():
 a=load(A/'audit_result.json');r=load(A/'result.json');assert a['verified_ticks']==r['committed']==7838
 c=load(A/'start.json')['payload']['config'];bb=next(x for x in a['life'] if x['kind']=='SEAL' and tuple(x['handle'])==F);assert bb['tick']==CUT
 roots={};labels={};nodes={};last={};counts=C.Counter();own=[];pending=[];birth=[];own_second=[];snapshot=[];birthkeys=set()
 for fs,vv in bb['final_versions'].items():
  f=int(fs);actual=vv['value'];alt=vv['before'];assert bb['material'][f]==actual
  if alt is None or alt==actual:continue
  d=(*F,f);key=(CUT,*d,f);roots[f]=dict(field=f,version=vv,actual=actual,alternative=alt)
  labels[d]={f:key};nodes[key]=dict(tick=CUT,target=d,actual=actual,alternative=alt,parents=[],own_first=False,has_first_own=False,accepted=[]);last[f]=CUT
 for seg in r['segments']:
  if seg['first_tick']+seg['count']<=CUT:continue
  p=A/seg['file'];assert v.sha_file(p)==seg['gzip_sha256'];h=hashlib.sha256();n=0
  for line in gzip.open(p,'rb'):
   h.update(line);n+=1;z=json.loads(line);t=z['tick']+1
   if t<=CUT:continue
   e=z['event'];pre=e['pre_rel'];post=z['after']['bodies']
   for j,f,x,y in e['input_changes']+e['gate_changes']:
    if x!=y:labels.pop(o.key(j,pre[j],f//5),None)
   for j,ep in e['releases']:
    for d in list(labels):
     if d[:2]==(j,ep):labels.pop(d,None)
   changes={};eff=effective(c,z)
   for dst,w in eff.items():
    qs=w['accepted'];ac={tuple(q['identity']) for q in qs};actual=w['value'];changes[dst]={};rd={ad for q in qs for ad,_ in q['reads']}
    candidates=C.defaultdict(dict)
    for ad in rd:
     for root,key in labels.get(o.key(ad//40,pre[ad//40],ad%40),{}).items():candidates[root][ad]=key
    for root,rds in candidates.items():
     if any(root in labels.get(o.key(q['actor'],pre[q['actor']],f),{}) for q in qs for f in range(q['window'],q['window']+5)):continue
     vals=[]
     for q in qs:
      assert o.calc(q,q['reads'])==actual
      vals.append(o.calc(q,[[ad,nodes[rds[ad]]['alternative'] if ad in rds else v0] for ad,v0 in q['reads']]))
     if len(set(vals))!=1 or vals[0]==actual:continue
     parents=sorted(set(rds.values()));first=any(key[0]==CUT and key[1:3]==F and ac=={F} for key in parents)
     has=first or any(nodes[key]['has_first_own'] for key in parents)
     k=(t,*dst,root);nodes[k]=dict(tick=t,target=dst,actual=actual,alternative=vals[0],parents=parents,own_first=first,has_first_own=has,accepted=qs)
     changes[dst][root]=k;counts['conditional_target_root_pairs']+=1
     if first:own.append(k)
     if pre[dst[0]]['status']==1 and dst[:2]==S and has:pending.append(k)
     if ac=={S} and any(key in birthkeys for key in parents):own_second.append(k)
   for d,lab in changes.items():
    if lab:labels[d]=lab
    else:labels.pop(d,None)
   for f in {f for lab in labels.values() for f in lab}:last[f]=t
   if t==291394 or t==BIRTH or t==r['last_tick']:
    snapshot.append(dict(tick=t,active_roots=sorted({f for lab in labels.values() for f in lab}),active_root_target_pairs=sum(map(len,labels.values()))))
   if t==BIRTH:
    for d,lab in labels.items():
     if d[:2]==S:
      for root,k in lab.items():
       if nodes[k]['has_first_own']:birth.append(k);birthkeys.add(k)
  assert n==seg['count'] and h.hexdigest()==seg['logical_sha256']
 # retain exact witness parent tree for all phase endpoints; no fabricated edges through changed words.
 selected=set(own+pending+birth+own_second);stack=list(selected)
 while stack:
  for p in nodes[stack.pop()]['parents']:
   if p not in selected:selected.add(p);stack.append(p)
 out=dict(status='CONDITIONAL_G17A_BIRTH_MATERIAL_TO_G17B_TEST',native_calls=0,roots=roots,counts=counts,last_alive=last,first_own=own,second_pending_with_first_own=pending,second_final_birth_with_first_own=birth,second_own_consumers=own_second,snapshots=snapshot,
  witnessed_nodes={':'.join(map(str,k)):nodes[k] for k in sorted(selected)},
  boundary='Only actual accepted words and operand addresses; matched source prewrite alternative and all other actual values fixed, conditional labels cannot pass through changed active word or phase changes. No full native alternate trajectory; no proof that an untracked route is absent.')
 (A/'g17_birth_continuity.json').write_text(json.dumps(out,indent=2,sort_keys=True)+'\n')
 print('G17a roots',len(roots),'own',len(own),'pending first-own',len(pending),'birth',len(birth),'own second',len(own_second),'snapshots',snapshot,'last',max(last.values()))
if __name__=='__main__':main()
