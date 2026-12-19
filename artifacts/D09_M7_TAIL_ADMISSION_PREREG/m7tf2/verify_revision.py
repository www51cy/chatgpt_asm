"""Zero-advance comparison and negative guards; no ASM imports, no live approval."""
import hashlib, importlib.util, json, pathlib, subprocess, sys, tempfile
from unittest.mock import patch
H=lambda b:hashlib.sha256(b).hexdigest()
P=pathlib.Path(__file__).resolve().parent
old=pathlib.Path(sys.argv[1]).resolve(); old_approval=pathlib.Path(sys.argv[2]).resolve()
s=old.read_text(); assert H(old.read_bytes())=='be34ce127c00ec98e642cba83ca3ac57335d11e5e2e1ce53bceae69fe26e6bd3'
assert H(old_approval.read_bytes())=='24f7b16e98c633bcdc335abfaee373cdf0d08745790d3a7d34c669a945f9e6a7'
edits=[('"""Proposed six short calls for the interrupted 132nd tick; no default live run."""','"""Stable-host six-cut continuation of tick132; no default live run."""'),('import fcntl, hashlib, json, os, resource, shutil, sqlite3, sys, time','import fcntl, hashlib, json, os, resource, shutil, socket, sqlite3, sys, time'),("decision='A_SLICE132_AFTER_D_READY',source_commit=SOURCE","decision='A_STABLE_HOST_SLICE132_AFTER_D_READY',failed_attempt_commit='03ba1cb700823a6fe83dfa09ba3cf2a2e97fc119',authorized_host='d282-run',source_commit=SOURCE"),("    x=source_check(root,source,evidence)\n","    need(work.parent.is_dir() and not work.parent.is_symlink(),'work parent must exist')\n    need(socket.gethostname()=='d282-run' and Path('/etc/machine-id').read_text().strip()=='e801c4db80a644fda3962a0280812f08' and Path('/proc/sys/kernel/random/boot_id').read_text().strip()=='9afa5472-9280-40fc-a5e6-5f1911aebac8','qualified host identity')\n    x=source_check(root,source,evidence)\n"),("            need(time.monotonic()-start<12,'no time reserve for mutating group')\n",''),("            elapsed=time.monotonic()-start;need(elapsed<20,'slice wall limit exceeded')","            elapsed=time.monotonic()-start")]
for a,b in edits: assert s.count(a)==1; s=s.replace(a,b)
new=P/'slice132.py'; assert s.encode()==new.read_bytes(); compile(s,str(new),'exec')
plan=lambda f:subprocess.check_output([sys.executable,'-B',str(f),'plan'])
assert plan(old)==plan(new)
spec=importlib.util.spec_from_file_location('candidate',new); m=importlib.util.module_from_spec(spec); spec.loader.exec_module(m)
neg={}
with tempfile.TemporaryDirectory() as tmp:
 t=pathlib.Path(tmp); work=t/'work'; src=t/'source'; ev=t/'ev'; root=t/'root'
 for n,ap in [('missing',t/'missing'),('stopped',old_approval)]:
  r=subprocess.run([sys.executable,'-B',str(new),'run',str(root),str(src),str(ev),str(work),str(ap),'0'],capture_output=True)
  assert r.returncode==1 and b'NO_NEW_AUTHORIZATION' in r.stderr and not work.exists() and not work.with_name('work.tf.lock').exists(); neg[n]='rejected before work/lock'
 # Inject a gate return ONLY for isolated guard tests; no valid approval is generated.
 with patch.object(m,'gate',return_value='fixture'),patch.object(m,'source_check',side_effect=AssertionError('must not reach source')),patch.object(m.socket,'gethostname',return_value='wrong-host'):
  for k,w,expected in [(0,t/'missing-parent'/'work','work parent must exist'),(0,work,'qualified host identity'),(-1,work,'slice range'),(6,work,'slice range')]:
   try:m.run(root,src,ev,w,t/'unused',k)
   except ValueError as e:assert str(e)==expected; neg[expected+(' '+str(k) if expected=='slice range' else '')]='rejected before source/work/lock'
   else:raise AssertionError(expected)
 assert not list(t.iterdir())
r={'old_sha256':H(old.read_bytes()),'new_sha256':H(new.read_bytes()),'protocol_sha256':H((P/'PROTOCOL.md').read_bytes()),'exact_allowed_text_edits':len(edits),'plan_byte_identical':True,'plans':6,'negative':neg,'new_advances':0,'new_authority_transactions':0,'new_reference':0,'positive_path_executed':False,'status':'CANDIDATE_WAIT_D'}
print(json.dumps(r,sort_keys=True,indent=2))
