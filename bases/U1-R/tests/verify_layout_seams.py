"""Fixed archived engineering comparison; no natural execution or source edits."""
import collections, gzip, hashlib, json, pathlib, sys
from unittest.mock import patch
P=pathlib.Path(__file__).resolve().parent
sys.path.insert(0,str(P))
from verify_unified import archive, st, u1r, fillid
from u1r import transition as tr
from u1r.relations import _compose_derived
assert __debug__
ARMS={'baseline':(), 'seam40':(40,), 'seam44':(44,), 'both_seams':(40,44), 'ordinary_control':(0,4)}
def root(rs):
    a=rs[0]; w=u1r.World.from_base(st.World(a['profile'],tuple(map(tuple,a['history'])),a['tick'],tuple(r['token'] for r in rs)))
    assert w.digest()==a['before'];return w

def sig(e):return {(e['tick'],*x) for x in fillid(e)}
def armstep(w,blocked,reverse=False):
    if not blocked:return u1r.step(w,reverse)
    def compose(rows,rels,t):
        return _compose_derived(rows,tuple(r for r in rels if r.address not in blocked),t)
    with patch.object(tr,'_compose_derived',compose):return u1r.step(w,reverse)
def main(out):
    groups,z,r=archive('G1'); out.mkdir(parents=True,exist_ok=True)
    result={'schema':'layout-seams-v1','input_commit':'9025b4f90772007716a74ec19e2545eff14414da','source_gzip_sha256':z,'source_raw_sha256':r,'arms':ARMS,'windows':{},'direct':{},'summary':{},'baseline_seams':{},'checks':collections.Counter()}
    totals={a:collections.Counter() for a in ARMS}; hist=collections.Counter(); direct={a:collections.Counter() for a in ARMS if a!='baseline'}
    for key,rs in groups.items():
        keystr='|'.join(map(str,key)); base=root(rs); baserecs=[]; before=[]; bs=set()
        for ref in rs:
            before.append(base); n,e=armstep(base,()); assert st.enc(e)==st.enc({k:ref[k] for k in e});result['checks']['baseline_event_exact']+=1
            bs|=sig(e);baserecs.append(e);base=n
            for label in ('offered','activated','accepted'):
                for rel in e[label]:
                    if rel['address'] in (40,44):hist[f"{label}_{rel['address']}_{rel['kind']}"]+=1
            for j,k,v in e['firstfill']:
                producers=[rel for rel in e['accepted'] if ((j,st.M+k),v) in rel['writes']]
                for rel in producers:
                    if rel['address'] in (40,44):hist[f"firstfill_producer_{rel['address']}"]+=1
        live=sum(x[st.S]==2 for x in base.base.rows)
        for a,blocked in ARMS.items():
            w=root(rs); ss=set(); records=[]; changes=collections.Counter()
            for i,ref in enumerate(rs):
                n,e=armstep(w,blocked);assert e['before']==w.digest() and e['after']==n.digest();assert armstep(w,blocked,True)==(n,e);assert u1r.World.restore(n.checkpoint())==n
                result['checks']['trajectory_reverse_restore']+=1;ss|=sig(e);records.append(e);w=n
                if a!='baseline':
                    bn,be=armstep(before[i],blocked);oe=baserecs[i]; assert be['offered']==oe['offered'] and be['activated']==oe['activated'] and be['cost']==oe['cost'] and be['pre_rel']==oe['pre_rel']
                    result['checks']['matched_same_input_offer_cost']+=1
                    d=direct[a];d['ticks']+=1;d['state_changed']+=bn.base.rows!=tuple(map(tuple,oe['image']['base']['rows']));d['conflict_changed']+=be['conflict']!=oe['conflict'];d['lost_firstfill']+=len(sig(oe)-sig(be));d['gained_firstfill']+=len(sig(be)-sig(oe));d['live_delta']+=sum(x[st.S]==2 for x in bn.base.rows)-sum(x[st.S]==2 for x in oe['image']['base']['rows']);
                    changes['matched_state_changed']+=bn.base.rows!=tuple(map(tuple,oe['image']['base']['rows']))
            end_live=sum(x[st.S]==2 for x in w.base.rows); t=totals[a]; t['base_signatures']+=len(bs);t['kept']+=len(bs&ss);t['lost']+=len(bs-ss);t['gained']+=len(ss-bs);t['end_live']+=end_live;t['unified_live']+=end_live if key[1]=='unified' else 0
            result['windows'].setdefault(keystr,{})[a]={'kept':sorted(bs&ss),'lost':sorted(bs-ss),'gained':sorted(ss-bs),'end_live':end_live,'old_live':live,'matched':dict(changes),'terminal':w.digest()}
            # Full trajectory events in deterministic raw gzip, one stream per arm.
            with (out/(a+'.jsonl')).open('ab') as f:
                for e in records:f.write(st.enc({'window':key,'event':e})+b'\n')
    result['summary']={a:dict(v) for a,v in totals.items()};result['direct']={a:dict(v) for a,v in direct.items()};result['baseline_seams']=dict(hist)
    for a in ARMS:
        p=out/(a+'.jsonl');raw=p.read_bytes();g=gzip.compress(raw,mtime=0);(out/(a+'.jsonl.gz')).write_bytes(g);p.unlink();result.setdefault('raw_sha256',{})[a]={'plain':hashlib.sha256(raw).hexdigest(),'gzip':hashlib.sha256(g).hexdigest()}
    (out/'layout_seams_result.json').write_text(json.dumps(result,sort_keys=True,indent=2)+'\n')
    print(json.dumps({k:result[k] for k in ('summary','direct','baseline_seams','checks')},indent=2))
if __name__=='__main__':
    if len(sys.argv)!=2:raise SystemExit('output directory required')
    p=pathlib.Path(sys.argv[1]);assert not p.exists() or not any(p.iterdir());main(p)
