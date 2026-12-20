"""Zero-step identity and noninterfering state decode; never grant authorization."""
import json,sys,tempfile,os,base64
from pathlib import Path
assert 'D09_NATURAL_AUTHORIZATION' not in os.environ
root=Path(__file__).resolve().parents[3]
sys.path.insert(0,str(root/'artifacts/D09_I08_ORIGIN144_NATURAL_RUNNER_FREEZE'))
import natural_runner as n
manifest,sha=n.check_freeze_manifest()
ns,checks=n.load_derived_ledger()
rows=[]
with tempfile.TemporaryDirectory(dir=root) as d:
 p=Path(d)/'origin';p.mkdir()
 for fresh in [True,False]:
  run=ns['Run'](p,'origin',fresh)
  assert run.index==0 and run.root==json.loads((n.LONG/'origin.json').read_bytes())
  assert run.root['identity']==n.IDENTITY and run.root['digest']==n.ROOT_DIGEST
  image=run.prior['image'];decoded=n.decode_state(image)
  assert run.prior['image']==image and n.sha256_bytes(base64.b64decode(image))==n.ROOT_DIGEST
  rows.append(dict(fresh=fresh,root=run.root['digest'],identity=run.root['identity'],token=run.l.state(),decoded=decoded,mro=[x.__name__ for x in type(run).__mro__]))
  run.close()
print(json.dumps(dict(freezeSHA=sha,derived=checks,naturalUnits=0,rows=rows),indent=2))
