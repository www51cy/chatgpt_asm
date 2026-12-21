"""Finite engineering replay and actual-cut projection; not a new natural trajectory."""
import argparse, base64, collections, gzip, hashlib, json, pathlib, sys
from dataclasses import replace
P=pathlib.Path(__file__).resolve().parent
sys.path.insert(0,str(P.parents[1]/'bases/U1-R/R0'))
from relations import State, derive, discover, execute, isolated_round, conflict
sha=lambda b:hashlib.sha256(b).hexdigest()
enc=lambda x:json.dumps(x,ensure_ascii=False,separators=(',',':')).encode()
pins=json.loads((P/'source_pins.json').read_bytes())

def original(row):
    x=row['state']; b=base64.b64decode(x['image'],validate=True)
    assert len(b)==2079 and sha(b)==x['digest'] and sha(enc(x))==row['after']
    assert x['identity']['run']=='I08-origin-v1'
    assert b[:64].hex()=='c21372a96d111d01d169c5c4db7f62de46b9aa43527e1508687fcf2e996815f7'+x['identity']['tape']
    v=int.from_bytes(b[64:543],'little')
    def fields(j):
        def f(k,n): return (v>>(2665+j*387+k))&((1<<n)-1)
        return (f(0,32),f(32,2),f(222,7),f(229,7),f(236,2),f(238,2),
                f(240,41),f(281,41),f(322,1))+tuple(f(34+2*k,2) for k in range(92))
    return State(tuple(fields(j) for j in range(3)),1000)

def verify_raw(dirs):
    groups=collections.defaultdict(dict)
    for o in pins['raw_objects']:
        name=pathlib.Path(o['path']).name
        p=next((d/name for d in dirs if (d/name).is_file()),None)
        assert p is not None, name
        b=p.read_bytes()
        assert sha(b)==o['sha'] and len(b)==o['size'] and o['chunks']==[o['sha']]
        lines=gzip.decompress(b).splitlines(keepends=True)
        assert len(lines)==272
        prev=None
        for i,line in enumerate(lines,int(name[:12])):
            r=json.loads(line); assert r['index']==i
            s=original(r)
            if prev:
                assert r['prev']==prev[0] and r['before']==prev[1]
            prev=(sha(line),r['after'])
            groups[o['class']][i]=(r,s)
    return groups

def verify_old(old):
    # Recover exact full-state payload differences from archived W11 observation.
    def get(n):
        p=old/n
        raw=p.read_bytes() if p.exists() else gzip.decompress((old/(n+'.gz')).read_bytes())
        assert sha(raw)==pins['old_pins'][n]
        return json.loads(raw)
    s=get('science-w11.json'); e=get('state-effect-w11.json'); role=get('role-w11.json')
    assert s['rawSHA']==e['rawSHA']==role['rawSHA']
    n=collections.Counter()
    for x in e['records']:
        f,w=x['fetch'],x['write']; assert f['p0']==w['k'] and f['r0']==w['value']
        d=[z for z in x['fields'] if z['field']=='1.payload']
        assert len(d)==int(w['old']!=w['value'])
        assert int(next(z for z in x['fields'] if z['field']=='G.work_remaining')['before'])-int(next(z for z in x['fields'] if z['field']=='G.work_remaining')['after'])==4222
        n['observed_writes']+=1
        if not d:
            n['same_value_without_full_payload']+=1; continue
        def cells(v): return tuple((int(v)>>(i*2))&3 for i in range(92))
        a,b=cells(d[0]['before']),cells(d[0]['after'])
        k=48+4*f['pc']; assert a[k:k+4]==tuple(f['word'])
        # Only known projected fields are initialized for this historical replay.
        row=(1,2,f['p0'],0,f['r0'],0,0,0,0)+a
        z=State((row,),1000); rel=derive(z,0,k)
        assert rel is not None and rel.kind=='WRITE' and rel.evidence[1:]==(w['k'],w['reg'],w['old'],w['value'])
        after=execute(z,[rel])
        assert after.rows[0][9:]==b
        n['changed_payload_exact']+=1
        n['program_change' if w['k']>=48 else 'content_change']+=1
        if derive(after,0,k) is None or derive(after,0,k).word!=rel.word:
            n['source_word_changed']+=1
    # Inherit the binding-history result by recomputing its ambiguity criterion.
    fs=s['postbirthFetches']; idx={v['unit']:i for i,v in enumerate(fs)}
    signatures=collections.defaultdict(collections.Counter)
    changes=0;single=0
    for a,b in zip(e['records'],e['records'][1:]):
        af,bf=a['fetch'],b['fetch']; mid=fs[idx[a['unit']]+1:idx[b['unit']]]
        p=(af['p0'],af['r0']);q=(bf['p0'],bf['r0'])
        signatures[(p,tuple((tuple(t['word']),t['result']) for t in mid))][q]+=1
        changes+=p!=q
        if len(mid)==1:
            assert mid[0]['word']==[2,2,2,2] and p==q;single+=1
    n['binding_changes']=changes;n['binding_signature_ambiguities']=sum(len(v)>1 for v in signatures.values())
    n['binding_signature_min_errors']=sum(sum(v.values())-max(v.values()) for v in signatures.values())
    n['single_intervening_unchanged']=single
    return dict(n)

def main():
    a=argparse.ArgumentParser()
    a.add_argument('--segments',type=pathlib.Path,nargs='+',required=True)
    a.add_argument('--old',type=pathlib.Path,required=True)
    a.add_argument('--out',type=pathlib.Path,required=True)
    args=a.parse_args()
    groups=verify_raw(args.segments)
    hist=verify_old(args.old)
    g=groups['D04_data_replay'];counts=collections.Counter(); examples={}; negatives=0; positive_cuts=[]; interventions=[]; credit_rejections=0
    for u,(r,after) in sorted(g.items()):
        if u-1 not in g: continue
        pre_r,before=g[u-1]
        assert r['before']==pre_r['after']
        for f in (e for e in r['events'] if e['op']=='FETCH'):
            actor=f['slot']; loc=48+4*f['pc'];kind=3*f['word'][0]+f['word'][1]
            if kind not in (1,2,3,6): continue
            rel=derive(before,actor,loc)
            if f['result']!='advance':
                # Data-word soft fault lacks a successful typed data effect.
                assert rel is None, (u,f,rel)
                counts['guard_rejections']+=1;continue
            assert rel is not None and rel.word==tuple(f['word']) and rel in discover(before),(u,f,rel)
            t=execute(before,[rel])
            assert t.rows==after.rows,(u,f,rel,t.rows,after.rows)
            counts[rel.kind]+=1
            if rel.kind in ('WRITE','READ'):
                ev=next(x for x in r['events'] if x['op']==rel.kind)
                assert rel.evidence==(ev['j'],ev['k'],ev['reg'],ev['old'],ev['value'])
                if rel.kind=='WRITE' and ev['old']==3:
                    counts['firstfill']+=1;examples.setdefault('firstfill',u)
                    autonomous,off,chosen=isolated_round(before)
                    positive_cuts.append({'unit':u,'target':ev['j'],'cell':ev['k'],'value':ev['value'],
                                         'old_actual_firstfill_preserved':autonomous.rows[ev['j']][9+ev['k']]==ev['value'],
                                         'offered':len(off),'chosen':len(chosen)})
                if rel.kind=='WRITE' and ev['k']>=48 and ev['old']!=ev['value']:
                    counts['program_change']+=1;examples.setdefault('program_change',u)
            if rel.kind=='LOAD':
                ev=next(x for x in r['events'] if x['op']=='LOAD')
                assert rel.evidence[1]==ev['k'] and rel.evidence[-1]==ev['value']
            # No stale transaction even if data happen to match, no forged output,
            # no overspend, no duplicate; original state remains immutable.
            for s,rs in [(t,[rel]),(before,[replace(rel,writes=())]),
                         (replace(before,credit=0),[rel]),(before,[rel,rel])]:
                try: execute(s,rs)
                except ValueError: negatives+=1
                else: raise AssertionError('invalid relation accepted')
            low=replace(before,credit=0);lowrel=derive(low,actor,loc)
            assert lowrel is not None
            try:execute(low,[lowrel])
            except ValueError as exc:
                assert 'credit' in str(exc);credit_rejections+=1
            else:raise AssertionError('budget accepted')
            examples.setdefault(rel.kind,u)
    # W11 fixed 15 actual HALT cuts, allocated child pending, zero fills.
    # Enumerate ALL data relations, not only production; test each singleton and
    # deterministic conservative round, without modifying original or using PC.
    g=groups['W11_allocated_cut'];arms=[]; conflict_checks=0; commuting=0
    for u,(r,actual_after) in sorted(g.items()):
        if u-1 not in g or not any(e['op']=='FETCH' and e['slot']==1 and e['result']=='halt' for e in r['events']):continue
        if not 695060<u<718123: continue
        _,pre=g[u-1]
        assert pre.rows[0][0:2]==(2,1) and pre.rows[1][0:2]==(1,2)
        assert all(x==3 for x in pre.rows[0][9:]) and all(x==3 for x in actual_after.rows[0][9:])
        allr=discover(pre);t,off,chosen=isolated_round(pre); assert allr==off
        witnesses=[]
        for rel in allr:
            new=execute(pre,[rel])
            added=[k for k,(b,c) in enumerate(zip(pre.rows[0][9:],new.rows[0][9:])) if b==3 and c!=3]
            if added: witnesses.append({'location':rel.location,'word':list(rel.word),'cells':added,'values':[new.rows[0][9+k] for k in added]})
        for i,r1 in enumerate(allr):
            for r2 in allr[:i]:
                if conflict(r1,r2):
                    try:execute(pre,[r1,r2])
                    except ValueError:conflict_checks+=1
                    else:raise AssertionError('conflict accepted')
                else:
                    x=execute(pre,[r1,r2]); y=execute(pre,[r2,r1]);assert x==y
                    # Re-evaluate the second relation after first, not stale reuse.
                    z=execute(pre,[r1]); q=derive(z,r2.actor,r2.location);assert q and q.writes==r2.writes
                    assert execute(z,[q]).rows==x.rows
                    commuting+=1
        # Exact material-only intervention at every actual isolated firstfill;
        # use 0000 (a lifecycle word outside R0) to remove just this data relation.
        # Recompute the complete PC-free batch; all other snapshot fields fixed.
        for rel in chosen:
            if rel.kind!='WRITE' or rel.evidence[0]!=0 or rel.evidence[3]!=3:continue
            rows=[list(q) for q in pre.rows]
            for k in range(rel.location,rel.location+4):rows[rel.actor][9+k]=0
            cf=State(tuple(map(tuple,rows)),pre.credit,pre.revision)
            assert derive(cf,rel.actor,rel.location) is None
            cf_after,_,_=isolated_round(cf)
            target=rel.evidence[1]
            interventions.append({'unit':u,'source_address':rel.location,'word':list(rel.word),
                                  'target':target,'factual':t.rows[0][9+target],
                                  'withdrawn':cf_after.rows[0][9+target],
                                  'restored':isolated_round(pre)[0].rows[0][9+target]})
        arms.append({'unit':u,'tick':r['tick'],'offered':len(allr),'types':dict(collections.Counter(q.kind for q in allr)),'isolated_count':len(chosen),
                     'actual_child_filled':0,'isolated_child_filled':sum(x!=3 for x in t.rows[0][9:]),
                     'singleton_firstfill':witnesses})
    assert len(arms)==15
    result={'status':'FINITE_ENGINEERING_ONLY','raw_segments':len(pins['raw_objects']),'raw_rows':sum(map(len,groups.values())),
            'historical_projection':hist,'data_replay':dict(counts),'examples':examples,'negative_controls':negatives,'budget_rejections':credit_rejections,'historical_firstfill_rounds':positive_cuts,'historical_firstfill_preserved':sum(x['old_actual_firstfill_preserved'] for x in positive_cuts),'material_withdrawal_arms':interventions,'material_withdrawal_loss':sum(x['withdrawn']==3 and x['factual']==x['restored']!=3 for x in interventions),
            'conflicting_pairs_rejected':conflict_checks,'compatible_pairs_commute':commuting,'W11_cuts':len(arms),
            'W11_singleton_firstfill_cuts':sum(bool(x['singleton_firstfill']) for x in arms),
            'W11_isolated_firstfill_cuts':sum(x['isolated_child_filled']!=0 for x in arms),'W11_arms':arms,
            'boundary':'R0 data-path projection only, no PC in candidate, observed selector for singleton replay, abstract credit; complete physical state, lifecycle, INPUT/GATE, control and autonomous scheduling not implemented; matched engineering projection not new natural evolution.'}
    args.out.write_text(json.dumps(result,indent=2)+'\n')
    print(json.dumps({k:v for k,v in result.items() if k!='W11_arms'},indent=2))
if __name__=='__main__':main()
