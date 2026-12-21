"""Fixed follow-up: expressed requests reserve conflicts before commit permission."""
import sys,pathlib,json,gzip,collections
P=pathlib.Path(__file__).resolve().parent
sys.path.insert(0,str(P))
from verify_expression_formation import candidate,roots,signature,archive,st,u1r,component_ids
from verify_unified import from_image,fillid
if not __debug__:raise RuntimeError('assertions required')
def effects(e,except_key):
    return {(tuple(k),v) for r in e['accepted'] for k,v in r['writes'] if tuple(k)!=except_key and e['pre_rel'][k[0]][k[1]]!=v}
def main():
    groups,z,r=archive('G1');raw=[];windows={};stats=collections.Counter();arms={'literal_reserve':(False,False),'gate_reserve':(False,True),'both_reserve':(True,True)}
    if len(sys.argv)==3 and sys.argv[1]=='--revival':arms={'both_reserve_revival':(True,True)}
    for arm,(se,ga) in arms.items():
        for key,rs in groups.items():
            w=roots(rs);old={v for e in rs for v in signature(e)};new=set()
            for ref in rs:
                n,e,d=candidate(w,se,ga,reserve=True,revival=arm.endswith("revival"))
                assert candidate(w,se,ga,True,reserve=True,revival=arm.endswith("revival"))==(n,e,d);stats['reverse_exact']+=1
                assert u1r.World.restore(n.checkpoint())==n;stats['restore_exact']+=1
                new|=signature(e);raw.append({'key':key,'arm':arm,'event':e,'classification':d})
                w=n
            windows.setdefault(arm,[]).append({'key':key,'old':len(old),'new':len(new),'lost':sorted(old-new),'gained':sorted(new-old),
              'old_live':sum(x[st.S]==2 for x in rs[-1]['image']['base']['rows']),'new_live':sum(x[st.S]==2 for x in w.base.rows)})
    totals={}
    for arm,ws in windows.items():
        total={k:sum(x[k] for x in ws) for k in ('old','new','old_live','new_live')}
        total.update(lost=sum(len(x['lost']) for x in ws),gained=sum(len(x['gained']) for x in ws),
          unified_old_live=sum(x['old_live'] for x in ws if x['key'][1]=='unified'),unified_new_live=sum(x['new_live'] for x in ws if x['key'][1]=='unified'))
        total['status']='LIMITED_SCREEN_PASS' if total['lost']==0 and total['unified_new_live']>total['unified_old_live'] else 'REJECT'
        totals[arm]=total
        # For a screen-positive candidate, compare exactly the old matched
        # prior-write perturbations on original source boundaries, not mix trajectories.
        if total['status']=='LIMITED_SCREEN_PASS':
            se,ga=arms[arm];c=collections.Counter()
            for key,rs in groups.items():
                root=roots(rs);w=root
                for ref in rs:
                    _,actual,_=candidate(w,se,ga,reserve=True,revival=arm.endswith("revival"))
                    for iv in ref['prior_write_interventions']:
                        cf=from_image(iv['cf_before'])
                        _,e,_=candidate(cf,se,ga,reserve=True,revival=arm.endswith("revival"))
                        except_key=tuple(iv['field']);x=effects(actual,except_key);y=effects(e,except_key)
                        f0={z for z in fillid(actual) if (z[0],st.M+z[2])!=except_key};f1={z for z in fillid(e) if (z[0],st.M+z[2])!=except_key}
                        target={ (tuple(k),v) for k,v in iv['effect_lost']}
                        tf={tuple(t) for t in iv['firstfill_lost']}
                        c['interventions']+=1;c['old_effect_lost_retained']+=len(target)<=len(x-y) and target<=x-y
                        c['old_firstfill_lost_retained']+=tf<=f0-f1
                        raw.append({'key':key,'arm':arm,'intervention':iv['field'],'tick':ref['tick'],'actual':actual,'counterfactual':e})
                    w=u1r.step(w)[0]
            total['matched_prior_causality']=dict(c)
    if len(sys.argv) in (2,3):pathlib.Path(sys.argv[-1]).write_bytes(gzip.compress(b''.join(st.enc(x)+b'\n' for x in raw),mtime=0))
    print(json.dumps({'input_commit':'a353bdef93833ccbc40f1fd9510e5ec55bbb87a8','component_ids':component_ids(),'archive_sha256':{'gzip':z,'raw':r},
      'arms':totals,'checks':dict(stats),'windows':windows,'boundary':'engineering only; all requests compete before qualification; no natural launch or full resource refinement'},sort_keys=True,indent=2))
if __name__=='__main__':main()
