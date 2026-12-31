"""D M2: bounded fixed legal probes and independently anchored archived single-transition comparisons. No new natural run."""
import argparse,pathlib,sys,gzip,json,itertools,collections,hashlib
p=argparse.ArgumentParser();p.add_argument('--repo',type=pathlib.Path,required=True);p.add_argument('--out',type=pathlib.Path,required=True);a=p.parse_args()
folder=a.repo/'artifacts/M2_STRUCTURAL_CONSTRUCTION';sys.path.insert(0,str(folder))
import m2_candidate as M
import u1r
st=M.st
calls=collections.Counter();phase='fixed'
orig_step=u1r.step;orig_advance=u1r.advance_state
def step(*args,**kwargs):
 calls[phase+':step']+=1;return orig_step(*args,**kwargs)
def advance(*args,**kwargs):
 calls[phase+':advance_state']+=1;return orig_advance(*args,**kwargs)
u1r.step=step;u1r.advance_state=advance
def kinds(e,k):return [x for x in e if x['kind']==k]
def edit(m,changes):
 for k,v in changes.items():m=m.with_material_cell(k,v)
 return m
def dif(a,b):return [[j,k,x,y] for j,(ra,rb) in enumerate(zip(a,b)) for k,(x,y) in enumerate(zip(ra,rb)) if x!=y]
words=list(itertools.product(range(3),repeat=3));formation=[];dormant=[];wide=[];ack=[]
# Real producer (not override) for each content; formation & replacement, same map, true copy.
for payload in words:
 m=M.make_fixture(pair_base0_word=(1,)+payload)
 n,e=m.step();y=M._map_of((1,)+payload);fs=kinds(e,'M2_FORM');assert len(fs)==1 and n.material[8:12]==(1,)+payload
 z,ze=M.counterfactual_step(n,suppress_positions=(0,4));assert z.material[80:83]==y and [x['identity'][1] for x in kinds(ze,'M2_PRODUCE')]==[8]
 formation.append({'payload':payload,'output':y,'formed_P':n.material[8:12],'B_produces':True,'output_matches':z.material[80:83]==y})
 # Independent feedback on a previously dormant B, not same-step producer.
 for bpay in words:
  b=edit(m,dict(zip(range(8,16),(0,)+bpay+(1,0,0,0))))
  bn,be=b.step();ids=[x['identity'][1] for x in kinds(be,'M2_FEEDBACK')]
  assert 8 not in [x['identity'][1] for x in kinds(be,'M2_PRODUCE')]
  match=payload==bpay;assert (12 in ids)==match and bn.material[8]==int(match)
  dormant.append({'A_payload':payload,'B_payload':bpay,'B_feedback':12 in ids,'B_token':bn.material[8]})
# Native inherited input variation same legal initial fixture, exactly one step per end.
for v in (0,0x10ffff):
 m=M.make_fixture(tape=(v,)*64);n,e=m.step()
 wide.append({'token':v,'outputs':n.material[80:83],'B':n.material[8:16],'P':len(kinds(e,'M2_PRODUCE')),'F':len(kinds(e,'M2_FEEDBACK')),'form':len(kinds(e,'M2_FORM')),'credit':n.state.base.credit,'events':[x['kind'] for x in e]})
# First form, then independently replace ack counter on allocated row and inspect same next-step function.
m=M.make_fixture();m,e=m.step()
for a0 in range(3):
 for a1 in range(3):
  z=edit(m,{5:a0,13:a1});n,e=z.step()
  ack.append({'initial_ack':(a0,a1),'output':n.material[80:83],'P':len(kinds(e,'M2_PRODUCE')),'F':len(kinds(e,'M2_FEEDBACK')),'new_ack':(n.material[5],n.material[13])})
# State change vs event count, repeated clearing only internal temporal boundary.
m=M.make_fixture();bound=[]
for j in range(4):
 n,e=m.step()
 bound.append({'step':j+1,'output_changes':sum(m.material[k]!=n.material[k] for k in M.OUTPUT_CELLS),'material_changes':sum(x!=y for x,y in zip(m.material,n.material)),'ack':(n.material[5],n.material[13]),'payload_A':n.material[0:4],'payload_B':n.material[8:12]});m=n
# Compare candidate active and exact legacy on identical certified archived preimages, never chaining active into original.
phase='archive'
folder=a.repo/'artifacts/U1_R_G1';raw=(folder/'world.jsonl.gz').read_bytes();pins={k:v for v,k in (l.split() for l in (folder/'SHA256SUMS').read_text().splitlines())}
assert hashlib.sha256(raw).hexdigest()==pins['artifacts/U1_R_G1/world.jsonl.gz']
plain=gzip.decompress(raw);assert hashlib.sha256(plain).hexdigest()==pins['artifacts/U1_R_G1/world.jsonl']
rows=[json.loads(l) for l in plain.splitlines()];assert len(rows)==320
out=[]
for i in range(0,len(rows),8):
 g=rows[i:i+8];f=g[0];w=u1r.World.from_base(u1r.BaseWorld(f['profile'],tuple(map(tuple,f['history'])),f['tick'],tuple(r['token'] for r in g)))
 for r in g:
  assert w.digest()==r['before']
  old,ev=step(w);assert old.digest()==r['after']
  # Compare active mode from exact same preimage to old committed state.
  rec={'segment':r['segment'],'profile':r['profile'],'tick':r['tick'],'slot1_before':w.base.rows[1][st.S],'slot1_legacy_after':old.base.rows[1][st.S],'old_digest':old.digest(),'legacy_accepted':len(ev['accepted']),'old_firstfills':ev['firstfill'],'legacy_credit':old.base.credit}
  try:
   new,ne=M.M2World(w).step()
   change=dif(old.base.rows,new.state.base.rows);hchange=dif(old.history,new.state.history)
   lost=[[(j,k),v,new.state.base.rows[j][k]] for rel in ev['accepted'] for (j,k),v in rel['writes'] if old.base.rows[j][k]==v and new.state.base.rows[j][k]!=v]
   firstlost=[(j,k,v,new.state.base.rows[j][st.M+k]) for j,k,v in ev['firstfill'] if new.state.base.rows[j][st.M+k]!=v]
   rec.update({'legal':True,'active_digest':new.state.digest(),'rows_diff':change,'history_diff':hchange,'credit_diff':old.base.credit-new.state.base.credit,'accepted_write_losses':lost,'firstfill_losses':firstlost,'events':ne})
  except Exception as ex:rec.update({'legal':False,'exception':type(ex).__name__+': '+str(ex)})
  out.append(rec);w=old
res={'reviewed':'936f4727ee494890ab31f0ae8043c52813ba83e1','formation_real_payload_sweep':formation,'dormant_consumer_sweep':dormant,'widechar':wide,'ack_sweep':ack,'boundary_changes':bound,'archive_paired_active':out,'legacy_native_calls':dict(calls),'new_natural_runs':0}
a.out.write_text(json.dumps(res,sort_keys=True,indent=2)+'\n')
print('fixed',len(formation),sum(v['B_feedback'] for v in dormant),len(dormant),wide,bound)
print('archive',collections.Counter((r['slot1_legacy_after'],r['legal'],r.get('exception')) for r in out))
print('legal diffs',sum(bool(r.get('rows_diff')) for r in out),sum(bool(r.get('history_diff')) for r in out),sum(bool(r.get('credit_diff')) for r in out),'losses',sum(len(r.get('accepted_write_losses',[])) for r in out),sum(len(r.get('firstfill_losses',[])) for r in out),'calls',calls)
