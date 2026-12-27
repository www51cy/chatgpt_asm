"""Read-only UH2 evidence verifier, plus handle/epoch lifecycle reducer.
Only consumes existing event + authenticated before checkpoint. No machine
transition entry, no mutation of a world; not a runner or admission authority.
"""
from pathlib import Path
import sys,json,hashlib,collections
ROOT=Path(__file__).resolve().parents[2]
sys.path.insert(0,str(ROOT/'bases/U1-R/src'))
from u1r import state as st,physics,relations as rel,unified_history_v2 as uh
def require(v,why):
    if not v:raise ValueError(why)
def canon(v):return json.dumps(v,sort_keys=True,separators=(',',':'),allow_nan=False).encode()
def sha(v):return hashlib.sha256(v).hexdigest()
def rows(x):return tuple(map(tuple,x))
def diff(A,B):return [((j,k),x,y) for j in range(3) for k,(x,y) in enumerate(zip(A[j],B[j])) if x!=y]
def handle(X,j):return st.handle(j,X[j][st.E])
def rimage(r):return dict(actor=r.actor,address=r.address,word=r.word,kind=r.kind,reads=r.reads,writes=r.writes)
def rid(r):return (r.actor,r.address)
def eff(r):
    keys={k for k,v in r.reads}|{(r.actor,st.E)}
    for (j,k),v in r.writes:
        if st.M<=k<st.BORN:
            f=st.M+4*((k-st.M)//4);keys.update((j,i) for i in range(f,f+4))
    return keys
def vals(rs):
    d=collections.defaultdict(set)
    for r in rs:
        for k,v in r.writes:d[k].add(v)
    return d
def lookup(G,k,vs):
    j,f=k;off=4*((f-st.M)//4);word=G[j][st.M+off:st.M+off+4]
    v=tuple(sorted(vs));ix={(0,1):0,(0,2):1,(1,2):2,(0,1,2):3}[v]
    return dict(field=[j,f],values=list(v),table_window=[j,off],table_word=list(word),table_index=ix,result=word[ix])
def mat(k):return st.M<=k[1]<st.BORN
def checkpoint_image(image):
    b=canon(image);cp=canon(dict(image=image,sha256=sha(b)))
    w=uh.restore_uh2(cp);require(w.checkpoint()==cp,'noncanonical image')
    return w
def verify_event(before,e):
    """Return recorded after-world and normalized verified frame. Rebuild all
    event fields via frozen phase primitives and independent composition/H.
    Input must be an already archived event; never exposes a step API."""
    require(type(before) is uh.UH2World,'before type')
    require(type(e) is dict,'event type')
    b=before.base;t=b.tick;X=b.rows;H=before.history
    require(b.cursor<len(b.tape),'event at EOF')
    token=b.tape[b.cursor]
    require(e.get('before')==before.digest(),'before digest')
    require(e.get('tick')==t and e.get('token')==token,'tick or token')
    after=checkpoint_image(e['image'])
    require(after.digest()==e.get('after'),'after digest')
    active=tuple(j for j,r in enumerate(X) if r[st.S] in (2,3))
    occ=tuple(j for j,r in enumerate(X) if r[st.S])
    inp=X
    for j in active:inp=physics.input_one(inp,j,token,active)
    aged=inp;releases=[]
    for j in occ:
        aged,rr=physics.age_one(aged,j,t,occ);releases+=list(rr)
    G=aged;gates=[]
    for j in active:
        G,g=physics.gate_one(G,j,active)
        if g is not None:gates.append(list(g))
    offered=[];GET={}
    for j in active:
        for k in range(0,92,4):
            a={};r=rel.derive(G,j,k,t,occ,active,audit=a)
            if r is not None:
                offered.append(r);GET[rid(r)]=dict(a['consumed'])
    dm={(j,k):(u,v) for (j,k),u,v in diff(H,G)}
    base=2048+32*3+len(active)*6144+len(occ)*512+(2048*len(active) if token!=st.ABSENT else 0)+3*23*256
    compare=sum(1+len(eff(r)) for r in offered)
    fixed=612;latent=276;total=base+fixed+latent+compare
    require(base<=st.GRANT,'physical base credit')
    eligible=[];support=[];nonmat=[];nontern=[];invalid=[];reject=[];attempt=[];commit=[]
    tables=[];attempted_tables=[];committed_tables=[];realized=[];cw=[];conf=[];cc=0;charged_cc=0;cleared=set()
    if total>st.GRANT:
        requested=total;charged=base+fixed+latent;compare_charged=False;Y=G;status='CREDIT_REJECT'
    else:
        for r in offered:
            keys=sorted(eff(r)&dm.keys());decision=bool(r.writes and keys)
            support.append([r.actor,r.address,[[k,*dm[k]] for k in keys],decision])
            if decision:eligible.append(r)
        v=vals(eligible)
        for k,vs in sorted(v.items()):
            if len(vs)<=1:continue
            if not mat(k):nonmat.append(k)
            elif not vs<={0,1,2}:nontern.append(k)
            elif lookup(G,k,vs)['result'] not in (0,1,2):invalid.append(k)
        conf=sorted(set(nonmat+nontern+invalid))
        reject=[r for r in eligible if any(k in conf for k,w in r.writes)]
        attempt=[r for r in eligible if r not in reject];pv=vals(attempt)
        tables=[lookup(G,k,vs) for k,vs in sorted(pv.items()) if len(vs)>1]
        cc=sum(4+2*len(u['values']) for u in tables);requested=total+cc
        if requested>st.GRANT:
            charged=base+fixed+latent;compare_charged=False;Y=G;status='CREDIT_REJECT'
            tables=[] # native event does not report uncharged table lookups
        else:
            charged=requested;compare_charged=True;charged_cc=cc
            union={};tm={tuple(u['field']):u for u in tables}
            for k,vs in pv.items():
                if len(vs)==1:union[k]=next(iter(vs))
                else:
                    u=tm[k];union[k]=u['result'];attempted_tables.append(u)
            Y=st.patch(G,union)
            if not st.legal(Y,t):Y=G;status='Q_REJECT'
            else:
                status='COMMIT';commit=attempt;committed_tables=attempted_tables
                cw=[dict(field=k,value=union[k]) for k in sorted(union)]
                realized=[dict(actor=r.actor,address=r.address,writes=[dict(field=k,raw=v,committed=union[k],realized=v==union[k]) for k,v in r.writes]) for r in commit]
                cleared=set().union(*(eff(r)&dm.keys() for r in commit))
    require(0<=charged<=st.GRANT,'charged envelope')
    # Independently reconstruct bounded history without latent helper.
    HH=[list(r) for r in G];ret=[]
    for j,(h,g) in enumerate(zip(H,G)):
        if g[st.S] and h[st.S] and g[st.E]==h[st.E] and g[st.S]==h[st.S]:
            for k in range(st.M,st.BORN):
                if (j,k) in dm and (j,k) not in cleared:
                    HH[j][k]=h[k];ret.append((j,k))
    HH=tuple(map(tuple,HH))
    require(after.base.rows==Y and after.history==HH,'recorded after X/H')
    require((after.base.tick,after.base.cursor,after.base.credit,after.base.profile,after.base.tape)==(t+1,b.cursor+1,st.GRANT-charged,b.profile,b.tape),'recorded boundary')
    expected=dict(candidate_id=uh.CANDIDATE_ID,law=uh.LAW_NAME,profile=b.profile,tick=t,token=token,before=before.digest(),after=after.digest(),before_inner=before.inner.digest(),
      requested_cost=requested,charged_cost=charged,cost=charged,base_cost=base,history_fixed_cost=fixed,compare_cost=compare,latent_retention_cost=latent,
      composition_cost_requested=cc,composition_cost_charged=charged_cc,compare_cost_charged=compare_charged,
      cost_components=dict(base_cost=base,history_fixed_cost=fixed,compare_cost=compare if compare_charged else 0,latent_retention_cost=latent,composition_cost=charged_cc),
      history_before=H,history_after=HH,pre_rel=G,delta=[(k,*v) for k,v in sorted(dm.items())],latent_cleared=sorted(cleared),latent_retained=ret,
      offered=[rimage(r) for r in offered],activation=support,activated=[rimage(r) for r in eligible],attempted_participating=[rimage(r) for r in attempt],
      committed_participating=[rimage(r) for r in commit],accepted=[rimage(r) for r in commit],rejected_noncomposable_conflict=[dict(actor=r.actor,address=r.address) for r in reject],
      nonmaterial_conflict=nonmat,nonternary_material_conflict=nontern,invalid_table_conflict=invalid,conflict=conf,composed_conflicts_attempted=attempted_tables,
      composed_conflicts_committed=committed_tables,material_table_lookups=tables,committed_writes=cw,raw_write_realization=realized,status=status,
      relation_changes=diff(G,Y),input_changes=[(j,k-st.M,u,v) for (j,k),u,v in diff(X,inp) if st.M<=k<st.M+48],age_releases=releases,gate=gates,image=after.image())
    require(set(e)==set(expected),'event schema')
    for k,v in expected.items():require(canon(e[k])==canon(v),'event field '+k)
    # Normalized lifecycle facts. No unverified event field supplies a fact.
    write_map={tuple(w['field']):w['value'] for w in cw}
    def sources(k,v,kind=None):
        return [r for r in commit if (kind is None or r.kind==kind) and (k,v) in r.writes and write_map.get(k)==v]
    frame=dict(t=t,alloc=[],fill=[],birth=[],release=[],revive=[],halt=[],material_writes=[],postbirth_consumers=[],cost=charged,status=status)
    # A relation read by an existing writer is not itself a separate product;
    # return exact GET, effective support and raw->final realizing writer group.
    def evidence(r):
        g=GET[rid(r)]
        return dict(actor=handle(G,r.actor),address=r.address,kind=r.kind,word=r.word,actual_GET=[[k,v] for k,v in sorted(g.items())],
                    effective_support=sorted(eff(r)&dm.keys()),actual_GET_support=sorted(g.keys()&dm.keys()))
    for j in range(3):
        if X[j][st.S] and not G[j][st.S]:
            require(j in releases,'unattributed AGE release')
            frame['release'].append(dict(handle=handle(X,j),cause='AGE'))
        if G[j][st.S] and not Y[j][st.S]:
            rr=sources((j,st.S),0,'HALT');require(rr,'unattributed relation release')
            frame['release'].append(dict(handle=handle(G,j),cause='HALT',writers=[evidence(r) for r in rr]))
        if not G[j][st.S] and Y[j][st.S]==1:
            h=handle(Y,j);parent=Y[j][st.PARENT];owner=st.resolve(G,parent)
            require(owner is not None and Y[j][st.E]==G[j][st.E]+1 and Y[j][st.M:st.BORN]==(st.HOLE,)*92,'allocation semantics')
            rr=[r for r in sources((j,st.S),1,'ALLOC') if r.actor==owner and ((owner,st.CHILD),h) in r.writes and ((j,st.PARENT),parent) in r.writes and ((j,st.E),Y[j][st.E]) in r.writes]
            require(rr and Y[owner][st.CHILD]==h,'allocation source')
            frame['alloc'].append(dict(handle=h,parent=parent,writers=[evidence(r) for r in rr]))
        if G[j][st.S]==1 and Y[j][st.E]==G[j][st.E] and Y[j][st.S]:
            h=handle(G,j);parent=G[j][st.PARENT];owner=st.resolve(G,parent)
            for k in range(st.M,st.BORN):
                if G[j][k]==st.HOLE and Y[j][k]!=st.HOLE:
                    require(owner is not None,'pending owner')
                    rr=[]
                    for r in sources((j,k),Y[j][k],'WRITE'):
                        a=GET[rid(r)]
                        if r.actor==owner and a.get((owner,st.CHILD))==h and a.get((owner,st.P0))==k-st.M and a.get((owner,st.R0))==Y[j][k] and a.get((j,st.PARENT))==parent and a.get((j,st.E))==G[j][st.E] and a.get((j,st.S))==1:
                            rr.append(r)
                    require(rr,'firstfill without precise realizing WRITE')
                    frame['fill'].append(dict(handle=h,parent=parent,address=k-st.M,value=Y[j][k],writers=[evidence(r) for r in rr]))
            if Y[j][st.S]==2:
                require(owner is not None and st.HOLE not in G[j][st.M:st.BORN] and Y[j][st.BORN]==t,'birth preimage')
                rr=[r for r in sources((j,st.S),2,'SEAL') if r.actor==owner and GET[rid(r)].get((owner,st.CHILD))==h and GET[rid(r)].get((j,st.PARENT))==parent]
                require(rr,'birth without actual SEAL')
                frame['birth'].append(dict(handle=h,parent=parent,pre_full=True,material=list(Y[j][st.M:st.BORN]),writers=[evidence(r) for r in rr]))
        if X[j][st.S]==3 and G[j][st.S]==2 and X[j][st.E]==G[j][st.E]:
            frame['revive'].append(dict(handle=handle(G,j),cause='GATE'))
        if G[j][st.S]==2 and Y[j][st.S]==3 and G[j][st.E]==Y[j][st.E]:
            frame['halt'].append(dict(handle=handle(G,j),cause='HALT',writers=[evidence(r) for r in sources((j,st.S),3,'HALT')]))
        if G[j][st.S]==3 and Y[j][st.S]==2 and G[j][st.E]==Y[j][st.E]:
            frame['revive'].append(dict(handle=handle(G,j),cause='WRITE'))
    for h,n in collections.Counter(x['handle'] for x in frame['fill']).items():require(n<=1,'multiple firstfills for one child/stage')
    # Version continuity: conservatively invalidate even same-value relation
    # writes and every material cell addressed by INPUT/GATE.
    for j in active:
        if token!=st.ABSENT:frame['material_writes'].extend([dict(handle=handle(X,j),address=k,cause='INPUT',value=inp[j][st.M+k]) for k in range(48)])
    for j,k,u,v in gates:frame['material_writes'].append(dict(handle=handle(G,j),address=k,cause='GATE',value=v))
    for (j,k),v in sorted(write_map.items()):
        if mat((j,k)) and G[j][st.S] and G[j][st.E]==Y[j][st.E]:frame['material_writes'].append(dict(handle=handle(G,j),address=k-st.M,cause='RELATION',value=v))
    return after,frame,len(expected)

class Lifecycle:
    """Reducer on authenticated facts. Scope label keeps independent arms apart.
    Terminal births only qualify with observed ALLOC and all 92 proven fills.
    Firstfill writer word provenance is a necessary consumption witness, not causality."""
    def __init__(self,scope,X):
        self.scope=scope;self.records={};self.events=0;self.last=None;self.max_cost=0;self.min_credit=st.GRANT;self.status=collections.Counter()
        for j,r in enumerate(X):
            if r[st.S]:
                h=handle(X,j);self.records[h]=dict(origin='INITIAL_PENDING' if r[st.S]==1 else 'INITIAL_OTHER',parent=r[st.PARENT],alloc=None,fills={},pending_values={k:v for k,v in enumerate(r[st.M:st.BORN]) if v!=st.HOLE} if r[st.S]==1 else {},birth=None,release=None,strict_words=set(),productive=[],halts=[],revivals=[])
    def consume(self,f):
        t=f['t']
        if self.last is not None:require(t==self.last+1,'frame gap')
        self.last=t;self.events+=1;self.max_cost=max(self.max_cost,f['cost']);self.min_credit=min(self.min_credit,st.GRANT-f['cost']);self.status[f['status']]+=1
        def rec(h):require(h in self.records,'unobserved identity');return self.records[h]
        for x in f['alloc']:
            h=x['handle'];require(h not in self.records,'reused epoch')
            self.records[h]=dict(origin='OBSERVED_ALLOC',parent=x['parent'],alloc=t,fills={},pending_values={},birth=None,release=None,strict_words=set(),productive=[],halts=[],revivals=[])
        # Physical phase invalidates any version touched before committed GET;
        # relation writes occur only after all preimage GETs.
        for x in f['material_writes']:
            if x['cause']!='RELATION':rec(x['handle'])['strict_words'].discard(x['address'])
        for x in f['fill']:
            rr=rec(x['handle']);k=x['address'];require(0<=k<92 and rr['parent']==x['parent'] and rr['birth'] is None and rr['release'] is None and k not in rr['fills'],'fill identity/duplicate')
            require(rr['alloc'] is None or t>rr['alloc'],'same-stage alloc/fill');require(x['writers'],'missing writer')
            rr['fills'][k]=dict(t=t,value=x['value'],writers=x['writers']);rr['pending_values'][k]=x['value']
            for w in x['writers']:
                p=rec(w['actor']);a=w['address']
                if p['birth'] is not None and p['birth']['qualified'] and t>p['birth']['t']:
                    actual={tuple(k):v for k,v in w['actual_GET']};j=(w['actor']>>1)&255
                    strict=all(a+i in p['strict_words'] and p['birth']['material'][a+i]==w['word'][i] and actual.get((j,st.M+a+i))==w['word'][i] for i in range(4))
                    p['productive'].append(dict(t=t,target=x['handle'],address=k,writer_address=a,birth_word_continuous=strict))
        for x in f['material_writes']:
            if x['cause']=='RELATION':
                rr=rec(x['handle']);rr['strict_words'].discard(x['address'])
                if rr['origin'] in ('OBSERVED_ALLOC','INITIAL_PENDING') and rr['birth'] is None:rr['pending_values'][x['address']]=x['value']
        for x in f['birth']:
            rr=rec(x['handle']);require(rr['birth'] is None and rr['release'] is None and rr['parent']==x['parent'] and x['pre_full'] and len(x['material'])==92 and st.HOLE not in x['material'] and x['writers'],'birth facts')
            require(all(x['material'][k]==v for k,v in rr['pending_values'].items()),'birth material/version mismatch')
            qualified=rr['origin']=='OBSERVED_ALLOC' and set(rr['fills'])==set(range(92)) and max(y['t'] for y in rr['fills'].values())<t
            rr['birth']=dict(t=t,qualified=qualified,coverage=len(rr['fills']),material=x['material'])
            if qualified:rr['strict_words']=set(range(92))
        for x in f['release']:
            rr=rec(x['handle']);require(rr['release'] is None,'duplicate release');rr['release']=dict(t=t,cause=x['cause']);rr['strict_words'].clear()
        for x in f['halt']:rec(x['handle'])['halts'].append(t)
        for x in f['revive']:rec(x['handle'])['revivals'].append(dict(t=t,cause=x['cause']))
    def result(self):
        births=[r['birth'] for r in self.records.values() if r['birth'] is not None]
        return dict(scope=self.scope,events=self.events,max_cost=self.max_cost,min_credit=self.min_credit,status=dict(self.status),
            observed_alloc=sum(r['origin']=='OBSERVED_ALLOC' for r in self.records.values()),firstfills=sum(len(r['fills']) for r in self.records.values()),
            births=len(births),qualified_births=sum(x['qualified'] for x in births),productive_fill_receipts=sum(len(r['productive']) for r in self.records.values()),
            strict_birth_word_productive_receipts=sum(x['birth_word_continuous'] for r in self.records.values() for x in r['productive']),
            lineages=[dict(handle=h,**{k:(sorted(v) if k=='strict_words' else v) for k,v in r.items()}) for h,r in sorted(self.records.items())])


def main():
    """Archive-only command. No start/resume/transition or write capability."""
    import argparse,gzip,re
    pa=argparse.ArgumentParser(description=main.__doc__)
    pa.add_argument('--root',type=Path,required=True)
    pa.add_argument('--expected-root-sha',required=True)
    pa.add_argument('--event-dir',type=Path)
    pa.add_argument('--expected-events',type=int,required=True)
    pa.add_argument('--check-boundaries',action='store_true')
    pa.add_argument('--scope',default='ARCHIVE_OBSERVATION')
    args=pa.parse_args()
    require(args.expected_events>=0,'negative event count')
    require(args.expected_events==0 or args.event_dir is not None,'event directory missing')
    require(not args.check_boundaries or args.event_dir is not None,'boundary directory missing')
    def load(p):
        b=p.read_bytes()
        return gzip.decompress(b) if p.suffix=='.gz' else b
    def unique(pairs):
        d={}
        for k,v in pairs:
            require(k not in d,'duplicate JSON field '+k);d[k]=v
        return d
    def guard(frame,event,arg):
        if event=='call' and '/u1r/' in frame.f_code.co_filename.replace('\\','/'):
            n=frame.f_code.co_name
            require(not (n.startswith(('step','advance','evolve','_evolve','prepare')) or n in ('_successor','physical','_physical')),'native entry denied: '+n)
    root=load(args.root)
    require(sha(root)==args.expected_root_sha,'root SHA256 mismatch')
    events={}
    if args.event_dir:
        for p in args.event_dir.glob('event_*'):
            m=re.fullmatch(r'event_(\d+)\.json\.gz',p.name)
            require(m is not None,'unexpected event filename '+p.name)
            i=int(m.group(1));require(i not in events,'duplicate event ordinal');events[i]=p
    require(set(events)==set(range(1,args.expected_events+1)),'event ordinal/count mismatch')
    sys.setprofile(guard)
    try:
        w=uh.restore_uh2(root);require(w.checkpoint()==root,'noncanonical root')
        tracker=Lifecycle(args.scope,w.base.rows);fields=0
        if args.check_boundaries:require(load(args.event_dir/'boundary_00.json.gz')==root,'root boundary mismatch')
        for i,p in sorted(events.items()):
            e=json.loads(load(p),object_pairs_hook=unique)
            w,frame,n=verify_event(w,e);tracker.consume(frame);fields+=n
            if args.check_boundaries:require(load(args.event_dir/f'boundary_{i:02}.json.gz')==w.checkpoint(),'archive boundary mismatch')
        print(canon(dict(root_sha256=sha(root),end_checkpoint_sha256=sha(w.checkpoint()),verified_event_fields=fields,native_calls=0,summary=tracker.result())).decode())
    finally:sys.setprofile(None)

if __name__=='__main__':main()
