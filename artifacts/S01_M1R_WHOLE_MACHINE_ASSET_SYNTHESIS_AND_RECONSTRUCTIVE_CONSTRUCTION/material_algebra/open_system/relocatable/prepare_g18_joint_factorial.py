"""Prepare matched interventions on exact fresh G17 writer versions, zero native steps."""
import collections as C,copy,gzip,hashlib,json,sys
from pathlib import Path
import verify_natural_once as v
import relative_kernel as k
import prepare_origin as p
from verify_causal_comparison import effective
H=Path(__file__).resolve().parent;F=H/'g18_joint_source_natural_14'
def load(p):return json.loads(p.read_text())
def sha(b):return hashlib.sha256(b).hexdigest()
def cp(c,s):
 q={'config':c,'state':s};return v.canon({'payload':q,'sha256':sha(v.canon(q).encode())})
def accepted(offers):
 groups=C.defaultdict(list);alloc=C.defaultdict(set)
 for q in offers:
  key=(q['kind']=='WRITE',q['target']);groups[key].append(q)
  if q['kind']=='ALLOC':alloc[q['actor']].add(key)
 bad={key for key,es in groups.items() if len({(q['kind'],q.get('value') if key[0] else q['actor']) for q in es})>1}
 for ks in alloc.values():
  if len(ks)>1:bad|=ks
 return [q for key in sorted(groups,key=lambda key:(not key[0],key[1])) if key not in bad for q in groups[key]], [list(x) for x in sorted(bad)]
def main(path):
 r=load(F/'result.json');a=load(F/'audit_result.json');j=load(F/'joint_source_trace.json')
 assert j['status']=='FRESH_DUAL_WRITER_BIRTH_OWN_USE_LIMITED_POSITIVE' and r['terminal_sha256']==a['terminal_sha256']==j['terminal_sha256']
 c=load(F/'start.json')['payload']['config'];cut=324122;end=324372
 use,=[q for q in j['own_birth_joint_reads'] if q['dual_sensitive']]
 w=next(q for q in j['all_fresh_pairs'] if q['pair_id']==use['pair_id'])
 assert w['pair_id']==13 and w['tick']==cut+1 and w['target']==[0,9,1] and w['eligible']
 A,B=w['version_a'],w['version_b'];assert (A['target'],A['before'],A['value'],A['tick'],A['writers'])==([0,9,38],9,43,324077,[[1,9]])
 assert (B['target'],B['before'],B['value'],B['tick'],B['writers'])==([1,9,5],36,3,324045,[[2,10]])
 assert j['release']<B['tick']<A['tick']<cut and use['tick']==324310
 ff=None;first=None;last=None;ds=hashlib.sha256();tokens=[];prevsha=None;verified=set();fact_events={}
 for seg in r['segments']:
  if seg['first_tick']+seg['count']<B['tick'] or seg['first_tick']>=end:continue
  fp=F/seg['file'];assert v.sha_file(fp)==seg['gzip_sha256'];h=hashlib.sha256();n=0
  for line in gzip.open(fp,'rb'):
   h.update(line);n+=1;z=json.loads(line);t=z['tick']+1
   if not B['tick']<=t<=end:continue
   assert z['after_sha']==v.checkpoint_sha(c,z['after'])
   if prevsha:assert z['before_sha']==prevsha
   prevsha=z['after_sha'];e=z['event'];eff=effective(c,z)
   for root in (A,B):
    dst=tuple(root['target']);slot,epoch,f=dst
    if t==root['tick']:
     assert v.canon(eff[dst])==v.canon({q:root[q] for q in ('target','before','value','accepted')})
     verified.add(dst)
    if root['tick']<t<=cut:
     assert dst not in eff and [slot,epoch] not in e['releases']
     assert all(not (jj==slot and gg//5==f and x!=y) for jj,gg,x,y in e['input_changes']+e['gate_changes'])
    if root['tick']<=t<=cut:
     b=z['after']['bodies'][slot];assert b['epoch']==epoch and v.fs(c,b)[f]==root['value']
   if t==cut:ff=z['after'];assert z['after_sha']=='376934fba85689f7cb110ec83ab09f40a01d50f514e31853011f0c126a395640'
   if cut<t<=end:
    assert t==cut+len(tokens)+1;ds.update(line);tokens.append(e['token'])
    if t==cut+1:
     first=e;assert z['after_sha']=='734a9af19097ed55233740855cde2bb937614de7cccb26f4d999e7b1cd97d611'
     assert v.canon(eff[(0,9,1)]['accepted'])==v.canon(w['accepted']) and eff[(0,9,1)]['value']==w['actual']==2
    if t in (324123,324308,324310,324312,324372):
     fact_events[str(t)]=dict(after_sha=z['after_sha'],child_status=z['after']['bodies'][0]['status'],child_field0=v.fs(c,z['after']['bodies'][0])[0],child_field1=v.fs(c,z['after']['bodies'][0])[1])
    if t==end:last=z['after_sha']
  assert n==seg['count'] and h.hexdigest()==seg['logical_sha256']
 assert verified=={tuple(A['target']),tuple(B['target'])} and ff and first and last and len(tokens)==end-cut==250
 assert [b['status'] for b in ff['bodies']]==[1,3,3] and [b['status'] for b in first['pre_rel']]==[1,2,2]
 assert first['revivals']==[1,2] and first['gate_changes']==[] and first['releases']==[]
 assert all(not (jj==0 and g//5==38 or jj==1 and g//5==5) for jj,g,x,y in first['input_changes'])
 arms={}
 for name,aa,bb,expected in [('factual',43,3,2),('restore_A',9,3,0),('restore_B',43,36,26),('restore_both',9,36,24)]:
  state=copy.deepcopy(ff)
  state['bodies'][0]['trits'][190:195]=v.enc(aa,5)
  state['bodies'][1]['trits'][25:30]=v.enc(bb,5)
  raw=cp(c,state);cc,ss=k.restore(raw);assert k.checkpoint(cc,ss)==raw and ss.tick==cut
  chk=copy.deepcopy(state);chk['bodies'][0]['trits'][190:195]=ff['bodies'][0]['trits'][190:195];chk['bodies'][1]['trits'][25:30]=ff['bodies'][1]['trits'][25:30];assert chk==ff
  # Fixed input/gate phase did not touch either field; both active bodies revive
  # from other input changes. Check the signature change with each initial value.
  pre=copy.deepcopy(ff);pre['bodies']=copy.deepcopy(first['pre_rel'])
  pre['bodies'][0]['trits'][190:195]=v.enc(aa,5);pre['bodies'][1]['trits'][25:30]=v.enc(bb,5)
  for i in (1,2):assert v.sig(c,state['bodies'][i],i)!=v.sig(c,pre['bodies'][i],i)
  _,ps=k.restore(cp(c,pre));offers,rejected,cost=k.relations(cc,ps.bodies);acc,bad=accepted(offers)
  if name=='factual':
   assert offers==first['offers'] and rejected==first['rejected'] and acc==first['accepted'] and bad==first['conflicts']
   assert sha(raw.encode())=='376934fba85689f7cb110ec83ab09f40a01d50f514e31853011f0c126a395640'
  q,=[q for q in offers if q['kind']=='WRITE' and q['target']==1 and q['actor']==1 and q['window']==30]
  assert q['raw']==w['accepted'][0]['raw'] and q['word']==w['accepted'][0]['word'] and q['reads']==[[91,177],[38,aa],[45,bb]] and q['value']==expected
  # No candidate commit: this is predicted acceptance under the group rule.
  af={v.canon(z) for z in first['offers']};bf={v.canon(z) for z in offers}
  arms[name]=dict(checkpoint=json.loads(raw),sha256=sha(raw.encode()),pending_field38=aa,g17a_field5=bb,predicted_first_output=expected,static_first_proposal=q,static_acceptance=q in acc,static_conflicts=bad,static_offer_removed=len(af-bf),static_offer_added=len(bf-af),g17a_window5_before=v.sig(c,state['bodies'][1],1)[1],g17a_window5_pre_rel=v.sig(c,pre['bodies'][1],1)[1])
 assert all(q['static_acceptance'] for q in arms.values())
 _,_,tape,_=p.prepare(path);off=cut-4*68488;assert list(tape[off:off+250])==tokens
 out=dict(status='ZERO_TRANSITION_G18_JOINT_FACTORIAL_PREPARED_NOT_AUTHORIZED',start=cut,end=end,per_arm_budget=250,new_arms=3,max_total=750,arms=arms,selected_pair=w,selected_own_use=use,fact_events=fact_events,factual_end_sha256=last,factual_suffix_sha256=ds.hexdigest(),tape_start_offset=off,tape_end_exclusive=off+250,tape_utf8_sha256=sha(''.join(map(chr,tokens)).encode()),fixed_tape_sha256=p.TAPE,native_calls=0,
 boundary='Restore two actual sole-writer values, not full mechanisms. B is active rule material and changes another decoded word; this is a whole-state intervention, not isolated operand replacement. First relation is a static prediction; actual trajectories, birth, own exact version consumption and later production require the three separate native branches. Factual branch is existing ledger; natural endpoint remains untouched. No authorization for execution.')
 (F/'next_g18_joint_factorial_seed.json').write_text(json.dumps(out,indent=2,sort_keys=True)+'\n')
 print(json.dumps({q:out[q] for q in ('status','start','end','max_total','factual_end_sha256','factual_suffix_sha256','fact_events','tape_start_offset','tape_end_exclusive')},sort_keys=True))
 for name,a in arms.items():print(name,{q:a[q] for q in ('sha256','predicted_first_output','static_acceptance','static_offer_removed','static_offer_added','g17a_window5_before','g17a_window5_pre_rel')})
if __name__=='__main__':main(sys.argv[1])
