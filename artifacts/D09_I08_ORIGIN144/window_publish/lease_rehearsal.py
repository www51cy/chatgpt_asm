"""Minimal external lease record rehearsal, strictly fixture-only, no execution.
Actual latest/CAS/readback are performed by authorized Git API caller, not by this file.
"""
import json,hashlib,sys
from pathlib import Path
def J(o):return json.dumps(o,sort_keys=True,separators=(',',':')).encode()
def H(b):return hashlib.sha256(b).hexdigest()
def require(ok,msg):
    if not ok:raise ValueError(msg)
def anchor(pointer,raw):
    m=json.loads(raw)
    require(H(raw)==pointer['manifestSHA'] and raw==J(m),'manifest bytes')
    require(m['schema']=='ASM-V2-remote-window-1','schema')
    q=m['proof']['seal'];t=q['state']['token']
    require(q['mode']=='fixture' and q['status']=='PAUSED' and q['state']['identity']['run']=='I08-fixture-v1','rehearsal requires fixture pause')
    u=m['units']
    require(u==pointer['unit']==t['u'] and 0<u<4352,'unit')
    require(pointer['anchor']==m['anchor']==H(J(q)),'anchor')
    require(pointer['previous']==m['previous'] and not t['locked'],'previous/lock')
    return dict(unit=u,anchor=m['anchor'],manifestSHA=H(raw),first=u+1,last=4352)
def initial(pointer,raw,branch,head):
    require(branch=='i08-window-lease-rehearsal-20261220','isolated branch only')
    a=anchor(pointer,raw)
    q=dict(schema='ASM-CAS-LEASE-REHEARSAL-1',scope='fixture-rehearsal-no-execution',
      branch=branch,latest=a,sourceHead=head,ticketsUsed=0,status='ATTEMPT_RECORDED_NO_EXECUTION',
      execution='NOT_AUTHORIZED')
    q['attemptID']=H(J(q));return q
def reserve(state,pointer,raw,receipt,classification):
    require(state['schema']=='ASM-CAS-LEASE-REHEARSAL-1' and state['scope']=='fixture-rehearsal-no-execution' and state['execution']=='NOT_AUTHORIZED','not rehearsal')
    require(state['status']=='ATTEMPT_RECORDED_NO_EXECUTION' and state['ticketsUsed']==0,'already consumed')
    require(state['latest']==anchor(pointer,raw),'latest changed')
    require(receipt['stateSHA']==H(J(state)) and receipt['verifiedReadback'] is True and len(receipt['commit'])==40,'readback')
    require(classification=='SIMULATED_INFRA_LOSS_NO_MACHINE_RAN','not simulated classified loss')
    n=dict(state);n.update(status='RECOVERY_RESERVED_NO_EXECUTION',ticketsUsed=1,
      priorReceipt=receipt,classification=classification,
      chargedUpperBound=state['latest']['last']-state['latest']['unit'])
    n['recoveryID']=H(J(n));return n
if __name__=='__main__':
    op,pointer,manifest,*args=sys.argv[1:]
    pointer=json.loads(Path(pointer).read_bytes());raw=Path(manifest).read_bytes()
    if op=='initial':z=initial(pointer,raw,*args)
    elif op=='reserve':
        state,receipt,classification=args
        z=reserve(json.loads(Path(state).read_bytes()),pointer,raw,json.loads(Path(receipt).read_bytes()),classification)
    else:raise ValueError(op)
    sys.stdout.buffer.write(J(z))
