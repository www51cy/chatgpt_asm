#!/usr/bin/env python3
"""D static read-only independent enumeration; never imports machine or runs transition."""
import json,gzip,hashlib,collections,subprocess,sys
from pathlib import Path
ROOT=Path(__file__).resolve().parents[2]
A=ROOT/'artifacts/U1H2_HISTORICAL_DIFFERENCE_ACTIVATION_TO_PRODUCTIVE_CONTRIBUTION_AND_MECHANISM_REENTRY'
C=A/'u1h2_checker.py'
assert hashlib.sha256(C.read_bytes()).hexdigest()=='aebe4b3ab5eea41f95ede146b8b0944f2cd200b7dd33f0245c88880726f03956'
raw=subprocess.check_output([sys.executable,'-I',str(C)])
assert raw==(A/'u1h2_result.json').read_bytes()
pub=json.loads(raw)
assert pub['evidence_pins']['ok']
R={v:[json.loads(l) for l in gzip.open(ROOT/f'artifacts/U1_R_{v}/world.jsonl.gz','rt')] for v in ('G0','G1')}
r=R['G1']; blocks=collections.defaultdict(list)
for i,x in enumerate(r):blocks[(x['segment'],x['profile'])].append(i)
nexts={i:j for group in blocks.values() for i,j in zip(group,group[1:])}
assert len(blocks)==40 and len(nexts)==280
for i,j in nexts.items():
 assert r[i]['after']==r[j]['before'] and r[i]['pre_rel']==r[j]['history'] and r[i]['tick']+1==r[j]['tick']
def base(x,v='G1'):return x['image']['base']['rows'] if v=='G1' else x['image']['rows']
events={};cnt=collections.Counter(); unique=collections.defaultdict(set); bad=[]
for i,x in enumerate(r):
 X,H,B=x['pre_rel'],x['history'],base(x)
 act={(a,b):(c,d) for a,b,c,d in x['activation']}
 delta={(j,k):(h,v) for (j,k),h,v in x['delta']}
 assert delta=={(j,k):(h,v) for j in range(len(X)) for k,(h,v) in enumerate(zip(H[j],X[j])) if h!=v}
 for z in x['accepted']:
  cnt['accepted']+=1
  ca,dec=act[z['actor'],z['address']]
  fields={tuple(f) for f,v in z['reads']}|{(z['actor'],0)}
  actual={tuple(f):(h,v) for f,h,v in ca}
  if not dec or not ca or actual!={f:delta[f] for f in fields & delta.keys()}:bad.append((i,z['actor'],z['address']))
  for f,v in z['writes']:
   j,k=f;assert B[j][k]==v
   typ='same' if X[j][k]==v else 'changed'
   cnt[typ]+=1;unique[typ].add((i,j,k,v))
   if 9<=k<=100 and typ=='changed':
    ev=events.setdefault((i,j,k,v),{'new_vs_H':v!=H[j][k],'writers':[]});ev['writers'].append([z['actor'],z['address']])
assert not bad
assert cnt=={'accepted':355,'same':558,'changed':309}
new={k:e for k,e in events.items() if e['new_vs_H']}
censored=[];survive=[];edges=[];rules=[]
for (i,j,k,v),e in events.items():
 if i not in nexts:
  if e['new_vs_H']:censored.append([i,j,k,v])
  continue
 y=r[nexts[i]];Y=y['pre_rel']
 if Y[j][k]!=v:continue
 if e['new_vs_H']:
  survive.append([i,j,k,v])
  for z in y['accepted']:
   if [[j,k],v] in z['reads']:
    target=[j,k] in [f for f,w in z['writes']]
    ca=next(a[2] for a in y['activation'] if a[:2]==[z['actor'],z['address']])
    edges.append({'source':[i,j,k,v],'source_tick':r[i]['tick'],'successor_tick':y['tick'],'reader':[z['actor'],z['address'],z['kind']],'target_old_read':target,'writers':e['writers'],'activation_causes':ca,'writes':z['writes']})
 if Y[j][1]==2 and (r[i]['profile']=='unified' or k>=57):
  for z in y['offered']:
   if z['actor']==j and z['address']==((k-9)//4)*4:rules.append({'source':[i,j,k,v],'source_tick':r[i]['tick'],'new_vs_H':e['new_vs_H'],'kind':z['kind'],'accepted':z in y['accepted']})
pub_edges=pub['successor_and_rule_window_analysis']['direct_successor_read_events']
assert len(pub_edges)==15 and sum(len(x['reads']) for x in pub_edges)==32
assert len(edges)==21 and len({tuple(e['source']) for e in edges})==10
non=[e for e in edges if not e['target_old_read']]
assert len(non)==7 and len({tuple(e['source']) for e in non})==2
assert len(events)==48 and len(new)==41 and len(censored)==7 and len(survive)==27
def window(v,seg):
 return [x for x in R[v] if seg in x['segment'] and x['profile']=='compat']
g0,g1=(window(v,'000000038081') for v in ('G0','G1'))
programs={tuple(q) for v,rs in [('G0',g0),('G1',g1)] for x in rs for q in (x['pre_rel'][1][57:101],base(x,v)[1][57:101])}
assert len(programs)==1
def rowtrace(v,rs):return [{'tick':x['tick'],'child_S':base(x,v)[1][1],'child_P0':base(x,v)[1][2],'child_R0':base(x,v)[1][4],'child_BORN':base(x,v)[1][101],'actor1_accepted':len([z for z in x['accepted'] if z['actor']==1])} for x in rs]
def accepted_causes(x,actor,address):
 return next(a[2] for a in x['activation'] if a[:2]==[actor,address] and a[3])
assert accepted_causes(g1[4],0,88)==[[[1,9],2,0]]
assert accepted_causes(g1[5],1,88)==[[[1,1],1,2]]
assert accepted_causes(g1[6],1,88)==[[[1,2],0,1]]
assert all(accepted_causes(g1[7],1,z['address'])==[[[1,2],1,2]] for z in g1[7]['accepted'] if z['actor']==1)
b=window('G1','000000005985')[2]
assert b['tick']==355 and accepted_causes(b,0,56)==[[[0,4],0,2],[[0,66],0,2]]
assert not any(z['actor']==0 and z['address']==80 for z in b['accepted'])
result={'reviewed_commit':'b9289dfb18c68232581b37a67d2be2910207a78f','pins':len(pub['evidence_pins']['files']),'byte_equal':True,'continuous_links':len(nexts),'counts':dict(cnt),'unique_write_events':{k:len(v) for k,v in unique.items()},'accepted_causes_exact_footprint_matches':355,'material_changed_all':len(events),'new_vs_X_H':len(new),'new_events_window_end_censored':censored,'new_events_next_pre_survive':len(survive),'new_events_next_pre_not_survive':len(new)-len(censored)-len(survive),'published_successor_rows':len(pub_edges),'published_nested_reader_refs':sum(len(x['reads']) for x in pub_edges),'distinct_read_edges':len(edges),'distinct_source_fields_with_read':10,'non_target_read_edges':len(non),'non_target_source_fields':2,'edges':edges,'all_changed_material_rule_window_edges':rules,'C_program_same_G0_G1_all_pre_and_after':True,'C_G0_trace':rowtrace('G0',g0),'C_G1_trace':rowtrace('G1',g1),'C_SEAL_cause':accepted_causes(g1[4],0,88),'C_history_reset_differences':g1[4]['history_reset']['differences'],'B_355_correct_cause':accepted_causes(b,0,56),'B_355_accepted_addresses':[z['address'] for z in b['accepted']],'B_2242_true_cause':accepted_causes(g1[1],0,48),'native_calls':0}
print(json.dumps(result,ensure_ascii=False,indent=2,sort_keys=True))
