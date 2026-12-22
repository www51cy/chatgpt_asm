"""Candidate transient packed request composition, not a public law or D04 micro-cost proof."""
import collections,gzip,hashlib,json,pathlib,sys
from unittest.mock import patch
P=pathlib.Path(__file__).resolve().parent
ROOT=P.parents[2]
sys.path.insert(0,str(P))
from verify_unified import archive,st,u1r
from u1r import transition as tr
from u1r.relations import _compose_derived
from u1r.observe import observe_history
from verify_formation_cost import boundary
assert __debug__
WIDTH=(32,2,7,7,2,2,41,41,1)+(2,)*92+(64,)
assert len(WIDTH)==102 and sum(WIDTH)==383
OFF=tuple(sum(w+2 for w in WIDTH[:k]) for k in range(len(WIDTH)))
STRIDE=sum(WIDTH)+2*len(WIDTH)
BITS=st.C*STRIDE
assert BITS==1761
EMPTY,SINGLE,CONFLICT,ACCEPTED=range(4)
def packed_compose(rows,rels,t,*,permit=None,stats=None):
    """Four tag states plus singleton value per actual field; no value-set or union map.
    Private domain: derived requests with writes fitting the canonical U1-R field widths.
    Host rels/ordering, guards, result copy and observer are outside this payload bound.
    """
    rels=tuple(sorted(rels,key=lambda r:(r.actor,r.address)))
    tab=0;counts=collections.Counter()
    def pos(k):
        j,f=k;return j*STRIDE+OFF[f],WIDTH[f]
    def get(k):
        p,w=pos(k);return (tab>>p)&3,(tab>>(p+2))&((1<<w)-1)
    def set_(k,tag,v):
        nonlocal tab
        p,w=pos(k);mask=((1<<(w+2))-1)<<p
        tab=(tab&~mask)|((tag|(v<<2))<<p)
        assert tab.bit_length()<=BITS
    for r in rels:
        for k,v in r.reads:
            if not st.field_key(k) or type(v) is not int or rows[k[0]][k[1]]!=v:raise ValueError('invalid or stale relation read')
            counts['read_checks']+=1
        for k,v in r.writes:
            if not st.field_key(k) or type(v) is not int:raise ValueError('invalid relation write')
            p,w=pos(k)
            if not 0<=v<1<<w:raise ValueError('outside packed derived-write domain')
            tag,old=get(k);counts['requests']+=1
            if tag==EMPTY:set_(k,SINGLE,v)
            elif tag==SINGLE and old!=v:set_(k,CONFLICT,0)
    accepted=[]
    for r in rels:
        if any(get(k)[0]==CONFLICT for k,v in r.writes):continue
        if permit is not None and not permit(r):continue
        accepted.append(r)
        for k,v in r.writes:
            tag,old=get(k);assert tag in (SINGLE,ACCEPTED) and old==v
            set_(k,ACCEPTED,v);counts['accepted_requests']+=1
    # Reconstruct whole candidate state without a second field-value union table.
    # The immutable host result is publication representation, not claimed free physical scratch.
    result=[];conflict=[]
    for j in range(st.C):
        row=[]
        for f in range(len(WIDTH)):
            tag,v=get((j,f));counts['field_visits']+=1
            if tag==CONFLICT:conflict.append((j,f))
            row.append(v if tag==ACCEPTED else rows[j][f])
        result.append(tuple(row))
    result=tuple(result);counts['relations']=len(rels);counts['conflict_fields']=len(conflict)
    counts['packed_bit_length']=tab.bit_length()
    if stats is not None:stats.append(dict(counts))
    if not st.legal(result,t):return rows,(),tuple(conflict),'Q_REJECT'
    return result,tuple(accepted),tuple(conflict),'COMMIT'
def root(rs):
    a=rs[0]; w=u1r.World.from_base(st.World(a['profile'],tuple(map(tuple,a['history'])),a['tick'],tuple(r['token'] for r in rs)))
    assert w.digest()==a['before'];return w
def replay(w,formation=False,reverse=False):
    if not formation:return u1r.step(w,reverse)
    n,*trace=tr.evolve_history(w,reverse,formation_trial=True)
    return n,observe_history(w,n,trace)
def sha(x):return hashlib.sha256(x).hexdigest()
def formation_archive():
    p=ROOT/'artifacts/U1_R_UNIFIED/formation_integration_world.jsonl.gz'
    b=p.read_bytes(); raw=gzip.decompress(b)
    assert sha(raw)=='6e9cd98b0cdb761d6b71c3f2de7a488bf2da12944652054351d5c890e99bb0e0'
    groups=collections.defaultdict(list)
    for line in raw.splitlines():
        r=json.loads(line);groups[(r['label'],*r['key'])].append(r['event'])
    assert len(groups)==80 and sum(map(len,groups.values()))==600
    return groups,sha(b),sha(raw)
def main(out):
    g,z,r=archive('G1');f,fz,fr=formation_archive()
    checks=collections.Counter(); maxima=collections.Counter(); receipts=[]
    for label,groups,trial in [('default',g,False),('formation',f,True)]:
        for key,rs in groups.items():
            w=root(rs);records=[]
            for ref in rs:
                base,event=replay(w,trial)
                assert st.enc(event)==st.enc({k:ref[k] for k in event})
                stats=[]
                def compose(rows,rels,t,*,permit=None):return packed_compose(rows,rels,t,permit=permit,stats=stats)
                with patch.object(tr,'_compose_derived',compose):
                    n,e=replay(w,trial);rn,re=replay(w,trial,True)
                    assert (n,e)==(base,event)==(rn,re)
                    assert u1r.World.restore(n.checkpoint())==n
                checks[label+'_events_exact']+=1;checks['reverse_restore']+=1
                for a in stats:
                    for k,v in a.items():maxima[k]=max(maxima[k],v)
                records.append({'tick':e['tick'],'event_sha256':sha(st.enc(e)),'stats':stats})
                w=n
            receipts.append({'label':label,'key':key,'records':records})
    # Actual old legal boundary: no new credit and no altered public transition.
    w=boundary('unified',0)
    n,e=replay(w,True);assert e['status']=='CREDIT_REJECT' and len(e['offered'])==69
    with patch.object(tr,'_compose_derived',packed_compose):
        assert replay(w,True)==(n,e)
    X,*_,rels,cost=tr.prepare(w.base)
    assert len(rels)==69
    stress=[]
    # Pure combination stress, all offered requests (not a physical submission).
    for permit in (None,lambda r:False):
        a=_compose_derived(X,rels,w.base.tick,permit=permit)
        s=[];b=packed_compose(X,rels,w.base.tick,permit=permit,stats=s)
        assert a==b==packed_compose(X,tuple(reversed(rels)),w.base.tick,permit=permit)
        stress.append({'permit':'all' if permit is None else 'none','status':a[3],'accepted':len(a[1]),'conflict':a[2],'stats':s})
    result={'status':'EXACT_PACKED_COMPOSITION_BOUNDED_ENGINEERING','input_commit':'53f8302ac356f64e4cd6d45abd4c3308285b9789','source':{'G1_gzip':z,'G1_raw':r,'formation_gzip':fz,'formation_raw':fr},'payload':{'fields':st.C*len(WIDTH),'value_bits':st.C*sum(WIDTH),'tag_bits':st.C*2*len(WIDTH),'total_bits':BITS,'D04_scratch_bits':2048,'remaining_payload_bits':2048-BITS,'control_reserved_bits':128,'remaining_after_control_reserve':2048-128-BITS},'checks':dict(checks),'maxima':dict(maxima),'stress':stress,'credit_reject_preserved':True,'receipts':receipts}
    out.write_text(json.dumps(result,sort_keys=True,indent=2)+'\n')
    print(json.dumps({k:v for k,v in result.items() if k!='receipts'},indent=2))
if __name__=='__main__':
    assert len(sys.argv)==2
    p=pathlib.Path(sys.argv[1]);assert not p.exists();main(p)
