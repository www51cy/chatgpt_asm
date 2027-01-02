"""Zero native transitions: select unique new-relative-root completed G12 return path and recover full factual/edited checkpoints plus fixed factual suffix."""
import copy,gzip,json,hashlib,sys,collections as C
from pathlib import Path
import verify_natural_once as v
import relative_kernel as k
import prepare_origin as p
HERE=Path(__file__).resolve().parent;OUT=HERE/'natural_continue_03'
def load(f):return json.loads(f.read_text())
a=load(OUT/'organization_trace.json');r=load(OUT/'result.json')
# Unique relative-root path into a final field of the last natural birth.
b=max(a['births'],key=lambda x:x['tick'])
choices=[(f['field'],l) for f in b['final_fields'] for l in f['loops'] if l['root']['mode']=='relative']
assert len(choices)==1 and b['generation']==12
field,loop=choices[0];root=loop['root'];t=root['tick'];j,ep,g=root['target']
assert t<b['tick']<r['last_tick']
c=load(OUT/'start.json')['payload']['config'];cut=None;rows=0;h=hashlib.sha256();birth=None;effective=C.Counter();child=tuple(b['handle'])
for seg in r['segments']:
 if seg['first_tick']+seg['count']<t:continue
 fp=OUT/seg['file'];assert v.sha_file(fp)==seg['gzip_sha256']
 for line in gzip.open(fp,'rb'):
  z=json.loads(line);tick=z['tick']+1;e=z['event']
  if tick==t:
   cut=z['after'];assert cut['bodies'][j]['epoch']==ep
   assert v.val(e['pre_rel'][j]['trits'][g*5:g*5+5])==root['alternative'] and v.val(cut['bodies'][j]['trits'][g*5:g*5+5])==root['actual']
   assert z['after_sha']==v.checkpoint_sha(c,cut)
   qs=[q for q in e['accepted'] if q['kind']=='WRITE' and q['target']==j*40+g]
   assert len(qs)==len(root['accepted']) and all(q['raw'][0]>=235 and q['value']==root['actual'] for q in qs)
  if tick<=t:continue
  rows+=1;h.update(line)
  if tick==b['tick']:
   q=z['after']['bodies'][child[0]];assert q['epoch']==child[1] and q['status']==2
   birth=v.fs(c,q);assert birth[field]==loop['last']['actual']
  if tick>b['tick']:
   groups=C.defaultdict(list)
   for q in e['accepted']:
    if q['kind']=='WRITE':groups[q['target']].append(q)
   for addr,qs in groups.items():
    if not any((q['actor'],e['pre_rel'][q['actor']]['epoch'])==child for q in qs):continue
    jj,ff=divmod(addr,40);before=v.val(e['pre_rel'][jj]['trits'][ff*5:ff*5+5])
    if before!=qs[0]['value']:effective['G12_effective_target_changes']+=1
assert cut and birth and rows==r['last_tick']-t
def cp(s):
 x={'config':c,'state':s};return v.canon({'payload':x,'sha256':v.sha_bytes(v.canon(x).encode())})
factual=cp(cut);alt=copy.deepcopy(cut);alt['bodies'][j]['trits'][g*5:g*5+5]=v.enc(root['alternative'],5);alternative=cp(alt)
for data in (factual,alternative):
 cc,ss=k.restore(data);assert k.checkpoint(cc,ss)==data
assert cut['tick']==alt['tick']==t and cut['cursor']==alt['cursor']==t
expected=copy.deepcopy(alt);expected['bodies'][j]['trits'][g*5:g*5+5]=cut['bodies'][j]['trits'][g*5:g*5+5];assert expected==cut
_,_,tape,_=p.prepare(sys.argv[1]);tokens=tape[t-136976:r['last_tick']-136976];assert len(tokens)==rows
result=dict(status='ZERO_TRANSITION_MATCHED_CAUSAL_COMPARISON_PREPARED_NOT_AUTHORIZED',selection='unique relative-exclusive root in completed G12 final birth return path',cut_tick=t,end_tick=r['last_tick'],counterfactual_budget=rows,
 factual_checkpoint=json.loads(factual),alternative_checkpoint=json.loads(alternative),factual_checkpoint_sha256=v.sha_bytes(factual.encode()),alternative_checkpoint_sha256=v.sha_bytes(alternative.encode()),
 edit=dict(handle=[j,ep],field=g,actual=root['actual'],prior=root['alternative']),witness=loop,factual_child=child,factual_birth_tick=b['tick'],factual_birth_material=birth,
 factual_terminal_sha256=r['terminal_sha256'],factual_suffix_logical_sha256=h.hexdigest(),factual_postbirth=effective,token_count=len(tokens),fixed_token_utf8_sha256=v.sha_bytes(''.join(map(chr,tokens)).encode()),native_calls=0,
 boundary='Factual suffix already run, no replay necessary. Alternative is a legal but explicitly externally intervened full state, not natural history; fixed all other state/physical law/future original tokens. Test full trajectory once only upon new explicit authorization; not a universal necessary-mechanism test.')
(OUT/'next_causal_seed.json').write_text(json.dumps(result,indent=2,sort_keys=True)+'\n')
print(json.dumps({k:z for k,z in result.items() if k not in ('factual_checkpoint','alternative_checkpoint','witness','factual_birth_material')},sort_keys=True))
