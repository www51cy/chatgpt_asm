"""Trace precise fact output and conditional descendants through existing natural tail.
No candidate transitions; exclude code-overlap, phase changes, same-value proposals."""
import gzip,hashlib,json,collections as C
from pathlib import Path
import verify_natural_once as v
import organization_trace as o
from verify_causal_comparison import effective,life
H=Path(__file__).resolve().parent;F=H/'g18_joint_source_natural_14';A=H/'g18_joint_factorial_15'
def load(p):return json.loads(p.read_text())
def sha(b):return hashlib.sha256(b).hexdigest()
def main():
 r=load(F/'result.json');a=load(F/'audit_result.json');j=load(F/'joint_source_trace.json');cmp=load(A/'comparison.json')
 own,=[q for q in j['own_birth_joint_reads'] if q['dual_sensitive']]
 root=tuple(own['target']);start=own['tick'];end=r['last_tick'];assert (root,start,end)==((0,9,0),324310,327862)
 assert cmp['status']=='FULL_G18_FOUR_ARM_JOINT_FACTORIAL_RECONSTRUCTED' and cmp['traces']['factual']['direct_birth_retained']
 c=load(F/'start.json')['payload']['config'];labels={};nodes={};versions={};root_alive=False;root_overwrite=None;direct_reads=[];direct_words=[];stats=C.Counter();last_signal={};last=None;ds=hashlib.sha256();n=0
 for seg in r['segments']:
  if seg['first_tick']+seg['count']<start or seg['first_tick']>=end:continue
  fp=F/seg['file'];assert v.sha_file(fp)==seg['gzip_sha256'];h=hashlib.sha256();num=0
  for line in gzip.open(fp,'rb'):
   h.update(line);num+=1;z=json.loads(line);t=z['tick']+1
   if not start<=t<=end:continue
   assert t==start+n;n+=1;ds.update(line)
   if last:assert z['before_sha']==last
   last=z['after_sha'];e=z['event'];pre=e['pre_rel'];eff=effective(c,z)
   if t==start:
    w=eff[root];assert v.canon(w['accepted'])==v.canon(own['accepted']) and w['value']==5
    roots={alt:(alt,(t,*root,alt)) for alt in (7,9)};root_alive=True
    labels[root]=roots
    for alt,(_,node) in roots.items():nodes[node]=dict(tick=t,target=root,actual=5,alternative=alt,parents=[],accepted=w['accepted'])
    continue
   changed={o.key(j,pre[j],g//5) for j,g,x,y in e['input_changes']+e['gate_changes'] if x!=y}
   for j,ep in e['releases']:changed|={d for d in labels if d[:2]==(j,ep)}
   if root_alive and root in changed:root_alive=False;root_overwrite=dict(tick=t,phase='input_gate_release')
   for d in changed:labels.pop(d,None)
   updates={}
   for dst,w in eff.items():
    qs=w['accepted'];act=w['value'];reads={ad for q in qs for ad,_ in q['reads']}
    if root_alive and 0 in reads:
     assert all(val==5 for q in qs for ad,val in q['reads'] if ad==0)
     direct_reads.append(dict(tick=t,target=dst,actual=act,accepted=qs))
    if root_alive and any(tuple(q['identity'])==(0,9) and q['window']==0 for q in qs):direct_words.append(dict(tick=t,target=dst,actual=act,accepted=qs))
    if dst in labels:updates[dst]={}
    for alt in {alt for ad in reads for alt in labels.get(o.key(ad//40,pre[ad//40],ad%40),{})}:
     inputs={ad:labels[o.key(ad//40,pre[ad//40],ad%40)][alt] for ad in reads if alt in labels.get(o.key(ad//40,pre[ad//40],ad%40),{})}
     if any(alt in labels.get(o.key(q['actor'],pre[q['actor']],g),{}) for q in qs for g in range(q['window'],q['window']+5)):
      stats['word_overlap_excluded']+=1;continue
     vals=[o.calc(q,[[ad,inputs[ad][0] if ad in inputs else val] for ad,val in q['reads']]) for q in qs]
     if len(set(vals))!=1 or vals[0]==act:continue
     node=(t,*dst,alt);assert node not in nodes
     nodes[node]=dict(tick=t,target=dst,actual=act,alternative=vals[0],parents=sorted({x[1] for x in inputs.values()}),accepted=qs)
     updates.setdefault(dst,{})[alt]=(vals[0],node);stats['conditional_target_root_pairs']+=1
   if root_alive and root in eff:root_alive=False;w=eff[root];root_overwrite=dict(tick=t,phase='write',record=w)
   for d,x in updates.items():
    if x:labels[d]=x
    else:labels.pop(d,None)
   for alt in (7,9):
    if any(alt in x for x in labels.values()):last_signal[str(alt)]=t
   # Existing complete audit established only G18 birth in this history.
   assert not any(x['kind']=='SEAL' for x in life(z))
  assert h.hexdigest()==seg['logical_sha256'] and num==seg['count']
 assert n==end-start+1 and last==a['terminal_sha256']==r['terminal_sha256']
 terminal=[]
 for d,labs in labels.items():
  for alt,(x,node) in labs.items():
   assert nodes[node]['actual']==v.fs(c,a['terminal']['bodies'][d[0]])[d[2]]
   terminal.append(dict(target=d,root_alt=alt,alternative=x,node=node))
 out=dict(status='FACTUAL_TAIL_CONDITIONAL_OUTPUT_SIGNAL_AUDITED',start=start,end=end,checked_rows=n,terminal_sha256=last,raw_tail_sha256=ds.hexdigest(),root=own,direct_reads=direct_reads,direct_word_uses=direct_words,first_overwrite=root_overwrite,conditional_stats=dict(stats),last_signal=last_signal,conditional_terminal=terminal,conditional_dag={':'.join(map(str,node)):nodes[node] for node in sorted(nodes)},native_calls=0,boundary='Only actual exact operand and word reads; conditional arithmetic propagation with fixed actual operations and other input values, no complete alternative trajectory. Absence under conservative trace is not absence of all historical causal effect.')
 (A/'g18_consumed_output_tail.json').write_text(json.dumps(out,indent=2,sort_keys=True)+'\n')
 print({x:out[x] for x in ('checked_rows','first_overwrite','conditional_stats','last_signal','conditional_terminal')});print('direct reads/word uses',len(direct_reads),len(direct_words),'nodes',len(nodes))
if __name__=='__main__':main()
