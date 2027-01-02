"""Zero candidate moves: exact source cut before first G15 uses parent's retained material to feed parent."""
import copy,gzip,hashlib,json,sys
from pathlib import Path
import verify_natural_once as v
import relative_kernel as k
import prepare_origin as p
H=Path(__file__).resolve().parent;A=H/'g14_successor_turnover_09'
def load(p):return json.loads(p.read_text())
def sha(b):return hashlib.sha256(b).hexdigest()
def main(src):
 a=load(A/'audit_result.json');b=load(A/'g14_recursive_bridge.json');r=load(A/'result.json');c=load(A/'start.json')['payload']['config']
 assert a['verified_ticks']==r['committed']==6930
 root=b['roots']['113'];assert (root['cohort'],root['target'],root['actual'],root['alternative'])==('first_child_birth_g14',[1,8,31],194,106)
 final=[x for x in b['final_birth_bridges'] if x['root']==113 and x['target'][:2]==[2,9]];own=[x for x in b['own_birth_version_consumers'] if x['root']==113 and x['source'][:2]==[2,9]]
 assert len(final)==6 and len(own)==4 and all(x['via_first_child'] for x in final+own)
 cut=250679;end=b['last_alive']['113']+1;assert end==251530
 source_tick=root['version']['tick']+1;assert source_tick==250258
 j=1;g=31;epoch=8;fact=None;terminal=None;first=None;found=False;tokens=[];h=hashlib.sha256();n=0
 for seg in r['segments']:
  if seg['first_tick']+seg['count']<source_tick or seg['first_tick']>=end:continue
  fp=A/seg['file'];assert v.sha_file(fp)==seg['gzip_sha256'];dh=hashlib.sha256();number=0
  for line in gzip.open(fp,'rb'):
   dh.update(line);number+=1;z=json.loads(line);t=z['tick']+1;e=z['event'];post=z['after']
   if t==source_tick:
    assert v.fs(c,e['pre_rel'][j])[g]==106 and v.fs(c,post['bodies'][j])[g]==194
    qs=[q for q in e['accepted'] if q['kind']=='WRITE' and q['target']==71]
    assert qs and all(q['actor']==0 and e['pre_rel'][0]['epoch']==7 and q['value']==194 for q in qs)
    found=True
   if source_tick<t<=cut:
    assert post['bodies'][j]['epoch']==epoch and v.fs(c,post['bodies'][j])[g]==194 and v.fs(c,e['pre_rel'][j])[g]==194
    assert not any(q[0]==j and q[1]//5==g and q[2]!=q[3] for q in e['input_changes']+e['gate_changes'])
   if t==cut:
    fact=post;cut_sha=z['after_sha'];assert fact['bodies'][j]['status']==3 and fact['bodies'][2]['status']==1
   if cut<t<=end:
    assert fact and z['tick']==cut+n;h.update(line);tokens.append(e['token']);n+=1
    if t==cut+1:first=z
    if t==end:terminal=post;end_sha=z['after_sha']
  assert number==seg['count'] and dh.hexdigest()==seg['logical_sha256']
 assert found and fact and terminal and first and n==end-cut==851
 def cp(s):
  q={'config':c,'state':s};return v.canon({'payload':q,'sha256':sha(v.canon(q).encode())})
 f=cp(fact);altstate=copy.deepcopy(fact);altstate['bodies'][j]['trits'][g*5:g*5+5]=v.enc(106,5);alt=cp(altstate)
 for image in (f,alt):
  cc,ss=k.restore(image);assert k.checkpoint(cc,ss)==image
 assert sha(f.encode())==cut_sha and sha(cp(terminal).encode())==end_sha
 check=copy.deepcopy(altstate);check['bodies'][j]['trits'][g*5:g*5+5]=fact['bodies'][j]['trits'][g*5:g*5+5];assert check==fact
 e=first['event'];q=[q for q in e['offers'] if q['kind']=='WRITE' and q['target']==13];assert len(q)==1 and q[0] in e['accepted'];q=q[0]
 assert q['actor']==1 and q['reads']==[[71,194],[42,2],[16,73]] and q['value']==50 and q['window']==15
 assert set(range(g*5,g*5+5)).isdisjoint({(cut+i)%200 for i in range(48)})
 # Static relation offers only, not commit or advance. ROM span is disjoint from edited trits.
 # Actual pre_rel adjusted only at field31; check revived signature would still change.
 cfg,sf=k.restore(f);_,sa=k.restore(alt)
 pre=copy.deepcopy(fact);pre['bodies']=copy.deepcopy(e['pre_rel']);palt=copy.deepcopy(pre);palt['bodies'][j]['trits'][g*5:g*5+5]=v.enc(106,5)
 _,pf=k.restore(cp(pre));_,pa=k.restore(cp(palt))
 assert k.signature(cfg,sf.bodies[j].trits,j)!=k.signature(cfg,pf.bodies[j].trits,j)
 assert k.signature(cfg,sa.bodies[j].trits,j)!=k.signature(cfg,pa.bodies[j].trits,j)
 f_off,_,_=k.relations(cfg,pf.bodies);a_off,_,_=k.relations(cfg,pa.bodies)
 assert f_off==e['offers']
 aa=[x for x in a_off if x['kind']=='WRITE' and x['target']==13]
 assert len(aa)==1 and aa[0]==dict(q,reads=[[71,106],[42,2],[16,73]],value=35)
 fs={v.canon(x) for x in f_off};aas={v.canon(x) for x in a_off}
 _,_,tape,_=p.prepare(src);offset=cut-205464;segment=tape[offset:offset+n];assert list(segment)==tokens
 out=dict(status='ZERO_TRANSITION_G15_INHERITED_FEEDBACK_CAUSAL_PREPARED_NOT_AUTHORIZED',root_id=113,cut_tick=cut,end_tick=end,counterfactual_budget=n,
 edit=dict(handle=[j,epoch],field=g,actual=194,prior=106),parent_product_write_tick=source_tick,first_child_birth_tick=250624,first_actual_read_tick=cut+1,
 factual_checkpoint=json.loads(f),alternative_checkpoint=json.loads(alt),factual_checkpoint_sha256=cut_sha,alternative_checkpoint_sha256=sha(alt.encode()),
 factual_terminal_sha256=end_sha,factual_suffix_logical_sha256=h.hexdigest(),fixed_token_utf8_sha256=sha(''.join(map(chr,segment)).encode()),tape_start_offset=offset,tape_end_exclusive=offset+n,
 factual_first_proposal=q,static_alternative_first_offer=aa[0],static_removed_offers=[json.loads(x) for x in sorted(fs-aas)],static_added_offers=[json.loads(x) for x in sorted(aas-fs)],
 factual_conditionally_affected_second_birth_fields=sorted(x['target'][2] for x in final),factual_second_child_own_conditionally_sensitive_reads=own,native_calls=0,
 boundary='One exact inherited G14 product in first G15 restored to actual prior value immediately before actual first-child feedback. Edited field also occupies active word window30, so alternative changes another offer in static relation derivation; must compare actual acceptance and do not infer unique mediation from whole trajectory. Static calculations do not commit or advance. Factual suffix already archived; single alternate 851 calls only if authorized.')
 (A/'next_g15_feedback_causal_seed.json').write_text(json.dumps(out,indent=2,sort_keys=True)+'\n')
 print('next',cut,end,n,'first',q,aa[0],'other offer changes',len(fs-aas),len(aas-fs),'sha',out['alternative_checkpoint_sha256'])
if __name__=='__main__':main(sys.argv[1])
