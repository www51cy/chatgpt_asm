"""Private fixed-64-bit table refinement; counts actual bounded accesses, not whole-machine cost."""
import collections,json,pathlib,sys
from array import array
from unittest.mock import patch
P=pathlib.Path(__file__).resolve().parent
sys.path.insert(0,str(P))
from verify_packed_competition import WIDTH, BITS, st, u1r, tr, root, replay, archive, formation_archive, sha, _compose_derived
from verify_formation_cost import live_row, boundary
assert __debug__
N=st.C*len(WIDTH); TAG_BITS=2*N; VSTRIDE=sum(WIDTH)
OFFSET=tuple(sum(WIDTH[:i]) for i in range(len(WIDTH)))
WORDS=(BITS+63)//64; MASK=(1<<64)-1
assert (N,TAG_BITS,BITS,WORDS)==(306,612,1761,28)
EMPTY,SINGLE,CONFLICT,ACCEPTED=range(4)

class Table:
    """Packed two-bit tags first, then canonical fields; no arbitrary-width table arithmetic."""
    def __init__(self):
        self.words=array('Q',[0])*WORDS
        assert self.words.itemsize==8
        self.count=collections.Counter({'word_clear_stores':WORDS})
    def load(self,i):
        assert 0<=i<WORDS
        self.count['word_loads']+=1
        return self.words[i]
    def store(self,i,v):
        assert 0<=i<WORDS and 0<=v<=MASK
        self.count['word_stores']+=1;self.words[i]=v
    @staticmethod
    def mask(n):
        assert 1<=n<=64
        return MASK>>(64-n)
    def get(self,p,n):
        assert 0<=p and 1<=n<=64 and p+n<=BITS
        i,d=divmod(p,64);a=min(n,64-d);self.count['field_loads']+=1
        v=(self.load(i)>>d)&self.mask(a)
        if a<n:
            self.count['cross_word_field_loads']+=1
            v|=(self.load(i+1)&self.mask(n-a))<<a
        assert 0<=v<=MASK
        return v
    def put(self,p,n,v):
        assert 0<=p and 1<=n<=64 and p+n<=BITS and type(v) is int and 0<=v<=self.mask(n)
        i,d=divmod(p,64);a=min(n,64-d);self.count['field_stores']+=1
        m=self.mask(a);self.store(i,(self.load(i)&(MASK^(m<<d)))|((v&m)<<d))
        if a<n:
            self.count['cross_word_field_stores']+=1
            m=self.mask(n-a);self.store(i+1,(self.load(i+1)&(MASK^m))|((v>>a)&m))
    def tag(self,k):
        j,f=k;return self.get(2*(j*len(WIDTH)+f),2)
    def mark(self,k,v):
        j,f=k;self.put(2*(j*len(WIDTH)+f),2,v)
    def value(self,k):
        j,f=k;return self.get(TAG_BITS+j*VSTRIDE+OFFSET[f],WIDTH[f])
    def write(self,k,v):
        j,f=k;self.put(TAG_BITS+j*VSTRIDE+OFFSET[f],WIDTH[f],v)
    def finish(self):
        assert len(self.words)==WORDS and all(0<=x<=MASK for x in self.words)
        assert self.words[-1]>>(BITS%64)==0
        self.count['word_cleanup_stores']=WORDS
        for i in range(WORDS):self.words[i]=0
        assert not any(self.words)

def word_compose(rows,rels,t,*,permit=None,stats=None):
    rels=tuple(sorted(rels,key=lambda r:(r.actor,r.address)))
    table=Table();c=table.count
    for r in rels:
        for k,v in r.reads:
            if not st.field_key(k) or type(v) is not int or rows[k[0]][k[1]]!=v:raise ValueError('stale read')
            c['request_read_checks']+=1
        for k,v in r.writes:
            if not st.field_key(k) or type(v) is not int or not 0<=v<=table.mask(WIDTH[k[1]]):raise ValueError('outside derived-write domain')
            c['requests']+=1;tag=table.tag(k)
            if tag==EMPTY:table.write(k,v);table.mark(k,SINGLE)
            elif tag==SINGLE and table.value(k)!=v:table.mark(k,CONFLICT);table.write(k,0)
    accepted=[]
    for r in rels:
        if any(table.tag(k)==CONFLICT for k,v in r.writes):continue
        if permit is not None and not permit(r):continue
        accepted.append(r)
        for k,v in r.writes:
            if table.tag(k)==SINGLE:table.mark(k,ACCEPTED)
            c['accepted_requests']+=1
    out=[];conflict=[]
    for j in range(st.C):
        row=[]
        for f in range(len(WIDTH)):
            k=(j,f);tag=table.tag(k)
            if tag==CONFLICT:conflict.append(k)
            row.append(table.value(k) if tag==ACCEPTED else rows[j][f])
        out.append(tuple(row))
    result=tuple(out);table.finish()
    c['relations']=len(rels);c['conflict_fields']=len(conflict)
    if stats is not None:stats.append(dict(c))
    if not st.legal(result,t):return rows,(),tuple(conflict),'Q_REJECT'
    return result,tuple(accepted),tuple(conflict),'COMMIT'

def field_test():
    table=Table();keys=[(j,f) for j in range(st.C) for f in range(len(WIDTH))];expected={}
    for k in keys:
        v=table.mask(WIDTH[k[1]]);tag=(k[0]+k[1])%4
        table.write(k,v);table.mark(k,tag);expected[k]=(v,tag)
        for p in keys:
            assert (table.value(p),table.tag(p))==expected.get(p,(0,0))
    for k in reversed(keys):
        table.write(k,0);table.mark(k,0);expected[k]=(0,0)
        for p in keys:assert (table.value(p),table.tag(p))==expected[p]
    table.finish()
    return {'fields':len(keys),'neighbor_checks':2*len(keys)**2,'stats':dict(table.count)}

def stress():
    # Three fully specified legal starting boundaries, no search and no natural step.
    alloc2=(live_row(1),live_row(2),st.free(0))
    alloc1=(live_row(1),st.free(0),st.free(0))
    writes=[]
    for j in range(3):
        a=list(live_row(j+1));a[st.P0]=j;a[st.R0]=j
        a[st.M:st.BORN]=(0,2,0,1)*23 # self WRITE, actual derive, not fabricated Rel
        writes.append(tuple(a))
    cases=[('one_live_two_free_alloc',alloc1),('two_live_one_free_alloc',alloc2),('three_live_self_write',tuple(writes))]
    records=[]
    for label,rows in cases:
        assert st.legal(rows,0)
        world=st.World('unified',rows,0,(st.ABSENT,))
        X,*_,rels,cost=tr.prepare(world)
        assert st.legal(X,0)
        for permit in (None,lambda r:False,lambda r:r.actor==0):
            s=[];a=_compose_derived(X,rels,0,permit=permit)
            b=word_compose(X,rels,0,permit=permit,stats=s)
            assert a==b==word_compose(X,tuple(reversed(rels)),0,permit=permit)
            records.append({'case':label,'permit':('all' if permit is None else 'none' if not any(permit(r) for r in rels) else 'actor0'),
                            'rows_sha256':sha(st.enc(rows)),'pre_rel_sha256':sha(st.enc(X)),
                            'offered':len(rels),'writes':sum(len(r.writes) for r in rels),'accepted':len(a[1]),
                            'status':a[3],'conflict':len(a[2]),'base_reservation':cost,'stats':s[0]})
    assert all(r['writes']>0 for r in records)
    return records
def main(out):
    checks=collections.Counter();peak=collections.Counter();record=[]
    g,z,r=archive('G1');f,fz,fr=formation_archive()
    for label,groups,formation in [('default',g,False),('formation',f,True)]:
        for key,rs in groups.items():
            w=root(rs);items=[]
            for ref in rs:
                base,event=replay(w,formation)
                assert st.enc(event)==st.enc({k:ref[k] for k in event})
                stats=[]
                def compose(rows,rels,t,*,permit=None):return word_compose(rows,rels,t,permit=permit,stats=stats)
                with patch.object(tr,'_compose_derived',compose):
                    n,e=replay(w,formation);rn,re=replay(w,formation,True)
                assert (n,e)==(base,event)==(rn,re)
                assert u1r.World.restore(n.checkpoint())==n and u1r.World.restore(rn.checkpoint())==rn
                assert len(stats)==2
                checks[label+'_events_exact']+=1;checks['forward_reverse_restore']+=1
                for a in stats:
                    for k,v in a.items():peak[k]=max(peak[k],v)
                items.append({'tick':e['tick'],'event_sha256':sha(st.enc(e)),'stats':stats});w=n
            record.append({'label':label,'key':key,'records':items})
    original=boundary('unified',0)
    n,e=replay(original,True);assert e['status']=='CREDIT_REJECT' and len(e['offered'])==69
    with patch.object(tr,'_compose_derived',word_compose):assert replay(original,True)==(n,e)
    result={'status':'BOUNDED_WORD_TABLE_EQUIVALENCE','source':{'G1_gzip':z,'G1_raw':r,'formation_gzip':fz,'formation_raw':fr},'table':{'payload_bits':BITS,'words':WORDS,'word_bits':64,'storage_bits':WORDS*64,'unallocated_arithmetic_difference_to_2048':2048-WORDS*64},'checks':dict(checks),'archived_peaks':dict(peak),'field_test':field_test(),'stress':stress(),'original_credit_reject_preserved':True,'records':record}
    out.write_text(json.dumps(result,sort_keys=True,indent=2)+'\n')
    print(json.dumps({k:v for k,v in result.items() if k!='records'},indent=2))
if __name__=='__main__':
    assert len(sys.argv)==2
    p=pathlib.Path(sys.argv[1]);assert not p.exists();main(p)
