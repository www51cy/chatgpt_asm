"""Zero candidate moves: separate two tracked materials converging on one actual pending-child operation.
Prepare matched 2x2 for actual interaction, not proof of independent mechanisms."""
import copy,gzip,hashlib,json,sys
from pathlib import Path
import verify_natural_once as v
import relative_kernel as k
import prepare_origin as p
H=Path(__file__).resolve().parent;F=H/'last_producer_turnover_06';A=H/'exit_causal_07'
def load(p):return json.loads(p.read_text())
def sha(b):return hashlib.sha256(b).hexdigest()
def index(node):return ':'.join(map(str,node))
x=load(F/'exit_inheritance.json');a=load(F/'audit_result.json');r=load(F/'result.json');cmp=load(A/'comparison.json')
assert cmp['status']=='FULL_EXIT_MATCHED_CAUSAL_TRAJECTORY_RECONSTRUCTED'
c=load(F/'start.json')['payload']['config'];cut=243453;end=244710;budget=end-cut
# Confirm prior overlapping fields share an exact serial chain rather than independent mechanisms.
shared=[]
for q in x['final_birth_contributions']:
 if q['root']!=4 or q['target'][2] not in (9,20,39):continue
 f=q['target'][2];node=x['witness_dag'][index(q['node'])]
 l=next(q2['loops'][0] for q2 in a['organization']['births'][0]['final_fields'] if q2['field']==f)
 mid=x['witness_dag'][index(node['parents'][0])];rr=x['witness_dag'][index(mid['parents'][0])]
 assert (tuple(mid['target']),mid['tick'])==(tuple(l['middle']['target']),l['middle']['tick'])
 assert (tuple(rr['target']),rr['tick'])==(tuple(l['root']['target']),l['root']['tick'])
 shared.append(dict(field=f,root_tick=rr['tick'],middle_tick=mid['tick'],last_tick=node['tick'],root_target=rr['target'],middle_target=mid['target'],last_target=node['target']))
assert {q['field'] for q in shared}=={9,20,39}
n4=x['witness_dag']['243454:write:0:7:24:4'];n17=x['witness_dag']['243454:write:0:7:24:17']
assert n4['proposals']==n17['proposals'] and n4['actual']==n17['actual']==1
p4=x['witness_dag'][index(n4['parents'][0])];p17=x['witness_dag'][index(n17['parents'][0])]
assert (p4['target'],p4['actual'],p4['alternative'])==([0,7,25],3,0)
assert (p17['target'],p17['actual'],p17['alternative'])==([0,7,6],172,159)
assert p4['root']==4 and p17['root']==17 and x['roots']['4']['target']!=x['roots']['17']['target']
ff=None;last=None;n=0;dh=hashlib.sha256();toks=[];q0=None
for seg in r['segments']:
 if seg['first_tick']+seg['count']<cut or seg['first_tick']>=end:continue
 fn=F/seg['file'];assert v.sha_file(fn)==seg['gzip_sha256']
 for line in gzip.open(fn,'rb'):
  z=json.loads(line);t=z['tick']+1
  if t==cut:
   ff=z['after'];assert z['after_sha']==v.checkpoint_sha(c,ff)
   assert ff['bodies'][0]['status']==1 and ff['bodies'][0]['epoch']==7 and ff['bodies'][0]['parent']==[2,8]
   assert v.fs(c,ff['bodies'][0])[6]==172 and v.fs(c,ff['bodies'][0])[25]==3
  if cut<t<=end:
   assert ff is not None and z['tick']==cut+n;dh.update(line);n+=1;toks.append(z['event']['token'])
   if t==cut+1:
    q0=z['event'];q=[q for q in q0['offers'] if q['kind']=='WRITE' and q['target']==24]
    assert len(q)==1 and q[0]==n4['proposals'][0] and q[0] in q0['accepted']
   if t==end:last=z['after_sha']
assert ff and q0 and n==budget==1257 and last==cmp['terminal']['factual_sha256']
def cp(s):
 q={'config':c,'state':s};return v.canon({'payload':q,'sha256':sha(v.canon(q).encode())})
arms={}
for name,numer,mod in [('factual',172,3),('root17_derived_only',159,3),('root4_derived_only',172,0),('both_derived',159,0)]:
 b=copy.deepcopy(ff);b['bodies'][0]['trits'][30:35]=v.enc(numer,5);b['bodies'][0]['trits'][125:130]=v.enc(mod,5)
 raw=cp(b);c2,s=k.restore(raw);assert k.checkpoint(c2,s)==raw and c2.width==5 and s.tick==cut
 chk=copy.deepcopy(b);chk['bodies'][0]['trits'][30:35]=ff['bodies'][0]['trits'][30:35];chk['bodies'][0]['trits'][125:130]=ff['bodies'][0]['trits'][125:130];assert chk==ff
 arms[name]=dict(checkpoint=json.loads(raw),sha256=sha(raw.encode()),field6=numer,field25=mod,expected_first_output=numer%(mod or 243))
_,_,tape,_=p.prepare(sys.argv[1]);tokens=tape[cut-3*68488:end-3*68488];assert list(tokens)==toks
out=dict(status='ZERO_TRANSITION_PENDING_FACTORIAL_PREPARED_NOT_AUTHORIZED',start=cut,end=end,per_arm_budget=budget,new_arms=3,max_total=3*budget,arms=arms,target=[0,7,24],first_actual_tick=cut+1,first_actual_proposal=q[0],factual_end_sha256=last,factual_suffix_sha256=dh.hexdigest(),tape_utf8_sha256=sha(''.join(map(chr,tokens)).encode()),tape_start_offset=cut-205464,tape_end_exclusive=end-205464,
 old_new_shared_serial_paths=shared,selected_root4_derived=p4,selected_root17_derived=p17,native_calls=0,
 boundary='The two changed pending fields are not active program words at cut; both alternatives are exact conditional dataflow witness values, not claimed historically realized previous values. All other state and input fixed. First operation: sole actual accepted writer, expected four arithmetic values; verify actual execution and birth/postbirth outputs. Intervene on derived material, not full separate functional mechanisms or full original roots; common serial loop is not independent accumulation. No fact replay or new natural computation.')
(A/'next_pending_factorial_seed.json').write_text(json.dumps(out,indent=2,sort_keys=True)+'\n')
print(json.dumps({k:q for k,q in out.items() if k not in ('arms','selected_root4_derived','selected_root17_derived')},sort_keys=True))
for name,q in arms.items():print(name,q['field6'],q['field25'],q['expected_first_output'],q['sha256'])
