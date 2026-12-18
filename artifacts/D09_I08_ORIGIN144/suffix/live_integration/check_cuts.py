"""Read-only cut checks. No worker imports, no advance, no write to the ledger."""
import gzip,json,sqlite3,sys,tempfile
from pathlib import Path
from contextlib import closing
import regression_v2 as v
from regression_v2 import J,H,need
here=Path(__file__).resolve().parent
base=Path(sys.argv[1])
tg=base/'m7tg_2448'
def read(n):return gzip.decompress((tg/'delta'/(n+'.gz')).read_bytes())
def check(digest,b):
    need(H(b)==digest,'original digest')
    return b
for line in (here/'SHA256SUMS').read_text().splitlines():
    h,n=line.split('  ')
    check(h,(here/n).read_bytes())
scene=json.loads((here/'result.json').read_bytes())['scene_2240']
measures={}
for arm in ['original','candidate']:
    x=scene['arms'][arm]['ops']
    need(x['inspect']['value']=='OBSERVATION_INCOMPLETE','status')
    measures[arm]=[x['inspect'][k] for k in ('pread_calls','pread_bytes','lease_checks')]
need(measures=={'original':[2176,228699533,335244],'candidate':[2176,228699533,19852]},'inspect counts')
faults={}
for k,d in scene['faults'].items():
    def errors(it):
        if isinstance(it,dict):
            for n,val in it.items():
                if n=='error':yield val
                else:yield from errors(val)
    a,b=[list(errors(d[arm])) for arm in ['original','candidate']]
    need(a==b and a,'fault '+k)
    faults[k]=a
inv=json.loads(check(v.INV,gzip.decompress((base/'live132_tf2/state/work132_inventory.json.gz').read_bytes())))
plain=[n[6:] for n in inv['files'] if n.startswith('plain/')]
m=check(v.RAW_SHA,(tg/'RAW_SHA256SUMS').read_bytes())
sums={n:h for h,n in [x.split('  ') for x in m.decode().splitlines()]}
ops=list(map(json.loads,check(sums['tg-operations.jsonl'],read('tg-operations.jsonl')).splitlines()))
need(len(ops)==650,'op count')
old=(here/'minimal_regression_entry.py').read_text()
need("len(list(plain.glob('*.unit'))) == u" in old,'v1 guard')
db=check(v.PKG_DB,read('integrated/authority/ledger.db'))
rejected=[]
def bad(name,f):
    try:f()
    except ValueError:rejected.append(name)
    else:raise ValueError('accepted '+name)
bad('missing',lambda:v.prefix_identity(plain[1:],2244,133))
bad('future',lambda:v.prefix_identity(plain+['000000002245.unit'],2244,133))
bad('off_by_one',lambda:v.prefix_identity(plain,2260,134))
bad('wrong_tick',lambda:v.prefix_identity(plain,2261,133))
cuts=[];receipts=0;units=0
with tempfile.TemporaryDirectory() as folder:
    tmp=Path(folder);(tmp/'db').write_bytes(db)
    w=tmp/'writer';(w/'segments').mkdir(parents=True)
    with closing(sqlite3.connect((tmp/'db').as_uri()+'?immutable=1&mode=ro',uri=True)) as c:
        need(c.execute('pragma integrity_check').fetchone()==('ok',),'integrity')
        prev=v.SOURCE_TOKEN
        for t in range(133,145):
            u=prev['u'];i=u+17
            v.prefix_identity(plain,u,t)
            need(v.token(prev)==v.boundary(u),'start token')
            cuts.append([t,u,len(plain)==u,True])
            names=[f'integrated/writer/segments/{u+1:012d}-{i:012d}'+ext for ext in ('.json','.jsonl.gz')]
            seg={n:check(sums[n],read(n)) for n in names}
            for n,b in seg.items():(w/'segments'/Path(n).name).write_bytes(b)
            v.segment_check(w,i,seg)
            rows=gzip.decompress(seg[names[1]]).splitlines(keepends=True)
            need(len(rows)==17,'width')
            for j,row in enumerate(rows,u+1):
                check(sums[f'plain/{j:012d}.unit'],row)
                need(c.execute('select h from units where i=?',(j,)).fetchone()==(H(row),),'unit row')
                units+=1
            for o in ops[(t-133)*54:(t-132)*54]:
                z=o['result']
                if 'receipt' in z:
                    rev=z['token']['v']
                    need(rev==prev['v']+1,'rev')
                    row=c.execute('select op,id,h,result from requests where rowid=?',(rev,)).fetchone()
                    v.check_receipt(row,o['op'],o['i'],z)
                    if receipts==0:bad('receipt_byte',lambda:v.check_receipt((*row[:3],row[3]+b' '),o['op'],o['i'],z))
                    prev=z['token'];receipts+=1
                need(z['token']==prev,'token mismatch')
            need(v.token(prev)==v.boundary(i),'end token')
            need(c.execute('select m from archives where i=?',(i,)).fetchone()==(seg[names[0]],),'manifest')
        need(prev==v.PKG_TOKEN and receipts==420 and units==204,'terminal')
        rec,h=c.execute('select record,digest from publication where g=8').fetchone()
        need(H(rec)==h==v.G8_DIGEST,'publication')
        v.compare_operation(ops[-1],dict(op='publish',commit=h))
        bad('publication',lambda:v.compare_operation(ops[-1],dict(op='publish',commit='0'*64)))
        bad('operation',lambda:v.compare_operation(ops[0],dict(ops[0],i=2246)))
        (w/'segments'/Path(names[1]).name).write_bytes(seg[names[1]]+b' ')
        bad('archive_byte',lambda:v.segment_check(w,2448,seg))
        bad('approval_missing',lambda:v.gate(tmp/'absent'))
need(len(faults)==9 and len(plain)==2244 and sum(q[2] for q in cuts)==1,'summary')
print(json.dumps(dict(input_commit='20997c0b8bfc4708249f6c967e61f8724289a561',entry_sha256=v.filehash(here/'regression_v2.py'),external_inspect=measures,faults=faults,columns=['tick','start_u','old_count_condition','v2_prefix_check'],cuts=cuts,receipts=receipts,units=units,segments=12,negative=rejected,publication=h,live_execution=False,advance=0,transactions=0,reference=0),sort_keys=True,indent=2))
