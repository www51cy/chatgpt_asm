"""Independent post-processing from recorded state, raw authority and V2 operation receipts."""
import gzip,json,sqlite3,sys,statistics
from pathlib import Path
from restore import H,check
def run(once):
    def get(n):return json.loads(Path(n+'.json').read_bytes())
    db=sqlite3.connect(Path('2448/authority/ledger.db').resolve().as_uri()+'?mode=ro&immutable=1',uri=True)
    check(H(Path('2448/authority/ledger.db').read_bytes())=='b0570b4d68f911ec46cf58b32500d915a753278cf1cef3576a76dd7a17be5b69','db')
    hist=gzip.decompress((once/'delta/rg-operations.jsonl.gz').read_bytes())
    check(H(hist)=='4846847d4075628545042ccd3a27ec6e18e0e9bf9421b1cb5e040b84c62b6524','raw ops')
    ops=list(map(json.loads,hist.splitlines()));matched=0
    for i in range(2245,2449):
        j=3*(i-2245)+3*((i-2245)//17)
        x,y=ops[j+1:j+3]
        check(x['op']=='confirmUnit' and y['op']=='observe' and x['result']['status']=='OBSERVATION_INCOMPLETE','ops')
        t=x['result']['token'];u,a,v=t['u'],t['a'],t['v']
        check(u==i and not t['locked'] and 1<=u-a<=17 and a%17==0 and v==2*u-1+a//17 and
              y['result']['token']==dict(t,v=v+1),'revision')
        row=db.execute('select count(*),max(i) from obs where rev<=?',(v,)).fetchone()
        check(row==(i-1,i-1) and db.execute('select rev from obs where i=?',(i,)).fetchone()==(v+1,),'gap')
        matched+=1
    db.close()
    result={'receipt_shape_only':matched,'arm':{}}
    controls=get('controls')
    for u,status in [('2244','READY'),('2448','BUDGET_END')]:
        a,b=controls[u]['V2'],controls[u]['prefix']
        check(a==b and b['receipt']['status']==status and b['observed']==int(u),'complete')
    z=controls['2240']['prefix'];check(z['after_lease_loss_auths']==2 and len(z['rejections'])==11,'controls')
    common=None
    for name in ['V2','prefix']:
        group=[]
        for n in [name,name+'-2']:
            r=get(n);m=r.pop('metrics');check(r.pop('arm')==name,'arm')
            if common is None:common=r
            check(r==common and r['receipt']==z['receipt'] and r['state']==z['state'] and r['head']==z['head'],'parity')
            check(r['worker_calls']==134 and r['observed']==2239 and r['auths']==1 and r['seals']==77,'resident')
            calls,size=(2176,228699533) if name=='V2' else (0,0)
            for x in m['inspect']+[m['receipt']]:
                check((x['pread_calls'],x['pread_bytes'])==(calls,size),'reads')
            check(m['cold']['pread_bytes']==229424058+size,'cold')
            group+=list(x['ns'] for x in m['inspect'])
        result['arm'][name]=dict(median_ns=statistics.median(group),pread_calls=calls,pread_bytes=size,n=len(group))
    result['local_inspect_ratio']=result['arm']['V2']['median_ns']/result['arm']['prefix']['median_ns']
    print(json.dumps(result,indent=2,sort_keys=True))
if __name__=='__main__':run(Path(sys.argv[1]))
