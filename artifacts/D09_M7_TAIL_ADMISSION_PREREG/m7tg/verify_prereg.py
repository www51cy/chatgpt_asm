"""Real import, pure plan and refusal tests. No source scene, no live approval, no advance."""
import hashlib,importlib.util,json,subprocess,sys,tempfile
from pathlib import Path
H=lambda b:hashlib.sha256(b).hexdigest()
new=Path(sys.argv[1]).resolve(); old_approval=Path(sys.argv[2]).resolve()
spec=importlib.util.spec_from_file_location('candidate',new);m=importlib.util.module_from_spec(spec);spec.loader.exec_module(m)
plan=json.loads(subprocess.check_output([sys.executable,'-B',str(new),'plan']))
assert len(plan)==12 and plan[0]['initial']==[2244,2244,4620] and plan[-1]['final']==[2448,2448,5040]
assert [x['tick'] for x in plan]==list(range(133,145)) and all(a['final']==b['initial'] for a,b in zip(plan,plan[1:]))
assert sum(x['actual'] for x in plan)==sum(x['reference'] for x in plan)==204 and sum(x['transactions'] for x in plan)==420 and sum(x['publish'] for x in plan)==1 and plan[-1]['publish']
assert H((m.ROOT/'m7tc/closure.py').read_bytes())==m.CLOSURE and H((m.ROOT/'m7tc/resume.py').read_bytes())==m.RESUME and H((m.REPO/'run/integrated/authority/ledger.db').read_bytes())==m.p.DB
neg={}
with tempfile.TemporaryDirectory() as t:
 q=Path(t);work=q/'work'
 for name,ap in [('missing',q/'missing'),('old',old_approval)]:
  r=subprocess.run([sys.executable,'-B',str(new),'run',str(q/'source'),str(q/'evidence'),str(work),str(ap),'133'],capture_output=True)
  assert r.returncode==1 and b'NO_NEW_AUTHORIZATION' in r.stderr and not list(q.iterdir());neg[name]={'exit':r.returncode,'work_created':False,'lock_created':False}
print(json.dumps(dict(status='PREREG_WAIT_D_ACTUAL_SOURCE_QUALIFY',candidate_sha256=H(new.read_bytes()),plan_ticks=12,planned_actual=204,planned_reference=204,planned_transactions=420,planned_publication=1,initial=plan[0]['initial'],final=plan[-1]['final'],dependencies_pins=3,negative=neg,new_advances=0,new_authority_transactions=0,new_reference=0,actual_source_qualified=False,positive_path_executed=False),sort_keys=True,indent=2))
