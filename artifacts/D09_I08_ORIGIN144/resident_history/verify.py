"""Read raw packets without importing the transition or using its decoded addresses."""
import json,base64,hashlib,gzip,csv,collections,math
from pathlib import Path
if not __debug__:raise RuntimeError("assertions required")
def H(b):return hashlib.sha256(b).hexdigest()
def raw(n):return gzip.decompress(Path(n+'.gz').read_bytes())
def data(n):return json.loads(Path(n+'.json').read_bytes())
def bits(b):return int.from_bytes(b[64:543],'little')
def g(x,k,n):return x>>k&((1<<n)-1)
def s(x,j,k,n):return g(x,2665+387*j+k,n)
def mem(x,j):return [s(x,j,34+2*k,2) for k in range(92)]
def stride(b,j):return b[543+512*j+4]
summary=data('continuous');report={}
assert summary['engine']==H(Path('machine.js').read_bytes())==data('test')['engine']
assert raw('common-end.bin')==raw('actual-start.bin')
assert [i for i,(a,b) in enumerate(zip(raw('actual-start.bin'),raw('removed-start.bin'),strict=True)) if a!=b]==[1059]
assert [stride(raw(n+'-start.bin'),1) for n in ('actual','removed')]==[91,0]
for n in ('common','actual','removed'):
 info=summary[n];prev=raw(n+'-start.bin')
 assert H(prev)==info['start']
 filled=set();writes=0;ops=collections.Counter();seals=[];grants=[];last={};source={};peak=0
 for ix,l in enumerate(raw(n+'.jsonl').splitlines(),0 if n=='common' else 48):
    row=json.loads(l);b=base64.b64decode(row['state'],validate=True)
    assert len(b)==2079 and b[:64]==prev[:64] and H(prev)==row['before'] and H(b)==row['after']
    x,y=bits(prev),bits(b);t=ix//17;p=g(x,0,3);j=g(x,331,8)
    assert row['i']==ix and g(x,3,64)==t and (p,j)==([(0,0)]+[(f,k) for f in range(1,6) for k in range(3)]+[(6,0)])[ix%17]
    active=p==5 and s(x,j,32,2)==2 and g(x,88+j,1)
    fee=4096 if active else 128 if p==3 else 0
    rec=row['receipt'];assert rec['fee']==fee and 0<rec['peak']<=32 and 0<rec['cost']<=[1024,32,2048,512,6144,1072,1024][p]
    rem=(53248 if p==0 else g(x,339,32))-fee-rec['cost']
    assert rem>=0 and g(y,339,32)==(0 if p==6 else rem)
    peak=max(peak,53248-rem)
    if active:
        pc=s(x,j,218,4);m=mem(x,j);a,d,e,f=m[48+pc*4:52+pc*4];op=3*a+d;arg=3*e+f
        if j==2:ops[op]+=1
        if op in (6,1):source[j]=arg if op==6 and arg!=8 else s(x,j,222,7)
        if j<2 and s(x,j+1,32,2)==1:
            old,new=mem(x,j+1),mem(y,j+1)
            if op==2 and arg%2==0:
                delta=[i for i in range(92) if old[i]!=new[i]]
                assert len(delta)<=1
                if j==1:writes+=1
                if delta:
                    k=delta[0];assert new[k]==s(x,j,236,2)
                    if old[k]==3 and j==1:filled.add(k)
                # Verify the stored last relation, including equal-value writes.
                for k in range(48,92):
                    off=543+512*j+73+9*(k-48)
                    if b[off:off+9]!=prev[off:off+9]:
                        last.pop((j,k),None)
                        if b[off]:
                            z=b[off]-1;assert z==source[j] and int.from_bytes(b[off+1:off+9],'little')==t
                            assert math.gcd((k-z)%92,92)==1 and new[k]==s(x,j,236,2)
                            last[j,k]=(t,k,z)
            if s(y,j+1,32,2)==2:
                assert op==4 and 3 not in old and new==old and s(y,j+1,323,64)==t
                seals.append([ix,j,j+1])
                ts,k,z=max(v for (actor,_),v in last.items() if actor==j)
                step=(k-z)%92;assert stride(b,j+1)==step
                grants.append([ix,j,j+1,ts,k,z,step])
    prev=b
 assert prev==raw(n+'-end.bin') and H(prev)==info['end']
 assert (seals,grants,writes,len(filled),sum(ops.values()))==(info['seals'],info['grants'],info['writes'],info['fill'],info['fetchAfterBirth'])
 report[n]=dict(filled=len(filled),writes=writes,seals=seals,grants=grants,grandchild_ops=ops,peak_charged_tick=peak)
assert report['actual']['filled']==92 and report['removed']['filled']==1
assert report['actual']['grandchild_ops'][0]==0
r=data('replay');assert r['grants']==data('../closure/roles')['grants']
assert r['rows']==53660 and r['restored']==1132 and r['hit']==1290
assert r['preDiff']==r['postDiff']==0
with gzip.open('replay.csv.gz','rt') as f:
 rows=list(csv.DictReader(f));assert len(rows)==53660 and all(v['pre_diff']==v['post_diff']=='0' for v in rows)
print(json.dumps(report,indent=2))
