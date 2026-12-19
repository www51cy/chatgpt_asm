"""Independent replay of recorded receipt digests from original segments and SQLite."""
import gzip,json,hashlib,sqlite3
from pathlib import Path
if not __debug__:raise RuntimeError('assertions required')
def H(b):return hashlib.sha256(b).hexdigest()
def read(p):return Path(p).read_bytes()
logs=[]
for line in Path('SHA256SUMS').read_text().splitlines():
    sha,name=line.split()
    data=gzip.decompress(read(name+'.gz'))
    assert H(data)==sha
    logs.extend(map(json.loads,data.splitlines()))
assert all(x['advances']==0 for x in logs)
it=iter(logs)
def take(event):
    r=next(it);assert r['event']==event,r['event']
    return r
pack=read('2448/packs/group-08.pack')
assert H(pack)=='6499246edbf92071fc93aa65c6b5a11544efbb12f47080e4cb87766afb813771'
assert pack[:8]==b'ASMPACK1'
offset=16+int.from_bytes(pack[8:16],'big')
parts={}
for name,i,n,digest in json.loads(pack[16:offset])['rows']:
    b=pack[offset+i:offset+i+n];assert len(b)==n and H(b)==digest
    parts[name]=b
summ={};gold={}
for u,rev,status,pin in [(2244,4620,'READY','81aa9e4ecf69121fc76828f884d5ee9b41fbc0ab5f8d9ec504526c75c70356e0'),(2448,5040,'BUDGET_END','b0570b4d68f911ec46cf58b32500d915a753278cf1cef3576a76dd7a17be5b69')]:
    p=Path(str(u));inv={str(f.relative_to(p)):H(f.read_bytes()) for f in p.rglob('*') if f.is_file()}
    assert inv['authority/ledger.db']==pin
    c=sqlite3.connect((p/'authority/ledger.db').resolve().as_uri()+'?mode=ro&immutable=1',uri=True)
    assert c.execute('select u,a,rev from runs').fetchall()==[(u,u,rev)]
    units={i:(h,b,z) for i,h,b,z in c.execute('select i,h,b,z from units where i>=2176')}
    head=dict(index=u,digest=units[u][0],state=units[u][2])
    token=dict(u=u,a=u,v=rev,unit=head['digest'],locked=False,archive=c.execute('select h from archives where i=?',(u,)).fetchone()[0])
    r=take('open')
    assert r['inv']==inv and r['token']==token and r['head']==head and r['status']==status and not r['negative'] and r['auths']==1
    ns=0
    for start in range(2177,u+1,17):
        name=f'segments/{start:012d}-{start+16:012d}.jsonl.gz'
        raw=parts[name] if u==2448 else (p/'writer'/name).read_bytes()
        assert raw==parts[name]
        lines=gzip.decompress(raw).splitlines(keepends=True);assert len(lines)==17
        batch=[]
        for i,b in enumerate(lines,start):
            row=json.loads(b)
            assert row['index']==i and (H(b),row['before'],row['after'])==units[i]
            assert (row['prev'],row['before'])==(units[i-1][0],units[i-1][2])
            assert gold.setdefault(i,b)==b
            batch.append([i,H(b),H(json.dumps(row,sort_keys=True,separators=(',',':')).encode())])
        x=take('batch');ns+=x['ns']
        assert x['rows']==batch and x['token']==token and x['head']==head
        assert (x['auths'],x['calls'],x['pid'])==(1,r['calls'],r['pid'])
        if start==2177:first=batch
    y=take('end');assert y['source']==y['end']==inv and y['auths']==1
    summ[u]=dict(count=u-2176,cold_ms=r['ns']/1e6,batch_total_ms=ns/1e6,mean_ms=round(ns/1e6/(u-2176),4),calls=r['calls'],auths=1)
    c.close()
for attempt in (1,2):
    r=take('open');assert r['negative'] and r['inv']==inv and r['token']==token and r['head']==head and r['auths']==1
    pid=r['pid'];controls={}
    for j,(k,why) in enumerate(zip(['lease','worker','version','restore','pack'],['lease/path identity','worker','version','version','lease/path identity']),1):
        x=take('blocked')
        assert (x['case'],x['why'],x['pid'],x['auths'])==(k,why,pid,j)
        if k=='pack':assert take('reject_pack')['why']=='sealed content mismatch'
        z=take('resume')
        assert z['case']==k and z['rows']==first and z['token']==token and z['head']==head
        assert z['auths']==j+1 and z['calls']==146*(j+1) and z['pid']!=pid
        pid=z['pid'];controls[k]=why
q=take('compare')
buf=bytearray(read('2448/authority/ledger.db'))
for j,a,b in q['deltas']:
    assert buf[j]==a and a!=b
    buf[j]=b
assert int.from_bytes(buf[96:100],'big')==sum(int(z)*v for z,v in zip(q['version'].split('.'),[1000000,1000,1]))
y=take('end')
assert next(it,None) is None and y['source']==inv and y['auths']==6
assert {**y['end'],'authority/ledger.db':pin}==inv and set(y['dbdiff'])<=set(range(24,28))|set(range(92,100))
assert y['dbdiff']==[z[0] for z in q['deltas']] and H(buf)==q['control']==y['end']['authority/ledger.db']
from collections import Counter
phases=[('ADMIT',0)]+[(op,k) for op in ('SNAPSHOT','INPUT','AGE','GATE','ISA') for k in range(3)]+[('FINISH',0)]
ops=Counter();fetch=Counter()
for i,b in sorted(gold.items()):
    r=json.loads(b)
    assert r['tick']==str((i-1)//17) and (r['phase'],r['slot'])==phases[(i-1)%17]
    for e in r['events']:
        ops[e['op']]+=1
        if e['op']=='FETCH':fetch[str((e['actor'],e['pc'],e['name'],e['result']))]+=1
import base64
ct=json.loads(read('deps/m5/design/D04_ARCHITECTURE_CONTRACT.json'))
F={};n=0
for f in ct['fields']:F[f['name']]=(n,f['bits']);n+=f['bits']
B=sum(f['bits'] for f in ct['global_fields'])
assert B==2665 and n==387
def decode(i):
    b=int.from_bytes(base64.b64decode(json.loads(gold[i])['state']['state']),'little')
    def val(j,f):
        p,w=F[f];return (b>>(B+j*n+p))&((1<<w)-1)
    return [[val(j,k) for k in ['status','slot_epoch','child','parent','born_tick']]+[sum((val(j,'payload')>>(2*l)&3)==3 for l in range(92))] for j in range(3)]
for g in range(8):
    z=read('2448/packs/group-%02d.pack'%g)
    assert H(z)==inv['packs/group-%02d.pack'%g]
    off=16+int.from_bytes(z[8:16],'big')
    for name,pos,length,h in json.loads(z[16:off])['rows']:
        if not name.endswith('.jsonl.gz'):continue
        data=z[off+pos:off+pos+length];assert H(data)==h
        for b in gzip.decompress(data).splitlines(keepends=True):
            i=json.loads(b)['index'];assert i not in gold
            gold[i]=b
assert sorted(gold)==list(range(1,2449))
c=sqlite3.connect('file:2448/authority/ledger.db?immutable=1',uri=True)
for i,d,pre,post in c.execute('select i,h,b,z from units where i>=1'):
    q=json.loads(gold[i])
    assert (q['index'],H(gold[i]),q['before'],q['after'])==(i,d,pre,post)
    assert q['tick']==str((i-1)//17) and (q['phase'],q['slot'])==phases[(i-1)%17]
    if i>1:assert q['prev']==H(gold[i-1]) and pre==json.loads(gold[i-1])['after']
c.close()
history=Counter()
for tick in range(144):
    i=17*tick+14
    e=next(e for e in json.loads(gold[i])['events'] if e['op']=='FETCH')
    history[str((e['pc'],e['name'],e['result']))]+=1
assert H(read('deps/m5/design/D04_ARCHITECTURE_CONTRACT.json'))=='997c5cc4ae125a09e46ac5a146560a0e76cef2342da8f3f674979736b03bdbcb'
assert H(read('deps/m5/design/d04_composition.js'))=='2e2a3a28e2357d8c579a6a0683c255c8a86b3570ca084011600861bcef382ff9'
fixed=[[2,1,515,0,0,0],[1,1,0,513,0,92],[0,0,0,0,0,92]]
assert decode(13)==[[2,1,0,0,0,0],[0,0,0,0,0,92],[0,0,0,0,0,92]]
for i in range(14,2449):assert decode(i)==fixed
for tick in range(144):
    i=17*tick+14
    e=next(e for e in json.loads(gold[i])['events'] if e['op']=='FETCH')
    b=int.from_bytes(base64.b64decode(json.loads(gold[i-1])['state']['state']),'little')
    pc=(b>>(B+218))&15
    assert pc==int(tick>0) and (b>>(B+34+2*(48+4*pc)))&255==0
    assert (e['actor'],e['pc'],e['word'],e['name'],e['result'])==([0,1],pc,'0000','ALLOC','refuse' if tick else 'advance')
allops=[e for b in gold.values() for e in json.loads(b)['events']]
gates=[e for e in allops if e['op']=='GATE']
gate_details=[(json.loads(gold[i])["tick"],e["changes"]) for i in sorted(gold) for e in json.loads(gold[i])["events"] if e["op"]=="GATE" and e["attempt"] is not None]
origin=dict(gate_details=gate_details,rows=len(gold),events=Counter(e['op'] for e in allops),fetch=history,gate_attempts=sum(e['attempt'] is not None for e in gates),gate_changes=sum(len(e['changes']) for e in gates),stable_projection_from_14=fixed)
print(json.dumps(dict(origin=origin,ticks=[128,143],events=ops,fetch=fetch,stable=summ,unique=len(gold),overlap=68,controls=controls,resumed_rows=85,db_header_offsets=y['dbdiff']),indent=2))
