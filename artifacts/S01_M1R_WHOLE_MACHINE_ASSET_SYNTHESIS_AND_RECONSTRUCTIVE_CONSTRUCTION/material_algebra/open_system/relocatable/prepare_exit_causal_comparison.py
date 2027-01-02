"""Zero native steps: exact post-release matched checkpoint for an actual old direct product."""
import copy,gzip,hashlib,json,sys
from pathlib import Path
import relative_kernel as k
import verify_natural_once as v
import prepare_origin as p
H=Path(__file__).resolve().parent;O=H/'last_producer_turnover_06'
def load(p):return json.loads(p.read_text())
def sha(x):return hashlib.sha256(x).hexdigest()
a=load(O/'audit_result.json');x=load(O/'exit_inheritance.json');r=load(O/'result.json');c=load(O/'start.json')['payload']['config']
cut=a['old_release_complete'];end=next(q['tick'] for q in x['timeline'] if q['kind']=='all_roots_lost')
assert cut==243034 and end==244710 and a['verified_ticks']==33474
# Choose only observed old direct-write root that reached the new child's final fields.
roots={int(q['root']) for q in x['final_birth_contributions']}
selection=[(int(i),z) for i,z in x['roots'].items() if int(i) in roots and 'old_direct_write' in z['types']]
assert len(selection)==1;idx,root=selection[0]
j,epoch,g=root['target'];old=root['alternative'];actual=root['actual'];before_write=root['version']['tick']+1
assert (idx,j,epoch,g,old,actual,before_write)==(17,2,8,21,37,8,242956)
factual=None;terminal=None;cut_sha=None;end_sha=None;dh=hashlib.sha256();n=0;found_write=False;birth=None;token_rows=[]
for seg in r['segments']:
 if seg['first_tick']+seg['count']<before_write or seg['first_tick']>=end:continue
 fp=O/seg['file'];assert v.sha_file(fp)==seg['gzip_sha256']
 for line in gzip.open(fp,'rb'):
  z=json.loads(line);t=z['tick']+1;e=z['event'];post=z['after']
  if t==before_write:
   pp=v.fs(c,e['pre_rel'][j]);qq=v.fs(c,post['bodies'][j])
   assert pp[g]==old and qq[g]==actual and {(q['actor'],e['pre_rel'][q['actor']]['epoch']) for q in e['accepted'] if q['kind']=='WRITE' and q['target']==j*40+g}=={(0,6)}
   found_write=True
  if before_write<t<=cut:
   assert post['bodies'][j]['epoch']==epoch and v.fs(c,post['bodies'][j])[g]==actual
   assert v.fs(c,e['pre_rel'][j])[g]==actual
   assert not any(q['kind']=='WRITE' and q['target']==j*40+g and q['value']!=actual for q in e['accepted'])
  if t==cut:
   factual=post;cut_sha=z['after_sha']
   assert [0,6] in e['releases'] and factual['bodies'][0]['status']==1 and factual['bodies'][0]['epoch']==7
  if cut<t<=end:
   assert factual is not None and z['tick']==cut+n
   dh.update(line);n+=1;token_rows.append(e['token'])
  if t==243556:
   birth=v.fs(c,post['bodies'][0]);assert post['bodies'][0]['epoch']==7 and post['bodies'][0]['status']==2
  if t==end:terminal=post;end_sha=z['after_sha']
assert found_write and factual and terminal and birth and n==end-cut==1676
def cp(s):
 q={'config':c,'state':s};return v.canon({'payload':q,'sha256':sha(v.canon(q).encode())})
f=cp(factual);b=copy.deepcopy(factual);b['bodies'][j]['trits'][g*5:g*5+5]=v.enc(old,5);alt=cp(b)
for image in (f,alt):
 cc,ss=k.restore(image);assert k.checkpoint(cc,ss)==image
assert sha(f.encode())==cut_sha and sha(cp(terminal).encode())==end_sha
check=copy.deepcopy(b);check['bodies'][j]['trits'][g*5:g*5+5]=factual['bodies'][j]['trits'][g*5:g*5+5];assert check==factual
_,_,tape,_=p.prepare(sys.argv[1]);base=3*68488;tokens=tape[cut-base:end-base];assert len(tokens)==n and list(tokens)==token_rows
out=dict(status='ZERO_TRANSITION_EXIT_CAUSAL_COMPARISON_PREPARED_NOT_AUTHORIZED',selection='unique direct old-write prior value root with proven conditional final birth effects',cut_tick=cut,end_tick=end,counterfactual_budget=n,edit=dict(handle=[j,epoch],field=g,actual=actual,prior=old),old_write_tick=before_write,root_id=idx,
 factual_checkpoint=json.loads(f),alternative_checkpoint=json.loads(alt),factual_checkpoint_sha256=cut_sha,alternative_checkpoint_sha256=sha(alt.encode()),factual_terminal_sha256=end_sha,factual_suffix_logical_sha256=dh.hexdigest(),
 factual_birth_tick=243556,factual_child=[0,7],factual_birth_material=birth,token_count=n,fixed_token_utf8_sha256=sha(''.join(map(chr,tokens)).encode()),tape_start_offset=cut-base,tape_end_exclusive=end-base,
 factual_old_direct_root_final_fields=sorted({q['target'][2] for q in x['final_birth_contributions'] if q['root']==idx}),native_calls=0,
 boundary='One legal alternate state immediately after actual old collaborator release and new allocation, restore one field to exact prewrite value, no other state or input changes. This field also belongs to an operation word, so full trajectory difference does not uniquely identify the monitored read path. Factual suffix is already archived, no replay, no additional native call unless user authorizes. Finite opportunity ends at factual tracked roots loss, not universal test.')
(O/'next_exit_causal_seed.json').write_text(json.dumps(out,indent=2,sort_keys=True)+'\n')
print(json.dumps({k:z for k,z in out.items() if k not in ('factual_checkpoint','alternative_checkpoint','factual_birth_material')},sort_keys=True))
