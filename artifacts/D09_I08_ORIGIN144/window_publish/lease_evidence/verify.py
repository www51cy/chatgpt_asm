import copy,json,sys
from pathlib import Path
sys.path.insert(0,'artifacts/D09_I08_ORIGIN144/window_publish')
from lease_rehearsal import *
w=Path(__file__).resolve().parent
p=json.loads((w/'latest.json').read_bytes()); m=(w/'manifest.json').read_bytes()
s=json.loads((w/'initial.json').read_bytes()); n=json.loads((w/'reserved.json').read_bytes())
r=json.loads((w/'attempt_receipt.json').read_bytes())
c='SIMULATED_INFRA_LOSS_NO_MACHINE_RAN'
assert J(initial(p,m,s['branch'],s['sourceHead']))==(w/'initial.json').read_bytes()
assert J(reserve(s,p,m,r,c))==(w/'reserved.json').read_bytes()
def changed(o,k,v):
    q=copy.deepcopy(o);q[k]=v;return q
cases={
 'duplicate':lambda:reserve(n,p,m,r,c),
 'wrong_unit':lambda:reserve(s,changed(p,'unit',2178),m,r,c),
 'wrong_anchor':lambda:reserve(s,changed(p,'anchor','0'*64),m,r,c),
 'wrong_manifest':lambda:reserve(s,p,m+b' ',r,c),
 'wrong_state_hash':lambda:reserve(s,p,m,changed(r,'stateSHA','0'*64),c),
 'unverified_receipt':lambda:reserve(s,p,m,changed(r,'verifiedReadback',False),c),
 'invalid_receipt_commit_length':lambda:reserve(s,p,m,changed(r,'commit','bad'),c),
 'scientific_error':lambda:reserve(s,p,m,r,'SCIENTIFIC_ERROR'),
 'unknown_loss':lambda:reserve(s,p,m,r,'UNKNOWN'),
 'main_branch':lambda:initial(p,m,'engineering/e1-e2-u1-matrix-contract',s['sourceHead']),
 'natural_scope':lambda:reserve(changed(s,'scope','natural'),p,m,r,c),
 'execution_authorized':lambda:reserve(changed(s,'execution','AUTHORIZED'),p,m,r,c),
}
results={}
for name,fn in cases.items():
    try:fn()
    except ValueError as e:results[name]=str(e)
    else:raise AssertionError('accepted '+name)
print(json.dumps(dict(negativeRejects=len(results),negatives=results,deterministicBytes=2,restoredSHA256=[H(J(s)),H(J(n))],machineUnits=0),sort_keys=True,indent=2))
