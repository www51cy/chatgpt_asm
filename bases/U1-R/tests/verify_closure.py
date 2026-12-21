"""Finite engineering closure using pinned G1 windows, not natural trajectories."""
import sys,pathlib,collections,tempfile,copy,random,json,gzip
from unittest.mock import patch
if not __debug__:raise RuntimeError('acceptance requires enabled assertions')
sys.path.insert(0,str(pathlib.Path(__file__).resolve().parent))
from verify_unified import archive,st,u1r,fillid
from u1r import continuity as co,relations as rel,transition as tr
from u1r.state import M,S,E,P0,P1,R0,R1,CHILD,PARENT,FAULT,BORN,handle
def reject(fn):
    try:fn()
    except ValueError:return
    raise AssertionError('missing refusal')

# Experimental operand table only, directly exercised through the current
# preparation, causal activation, and atomic composition. Not the current law.
def dual(rows,j,k,t,occupied,active):
    if j not in active or rows[j][S]!=2:return None
    reads={};writes={}
    def get(a,b):v=rows[a][b];reads[a,b]=v;return v
    def cell(a,b):return get(a,M+b)
    def put(a,b,v):writes[a,b]=v
    def addr(begin,mod):return sum(cell(j,begin+i)*3**i for i in range(5))%mod
    get(j,S)
    word=tuple(cell(j,i) for i in range(k,k+4))
    if 3 in word:return None
    op=3*word[0]+word[1];arg=3*word[2]+word[3]
    if op not in (1,2,3):return rel.derive(rows,j,k,t,occupied,active)
    if op==1 and arg==8:
        kind='MIX';a,b=get(j,R0),get(j,R1)
        if 3 in (a,b):return None
        put(j,R1,(a+b)%3)
    elif op in (1,2):
        tab=((0,P0,R0),(0,P1,R1),(1,P0,R0),(1,P1,R1),(0,P1,R0),(0,P0,R1),(1,P1,R0),(1,P0,R1)) if op==1 else ((2,P0,R0),(0,P0,R0),(2,P1,R1),(0,P1,R1),(1,P0,R0),(1,P1,R1),(0,P0,R1),(1,P0,R1),(2,P0,R1))
        target,ptr,reg=tab[arg];p=get(j,ptr);i=j
        if target==1:i=addr(14,st.C);get(i,E)
        elif target==2:
            h=get(j,CHILD);i=(h>>1)&255
            if not h&1 or i>=st.C or get(i,E)!=h>>9:return None
        status=get(i,S)
        if status<2 and not (target==2 and status==1 and get(i,PARENT)==handle(j,get(j,E))):return None
        old=cell(i,p)
        if op==1:kind='READ';put(j,reg,old)
        else:
            kind='WRITE';v=get(j,reg)
            if v==3:return None
            put(i,M+p,v)
            if status==3 and p>=48 and old!=v:put(i,S,2);put(i,FAULT,0)
    else:
        kind=('NEXT0','NEXT1','SET0','ZERO0','SET1','ZERO1','COPY10','COPY01','SWAP')[arg]
        if arg==0:put(j,P0,(get(j,P0)+1)%92)
        elif arg==1:put(j,P1,(get(j,P1)+1)%92)
        elif arg==2:put(j,P0,addr(0,92))
        elif arg==3:put(j,P0,0)
        elif arg==4:put(j,P1,addr(7,92))
        elif arg==5:put(j,P1,0)
        elif arg==6:put(j,P0,get(j,P1))
        elif arg==7:put(j,P1,get(j,P0))
        else:put(j,P0,get(j,P1));put(j,P1,get(j,P0))
    for a,b in writes:
        if (a,b) not in reads:get(a,b)
    return rel.Rel(j,k,word,kind,tuple(sorted(reads.items())),tuple(sorted(writes.items())))

def main():
    if len(sys.argv)==3 and sys.argv[1]=='--raw':raw=[]
    elif len(sys.argv)==1:raw=None
    else:raise ValueError('usage: verify_closure.py [--raw PATH]')
    groups,_,_=archive('G1');law=co.physics_id();stats=collections.Counter();experiments=[]
    for key,rs in groups.items():
        a=rs[0];b=st.World(a['profile'],tuple(map(tuple,a['history'])),a['tick'],tuple(r['token'] for r in rs))
        root=u1r.World.from_base(b);pin=a['before']
        assert root.digest()==pin
        end,records,events,head=co.generate(root,pin,law,8)
        assert end.digest()==rs[-1]['after']
        with tempfile.TemporaryDirectory() as td:
            paths=[pathlib.Path(td)/str(i) for i in range(8)]
            for p,r in zip(paths,records):
                co.publish(p,r);co.publish(p,r)
                assert co.read(p)==r
                stats['durable_idempotent_receipts']+=1
            reopened=[co.read(p) for p in paths]
            assert co.replay(root,pin,law,reopened,head)==end
            stats['reopened_exact_windows']+=1
            bad=copy.deepcopy(reopened);bad[0]['event']='0'*64
            for rr,h in [(bad,head),(reopened[:-1],head),(reopened[::-1],head),(reopened,'0'*64)]:
                reject(lambda:co.replay(root,pin,law,rr,h));stats['bad_chain_rejected']+=1
            reject(lambda:co.publish(paths[0],bad[0]));stats['overwrite_rejected']+=1
        reject(lambda:co.replay(root,'0'*64,law,records,head))
        reject(lambda:co.replay(root,pin,'0'*64,records,head))
        stats['wrong_root_or_law_rejected']+=2
        for receipt,e,r in zip(records,events,rs):
            if raw is not None:raw.append({'key':key,'arm':'current','receipt':receipt,'event':e,'archived_before':r['before'],'archived_after':r['after']})
            c=e['credit_ledger']
            assert c['base']+c['history_delta']+c['compare_consumed']+c['remaining']==c['grant']
            assert e['firstfill']==[tuple(x) for x in r['firstfill']]
            stats['credit_reconciled']+=1
            stats['accepted_relation_identities']+=len(e['relation_handles'])
        # Compare actual first-fill identities, including tick and epoch;
        # exact preservation is a conservative necessary acceptance condition.
        old={(r['tick'],*x) for r in rs for x in fillid(r)}
        new=set();cur=root
        with patch.object(tr,'derive',dual):
            for _ in rs:
                cur,e=u1r.step(cur)
                new.update((e['tick'],*x) for x in fillid(e))
                if raw is not None:raw.append({'key':key,'arm':'dual_test','event':e})
        experiments.append({'key':key,'old':len(old),'new':len(new),'lost':len(old-new),'gained':len(new-old),
                            'old_live':sum(r[S]==2 for r in end.base.rows),'new_live':sum(r[S]==2 for r in cur.base.rows)})
    # Exhaustive external token-classifier domain (21-bit), not SHA/INPUT full mapping.
    assert sum(st.valid_token(i) for i in range(2**21))==1112065
    stats['token_domain_checked']=2**21
    # Finite legal boundary induction: deterministic synthetic material fixtures.
    rng=random.Random(230);counts=collections.Counter()
    for _ in range(240):
        rows=[]
        for j in range(3):
            r=list(st.free(1))
            if rng.randrange(2):
                r[S]=rng.choice((2,3));r[M:BORN]=[rng.randrange(3) for _ in range(92)]
                r[P0:P1+1]=[rng.randrange(92) for _ in range(2)]
                r[R0:R1+1]=[rng.randrange(4) for _ in range(2)]
            rows.append(tuple(r))
        b=st.World(rng.choice(('unified','compat')),tuple(rows),0,(st.ABSENT,65))
        w=u1r.World.from_base(b)
        for _ in range(2):
            n,e=u1r.step(w);assert n==u1r.advance_state(w) and n==u1r.step(w,True)[0]
            assert st.legal(n.base.rows,n.base.tick) and n.history==tuple(e['pre_rel'])
            counts[e['status']]+=1;w=n
    if raw is not None:
        pathlib.Path(sys.argv[2]).write_bytes(gzip.compress(b''.join(st.enc(r)+b'\n' for r in raw),mtime=0))
    print(json.dumps({'status':'LIMITED_ENGINEERING_PASS','law':law,'checks':dict(stats),'synthetic_transition_status':dict(counts),
      'dual_port_proposal':{'status':'REJECT' if any(r['lost'] for r in experiments) else 'NOT_PROVEN','windows':experiments,
      'total':{k:sum(r[k] for r in experiments) for k in ('old','new','lost','gained','old_live','new_live')}},
      'boundary':'All receipts externally anchored to known engineering fixture root; generated head is test oracle only, not independent operational confirmation. Dual table only; no PC semantics added. No natural trajectory.'},indent=2,sort_keys=True))
if __name__=='__main__':main()
