"""Read-only D05 receipt projection. No recovery, authority writes or native steps."""
import json,sqlite3,sys,gzip,hashlib,tempfile
from pathlib import Path
from collections import Counter
H=lambda b:hashlib.sha256(b).hexdigest()
def require(x,why):
    if not x:raise ValueError(why)
def check(rows):
    u=a=o=0;prev=None;aliases=Counter();last=None
    for v,(op,name,h,b) in enumerate(rows,1):
        z=json.loads(b);t=z['token'];i=z['i']
        require(z['status']=='OK' and z['request']==h and name==dict(unit='confirmUnit',obs='observe',archive='confirmArchive')[op]+'-'+str(i),'receipt')
        if op=='unit':
            require(u==o==i-1 and u-a<17 and units[i][4]==v,'unit');u=i
        elif op=='obs':
            require(u==i==o+1 and obs[i]==(i,issued[i][2],units[i][1],v) and issued[i][1]==units[i][1] and z['binding']==list(obs[i][1:]),'observation')
            o=i
        else:
            require(op=='archive' and u==o==i==a+17 and arcs[i][3]==v,'archive');a=i
        require(t==dict(u=u,a=a,v=v,unit=units[u][1],archive=arcs[a][2],locked=False),('token',v))
        key=u,a,t['unit'],t['archive']
        if key==last:
            require(prev=='unit' and op=='obs','pair')
            aliases['all']+=1
            if i>2244:aliases['suffix']+=1
        last=key;prev=op
    require((u,a,o,v)==(2448,2448,2448,5040),'terminal')
    return dict(aliases),t
pkg=Path(sys.argv[1])
raw=gzip.decompress((pkg/'delta/integrated/authority/ledger.db.gz').read_bytes())
require(H(raw)=='b0570b4d68f911ec46cf58b32500d915a753278cf1cef3576a76dd7a17be5b69','db')
with tempfile.TemporaryDirectory() as tmp:
    path=Path(tmp)/'db';path.write_bytes(raw)
    d=sqlite3.connect(path.as_uri()+'?immutable=1&mode=ro',uri=True)
    def table(t):return {r[0]:r for r in d.execute('select * from '+t)}
    units,obs,issued,arcs=map(table,['units','obs','issued','archives'])
    rows=list(d.execute('select * from requests order by rowid'))
    pairs,end=check(rows)
    require(d.execute('select u,a,rev from runs').fetchall()==[(2448,2448,5040)] and not table('conflicts'),'run')
    record,digest=d.execute('select record,digest from publication where g=8').fetchone()
    r=json.loads(record)
    require(H(record)==digest=='6d474ed24b26bab8d9508ed2d236d09b0aa8bfa8f2939d8457b4afab28cbe4fa' and r['confirmed']=={k:end[k] for k in ('u','a','v')} and r['prior']==table('publication')[7][2],'published')
    d.close();require(path.read_bytes()==raw,'db unchanged')
neg=[]
for j in (1,4619,4621,5038):
    try:check(rows[:j]+rows[j+1:])
    except ValueError as exc:neg.append([j+1,str(exc)])
    else:raise ValueError('gap')
ns=[];stop=0
for tick in range(133,145):
    x=json.loads((pkg/f'logs/tick-{tick}.external.json').read_bytes())
    delta=x['end_wall_ns']-x['start_wall_ns']
    require(x['tick']==tick and x['exit_code']==0 and x['start_wall_ns']>=stop and abs(delta-x['wall_elapsed_s']*1e9)<1,'clock')
    stop=x['end_wall_ns'];ns.append(delta)
print(json.dumps(dict(receipts=len(rows),same_head_before_after_observation=pairs,terminal=end,
 group8=digest,gap_rejections=neg,tick_ns=ns,total_seconds=sum(ns)/1e9,first6_seconds=sum(ns[:6])/1e9,
 last6_seconds=sum(ns[6:])/1e9,ratio=ns[-1]/ns[0],strict_increases=sum(a<b for a,b in zip(ns,ns[1:])),
 new_units=0,new_authority_transactions=0),indent=2,sort_keys=True))
