"""One fixed engineering counterfactual: conflict over effective changes only."""
import sys,pathlib,json,gzip
from dataclasses import replace
from unittest.mock import patch
if not __debug__:raise RuntimeError('acceptance requires enabled assertions')
P=pathlib.Path(__file__).resolve().parent
sys.path.insert(0,str(P))
from verify_unified import archive,st,u1r,fillid
from u1r import transition as tr
from u1r.relations import _compose_derived
def effective(rows,rels,t):
    # Test-only substitution in the unique current kernel, not new machine.
    return _compose_derived(rows,[replace(r,writes=tuple((key,v) for key,v in r.writes if rows[key[0]][key[1]]!=v)) for r in rels],t)
def main():
    groups,_,_=archive('G1');out=[];raw=[]
    for key,rs in groups.items():
        a=rs[0];w=u1r.World.from_base(st.World(a['profile'],tuple(map(tuple,a['history'])),a['tick'],tuple(r['token'] for r in rs)))
        assert w.digest()==a['before']
        old={(r['tick'],*x) for r in rs for x in fillid(r)};new=set()
        with patch.object(tr,'_compose_derived',effective):
            for _ in rs:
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
