"""Actual same-kernel trial with explicit engineering credit reservation."""
import sys,pathlib,json,gzip,collections
P=pathlib.Path(__file__).resolve().parent
sys.path.insert(0,str(P))
from verify_expression_formation import candidate,roots,signature,archive,st,u1r,component_ids
from verify_expression_holdout import decode
from verify_unified import from_image,fillid
from verify_expression_reservation import effects
from u1r import transition as tr
from u1r.observe import observe_history
from unittest.mock import patch
if not __debug__:raise RuntimeError('assertions required')
def real(w,reverse=False):
    n,*trace=tr.evolve_history(w,reverse,formation_trial=True)
    return n,observe_history(w,n,trace)
def equal_semantics(a,b):
    # Candidate fee changes boundary digests and credits, not effect semantics.
    assert (a.base.rows,a.history,a.base.tick,a.base.cursor)==(b.base.rows,b.history,b.base.tick,b.base.cursor)
def main():
    folder=pathlib.Path(sys.argv[1]);groups,_,_=archive('G1');checks=collections.Counter();raw=[];summary={};window=[]
    def exercise(label,key,root,refs=None):
        w=other=base=root;old=set();new=set();max_fee=0
        for i in range(len(root.base.tape)-root.base.cursor):
            base,e=u1r.step(base);old|=signature(e)
            if refs is not None:assert st.enc(e)==st.enc({k:refs[i][k] for k in e})
            other,expected,_=candidate(other,True,True,reserve=True,revival=True)
            after,event=real(w)
            assert real(w,True)==(after,event)
            assert u1r.World.restore(after.checkpoint())==after
            checks['actual_trial_ticks']+=1
            added=tr.FORMATION_PER_OFFER*len(event['offered'])
            max_fee=max(added,max_fee)
            checks['formation_credit_reserved']+=added
            checks['credit_reject']+=event['status']=='CREDIT_REJECT'
            if event['status']=='CREDIT_REJECT':
                assert not event['accepted'] and after.base.rows==tuple(event['pre_rel']) and after.base.credit==st.GRANT-event['base_cost']-event['history_fixed_cost']
            else:
                equal_semantics(after,other)
                assert event['compare_cost']==expected['compare_cost']+added
                assert event['cost']==expected['cost']+added
                assert after.base.credit==st.GRANT-event['cost']
                for field in ('pre_rel','activation','activated','accepted','conflict','status','firstfill','allocation','seal','relation_changes'):
                    assert st.enc(event[field])==st.enc(expected[field])
                checks['screen_semantics_exact']+=1
            new|=signature(event);raw.append({'label':label,'key':key,'event':event,'reservation':added});w=after
        window.append({'label':label,'key':key,'base':len(old),'candidate':len(new),'lost':sorted(old-new),'gained':sorted(new-old),
                       'base_live':sum(r[st.S]==2 for r in base.base.rows),'candidate_live':sum(r[st.S]==2 for r in w.base.rows),'max_fee':max_fee})
    for key,rs in groups.items():exercise('screen',key,roots(rs),rs)
    pins=json.loads((folder/'source_pins.json').read_bytes())
    for entry in pins['raw_objects']:
        b=(folder/entry['sha']).read_bytes()
        from verify_expression_holdout import sha
        assert sha(b)==entry['sha'];records=[json.loads(line) for line in gzip.decompress(b).splitlines()]
        f=[r for r in records if r['phase']==6][8];rows,t,_=decode(f)
        tape=tuple(decode(r)[2] for r in records if r['index']>f['index'] and r['phase']==0)
        assert len(tape)==7
        for profile in ('compat','unified'):
            exercise('holdout',(entry['path'],profile,f['index']),u1r.World.from_base(st.World(profile,rows,t,tape)))
    # Test-only lower grant branch: candidate activation cannot use unreserved work.
    root=roots(next(iter(groups.values())))
    one=real(root)[1]
    with patch.object(tr,'GRANT',one['base_cost']+one['history_fixed_cost']):
        n,e=real(root)
        assert e['status']=='CREDIT_REJECT' and n.base.rows==tuple(e['pre_rel']) and not e['accepted']
    checks['conditional_grant_rejected']+=1
    # Matched original counterfactuals: distinguish nonempty evidence.
    for key,rs in groups.items():
        w=roots(rs)
        for ref in rs:
            _,actual=real(w)
            for iv in ref['prior_write_interventions']:
                _,cf=real(from_image(iv['cf_before']))
                k=tuple(iv['field']);target={(tuple(k),v) for k,v in iv['effect_lost']}
                fa={z for z in fillid(actual) if (z[0],st.M+z[2])!=k};fc={z for z in fillid(cf) if (z[0],st.M+z[2])!=k}
                tf={tuple(t) for t in iv['firstfill_lost']}
                assert target<=effects(actual,k)-effects(cf,k) and tf<=fa-fc
                checks['matched_interventions']+=1
                checks['positive_effect_interventions']+=bool(target);checks['old_effects_lost']+=len(target)
                checks['positive_firstfill_interventions']+=bool(tf)
            w=u1r.step(w)[0]
    for label in ('screen','holdout'):
        ws=[x for x in window if x['label']==label];u=[x for x in ws if x['key'][1]=='unified']
        s={'base':sum(x['base'] for x in ws),'candidate':sum(x['candidate'] for x in ws),
           'lost':sum(len(x['lost']) for x in ws),'gained':sum(len(x['gained']) for x in ws),
           'base_live':sum(x['base_live'] for x in u),'candidate_live':sum(x['candidate_live'] for x in u),
           'max_fee':max(x['max_fee'] for x in ws)}
        s['status']='LIMITED_ENGINEERING_PASS' if not s['lost'] and s['candidate_live']>s['base_live'] else 'REJECT';summary[label]=s
    if len(sys.argv)==3:pathlib.Path(sys.argv[2]).write_bytes(gzip.compress(b''.join(st.enc(x)+b'\n' for x in raw),mtime=0))
    print(json.dumps({'input_commit':'a353bdef93833ccbc40f1fd9510e5ec55bbb87a8','component_ids':component_ids(),'fee_per_offer':tr.FORMATION_PER_OFFER,
        'checks':dict(checks),'summary':summary,'windows':window,'boundary':'private same-engine engineering trial with abstract reservation, not public law or natural evidence'},sort_keys=True,indent=2))
if __name__=='__main__':main()
