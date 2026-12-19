"""Two-hop material-carried relation, only when native grant is absent.
No extra relation register, address redirection, or synthetic native receipt.
Both hops are witnessed native program transfers; the second is a same-address
READ.  Existing history is consulted only at actual birth, with explicit cost.
"""
from collections import defaultdict
from math import gcd
from .u1_coexisting_branch_condition import CoexistingBranchPool

N=92
PB=48

def ancestral_paths(events, tick, producer, child, child_program):
    """Strict observational path certificates, not independent causal proofs."""
    birth=[b for b in events['events'] if b[0]=='BIRTH' and b[3]==producer and b[1]<tick]
    if len(birth)!=1 or len(child_program)!=44:
        return []
    born=birth[0][1]; grand=birth[0][2]
    checks=defaultdict(list); writes=defaultdict(list); trace=defaultdict(list); changes=defaultdict(list)
    for c in events['copy_checks']:
        if c['tick']<=tick and c['recipient'] in (producer,child): checks[c['recipient'],c['ptr']].append(c)
    for p in events['provenance']:
        if p['tick']<=tick and p['recipient'] in (producer,child):
            writes[p['recipient'],p['ptr']].append(p)
            if p['changed']:changes[p['recipient'],p['ptr']].append((p['tick'],'native'))
    for g in events['generic_writes']:
        if g['tick']<=tick and g['changed'] and g['uid'] in (producer,child): changes[g['uid'],g['address']].append((g['tick'],'gate'))
    for w in events['selfwrites_all']:
        if w['tick']<=tick and w['changed'] and w['writer'] in (producer,child): changes[w['writer'],w['ptr']].append((w['tick'],'self'))
    for x in events['trace']:
        if x['tick']<=tick and x['uid'] in (grand,producer): trace[tuple(x[k] for k in ('uid','tick','pc','op','ptr'))].append(x)
    def source(c):
        s=c.get('source')
        if not s or set(s)!= {'op','pc','ptr','tick','value'} or s['op']!=1 or not PB<=s['ptr']<N or s['tick']>=c['tick'] or s['value'] not in (0,1,2): return None
        if len(trace[c['writer'],s['tick'],s['pc'],1,s['ptr']])!=1:return None
        hits=trace[c['writer'],c['tick'],c['pc'],2,c['ptr']]
        if len(hits)!=1 or hits[0]['arg']!=0 or hits[0]['child']!=c['recipient'] or hits[0]['reg']!=s['value']:return None
        pp=[w for w in writes[c['recipient'],c['ptr']] if (w['tick'],w['writer'],w['instruction_pc'],w['new'],w['selfwrite'])==(c['tick'],c['writer'],c['pc'],s['value'],0)]
        if len(pp)!=1:return None
        return s,pp[0]
    ans=[]
    for j in range(PB,N):
        cs=checks[child,j]
        if not cs: continue
        c=cs[-1]; h=source(c)
        if c['writer']!=producer or not h or not c['actual_read'] or c['tick']<=born:continue
        s,p=h; v=s['value']
        if s['ptr']!=j or child_program[j-PB]!=v or s['tick']<=born:continue
        if any(t>c['tick'] or (t==c['tick'] and typ!='native') for t,typ in changes[child,j]):continue
        prior=[w for w in writes[producer,j] if w['changed'] and w['tick']<s['tick']]
        if not prior:continue
        origin=prior[-1]
        if origin['writer']!=grand or origin['selfwrite'] or origin['tick']>born or origin['new']!=v:continue
        if any(origin['tick']<=t<=s['tick'] and (t!=origin['tick'] or typ!='native') for t,typ in changes[producer,j]):continue
        # Any additional changed native write at the origin tick is ambiguous.
        if sum(t==origin['tick'] and typ=='native' for t,typ in changes[producer,j])!=1:continue
        first=[x for x in checks[producer,j] if (x['tick'],x['writer'],x['pc'])==(origin['tick'],grand,origin['instruction_pc'])]
        if len(first)!=1:continue
        k=source(first[0])
        if not k or k[0]['value']!=v:continue
        q=k[0]['ptr']; stride=(j-q)%N
        if gcd(stride,N)!=1:continue
        ans.append(dict(tick=c['tick'],source=q,intermediate=j,destination=j,stride=stride,value=v,
                        origin_tick=origin['tick'],origin_read=k[0]['tick'],read_tick=s['tick'],grandparent=grand,
                        producer=producer,child=child))
    return sorted(ans,key=lambda x:(x['tick'],x['destination'],x['source'],x['stride']))

class AncestralRelationCompositionPool(CoexistingBranchPool):
    def __init__(self,*a,**kw):
        super().__init__(*a,**kw)
        self.ancestral_relation_events=[]

    def _grant_birth_relation(self,tick,producer,child):
        super()._grant_birth_relation(tick,producer,child)
        if child in self.delivery_stride:return
        node=self.nodes.get(child)
        if node is None or not node.live:return
        events={k:getattr(self,k) for k in ('events','copy_checks','provenance','generic_writes','selfwrites_all','trace')}
        candidates=ancestral_paths(events,tick,producer,child,node.mem[PB:])
        if not candidates:return
        hit=candidates[-1]
        self.delivery_stride[child]=hit['stride']
        self.ancestral_relation_events.append(dict(hit,birth_tick=tick,candidates=len(candidates)))
        self.delivery_events.append(dict(kind='grant',tick=tick,uid=child,producer=producer,
            origin='two_hop_material_relation',relation_tick=hit['tick'],source=hit['source'],
            destination=hit['destination'],stride=hit['stride'],state_cost='one stride token'))

    def profile_record(self):
        d=super().profile_record();d['ancestral_relation_composition']='native grant priority; exact two-hop native program READ material chain at otherwise ungranted birth; one existing stride token; history lookup at birth';return d
