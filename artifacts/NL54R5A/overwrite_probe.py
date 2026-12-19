"""Constructed diagnostic, not a natural witness. Test changed-sensitive revival on a known natural gate."""
import sys,json,copy,hashlib
from pathlib import Path
R=Path(__file__).resolve().parent;sys.path.insert(0,str(R/'dependency/nl71'))
from audit_relay import T71,state_sha
from asm_core.experiments.nl15_full_state_panel_audit import restore_state,snapshot_state
S=json.loads((R/'dependency/results/P59_checkpoint.json').read_text());assert state_sha(S)=='a987906836771bc8e0c2588e501733d2b4a5b088d5200966ca5ac35f092601d3'
p=restore_state(copy.deepcopy(S),T71);t=817126
for k in range(816049,t):
 p.step(k);p.trace.clear();p.copy_writes.clear();p.uid_before.clear();p.uid_after.clear()
C=snapshot_state(p);out=[]
for v in (0,1,2):
 q=restore_state(copy.deepcopy(C),T71);n=q.nodes[59];n.pc=11;n.fault=True;n.halt=False;n.mem[90]=v
 g=len(q.generic_writes);r=len(q.revivals);q.step(t);n=q.nodes[59]
 gate=[x for x in q.generic_writes[g:] if x['uid']==59];assert len(gate)==1 and gate[0]['address']==90 and gate[0]['new']==0
 out.append(dict(old=v,gate=gate[0],revivals=q.revivals[r:],post_pc=n.pc,post_fault=n.fault,post_value=n.mem[90],post_snapshot_sha=state_sha(snapshot_state(q))))
assert [x['post_value'] for x in out]==[0,0,0]
assert not out[0]['revivals'] and all(any(y['uid']==59 for y in x['revivals']) for x in out[1:])
assert out[0]['post_fault'] and all(not x['post_fault'] for x in out[1:])
(R/'overwrite_probe.json').write_text(json.dumps(out,indent=2));print(json.dumps(out,indent=2))
