"""Private shared ALLOC effect; retain every source relation and permit independently."""
import collections,json,pathlib,sys
from unittest.mock import patch
sys.path.insert(0,str(pathlib.Path(__file__).resolve().parent))
from verify_word_competition import (Table,WIDTH,EMPTY,SINGLE,CONFLICT,ACCEPTED,
    st,u1r,tr,root,replay,archive,formation_archive,sha,_compose_derived,word_compose,live_row,boundary)
from u1r.relations import Rel
from u1r.resources import work_cost,arithmetic_usage
assert __debug__
ORIG_PREP=tr.prepare
ORIG_DERIVE=tr.derive

def shared_prepare(w,reverse=False,*,dependencies=None,stats=None):
    if dependencies is not None: # preserve exact audit path; no claim of compression there
        return ORIG_PREP(w,reverse,dependencies=dependencies)
    rows,token,active,occ,after_input,releases,gates=tr.physical(w)
    windows=range(48 if w.profile=='compat' else 0,92,4)
    c=collections.Counter();rels=[]
    for j in active:
        template=None
        for k in windows:
            word=tuple(rows[j][st.M+k:st.M+k+4])
            is_alloc=rows[j][st.S]==2 and word[:2]==(0,0) and all(v in (0,1,2) for v in word)
            if is_alloc and template is not None:
                # For ALLOC, actor/state/occupied/tick fix all non-source reads and writes.
                # Target if allocated is FREE and hence never the LIVE actor.
                common,writes=template
                reads=tuple(sorted(common+tuple(((j,st.M+k+i),v) for i,v in enumerate(word))))
                r=Rel(j,k,word,'ALLOC',reads,writes)
                c['alloc_reused']+=1
            else:
                r=ORIG_DERIVE(rows,j,k,w.tick,occ,active);c['derive_calls']+=1
                if is_alloc:
                    assert r is not None and r.kind=='ALLOC'
                    assert not any(a==j and st.M<=b<st.BORN for (a,b),v in r.writes)
                    common=tuple((key,v) for key,v in r.reads if not (key[0]==j and st.M+k<=key[1]<st.M+k+4))
                    assert not any(a==j and st.M<=b<st.BORN for (a,b),v in common)
                    template=(common,r.writes);c['alloc_templates']+=1
            if r is not None:rels.append(r)
    c['offers']=len(rels);c['logical_writes']=sum(len(r.writes) for r in rels)
    if stats is not None:stats.append(dict(c))
    if reverse:rels.reverse()
    cost=work_cost(active,occ,token,windows);arithmetic_usage(active,token,releases)
    return rows,token,active,occ,after_input,releases,gates,tuple(rels),cost

def shared_compose(rows,rels,t,*,permit=None,stats=None):
    rels=tuple(sorted(rels,key=lambda r:(r.actor,r.address)))
    table=Table();c=table.count
    seen=[None]*st.C
    # Identity reuse only: shared_prepare produces one immutable writes tuple per actor.
    # Other callers may use different tuples, which are processed normally.
    for r in rels:
        for k,v in r.reads:
            if not st.field_key(k) or type(v) is not int or rows[k[0]][k[1]]!=v:raise ValueError('stale read')
            c['request_read_checks']+=1
        c['logical_requests']+=len(r.writes)
        if r.kind=='ALLOC' and seen[r.actor] is r.writes:
            c['aggregate_reused']+=1;continue
        if r.kind=='ALLOC':seen[r.actor]=r.writes
        for k,v in r.writes:
            if not st.field_key(k) or type(v) is not int or not 0<=v<=table.mask(WIDTH[k[1]]):raise ValueError('outside domain')
            c['requests']+=1;tag=table.tag(k)
            if tag==EMPTY:table.write(k,v);table.mark(k,SINGLE)
            elif tag==SINGLE and table.value(k)!=v:table.mark(k,CONFLICT);table.write(k,0)
    seen=[None]*st.C;bad=[False]*st.C;marked=[False]*st.C
    accepted=[]
    for r in rels:
        shared=r.kind=='ALLOC' and seen[r.actor] is r.writes
        if shared:
            conflict=bad[r.actor];c['conflict_reused']+=1
        else:
            conflict=any(table.tag(k)==CONFLICT for k,v in r.writes)
            if r.kind=='ALLOC':seen[r.actor]=r.writes;bad[r.actor]=conflict;marked[r.actor]=False
        if conflict:continue
        if permit is not None and not permit(r):continue
        accepted.append(r);c['logical_accepted_requests']+=len(r.writes)
        if shared and marked[r.actor]:c['mark_reused']+=1;continue
        for k,v in r.writes:
            if table.tag(k)==SINGLE:table.mark(k,ACCEPTED)
            c['accepted_requests']+=1
        if r.kind=='ALLOC':marked[r.actor]=True
    out=[];conflict=[]
    for j in range(st.C):
        row=[]
        for f in range(len(WIDTH)):
            k=(j,f);tag=table.tag(k)
            if tag==CONFLICT:conflict.append(k)
            row.append(table.value(k) if tag==ACCEPTED else rows[j][f])
        out.append(tuple(row))
    result=tuple(out);table.finish();c['relations']=len(rels);c['conflict_fields']=len(conflict)
    if stats is not None:stats.append(dict(c))
    if not st.legal(result,t):return rows,(),tuple(conflict),'Q_REJECT'
    return result,tuple(accepted),tuple(conflict),'COMMIT'

def compare_prepare(w,reverse=False,*,dependencies=None,stats):
    p=[];a=ORIG_PREP(w,reverse,dependencies=dependencies)
    b=shared_prepare(w,reverse,dependencies=dependencies,stats=p)
    assert a==b
    stats.extend(p);return b

def compare_compose(rows,rels,t,*,permit=None,stats):
    a=[];b=[];x=word_compose(rows,rels,t,permit=permit,stats=a)
    y=shared_compose(rows,rels,t,permit=permit,stats=b)
    assert x==y==_compose_derived(rows,rels,t,permit=permit)
    stats.append({'word':a[0],'shared':b[0]});return y

def stress():
    alloc1=(live_row(1),st.free(0),st.free(0))
    alloc2=(live_row(1),live_row(2),st.free(0))
    mixed=list(live_row(1));mixed[st.M:st.BORN]=(0,0,0,0)*11+(0,2,0,1)+(0,0,2,2)*11
    mixed=(tuple(mixed),st.free(0),st.free(0))
    rows3=[]
    for j in range(3):
        a=list(live_row(j+1));a[st.P0]=j;a[st.R0]=j;a[st.M:st.BORN]=(0,2,0,1)*23
        rows3.append(tuple(a))
    cases=[('one_live_two_free',alloc1),('two_live_one_free',alloc2),('mixed_windows',mixed),('three_live_write',tuple(rows3))]
    records=[]
    for name,rows in cases:
        assert st.legal(rows,0)
        w=st.World('unified',rows,0,(st.ABSENT,))
        p=[];X,*_,rs,cost=compare_prepare(w,stats=p)
        for label,permit in [('all',None),('none',lambda r:False),('actor0',lambda r:r.actor==0),('alternating',lambda r:(r.address//4)%2==1)]:
            s=[];a=compare_compose(X,rs,0,permit=permit,stats=s)
            assert a==shared_compose(X,tuple(reversed(rs)),0,permit=permit)
            records.append(dict(case=name,permit=label,prepare=p[0],compose=s[0],accepted=len(a[1]),conflict=len(a[2]),status=a[3],pre_rel_sha256=sha(st.enc(X))))
    # Adversarial same-actor ALLOC labels but distinct effects cannot be collapsed.
    r0=Rel(0,0,(0,0,0,0),'ALLOC',(),(((0,st.R0),1),))
    r1=Rel(0,4,(0,0,0,0),'ALLOC',(),(((0,st.R0),2),))
    s=[];a=compare_compose(alloc1,(r0,r1),0,stats=s);assert len(a[2])==1 and not a[1]
    return records

def main(out):
    g,z,r=archive('G1');f,fz,fr=formation_archive()
    checks=collections.Counter();tot=collections.Counter();records=[]
    for label,groups,trial in [('default',g,False),('formation',f,True)]:
        for key,rs in groups.items():
            w=root(rs);items=[]
            for ref in rs:
                base,event=replay(w,trial)
                assert st.enc(event)==st.enc({k:ref[k] for k in event})
                p=[];s=[]
                def prep(w,reverse=False,*,dependencies=None):return compare_prepare(w,reverse,dependencies=dependencies,stats=p)
                def comp(rows,rels,t,*,permit=None):return compare_compose(rows,rels,t,permit=permit,stats=s)
                with patch.object(tr,'prepare',prep),patch.object(tr,'_compose_derived',comp):
                    n,e=replay(w,trial);rn,re=replay(w,trial,True)
                assert (n,e)==(base,event)==(rn,re);assert u1r.World.restore(n.checkpoint())==n and u1r.World.restore(rn.checkpoint())==rn
                assert len(p)==len(s)==2
                checks[label]+=1
                for q in p[:1]:tot.update(q)
                for q in s[:1]:
                    for arm in q:
                        for k,v in q[arm].items():tot[arm+'_'+k]+=v
                items.append(dict(tick=e['tick'],event_sha256=sha(st.enc(e)),prepare=p,compose=s));w=n
            records.append(dict(label=label,key=key,records=items))
    orig=boundary('unified',0);n,e=replay(orig,True);assert e['status']=='CREDIT_REJECT' and len(e['offered'])==69
    p=[]
    def prep(w,reverse=False,*,dependencies=None):return compare_prepare(w,reverse,dependencies=dependencies,stats=p)
    with patch.object(tr,'prepare',prep),patch.object(tr,'_compose_derived',shared_compose):assert replay(orig,True)==(n,e)
    result=dict(status='SHARED_ALLOC_EQUIVALENCE',source=dict(G1_gzip=z,G1_raw=r,formation_gzip=fz,formation_raw=fr),checks=dict(checks),archived_forward_totals=dict(tot),stress=stress(),original_credit_reject_preserved=True,records=records)
    out.write_text(json.dumps(result,sort_keys=True,indent=2)+'\n')
    print(json.dumps({k:v for k,v in result.items() if k not in ('records','stress')},indent=2))
if __name__=='__main__':
    assert len(sys.argv)==2
    p=pathlib.Path(sys.argv[1]);assert not p.exists();main(p)
