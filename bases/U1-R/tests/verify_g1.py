"""G1 fixed actual-cut whole-machine comparison and matching interventions."""
import argparse,collections,gzip,hashlib,json,pathlib,sys
from dataclasses import replace
P=pathlib.Path(__file__).resolve().parent
ROOT=P.parents[2]
sys.path.insert(0,str(P.parent/'src'))
import g0a as g0
import g1
import verify_world as h
S=g1.st

def fill_id(event):
    return set((j,event['image']['base']['rows'][j][S.E],k,x) for j,k,x in event['firstfill'])

def run():
    a=argparse.ArgumentParser()
    a.add_argument('--segments',type=pathlib.Path,nargs='+',required=True)
    a.add_argument('--old',type=pathlib.Path,required=True)
    a.add_argument('--out',type=pathlib.Path,required=True)
    a.add_argument('--ledger',type=pathlib.Path,required=True)
    args=a.parse_args()
    groups=h.v.verify_raw(args.segments);hist=h.v.verify_old(args.old)
    assert hist['changed_payload_exact']==273
    records={u:(r,h.parse(r,s)) for group in groups.values() for u,(r,s) in group.items()}
    oldbytes=gzip.decompress((ROOT/'artifacts/U1_R_G0/world.jsonl.gz').read_bytes())
    olddigest=hashlib.sha256(oldbytes).hexdigest()
    assert olddigest==json.loads((ROOT/'artifacts/U1_R_G0/result.json').read_text())['ledger_raw_sha256']
    oldrows=[json.loads(line) for line in oldbytes.splitlines()]
    old={ (r['segment'],r['profile'],r['original_admit']):r for r in oldrows }
    assert len(old)==320
    stats=collections.defaultdict(collections.Counter);cases=[];witnesses=[]
    with gzip.GzipFile(filename=str(args.ledger),mode='wb',mtime=0) as f:
        def emit(o): f.write(S.enc(o)+b'\n')
        for entry in h.v.pins['raw_objects']:
            name=pathlib.Path(entry['path']).name;start=int(name[:12]);end=start+271
            u=next(x for x in range(start,end+1) if records[x][0]['phase']==6)
            init=records[u][1]
            admit=[x for x in range(u+1,end+1) if records[x][0]['phase']==0][:8]
            assert admit==[u+1+17*k for k in range(8)]
            tape=tuple(records[x][1][2] for x in admit)
            for profile in ('compat','unified'):
                base=g0.World(profile,init[0],init[1],tape)
                w=g1.World.from_base(base);s=collections.Counter();previous=None
                newfills=set();oldfills=set();saved=None
                for i,ad in enumerate(admit):
                    n,e=g1.transition(w);n_rev,e_rev=g1.transition(w,True)
                    assert e==e_rev and n==n_rev
                    assert g1.World.restore(n.checkpoint())==n
                    assert n.history==e['pre_rel'] and n.base.credit==S.GRANT-e['cost']
                    c=old[entry['path'],profile,ad]
                    s['ticks']+=1;s['order_equal']+=1;s['restore_equal']+=1
                    s['offered']+=len(e['offered']);s['activated']+=len(e['activated']);s['accepted']+=len(e['accepted'])
                    s['empty_activated']+=not e['activated'];s['credit_reject']+=e['status']=='CREDIT_REJECT';s['Q_reject']+=e['status']=='Q_REJECT'
                    s['content_origin_accepted']+=sum(r['address']<48 for r in e['accepted'])
                    s['changed_relation_ticks']+=bool(e['relation_changes'])
                    s['changed_relation_fields']+=len(e['relation_changes'])
                    s['nontrivial_accepted']+=sum(any(e['pre_rel'][k[0]][k[1]]!=v for k,v in r['writes']) for r in e['accepted'])
                    for k in ('firstfill','allocation','seal','age_releases','released','gate'):s[k]+=len(e[k]);s['baseline_'+k]+=len(c[k])
                    s['baseline_accepted']+=len(c['accepted'])
                    oldfills.update((j,c['image']['rows'][j][S.E],k,x) for j,k,x in c['firstfill'])
                    newfills.update(fill_id(e))
                    # Same present state, external symbol and physical phase, history reset only.
                    reset=replace(w,history=e['pre_rel']);rn,rr=g1.transition(reset)
                    assert rr['pre_rel']==e['pre_rel'] and not rr['activated']
                    s['history_reset_cases']+=1
                    s['history_causal_slot_changes']+=rn.base.rows!=n.base.rows
                    s['history_causal_firstfill']+=fill_id(e)!=fill_id(rr)
                    reset_delta=[(j,k,a,b) for j in range(S.C) for k,(a,b) in enumerate(zip(n.base.rows[j],rn.base.rows[j])) if a!=b]
                    interventions=[]
                    if previous is not None:
                        # Only actual preceding committed relation changes that are read
                        # by a present committed relation; no predetermined field/word.
                        prev_changed={tuple(key):(before,after) for key,before,after in previous['relation_changes']}
                        reads={tuple(key) for r in e['accepted'] for key,_ in r['reads']}
                        for key in sorted(reads & prev_changed.keys()):
                            oldv,newv=prev_changed[key];j,k=key
                            if w.base.rows[j][k]!=newv:raise AssertionError('boundary chain')
                            s['prior_read_intersections']+=1
                            cfrows=S.patch(w.base.rows,{key:oldv})
                            if not S.legal(cfrows,w.base.tick):
                                s['intervention_illegal']+=1;continue
                            cf=replace(w,base=replace(w.base,rows=cfrows))
                            nn,ee=g1.transition(cf)
                            s['interventions_executed']+=1
                            # Compare accepted relations' actual non-trivial write values,
                            # excluding directly reset field; compare later material birth fill.
                            def effects(event):
                                return {(tuple(k),v) for r in event['accepted'] for k,v in r['writes'] if tuple(k)!=key and event['pre_rel'][k[0]][k[1]]!=v}
                            x,y=effects(e),effects(ee)
                            f0={z for z in fill_id(e) if (z[0],S.M+z[2])!=key};f1={z for z in fill_id(ee) if (z[0],S.M+z[2])!=key}
                            changed=x!=y;productive=f0!=f1
                            s['later_nontrivial_effect_changed']+=changed;s['later_firstfill_changed']+=productive
                            control,control_e=g1.transition(w)
                            assert control==n and control_e==e
                            s['intervention_restore_equal']+=1
                            item={'field':key,'actual':newv,'reverted':oldv,'cf_before':cf.image(),'cf_after':nn.image(),
                                  'effect_lost':sorted(x-y),'effect_gained':sorted(y-x),'firstfill_lost':sorted(f0-f1),'firstfill_gained':sorted(f1-f0)}
                            interventions.append(item)
                            if changed:
                                witnesses.append({'segment':entry['path'],'profile':profile,'admit':ad,'tick':e['tick'],'field':key,'actual':newv,'reverted':oldv,'effect_lost':sorted(x-y),'effect_gained':sorted(y-x),'firstfill_lost':sorted(f0-f1),'firstfill_gained':sorted(f1-f0)})
                    emit({'segment':entry['path'],'source_boundary':u,'original_admit':ad,'history_reset':{'after':rn.image(),'differences':reset_delta,'firstfill':rr['firstfill']},'prior_write_interventions':interventions,**e})
                    if i==3:saved=n.checkpoint()
                    w=n;previous=e
                recovered=g1.World.restore(saved)
                for _ in range(4):recovered,_=g1.transition(recovered)
                assert recovered==w;s['split_restore_equal']+=1
                try:g1.transition(w)
                except EOFError:s['eof']+=1
                else:raise AssertionError
                # Check that complete history is validated independently of checksum.
                bad=json.loads(w.checkpoint());bad['image']['history'][0][S.P0]=92
                bad['sha256']=hashlib.sha256(S.enc(bad['image'])).hexdigest()
                try:g1.World.restore(S.enc(bad))
                except ValueError:s['invalid_history_rejected']+=1
                else:raise AssertionError
                try:g1.World(w.base,list(w.history))
                except ValueError:s['mutable_history_rejected']+=1
                else:raise AssertionError
                s['end_live']=sum(r[S.S]==2 for r in w.base.rows);s['end_pending']=sum(r[S.S]==1 for r in w.base.rows)
                s['baseline_end_live']=sum(r[S.S]==2 for r in c['image']['rows']);s['baseline_end_pending']=sum(r[S.S]==1 for r in c['image']['rows'])
                s['baseline_fill_identities']=len(oldfills);s['new_fill_identities']=len(newfills)
                s['baseline_fill_preserved']=len(oldfills&newfills);s['new_fill_not_baseline']=len(newfills-oldfills)
                stats[profile].update(s)
                cases.append({'segment':entry['path'],'profile':profile,'source_boundary':u,'end_sha':w.digest(),'fills_preserved':sorted(oldfills&newfills),'fills_lost':sorted(oldfills-newfills),'fills_new':sorted(newfills-oldfills),**dict(s)})
    result={'status':'BOUNDED_G1_ENGINEERING','raw_segments':20,'raw_rows':len(records),'source_commit':'379405d33e8cc55389bb46f92e10a46459fa2284',
            'baseline_raw_sha256':olddigest,'ledger_raw_sha256':hashlib.sha256(gzip.decompress(args.ledger.read_bytes())).hexdigest(),
            'profiles':{k:dict(v) for k,v in stats.items()},'cases':cases,'witnesses':witnesses,
            'boundary':'G1 finite history physical state is one previous pre-relation projection; inherited read support guards are partial. No new U1/I08 natural trajectory, no PC, no persistent organization, shared binding retained, abstract cost. Interventions are matched engineering counterfactuals.'}
    args.out.write_text(json.dumps(result,indent=2)+'\n')
    print(json.dumps({k:v for k,v in result.items() if k not in ('cases','witnesses')},indent=2))
if __name__=='__main__':run()
