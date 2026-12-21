"""One fixed engineering counterfactual: retained material expression."""
import sys,pathlib,json,gzip
from unittest.mock import patch
if not __debug__:raise RuntimeError('acceptance requires enabled assertions')
P=pathlib.Path(__file__).resolve().parent
sys.path.insert(0,str(P))
from verify_unified import archive,st,u1r,fillid
from u1r import transition as tr
from u1r.relations import _compose_derived
def retained(w):
    def compose(rows,rels,t):
        def persists(r):
            j,k=r.actor,r.address
            h,b,x=w.history[j],w.base.rows[j],rows[j]
            word=lambda a:a[st.M+k:st.M+k+4]
            return h[st.E]==b[st.E]==x[st.E] and word(x) in (word(h),word(b))
        return _compose_derived(rows,[r for r in rels if persists(r)],t)
    return compose
def main():
    groups,_,_=archive('G1');out=[];raw=[]
    for key,rs in groups.items():
        a=rs[0];w=u1r.World.from_base(st.World(a['profile'],tuple(map(tuple,a['history'])),a['tick'],tuple(r['token'] for r in rs)))
        assert w.digest()==a['before']
        old={(r['tick'],*x) for r in rs for x in fillid(r)};new=set()
        for _ in rs:
            with patch.object(tr,'_compose_derived',retained(w)):
                n,e=u1r.step(w);assert n==u1r.step(w,True)[0]
            new.update((e['tick'],*x) for x in fillid(e));w=n
            raw.append({'key':key,'event':e})
        out.append({'key':key,'old':len(old),'new':len(new),'lost':len(old-new),'gained':len(new-old),
                    'old_live':sum(r[st.S]==2 for r in rs[-1]['image']['base']['rows']),'new_live':sum(r[st.S]==2 for r in w.base.rows)})
    total={k:sum(r[k] for r in out) for k in ('old','new','lost','gained','old_live','new_live')}
    unified=[r for r in out if r['key'][1]=='unified']
    live=sum(r['new_live'] for r in unified);before=sum(r['old_live'] for r in unified)
    status='REJECT' if total['lost'] or live<=before else 'LIMITED_SCREEN_PASS'
    if len(sys.argv)==3 and sys.argv[1]=='--raw':pathlib.Path(sys.argv[2]).write_bytes(gzip.compress(b''.join(st.enc(r)+b'\n' for r in raw),mtime=0))
    print(json.dumps({'status':status,'total':total,'unified_old_live':before,'unified_new_live':live,'windows':out,
                     'boundary':'Fixed archived engineering window; not a natural trajectory or accepted physical law.'},sort_keys=True,indent=2))
if __name__=='__main__':main()
