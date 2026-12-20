"""Pure A-candidate calculation. No IO authorization, execution, restore or retry.
The trusted receipt/lease predicates are externally audited facts, not booleans supplied by a runner.
"""
import json
from pathlib import Path
N=1164297
W=69632
CAP=N+W
ZERO='0'*64
def end(u):
    if type(u) is not int or not 0<=u<N:raise ValueError('u')
    return min((u//W+1)*W,N)
def charge(u):
    if not 0<u<N:raise ValueError('no already-published positive anchor or terminal')
    return end(u)-u
def ticket(*,published,actual_latest,mode,old_process_dead,infra_loss,scientific_error,receipt_readback,reserved,requested_first,requested_last):
    """Math/structure precheck only. A/D must verify evidence behind flags and external CAS.
    A spent ticket remains consumed even if the retry never starts.
    """
    u,anchor=published
    if mode!='origin' or not isinstance(anchor,str) or len(anchor)!=64 or anchor==ZERO or any(c not in '0123456789abcdef' for c in anchor):raise ValueError('origin anchor required')
    if published!=actual_latest:raise ValueError('not latest')
    if reserved!=0:raise ValueError('one global recovery ticket only')
    if not old_process_dead or not infra_loss or scientific_error or not receipt_readback:raise ValueError('evidence gate')
    b=end(u);c=charge(u)
    if requested_first!=u+1 or requested_last!=b:raise ValueError('not exact remaining original window')
    if c>W or N+c>CAP:raise ValueError('budget')
    return dict(anchor=anchor,published=u,first=u+1,last=b,chargedUpperBound=c,totalPhysicalCallsUpperBound=N+c,ticketsAfterReservation=1,execution='NOT_AUTHORIZED')
def verify(mid,terminal,base):
    # Exhaustive integer domain of anchor positions, not natural transitions.
    count=0;maximum=0;minv=W;boundaries=[]
    for u in range(N):
        b=end(u);v=b-u
        assert 1<=v<=W and b<=N
        if u>0:
            assert charge(u)==v and N+v<=CAP
            maximum=max(maximum,v);minv=min(minv,v);count+=1
        if u%W==0:boundaries.append(dict(start=u,end=b,units=v))
    assert len(boundaries)==17 and sum(x['units'] for x in boundaries)==N and maximum==W
    # Actual remote fixture proof: accepted prefix is strictly monotone, not replay-authorized.
    import hashlib
    def rd(p):
        b=Path(p).read_bytes();return json.loads(b),hashlib.sha256(b).hexdigest()
    a,ah=rd(base);m,mh=rd(mid);z,zh=rd(terminal)
    for old,new,h in ((a,m,ah),(m,z,mh)):
        assert new['previous']==h and new['proof']['seal']['prev']==old['anchor']
        assert new['proof']['seal']['first']==old['units']+1
    assert [a['units'],m['units'],z['units']]==[272,2177,4352]
    assert m['proof']['seal']['state']['token']['u']==2177
    real=dict(units=[272,2177,4352],newUnits=[1905,2175],midSHA=mh,endSHA=zh,publishedChainMonotoneNoDuplicateAcceptedPrefix=True)
    # Hypothetical cases: these are not real origin anchors or receipts.
    dummy='1'*64;u=W;kwargs=dict(published=(u,dummy),actual_latest=(u,dummy),mode='origin',old_process_dead=True,infra_loss=True,scientific_error=False,receipt_readback=True,reserved=0,requested_first=u+1,requested_last=2*W)
    ok=ticket(**kwargs);assert ok['chargedUpperBound']==W
    cases=dict(no_first_anchor=dict(published=(0,dummy),actual_latest=(0,dummy),requested_first=1,requested_last=W),
      terminal=dict(published=(N,dummy),actual_latest=(N,dummy),requested_first=N+1,requested_last=N),
      stale=dict(actual_latest=(u+1,dummy)),wrong_anchor=dict(actual_latest=(u,'2'*64)),second_replay=dict(reserved=1),
      process_alive=dict(old_process_dead=False),unknown_infrastructure=dict(infra_loss=False),scientific_failure=dict(scientific_error=True),unconfirmed_ticket=dict(receipt_readback=False),
      replay_published=dict(requested_first=u),skip_prefix=dict(requested_first=u+2),overrun=dict(requested_last=2*W+1),
      fixture_as_natural=dict(mode='fixture',published=(2177,m['anchor']),actual_latest=(2177,m['anchor']),requested_first=2178,requested_last=end(2177)))
    rejected=[]
    for name,patch in cases.items():
        try:ticket(**dict(kwargs,**patch))
        except ValueError:rejected.append(name)
        else:raise AssertionError('accepted '+name)
    return dict(physicalTrajectoryUnits=N,normalUnits=N-1,maximumExtraCalls=W,maximumPhysicalCalls=CAP,numberOfWindows=len(boundaries),windowBounds=boundaries,enumeratedPositiveAnchors=count,maximumCharge=maximum,minimumCharge=minv,realFixturePrefixEvidence=real,hypotheticalTicket=ok,rejections=rejected,execution='NOT_AUTHORIZED',naturalUnits=0,fixtureUnits=0)
if __name__=='__main__':
    import sys
    print(json.dumps(verify(*sys.argv[1:]),indent=2,sort_keys=True))
