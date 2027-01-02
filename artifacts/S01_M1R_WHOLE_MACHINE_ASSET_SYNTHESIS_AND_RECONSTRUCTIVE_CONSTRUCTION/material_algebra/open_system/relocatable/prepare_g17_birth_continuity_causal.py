"""Prepare single matched intervention for actual cross-release birth-to-birth-to-own-use witness. No advance."""
import copy,gzip,hashlib,json,sys
from pathlib import Path
import relative_kernel as k,prepare_origin as p,verify_natural_once as v
H=Path(__file__).resolve().parent;A=H/'g16_double_exit_12'
def load(p):return json.loads(p.read_text())
def sha(b):return hashlib.sha256(b).hexdigest()
def cp(c,s):
 q={'config':c,'state':s};return v.canon({'payload':q,'sha256':sha(v.canon(q).encode())})
def main(src):
 r=load(A/'result.json');a=load(A/'audit_result.json');b=load(A/'g17_birth_continuity.json');c=load(A/'start.json')['payload']['config']
 assert r['committed']==a['verified_ticks']==7838
 root=b['roots']['17'];cut=291141;end=b['last_alive']['17']+1;assert end==292135
 assert (root['actual'],root['alternative'],root['version']['tick']+1)==(5,3,290847)
 fkeys=[x for x in b['second_final_birth_with_first_own'] if x[-1]==17];own=[x for x in b['second_own_consumers'] if x[-1]==17];assert len(fkeys)==3 and len(own)==1 and own[0][0]==292118
 nodes=b['witnessed_nodes'];pred=[dict(target=x[1:4],actual=nodes[':'.join(map(str,x))]['actual'],conditional_alternative=nodes[':'.join(map(str,x))]['alternative'],write_tick=x[0]) for x in fkeys]
 j=1;g=17;fact=None;first=None;term=None;tokens=[];h=hashlib.sha256();last=None
 for seg in r['segments']:
  if seg['first_tick']+seg['count']<cut or seg['first_tick']>=end:continue
  fp=A/seg['file'];assert v.sha_file(fp)==seg['gzip_sha256'];dh=hashlib.sha256();nn=0
  for line in gzip.open(fp,'rb'):
   dh.update(line);nn+=1;z=json.loads(line);t=z['tick']+1
   if t==cut:fact=z['after'];cut_sha=z['after_sha'];assert fact['bodies'][j]['epoch']==9 and fact['bodies'][j]['status']==2 and v.fs(c,fact['bodies'][j])[g]==5;last=cut_sha
   if cut<t<=end:
    assert fact and z['before_sha']==last and z['tick']==cut+len(tokens);last=z['after_sha'];h.update(line);tokens.append(z['event']['token'])
    if t==cut+1:first=z
    if t==end:term=z['after'];end_sha=z['after_sha']
  assert nn==seg['count'] and dh.hexdigest()==seg['logical_sha256']
 assert fact and first and term and len(tokens)==end-cut==994
 f=cp(c,fact);ast=copy.deepcopy(fact);ast['bodies'][j]['trits'][g*5:g*5+5]=v.enc(3,5);alt=cp(c,ast);assert sha(f.encode())==cut_sha and sha(cp(c,term).encode())==end_sha
 for im in (f,alt):
  cfg,st=k.restore(im);assert k.checkpoint(cfg,st)==im
 back=copy.deepcopy(ast);back['bodies'][j]['trits'][g*5:g*5+5]=fact['bodies'][j]['trits'][g*5:g*5+5];assert back==fact
 e=first['event'];assert set(range(g*5,g*5+5)).isdisjoint({(cut+i)%200 for i in range(48)})
 pre=copy.deepcopy(fact);pre['bodies']=copy.deepcopy(e['pre_rel']);pa=copy.deepcopy(pre);pa['bodies'][j]['trits'][g*5:g*5+5]=v.enc(3,5)
 _,sf=k.restore(cp(c,pre));_,sa=k.restore(cp(c,pa));fo,_,_=k.relations(cfg,sf.bodies);ao,_,_=k.relations(cfg,sa.bodies);assert fo==e['offers']
 q=[q for q in fo if q['actor']==1 and q['kind']=='WRITE' and q['target']==24 and q['reads']==[[7,12],[57,5],[50,3]]];assert len(q)==1 and q[0] in e['accepted'] and q[0]['value']==2
 qa=[x for x in ao if x['kind']=='WRITE' and x['actor']==1 and x['target']==24 and x['window']==q[0]['window']];assert qa==[dict(q[0],reads=[[7,12],[57,3],[50,3]],value=0)]
 fs={v.canon(x) for x in fo};aas={v.canon(x) for x in ao};_,_,tape,_=p.prepare(src);offset=cut-4*68488;segment=tape[offset:offset+len(tokens)];assert list(segment)==tokens
 out=dict(status='ZERO_TRANSITION_G17_BIRTH_TO_BIRTH_OWN_USE_CAUSAL_PREPARED_NOT_AUTHORIZED',cut_tick=cut,end_tick=end,counterfactual_budget=len(tokens),edit=dict(handle=[1,9],field=17,actual=5,prior=3),
 first_child_birth_tick=cut,second_old_contributor_release_tick=291394,factual_second_child_birth_tick=292091,factual_checkpoint=json.loads(f),alternative_checkpoint=json.loads(alt),factual_checkpoint_sha256=cut_sha,alternative_checkpoint_sha256=sha(alt.encode()),factual_terminal_sha256=end_sha,factual_suffix_logical_sha256=h.hexdigest(),fixed_token_utf8_sha256=sha(''.join(map(chr,segment)).encode()),tape_cycle=5,tape_start_offset=offset,tape_end_exclusive=offset+len(tokens),
 factual_first_proposal=q[0],static_alternative_first_offer=qa[0],static_removed_offers=[json.loads(x) for x in sorted(fs-aas)],static_added_offers=[json.loads(x) for x in sorted(aas-fs)],conditional_birth_predictions=pred,conditional_own_prediction=nodes[':'.join(map(str,own[0]))],native_calls=0,authorized=False,
 scientific_test='Single inherited field restored to actual prior value at birth 291141. Compare actual first G17a production, both old contributor exits, second G17b birth and its own actual production (factual 292118 exact birth-version use). Reject full trajectory prediction if mismatched; no birth by 292135 is bounded adverse evidence. Compare distinct retained/recreated functions, not just divergence or birth counts. Do not replay factual arm; preserve natural terminal 295490.',
 boundary='Static offers-only check, no commit/advance. Edited field is also active material word operand; other changed offers are explicitly recorded. Conditional arithmetic DAG is not an actual alternate trajectory or proof of sole mediation.')
 (A/'next_g17_birth_continuity_causal_seed.json').write_text(json.dumps(out,indent=2,sort_keys=True)+'\n')
 print('prepared',cut,end,len(tokens),offset,'first',q[0]['value'],qa[0]['value'],'removed',len(fs-aas),'added',len(aas-fs),'birth predictions',pred,'own prediction',out['conditional_own_prediction']['actual'],out['conditional_own_prediction']['alternative'])
if __name__=='__main__':main(sys.argv[1])
