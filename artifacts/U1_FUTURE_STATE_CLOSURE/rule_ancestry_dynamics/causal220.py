"""Join version-lineage observations to two earlier, distinct matched experiments.
No machine stepping. Local decode truth table is not a dynamic counterfactual.
"""
import csv, gzip, hashlib, json, sys, itertools, collections as C
from pathlib import Path
D,X,Y,O=map(Path,sys.argv[1:]);H=lambda b:hashlib.sha256(b).hexdigest()
def read(d,n):
 p=d/n
 return p.read_bytes() if p.exists() else gzip.decompress(Path(str(p)+'.gz').read_bytes())
def manifest(d):
 rows=[(h,n) for h,n in (l.split() for l in (d/'SHA256SUMS').read_text().splitlines())];
 for h,n in rows:assert H(read(d,n))==h,(d,n)
 return len(rows)
def cp(d,n):
 c=json.loads(read(d,n));assert H(json.dumps(c['payload'],sort_keys=True,separators=(',',':'),ensure_ascii=False).encode())==c['sha256'];return c['payload']
def decode(v):
 if not isinstance(v,dict):return v
 if v['__asm_type__']=='dict':return {k:decode(x) for k,x in v['items']}
 if v['__asm_type__'] in ('list','tuple'):return [decode(x) for x in v['items']]
 raise ValueError(v)
fields=['uid','parent','gen','mem','born','live','pc','ptr','reg','child','halt','fault']
def nodes(p):return sorted([[n[k] for k in fields] for n in map(decode,p['nodes'])])
def states(d,n):return [json.loads(l) for l in read(d,n).splitlines()]
def edit(c,s,uid,expected):
 assert {k:v for k,v in c.items() if k not in ('nodes','run_id')}=={k:v for k,v in s.items() if k not in ('nodes','run_id')}
 a,b=nodes(c),nodes(s);diff=[]
 for p,q in zip(a,b):
  assert p[:3]==q[:3] and p[4:]==q[4:] and len(p[3])==len(q[3])
  diff.extend((p[0],j,x,y) for j,(x,y) in enumerate(zip(p[3],q[3])) if x!=y)
 assert len(a)==len(b) and diff==[(uid,*x) for x in expected],diff
 return diff
def filt(e,k,lo,hi):return [x for x in e[k] if lo<=(x['tick'] if isinstance(x,dict) else x[1])<hi]
def save(n,h,r):
 with (O/n).open('w',newline='') as f:w=csv.writer(f,lineterminator='\n');w.writerow(h);w.writerows(r)
nh=[manifest(x) for x in (D,X,Y)];E=json.loads(read(D,'events.json')); S=dict(states(D,'states.jsonl'))
keys=['trace','provenance','copy_checks','selfwrites_all','generic_writes','events']
# Actual lineage handoffs, explicitly verified at birth and at later native fetch.
r={x['root']:x for x in csv.DictReader((O/'roots220.csv').open())}; tr=list(csv.DictReader((O/'transfers220.csv').open())); births=list(csv.DictReader((O/'birth_versions220.csv').open())); fetch=list(csv.DictReader((O/'self_fetches220.csv').open())); products=list(csv.DictReader((O/'self_products220.csv').open())); formations=list(csv.DictReader((O/'formation220.csv').open()))
root='self:463';desc='self:775';final='self:962';aux='self:951'
assert (r[root]['uid'],r[root]['tick'],r[root]['address'],r[root]['old'],r[root]['new'])==('2','15358','57','0','2')
line=[]
for u in range(2,8):
 t,=[x for x in tr if x['root']==root and int(x['writer'])==u and int(x['recipient'])==u+1 and x['source_address']==x['target_address']=='57' and x['actual_same_address_read']=='1'];b,=[x for x in births if int(x['child'])==u+1]; assert b['last_change_root_labels'].split(';')[9]==root
 fs=[x for x in fetch if x['root']==root and int(x['uid'])==u+1]; assert fs
 line.append([root,u,u+1,E['trace'][int(t['source_trace_index'])]['tick'],t['tick'],b['tick'],b['program'][8:12],fs[0]['tick'],fs[0]['word'],len(fs),sum(x['op']=='2' and x['arg']=='0' for x in fs),sum(x['op']=='2' and x['arg']=='1' for x in fs)])
assert line[-1][10:]==[0,42]
assert any(x['prior_root']==root and x['new_root']==desc and x['in_executed_word']=='1' and x['prior_still_in_program']=='1' for x in formations)
assert any(x['prior_root']==desc and x['new_root']==final and x['in_executed_word']=='1' and x['prior_still_in_program']=='1' for x in formations)
assert len([x for x in formations if x['prior_root']==desc and x['uid']=='9' and x['in_executed_word']=='1'])==14
# Verify all 29 distinct actual changed child writes jointly contain both roots and the same LOAD source.
pp=[x for x in products if x['root']==final];assert len(pp)==29
assert {x['provenance_index'] for x in pp}<={x['provenance_index'] for x in products if x['root']==desc}
assert all(E['copy_checks'][int(x['provenance_index'])]['source']['tick']==27671 and E['copy_checks'][int(x['provenance_index'])]['source']['op']==6 for x in pp)
assert not any(x['uid']=='9' and x['root']==desc and x['op']=='2' and x['arg']=='1' and int(x['tick'])>27793 for x in fetch)
assert not any(x['writer']==9 and x['band']=='program' and x['changed'] and 27793<x['tick']<32625 for x in E['selfwrites_all'])
assert not any(x['root']==final for x in tr)
# Exact local decode relation from the first observed post-generation fetch.
actual,=[x for x in fetch if x['root']==final and x['tick']=='27796'];assert actual['word']=='0222'
truth=[]
for a,b,c in itertools.product((0,1),repeat=3):
 w=[0 if a else 2,2,2 if b else 1,2 if c else 0];op=3*w[0]+w[1];raw=3*w[2]+w[3];arg=raw%2 if op==2 else raw
 truth.append([a,b,c,''.join(map(str,w)),op,raw,arg,int(op==2 and arg==0)])
assert all(x[-1]==x[0]*x[1] for x in truth)
# All raw ternary words: a fixed normalized WRITE word cannot be both roles.
words=0
for a,b,c,d in itertools.product(range(3),repeat=4):
 op=3*a+b;parity=(3*c+d)%2
 self_role=int(op==2 and parity==1);child_role=int(op==2 and parity==0)
 assert self_role*child_role==0 and self_role+child_role==int(op==2);words+=1
# §182: same-cut interventions, 813 recorded ticks per arm. Physical class is §180,
# not §200. Compare common/prefix node projection and six raw lists, not full cross-class states.
xc=cp(X,'common.json');assert xc['next_tick']==25370 and nodes(xc)==S[25369]
px=cp(X,'prefix.json'); assert px['next_tick']==24576 and nodes(px)==S[24575]
common_rows=states(X,'common_states.jsonl');assert len(common_rows)==794 and all(S[t]==n for t,n in common_rows)
rows=[];matches={};ends=[]
for arm in ['11','01','10','00']:
 s=cp(X,arm+'/start.json');e=cp(X,arm+'/end.json');assert s['next_tick']==25370 and e['next_tick']==26183
 diffs=edit(xc,s,8,[(a,0,2) for keep,a in zip(arm,(48,52)) if keep=='0'])
 st=states(X,arm+'/states.jsonl');assert [t for t,n in st]==list(range(25370,26183));assert nodes(e)==st[-1][1]
 F=json.loads(read(X,arm+'/events.json'));y=[x for x in F['events'] if x[0]=='BIRTH'];
 if arm=='11':
  assert all(S[t]==n for t,n in st)
  for k in keys:assert filt(E,k,25370,26183)==F[k];matches[k]=len(F[k])
 n9=next(n for n in st[-1][1] if n[0]==9);cov=sum(v is not None for v in n9[3]);rows.append([182,arm,25370,26183,json.dumps(diffs),len(y),cov,sum(p['writer']==8 and p['changed'] and p['selfwrite'] for p in F['provenance']),sum(p['writer']==8 and not p['selfwrite'] and p['changed'] for p in F['provenance']),0]);ends.append(cov)
assert [x[5] for x in rows]==[2,0,0,0]
# §203: same complete checkpoint except one material and run label. Archived
# prefix through cut agrees with natural node rows; no new run or restoration.
yc=cp(Y,'common.json');yw=cp(Y,'withdrawal.json');ye=cp(Y,'end.json');assert nodes(yc)==S[27421]
diffs=edit(yc,yw,9,[(48,0,2)]);assert yc['next_tick']==yw['next_tick']==27422 and ye['next_tick']==32625
st=states(Y,'states.jsonl');assert [t for t,n in st]==list(range(15359,32625));assert all(S[t]==n for t,n in st if t<27422);assert nodes(ye)==st[-1][1]
F=json.loads(read(Y,'events.json'));pm={}
for k in keys:
 a=filt(E,k,0,27422);b=filt(F,k,0,27422);assert a==b,(k,len(a),len(b));pm[k]=len(a)
for arm,ev,endnode in [('natural',E,S[32624]),('withdrawal',F,st[-1][1])]:
 b=filt(ev,'events',27422,32625);p=filt(ev,'provenance',27422,32625);n=next(n for n in endnode if n[0]==11);nfill=sum(x is not None for x in n[3]);
 rows.append([203,arm,27422,32625,json.dumps(diffs if arm=='withdrawal' else []),sum(x[0]=='BIRTH' and x[2:4]==[9,11] for x in b),nfill,sum(x['writer']==9 and x['selfwrite'] and x['changed'] for x in p),sum(x['writer']==9 and x['recipient']==11 and not x['selfwrite'] and x['changed'] for x in p),sum(x['writer']==9 and x['recipient']==11 and not x['selfwrite'] and x['changed'] and x['instruction_pc']==0 for x in p)])
assert [x[5:9] for x in rows[-2:]]==[[1,92,14,34],[0,32,0,8]]
save('lineage_chain220.csv',['root','parent','child','read_tick','write_tick','birth_tick','birth_word','first_fetch_tick','first_fetch_word','fetches','child_write_fetches','self_write_fetches'],line)
save('local_truth220.csv',['inherited_opcode_kept','new_parity_trit_kept','new_even_low_trit_kept','raw_word','op','raw_arg','normalized_arg','child_write'],truth)
save('causal_arms220.csv',['section','arm','start','end_exclusive','start_differences','births','target_coverage','parent_changed_self_program','parent_changed_child_program','generated_29_writes'],rows)
summary={'manifest_items':nh,'section182_common_rows':len(common_rows),'section182_keep_rows':813,'section182_keep_event_lists':matches,'section203_prefix_rows':12063,'section203_prefix_event_lists':pm,'section203_withdrawal_rows':5203,'section182_birth_interaction':rows[0][5]-rows[1][5]-rows[2][5]+rows[3][5],'ancestral_same_address_handoffs':len(line),'new_selfwrites_from_inherited_root775':14,'joint_root_changed_child_writes':len(pp),'local_decode_truth_table_rows':len(truth),'all_ternary_words_checked':words,'scope':'182 is a distinct physical class, equality of selected archived node rows and six event lists only; 203 has same-cut one-material total effect; local decoder truth table not dynamic necessity of individual trits or physical function identity. No new machine ticks.'}
(O/'causal_verified220.json').write_text(json.dumps(summary,indent=2,sort_keys=True)+'\n');print(json.dumps(summary,indent=2))
