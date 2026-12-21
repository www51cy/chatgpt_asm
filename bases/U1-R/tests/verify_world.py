"""G0 pre-registered engineering comparison using exact R0 source lock."""
import argparse,base64,collections,gzip,hashlib,importlib.util,json,pathlib,sys
from dataclasses import replace
P=pathlib.Path(__file__).resolve().parent
ROOT=P.parents[2]
sys.path.insert(0,str(P.parent/'src'))
import world as w
spec=importlib.util.spec_from_file_location('r0verify',ROOT/'artifacts/U1_R_R0/verify.py')
v=importlib.util.module_from_spec(spec);sys.modules[spec.name]=v;spec.loader.exec_module(v)
def parse(r,s):
    b=int.from_bytes(base64.b64decode(r['state']['image'])[64:543],'little')
    def f(offset,n):return (b>>offset)&((1<<n)-1)
    rows=tuple(row+(f(2665+j*387+323,64),) for j,row in enumerate(s.rows))
    return rows,f(3,64),f(67,21),tuple(j for j in range(3) if f(88,243)&1<<j),tuple(j for j in range(3) if f(374,243)&1<<j)
def filled(rows):return sum(x!=3 for r in rows if r[w.S]==1 for x in r[w.M:w.BORN])
def run():
    a=argparse.ArgumentParser();a.add_argument('--segments',type=pathlib.Path,nargs='+',required=True);a.add_argument('--old',type=pathlib.Path,required=True);a.add_argument('--out',type=pathlib.Path,required=True);a.add_argument('--ledger',type=pathlib.Path,required=True)
    arg=a.parse_args();g=v.verify_raw(arg.segments);hist=v.verify_old(arg.old);assert hist['changed_payload_exact']==273
    records={u:(r,parse(r,s)) for group in g.values() for u,(r,s) in group.items()}
    ct=collections.Counter();neg=[];cases=[];detailed=[];profile=collections.defaultdict(collections.Counter)
    for u,(r,post) in sorted(records.items()):
        if u-1 not in records:continue
        prior,pre=records[u-1];assert r['before']==prior['after']
        rows,t,token,active,occ=pre;after=post[0];j=r['slot'];ph=r['phase']
        if ph in (2,3,4):
            if ph==2:actual=w.input_one(rows,j,token,active);kind='INPUT'
            elif ph==3:actual,_=w.age_one(rows,j,t,occ);kind='AGE'
            else:actual,gate=w.gate_one(rows,j,active);kind='GATE'
            ct[kind+'_cases']+=1
            if actual==after:ct[kind+'_exact']+=1
            else:neg.append({'unit':u,'kind':kind,'diff':[(aa,k,x,y) for aa,(l,m) in enumerate(zip(actual,after)) for k,(x,y) in enumerate(zip(l,m)) if x!=y]})
            if rows!=after:ct[kind+'_changed']+=1
            if ph==4 and gate is not None:ct['GATE_trigger']+=1
        if ph==5:
            for ev in r['events']:
                if ev['op']!='FETCH':continue
                kind=3*ev['word'][0]+ev['word'][1]
                if kind not in (0,1,2,3,4,5,6):continue
                rel=w.derive(rows,j,48+4*ev['pc'],t,occ,active)
                if kind in (1,2,3,6):
                    if ev['result']=='advance':
                        ct['old_data_cases']+=1
                        if rel is not None and w.patch(rows,dict(rel.writes))==after:ct['old_data_exact']+=1
                        else:neg.append({'unit':u,'kind':'old_data','word':ev['word']})
                    else:
                        ct['old_data_guard_cases']+=1
                        if rel is None:ct['old_data_guard_exact']+=1
                        else:neg.append({'unit':u,'kind':'old_data_guard'})
                else:
                    name={0:'ALLOC',4:'SEAL',5:'HALT'}[kind]
                    ct[name+'_cases']+=1
                    pred=rows if rel is None else w.patch(rows,dict(rel.writes))
                    if pred==after:ct[name+'_exact']+=1
                    else:neg.append({'unit':u,'kind':name,'word':ev['word'],'diff':[(aa,k,x,y) for aa,(l,m) in enumerate(zip(pred,after)) for k,(x,y) in enumerate(zip(l,m)) if x!=y]})
                    if rows!=after:ct[name+'_changed']+=1
    # Fixed independent segment-based 8-tick comparison.
    with gzip.GzipFile(filename=str(arg.ledger),mode='wb',mtime=0) as fh:
        def emit(o):fh.write(w.enc(o)+b'\n')
        for entry in v.pins['raw_objects']:
            name=pathlib.Path(entry['path']).name;start=int(name[:12]);end=start+271
            starts=[u for u in range(start,end+1) if records[u][0]['phase']==6]
            u=starts[0];init=records[u][1];raw_admit=[x for x in range(u+1,end+1) if records[x][0]['phase']==0][:8]
            if len(raw_admit)<8:ct['short_segment']+=1;continue
            tape=tuple(records[x][1][2] for x in raw_admit)
            assert all(w.valid_token(x) for x in tape)
            assert raw_admit==[u+1+17*k for k in range(8)]
            for name in ('compat','unified'):
                s=w.World(name,init[0],init[1],tape)
                first=s;stats=collections.Counter();initial_filled=filled(s.rows)
                for i in range(8):
                    n,e=w.advance(s);n2,e2=w.advance(s,reverse=True);assert n==n2 and e==e2
                    assert n.credit==w.GRANT-e['cost']
                    assert w.World.restore(n.checkpoint())==n
                    stats['ticks']+=1;stats['order_equal']+=1;stats['checkpoint_equal']+=1
                    stats['input_changed_ticks']+=bool(e['input_changes']);stats['input_changed_cells']+=len(e['input_changes'])
                    stats['gate_triggers']+=len(e['gate']);stats['gate_program_changes']+=sum(k>=48 and b!=a for j,k,b,a in e['gate'])
                    stats['age_release']+=len(e['age_releases']);stats['allocated']+=len(e['allocation']);stats['sealed']+=len(e['seal']);stats['released']+=len(e['released'])
                    stats['offered']+=len(e['offered']);stats['accepted']+=len(e['accepted']);stats['Q_reject']+=e['status']=='Q_REJECT'
                    stats['content_origin_accepted']+=sum(x['address']<48 for x in e['accepted'])
                    stats['material_change_ticks']+=any(a[w.M:w.BORN]!=b[w.M:w.BORN] for a,b in zip(s.rows,n.rows))
                    stats['firstfills']+=len(e['firstfill'])
                    stats['firstfill_ticks']+=bool(e['firstfill'])
                    # Gate-written source word and actual relation consumption in SAME fixed tick.
                    produced={(j,k) for j,k,b,a in e['gate'] if b!=a}
                    consumed=[q for q in e['accepted'] if any(j==q['actor'] and q['address']<=k<q['address']+4 for j,k in produced)]
                    stats['gate_word_consumed']+=len(consumed)
                    producers=[]
                    for j,k,val in e['firstfill']:
                        rs=[(r['actor'],r['address'],r['word']) for r in e['accepted'] if ((j,w.M+k),val) in r['writes']]
                        assert rs;producers.append({'target':[j,k,val],'sources':rs})
                    emit({'segment':entry['path'],'source_boundary':u,'original_admit':raw_admit[i],'firstfill_sources':producers,**e})
                    if i==3:saved=n.checkpoint()
                    s=n
                resumed=w.World.restore(saved)
                for _ in range(4):resumed,_=w.advance(resumed)
                assert resumed.checkpoint()==s.checkpoint();stats['split_resume_equal']+=1
                try:w.advance(s)
                except EOFError:stats['EOF_rejected']+=1
                else:raise AssertionError
                stats['end_live']=sum(r[w.S]==2 for r in s.rows);stats['end_pending']=sum(r[w.S]==1 for r in s.rows)
                profile[name].update(stats);cases.append({'segment':entry['path'],'source_boundary':u,'admit_units':raw_admit,'profile':name,'initial_filled':initial_filled,'end_filled':filled(s.rows),'final_sha':s.digest(),**dict(stats)})
            # once per identical initial state: explicit absence, invalid input and tamper gates
            absent=w.World('compat',init[0],init[1],(w.ABSENT,));z,ev=w.advance(absent);assert not ev['input_changes'];ct['ABSENT_no_input_change']+=1
            for tok in (-1,0xd800,0x110001):
                try:w.World('compat',init[0],init[1],(tok,))
                except ValueError:ct['bad_unicode_rejected']+=1
                else:raise AssertionError
            try:replace(absent,credit=w.GRANT+1)
            except ValueError:ct['credit_rejected']+=1
            else:raise AssertionError
            x=json.loads(absent.checkpoint());x['image']['credit']=1
            try:w.World.restore(w.enc(x))
            except ValueError:ct['tamper_rejected']+=1
            else:raise AssertionError
            # Explicit legal-domain corruption, rehashed to distinguish checksum from Q.
            x=json.loads(absent.checkpoint());x['image']['rows'][0][w.P0]=92;x['sha256']=hashlib.sha256(w.enc(x['image'])).hexdigest()
            try:w.World.restore(w.enc(x))
            except ValueError:ct['Q_rejected']+=1
            else:raise AssertionError
    res={'status':'BOUNDED_INTEGRATED_ENGINEERING_ONLY','raw_segments':20,'raw_rows':len(records),'reference':dict(ct),'reference_mismatches':neg,
         'profiles':{k:dict(z) for k,z in profile.items()},'cases':cases,
         'ledger_raw_sha256':hashlib.sha256(gzip.decompress(arg.ledger.read_bytes())).hexdigest(),
         'boundary':'New integrated finite engine from actual historical cuts, no PC, no new U1/I08 natural tick. D04 input and gate geometry retained. Fixed 3 slot topology and TTL. BRANCH/JUMP, complete physical work/stock refinement, old historical consumers, D05 authority and natural closed production/recursive accumulation open.'}
    arg.out.write_text(json.dumps(res,indent=2)+'\n');print(json.dumps({k:v for k,v in res.items() if k!='cases'},indent=2))
if __name__=='__main__':run()
