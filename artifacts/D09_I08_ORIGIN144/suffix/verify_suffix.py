"""Offline bounded receipt-chain replay on actual 2244->2448 snapshots; no live authority."""
import gzip, hashlib, json, sqlite3, struct, sys, tempfile, zipfile
from pathlib import Path
H=lambda b:hashlib.sha256(b).hexdigest()
J=lambda v:json.dumps(v,ensure_ascii=False,separators=(',',':')).encode()
OLD='81aa9e4ecf69121fc76828f884d5ee9b41fbc0ab5f8d9ec504526c75c70356e0'
NEW='b0570b4d68f911ec46cf58b32500d915a753278cf1cef3576a76dd7a17be5b69'
PACK='6499246edbf92071fc93aa65c6b5a11544efbb12f47080e4cb87766afb813771'
MAN='2771cd312279fabb8b6e108567a105aa9dc9ae8d500f59d9211b548e131f754a'
ROOT='a13d7ab292472a052714c68fcac44728dc0649da00778eabc036463579219636'
def need(ok,msg):
    if not ok:raise ValueError(msg)
def read_db(b,p,pin):
    need(H(b)==pin,'database identity');p.write_bytes(b)
    with sqlite3.connect(p.as_uri()+'?mode=ro&immutable=1',uri=True) as c:
        need(c.execute('pragma integrity_check').fetchone()==('ok',),'integrity')
        tables={t:c.execute('select * from '+t).fetchall() for t in ('runs','units','archives','obs','issued','requests','publication','publication_base','conflicts')}
    c.close()
    return tables
def check_prefix(a,b):
    need(len(a['runs'])==len(b['runs'])==1 and a['runs'][0][0]==b['runs'][0][0] and a['runs'][0][1:]==(2244,2244,4620) and b['runs'][0][1:]==(2448,2448,5040),'run identity')
    need(not a['conflicts'] and not b['conflicts'],'conflict')
    sizes={'units':204,'obs':204,'issued':204,'archives':12,'requests':420,'publication':1,'publication_base':0}
    for t,n in sizes.items():
        x,y=set(a[t]),set(b[t]);need(len(x)==len(a[t]) and len(y)==len(b[t]) and x<=y and len(y-x)==n,'append-only '+t)
    return {t:len(a[t]) for t in sizes}
def main(oldzip,pkg):
    if oldzip.name.endswith('.gz'):old=gzip.decompress(oldzip.read_bytes())
    else:
        with zipfile.ZipFile(oldzip) as z:
            old=gzip.decompress(z.read('payload/artifacts/D09_M7_TAIL_ADMISSION_PREREG/live132_tf2/delta/integrated/authority/ledger.db.gz'))
    mb=(pkg/'RAW_SHA256SUMS').read_bytes();need(H(mb)==MAN,'manifest identity');manifest={n:h for h,n in (l.split('  ',1) for l in mb.decode().splitlines())}
    def raw(n):
        b=gzip.decompress((pkg/'delta'/(n+'.gz')).read_bytes());need(H(b)==manifest[n],'raw '+n);return b
    new=raw('integrated/authority/ledger.db');pack=raw('integrated/packs/group-08.pack');need(H(pack)==PACK and pack[:8]==b'ASMPACK1','pack pin')
    with tempfile.TemporaryDirectory() as td:
        a=read_db(old,Path(td)/'old',OLD);b=read_db(new,Path(td)/'new',NEW)
    prefix=check_prefix(a,b);u={r[0]:r[1:] for r in b['units']};o={r[0]:r[1:] for r in b['obs']};issued={r[0]:r[1:] for r in b['issued']};ar={r[0]:r[1:] for r in b['archives']};req={(r[0],r[1]):r[2:] for r in b['requests']}
    spec=json.loads(a['runs'][0][0])['spec'];n=struct.unpack('>Q',pack[8:16])[0];head=pack[16:16+n];idx=json.loads(head);members={};off=0
    for name,pos,size,h in idx['rows']:
        need(name not in members and pos==off and size>0,'pack extent');members[name]=(pos,size,h);off+=size
    need(idx['group']==8 and len(members)==304 and 16+n+off==len(pack),'pack coverage')
    def member(name):
        pos,size,h=members[name];v=pack[16+n+pos:16+n+pos+size];need(H(v)==h,'member identity');return v
    def token(i,j,v):return dict(u=i,a=j,v=v,unit=u[i][0],archive=ar[j][1],locked=False)
    start=token(2244,2244,4620);end=token(2448,2448,5040);ops=[json.loads(l) for l in raw('tg-operations.jsonl').splitlines()];need(len(ops)==650,'operations count')
    records=[];used=set();pos=0;anchor=start;prior=H(J(start));cost=[]
    def receipt(op,i,before,after,payload):
        tag={'confirmUnit':'unit','observe':'obs','confirmArchive':'archive'}[op];key=(tag,op+'-'+str(i));h,r=req[key];need(H(J([tag,key[1],before,payload]))==h,'request digest')
        expected=dict(status='OK',i=i,token=after,request=h)
        if tag=='obs':expected['binding']=list(o[i])
        need(J(expected)==r and key not in used,'receipt identity');used.add(key);return expected
    def operation(op,i,t,rec=None,m=None):
        nonlocal pos
        x=ops[pos];pos+=1;need((x['op'],x['i'])==(op,i) and x['result']['token']==t,'operation order/token')
        if rec is not None:need(x['result']['receipt']==rec,'operation receipt')
        if m is not None:need(x['result']['manifest']==m,'operation manifest')
    for tick in range(133,145):
        lo=anchor['u']+1;hi=lo+16;v=anchor['v'];before=anchor;stem=f'segments/{lo:012d}-{hi:012d}';meta=member(stem+'.json');body=member(stem+'.jsonl.gz');m=json.loads(meta);plain=gzip.decompress(body);rows=plain.splitlines(keepends=True);need(len(rows)==17,'segment rows')
        need(meta==raw('integrated/writer/'+stem+'.json') and body==raw('integrated/writer/'+stem+'.jsonl.gz'),'archive original equality')
        prev=anchor['unit'];state=u[lo-1][2];first=state;total=len(meta)+len(body);dig=hashlib.sha256();dig.update(meta);dig.update(body)
        for i,rb in zip(range(lo,hi+1),rows):
            ob=member(f'obs/{i:012d}.unit');need(rb==raw(f'plain/{i:012d}.unit') and ob==raw(f'integrated/writer/obs/{i:012d}.unit'),'original equality');x=json.loads(rb);s=json.loads(ob);uh,oh=H(rb),H(ob)
            need(x['index']==i and x['prev']==prev and x['before']==state and u[i]==(uh,state,x['after'],v+1),'unit chain')
            need((s['index'],s['unit'],s['before'],s['after'],s['root'],s['run'])==(i,uh,state,x['after'],ROOT,x['run']) and o[i]==(oh,uh,v+2) and issued[i]==(uh,oh),'observation chain')
            operation('advance',i,before);after=token(i,lo-1,v+1);r=receipt('confirmUnit',i,before,after,dict(i=i,h=uh));operation('confirmUnit',i,after,r)
            t=token(i,lo-1,v+2);r=receipt('observe',i,after,t,dict(i=i,unit=uh,spec=spec,part='all',src='obs',h=oh));operation('observe',i,t,r)
            before=t;v+=2;prev=uh;state=x['after'];total+=len(ob);dig.update(ob)
        need(m==dict(first=lo,last=hi,previous=anchor['unit'],firstBefore=first,lastDigest=prev,lastState=state,bytes=len(plain),sha256=H(plain),previousSegment=anchor['archive']) and ar[hi]==(meta,H(meta),v+1),'manifest transition')
        operation('packSegment',hi,before,m=m);t=token(hi,hi,v+1);r=receipt('confirmArchive',hi,before,t,dict(i=hi,m=m));operation('confirmArchive',hi,t,r);operation('reclaim',hi,t)
        cut=json.loads(raw(f'tg-tick-{tick}.json'));need(cut['initial']==anchor and cut['final']==t and cut['head']==dict(index=hi,digest=prev,state=state),'actual cut')
        q=dict(tick=tick,initial=anchor,final=t,objects=19,bytes=total,objects_sha256=dig.hexdigest(),previous_certificate=prior);prior=H(J(q));q['certificate']=prior;records.append(q);anchor=t
        cost.append(dict(tick=tick,wall_s=cut['elapsed_s'],advance_wall_s=sum(c['wall'] for c in cut['worker_calls'] if c['kind']=='advance')/1e9,worker_wall_s=sum(c['wall'] for c in cut['worker_calls'])/1e9,full_auth_s=sum(c['ns'] for c in cut['auths'])/1e9))
    need(anchor==end and used==set(req)-{(r[0],r[1]) for r in a['requests']},'complete suffix')
    need(len(ops[pos:])==2 and ops[pos]==dict(op='finish',i=0,result=dict(token=end,status='BUDGET_END')) and ops[pos+1]['op']=='publish','end operations')
    g,pr,ph=b['publication'][-1];p=json.loads(pr);need(ops[pos+1]==dict(op='publish',commit=ph) and g==8 and H(pr)==ph and p['prior']==a['publication'][-1][2] and p['pack_sha256']==PACK and p['index_sha256']==H(head) and p['confirmed']==dict(u=2448,a=2448,v=5040) and p['last']==dict(index=2448,digest=end['unit'],state=u[2448][2],manifest=end['archive']),'publication')
    # Negative tests on detached data: not transactions on either authority.
    neg={}
    def reject(n,f):
        try:f()
        except (ValueError,KeyError):neg[n]=True
        else:raise ValueError('accepted '+n)
    bad=dict(b);bad['units']=b['units'].copy();bad['units'][1]=(1,'0'*64,*bad['units'][1][2:]);reject('changed_old_unit',lambda:check_prefix(a,bad))
    bad=dict(b);bad['requests']=b['requests'][:-1];reject('missing_request',lambda:check_prefix(a,bad))
    old_used=used.copy();used.clear();first=token(2245,2244,4621);reject('stale_token',lambda:receipt('confirmUnit',2245,dict(start,v=4619),first,dict(i=2245,h=u[2245][0])))
    reject('wrong_payload',lambda:receipt('confirmUnit',2245,start,first,dict(i=2245,h='0'*64)))
    receipt('confirmUnit',2245,start,first,dict(i=2245,h=u[2245][0]));reject('duplicate_receipt',lambda:receipt('confirmUnit',2245,start,first,dict(i=2245,h=u[2245][0])));used=old_used
    return dict(status='BOUNDED_OFFLINE_SUFFIX_CERTIFICATE_WAIT_D',old_db=OLD,new_db=NEW,pack=PACK,old_rows=prefix,new_requests=len(used),initial=start,terminal=end,cuts=records,negative=neg,objects=sum(x['objects'] for x in records),bytes=sum(x['bytes'] for x in records),cost=cost,new_advances=0,new_authority_transactions=0,new_reference=0)
if __name__=='__main__':print(json.dumps(main(*(Path(x).resolve() for x in sys.argv[1:])),sort_keys=True,indent=2))
