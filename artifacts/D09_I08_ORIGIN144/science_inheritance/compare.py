"""Read-only historical evidence projection; no machine engine import or steps."""
import csv,gzip,hashlib,json,collections,sys
from pathlib import Path
ROOT=Path(__file__).resolve().parents[3]
S=ROOT/'artifacts/U1_FUTURE_STATE_CLOSURE/coexisting_branch_condition/run200'
D=ROOT/'design'
O=Path(sys.argv[1]);O.mkdir(parents=True,exist_ok=True)
def h(b):return hashlib.sha256(b).hexdigest()
def require(x,msg):
    if not x:raise ValueError(msg)
raw={}
for line in (S/'SHA256SUMS').read_text().splitlines():
    digest,name=line.split()
    p=S/name
    b=p.read_bytes() if p.exists() else gzip.decompress((S/(name+'.gz')).read_bytes())
    require(h(b)==digest,'raw digest '+name);raw[name]=b
status=json.loads(raw['status.json']); events=json.loads(raw['events.json'])
birth={uid:(t,p,g) for _,t,p,uid,g in status['births']}
lineage={int(r['uid']):r for r in csv.DictReader((D/'d04_origin_lineage.csv').open())}
fills={(int(r['tick']),int(r['uid']),int(r['address'])):(int(r['parent']),int(r['value'])) for r in csv.DictReader((D/'d04_origin_fills.csv').open())}
tr=collections.defaultdict(list)
for ord,r in enumerate(events['trace']):tr[r['tick']].append((ord,r))
soft={(r['tick'],r['uid'],r['pc']) for r in events['soft_events']}
def word(r):return [r['op']//3,r['op']%3,r['arg']//3,r['arg']%3]
def matches(m,r):return m[48+4*r['pc']:52+4*r['pc']]==word(r)
def fill_matches(r,p,k,v):return r['uid']==p and r['op']==2 and r['ptr']==k and r['reg']==v
def birth_eligible(m,r):return matches(m,r)
def check_complete(seen,expected):require(seen==expected,'fill set mismatch')
seen={};delivered={};last={};birth_rows={};observations=[];productions=[]
for t,b in enumerate(raw['states.jsonl'].splitlines()):
    tick,nodes=json.loads(b);require(tick==t,'tick continuity')
    now={x[0]:x for x in nodes}
    for uid,x in now.items():
        require(len(x[3])==92,'matrix width')
        if uid and uid not in last:require(x[3]==[None]*92,'nonempty allocation')
        if uid in last and uid and not last[uid][5]:
            for k,(v,w) in enumerate(zip(last[uid][3],x[3])):
                if v is None and w is not None:
                    key=(t,uid,k);value=(x[1],w)
                    require(fills.get(key)==value,'first fill discrepancy');seen[key]=value
    # Record complete birth matrices even if no later trace.
    for uid,(bt,parent,g) in birth.items():
        if bt!=t:continue
        x=now[uid];require(x[5] and x[1]==parent and None not in x[3],'birth matrix')
        require(uid in last and not last[uid][5],'birth transition')
        require(int(lineage[uid]['birth'])==bt,'birth lineage')
        require(len([v for (_,q,_),v in seen.items() if q==uid])==92,'birth fill coverage')
        delivered[uid]=x[3].copy()
        birth_rows[uid]=dict(uid=uid,parent=parent,generation=g,birth=bt,program=''.join(map(str,x[3][48:])),postbirth_fetch=0,birth_word_value_match=0,prior_word_value_match=0,both_match_single_actor=0,write_attempt=0,soft_write=0,productive_firstfills=0,productive_birthword_prior_single=0,next_births=0)
    actor_counts=collections.Counter(r['uid'] for _,r in tr[t])
    for ord,r in tr[t]:
        uid=r['uid'];kid=r['child'];pc=r['pc'];k=r['ptr'];v=r['reg']
        candidate=(t,kid,k)
        target=fills.get(candidate)
        if target and fill_matches(r,target[0],k,target[1]):
            exact=[q for _,q in tr[t] if q['child']==kid and fill_matches(q,target[0],k,target[1])]
            require(len(exact)==1 and seen.get(candidate)==target,'unique trace fill')
            productions.append((t,ord,uid,kid,k,v))
        if uid not in delivered or t<=birth[uid][0]:continue
        row=birth_rows[uid];bm=birth_eligible(delivered[uid],r);pm=uid in last and matches(last[uid][3],r);single=actor_counts[uid]==1
        productive=bool(target and fill_matches(r,target[0],k,target[1]))
        sf=(t,uid,pc) in soft
        row['postbirth_fetch']+=1;row['birth_word_value_match']+=bm;row['prior_word_value_match']+=pm;row['both_match_single_actor']+=bm and pm and single
        row['write_attempt']+=r['op']==2;row['soft_write']+=r['op']==2 and sf
        row['productive_firstfills']+=productive;row['productive_birthword_prior_single']+=productive and bm and pm and single and not sf
        if r['op']==2 or productive:
            observations.append(dict(tick=t,trace_ordinal=ord,uid=uid,child=kid,pc=pc,word=''.join(map(str,word(r))),birth_word_match=int(bm),prior_word_match=int(pm),single_actor_trace=int(single),soft_same_tick_pc=int(sf),first_fill=int(productive),address=k,value=v))
    last=now
require(t+1==68488,'truncated states');check_complete(seen,fills)
require(len(productions)==len(fills) and len({(t,q,k) for t,_,_,q,k,_ in productions})==len(fills),'missing or duplicate first-fill traces')
for uid,(bt,p,g) in birth.items():
    if p in birth_rows:birth_rows[p]['next_births']+=1
def write(name,rows):
    with (O/name).open('w') as f:
        w=csv.DictWriter(f,fieldnames=list(rows[0]),lineterminator='\n');w.writeheader();w.writerows(rows)
write('births.csv',list(birth_rows.values()));write('postbirth_writes.csv',observations)
write('firstfills.csv',[dict(zip(('tick','trace_ordinal','parent','child','address','value'),row)) for row in productions])
# Controls on actual positive evidence, not engine execution.
witness=next(r for t in range(26183,26246) for _,r in tr[t] if r['uid']==10 and r['pc']==3 and r['op']==2)
require(birth_eligible(delivered[10],witness),'UID10 witness')
bad=delivered[10].copy();bad[60]=(bad[60]+1)%3;require(not birth_eligible(bad,witness),'birth word mutation accepted')
t0,o0,p0,q0,k0,v0=productions[0];r0=events['trace'][o0]
require(not fill_matches(r0,p0,k0,(v0+1)%3),'bad fill accepted')
try:check_complete(dict(list(seen.items())[1:]),fills)
except ValueError:pass
else:raise ValueError('omitted fill accepted')
uid10=[r for r in observations if r['uid']==10 and 26182<r['tick']<=26245 and r['pc']==3 and r['word']=='0200']
require(len(uid10)==5 and all(r['birth_word_match'] and r['prior_word_match'] and r['soft_same_tick_pc'] and r['child']==-1 and not r['first_fill'] for r in uid10),'UID10 bounded reuse regression')
summary=dict(states=tick+1,trace_rows=len(events['trace']),births=len(birth_rows),firstfills=len(fills),born_firstfills=sum(q in birth for _,_,_,q,_,_ in productions),postbirth_fetches=sum(r['postbirth_fetch'] for r in birth_rows.values()),postbirth_write_attempts=len(observations),postbirth_firstfills=sum(r['productive_firstfills'] for r in birth_rows.values()),postbirth_firstfills_birthword_prior_single=sum(r['productive_birthword_prior_single'] for r in birth_rows.values()),born_producers=sum(r['next_births']>0 for r in birth_rows.values()),uid10_bounded_write_witness=uid10,negative_controls=3,units_executed=0,source_sha256={k:h(v) for k,v in raw.items()},csv_sha256={n:h((D/n).read_bytes()) for n in ['d04_origin_fills.csv','d04_origin_lineage.csv']})
(O/'result.json').write_text(json.dumps(summary,indent=2,sort_keys=True)+'\n')
print(json.dumps({k:v for k,v in summary.items() if not isinstance(v,(dict,list))},indent=2))
