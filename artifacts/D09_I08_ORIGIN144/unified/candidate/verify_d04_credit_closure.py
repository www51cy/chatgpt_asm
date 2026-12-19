"""A: read-only Q boundary/credit refinement; no machine, restore or fetch calls."""
import base64, gzip, hashlib, json, sys
from collections import Counter
from pathlib import Path
D = Path(sys.argv[1] if len(sys.argv)>1 else '.').resolve()/'design'
def sha(b): return hashlib.sha256(b).hexdigest()
def read(n): return json.loads((D/n).read_bytes())
def wire(x): return json.dumps(x,ensure_ascii=False,separators=(',',':')).encode()
def archive(n,meta):
    raw=gzip.decompress((D/n).read_bytes())
    assert len(raw)==meta['bytes'] and sha(raw)==meta['sha256']
    return list(map(json.loads,raw.splitlines()))
def layout(items):
    out={};off=0
    for f in items:
        out[f['name']]=(off,f['bits']);off+=f['bits']
    return out,off
contract=read('D04_ARCHITECTURE_CONTRACT.json'); G,B=layout(contract['global_fields']); F,N=layout(contract['fields'])
assert (B,N,G['scratch'])==(2665,387,(617,2048))
phases=['ADMIT','SNAPSHOT','INPUT','AGE','GATE','ISA','FINISH']
def caps(C): return [1024,32,2048,512,6144,1024+16*C,1024]
def budget(C): return 4096+16384*C
def remaining(C,p,j): return sum(caps(C)[q]*(1 if q==6 else C-(j if q==p else 0)) for q in range(p,7))
def past(C,p,j): return 1+(p-1)*C+j
def schedule(C,p,j):
    if p==0:return 1,0
    if p==6:return 0,0
    return (p+1,0) if j==C-1 else (p,j+1)
# Check general interval endpoints rather than sampling balances. Any 1<=d<=L
# and remaining<=w<=W-past satisfy next interval, by monotonic subtraction.
count=Counter(); min_interval=None
M=(1<<64)-1; lane=((1<<32)-1)<<19
for C in range(1,244):
    W=budget(C); L=caps(C)
    assert W-L[0]>=remaining(C,1,0) and W-1==W-past(C,1,0)
    count['admit']+=1
    for p in range(1,7):
        for j in range(1 if p==6 else C):
            lo,hi=remaining(C,p,j),W-past(C,p,j)
            assert 0<L[p]<=lo<=hi<W<2**32
            slack=hi-lo; min_interval=slack if min_interval is None else min(min_interval,slack)
            np,nj=schedule(C,p,j)
            if p<6:
                assert lo-L[p]==remaining(C,np,nj) and hi-1==W-past(C,np,nj)
                count['normal_suffix']+=1
            else:
                assert np==nj==0; count['finish_expire']+=1
            # For any w in interval, floor f=w-L. base and release bit below
            # bit19, so lane compare iff integer balance > floor. Endpoints
            # test exact threshold encoding and subtraction preserve other bits.
            b=B+N*j; assert 0<=b<2**17
            for w in (lo,hi):
                f=w-L[p]
                for released in (0,1):
                    T=(f<<19)|b|(released<<17); ctrl=M^T
                    assert (M^ctrl)&131071==b and (M^ctrl)>>19==f
                    for bal,expect in ((f,False),(f+1,True),(w,True)):
                        assert ((bal<<19)>(M^ctrl))==expect
                        if expect:
                            h=(bal<<19)|0x40001|(1<<57)
                            assert (h-(1<<19))&~lane==h&~lane
                            assert ((h-(1<<19))&lane)>>19==bal-1
                        count['threshold_endpoint_checks']+=1
# Decode canonical persisted bytes directly, not a runtime restore.
def get(x,off,n): return (x>>off)&((1<<n)-1)
def unpack(obj):
    C=obj['identity']['C']; b=base64.b64decode(obj['state'],validate=True); x=int.from_bytes(b,'little')
    assert len(b)==(B+N*C+7)//8 and x>>(B+N*C)==0
    h={k:get(x,*v) for k,v in G.items()}; slots=[get(x,B+i*N,N) for i in range(C)]
    return h,slots

def f(x,k): return get(x,*F[k])
def trit(x,k): return get(x,F['payload'][0]+2*k,2)
def handle(i,e): return (e<<9)|(i<<1)|1
HOLES=(1<<184)-1
# Independent boundary predicate, with declared known tape used only for these fixtures.
def q(h,s,word,tape_len):
    C=len(s); p,j,t=h['phase'],h['slot_cursor'],h['tick_cursor']; oc,ac,w=h['occupied_at_start_mask'],h['active_mask'],h['work_remaining']
    assert p<=7 and j<C and h['scratch']==0 and ac&~oc==0 and oc>>C==0
    if p in (0,7):
        assert not(j or oc or ac or w or h['input_scalar'])
        assert h['terminal']==(0 if p==0 else 3 if t==M else 1 if t>=tape_len else 2)
    else:
        assert h['terminal']==0 and t<tape_len and h['input_scalar']==word
        assert remaining(C,p,j)<=w<=budget(C)-past(C,p,j)
        if p==6: assert j==0
    for i,x in enumerate(s):
        st,e=f(x,'status'),f(x,'slot_epoch'); o=(oc>>i)&1;a=(ac>>i)&1
        born=f(x,'born_tick'); assert born<=t and f(x,'pc')<11 and f(x,'p0')<92 and f(x,'p1')<92
        if st: assert e>0
        else: assert x>>218==0 and f(x,'payload')==HOLES
        if st>=2: assert all(trit(x,k)!=3 for k in range(92))
        if st==1: assert f(x,'parent') and not f(x,'child')
        if p in (1,2):
            seen=p==2 or i<j; assert bool(o)==(seen and st!=0) and bool(a)==(seen and st>=2)
        if 3<=p<=6:
            if not st:
                if p==3 and i>=j: assert not a
            else:
                if p>3 or i<j: assert t-born<40000
                if p<=4: assert o and bool(a)==(st>=2)
                elif st==1:
                    assert not a
                    if not o:
                        owner=(f(x,'parent')>>1)&255
                        assert born==t and owner<(C if p==6 else j) and (ac>>owner)&1
                else:
                    assert o
                    if not a: assert born==t
        for key in ('parent','child'):
            v=f(x,key)
            if not v: continue
            l=(v>>1)&255; ep=v>>9
            assert v&1 and l<C and 0<ep<=f(s[l],'slot_epoch')
            target=s[l]; current=ep==f(target,'slot_epoch'); status=f(target,'status')
            if key=='parent' and st==1: assert current and status>=2 and f(target,'child')==handle(i,e)
            if key=='child' and current and status==1: assert st>=2 and f(target,'parent')==handle(i,e)

def diffs(a,b): return {k for k in F if f(a,k)!=f(b,k)}
checks=Counter(); coverage=Counter(); changed=Counter(); status_edges=Counter(); events=Counter(); credit_min=None
info=read('verified_d04_word_journal.json'); dense=read('verified_d04_word_capacity.json')
assert info['engine']==dense['engine']==read('verified_d04_word.json')['candidate']
assert sha((D/'d04_word_journal.js').read_bytes())==info['format']==dense['format']
a=archive('d04_word_arms.jsonl.gz',info['archive']); root,*rows=archive('d04_word_dense.jsonl.gz',dense['archive'])
fixtures=[(x['root'],x['packets'],info['arms'][i]['head'],0x110000,11) for i,x in enumerate(a)]+[(root,rows,dense['head'],0x10ffff,1)]
probe_info=read('version_edges/probes.json')
probe_raw=gzip.decompress((D/'version_edges/d04_version_probes.jsonl.gz').read_bytes())
assert sha(probe_raw)==probe_info['sha256'] and len(probe_raw)==probe_info['rawBytes']
probes=list(map(json.loads,probe_raw.splitlines())); assert len(probes)==3
for probe,head in zip(probes,probe_info['heads']):
    assert probe['head']==head and probe['digest']==sha(wire(probe['root']))
    fixtures.append((probe['root'],probe['packets'],head,0x110000,40001))
for root,rows,head,word,tape_len in fixtures:
    ident=root['identity']; C=ident['C']; assert ident['engine']==info['engine'] and ident['journal']==info['format'] and int(ident['words'])==tape_len
    assert ident['tape21LE']==sha(word.to_bytes(3,'little')*tape_len)
    h,s=unpack(root); q(h,s,word,tape_len); checks['boundary_states']+=1; checks['slot_states']+=C
    prev=state=sha(wire(root)); assert h['phase']==0
    for i,row in enumerate(rows,1):
        assert row['index']==i and row['prev']==prev and row['before']==state and row['state']['identity']==ident
        assert row['engine']==info['engine'] and row['format']==info['format'] and row['run']==ident['run']
        state=sha(wire(row['state'])); assert state==row['after']; prev=sha(wire(row)+b'\n')
        g,z=unpack(row['state']); q(g,z,word,tape_len); checks['boundary_states']+=1; checks['slot_states']+=C
        p,j,t=h['phase'],h['slot_cursor'],h['tick_cursor']; name=phases[p]; assert row['phase']==name and row['slot']==j and int(row['tick'])==t
        assert (g['phase'],g['slot_cursor'])==schedule(C,p,j); assert g['tick_cursor']==t+(p==6)
        cost=row['receipt']['cost']; assert 1<=cost<=caps(C)[p]; assert cost<=row['receipt']['actions']<=32*cost and row['receipt']['peak']<=32
        assert g['work_remaining']==(0 if p==6 else (budget(C) if p==0 else h['work_remaining'])-cost)
        checks['credit_transitions']+=1
        if 1<=g['phase']<=6:
            slack=g['work_remaining']-remaining(C,g['phase'],g['slot_cursor']);credit_min=slack if credit_min is None else min(credit_min,slack)
        for mask,cond in [('active_mask',f(s[j],'status')>=2),('occupied_at_start_mask',f(s[j],'status')!=0)]:
            expected=(h[mask]&~(1<<j))|(int(cond)<<j) if p==1 else 0 if p==6 else h[mask]
            assert g[mask]==expected
        assert g['input_scalar']==(word if p==0 else 0 if p==6 else h['input_scalar'])
        coverage[name]+=1
        ev=row['events']; assert [e['ordinal'] for e in ev]==list(range(len(ev)))
        for e in ev: events[e['op']]+=1
        ids=[k for k,(x,y) in enumerate(zip(s,z)) if x!=y]; changed[name]+=len(ids)
        # Exact net payload deltas and their matching committed event, except release clears.
        payload={}; lifecycle={}
        for e in ev:
            op=e['op']
            if op=='INPUT':
                assert p==2 and e['to'][0]==j and e['scalar']==word and word!=0x110000 and len(e['cells'])==48
                for k,old,v in e['cells']: assert trit(s[j],k)==old and trit(z[j],k)==v;payload[j,k]=(old,v)
            if op=='GATE':
                assert p==4 and e['actor'][0]==j and len(e['changes'])<=1
                for k,old,v in e['changes']: assert trit(s[j],k)==old and trit(z[j],k)==v;payload[j,k]=(old,v)
            if op=='WRITE':
                k=e['cell']; l=e['to'][0]; assert p==5 and e['from'][0]==j and trit(s[l],k)==e['old'] and trit(z[l],k)==e['value'];payload[l,k]=(e['old'],e['value'])
            if op in ('ALLOC','SEAL','STATUS','AGE','RELEASE'):
                l=e['to'][0]; assert f(s[l],'status')==e['old'] and f(z[l],'status')==e['value']; lifecycle[l]=op
        if p in (0,1,6): assert not ids
        if p in (2,4): assert all(k==j for k in ids)
        if p==3: assert len(ids)<=2
        if p==5: assert len(ids)<=2
        for l in ids:
            x,y=s[l],z[l]; ds=diffs(x,y); old,new=f(x,'status'),f(y,'status')
            if old!=new:
                assert l in lifecycle;status_edges[f'{name}:{old}->{new}']+=1
            if p==2: assert ds<= {'payload'} and all(trit(x,k)==trit(y,k) for k in range(48,92))
            if p==4: assert ds<={'payload','status','fault'}
            if p==3: assert new==0 and (l==j or (old==1 and f(x,'parent')==handle(j,f(s[j],'slot_epoch'))))
            if p==5 and l!=j: assert ds<= {'slot_epoch','status','payload','parent','born_tick','fault'}
            if 'slot_epoch' in ds: assert p==5 and old==0 and new==1 and f(y,'slot_epoch')==f(x,'slot_epoch')+1 and not ((h['occupied_at_start_mask']>>l)&1)
            if 'payload' in ds and new!=0:
                for k in range(92):
                    before,after=trit(x,k),trit(y,k)
                    if before!=after: assert payload.get((l,k))==(before,after);checks['changed_payload_event_matches']+=1
            checks['changed_slot_frames']+=1
        assert all(l in ids for l in lifecycle)
        checks['phase_frame_transitions']+=1
        h,s=g,z
    assert head==dict(index=len(rows),digest=prev,state=state)
    checks['runs']+=1
out={'engine':info['engine'],'format':info['format'],'credit_proof':dict(count),'min_interval_width':min_interval,'archive':dict(checks),'phase_units':dict(coverage),'changed_slots':dict(changed),'status_edges':dict(status_edges),'event_counts':dict(events),'min_observed_suffix_margin':credit_min,'machine_units':0,'restore':0,'fetch':0}
print(json.dumps(out,ensure_ascii=False,indent=2))
