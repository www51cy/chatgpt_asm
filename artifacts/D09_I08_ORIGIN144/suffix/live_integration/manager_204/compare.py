"""Manager comparison of the two archived runs, without engine imports."""
import collections,gzip,hashlib,json,struct,sys
from pathlib import Path
H=lambda b:hashlib.sha256(b).hexdigest()
def ck(b,m):
    if not b: raise ValueError(m)
def unpack(p):return gzip.decompress(p.read_bytes())
def manifest(p,h):
    ck(H(p.read_bytes())==h,p)
    return {k:s for s,k in (l.split('  ',1) for l in p.read_text().splitlines())}
def run(root,pr):
    old=pr/'m7tg_2448'
    files=manifest(root/'SHA256SUMS','72fe02f3bfa8bccadcd911dce8cca3140f91acc1f2a99cbae930408369c07580')
    ck(len(files)==78 and all(H((root/k).read_bytes())==v for k,v in files.items()),'bundle')
    ref=manifest(old/'RAW_SHA256SUMS','2771cd312279fabb8b6e108567a105aa9dc9ae8d500f59d9211b548e131f754a')
    sums=manifest(root/'RAW_SHA256SUMS','50c3d3dec3d14c85e2ece64a5338f38396cd2c1dfe2a8461994c3c98e52feed3')
    raw={n:unpack(root/'delta'/(n+'.gz')) for n in sums}
    ck(len(raw)==16 and all(H(raw[n])==s for n,s in sums.items()),'raw')
    pack='integrated/packs/group-08.pack';db='integrated/authority/ledger.db'
    for k,n in [(pack,pack),(db,db),('rg-operations.jsonl','tg-operations.jsonl')]:
        ck(H(raw[k])==ref[n] and raw[k]==unpack(old/'delta'/(n+'.gz')),n)
    ops=list(map(json.loads,raw['rg-operations.jsonl'].splitlines()))
    ck(len(ops)==650,'ops')
    p=raw[pack];n=struct.unpack('>Q',p[8:16])[0];data={}
    for name,pos,size,h in json.loads(p[16:16+n])['rows']:
        b=p[16+n+pos:16+n+pos+size];ck(H(b)==h and name not in data,name);data[name]=b
    before=unpack(pr/'live132_tf2/state/work132_inventory.json.gz')
    ck(H(before)=='9c6bc8b719b01aba21cf75e83d4fdc04cdcbbf0200fdeb10019831f86c5daeb2','source')
    src=json.loads(before)['files'];dst=json.loads(unpack(root/'state/work_inventory.json.gz'))['files']
    missing=src.keys()-dst.keys()
    ck(len(missing)==76 and len(src)==2360 and len(dst)==2299,'inventory')
    for k in missing:
        ck(k.startswith('integrated/writer/') and H(data[k[len('integrated/writer/'):]])==src[k],k)
    ck(dict({k:v for k,v in src.items() if k not in missing},**sums)==dst,'exact delta')
    totals=collections.defaultdict(collections.Counter);ticks=[];last=None
    for t in range(133,145):
        hi=17*t;lo=hi-16
        r=json.loads(raw[f'rg-tick-{t}.json'])
        ck((last is None or last==r['initial']) and r['final']['v']==35*t and r['final']['u']==r['final']['a']==hi,'cut')
        last=r['final']
        stem=f'segments/{lo:012d}-{hi:012d}'
        units=gzip.decompress(data[stem+'.jsonl.gz']).splitlines(keepends=True)
        calls=[c for c in r['worker_calls'] if c['kind']=='advance']
        ck(len(calls)==len(units)==17,'count')
        for i,(c,b) in enumerate(zip(calls,units),lo):
            o=data[f'obs/{i:012d}.unit'];x=json.loads(b)
            ck(H(b)==ref[f'plain/{i:012d}.unit'] and H(o)==ref[f'integrated/writer/obs/{i:012d}.unit'],'pair')
            ck(c['head']==dict(index=i,digest=H(b),state=x['after']) and json.loads(o)['unit']==H(b),'head')
        a=json.loads((old/f'logs/tick-{t}.external.json').read_bytes())
        b=json.loads((root/f'logs/tick-{t}.external.json').read_bytes())
        base=a['end_wall_ns']-a['start_wall_ns'];wall=b['wall_ns']
        ck(a['exit_code']==b['exit_code']==0 and a['tick']==b['tick']==t,'clock')
        tm=r['timings_before_cut'];samples=tm['operations']
        order=[(x['op'],x.get('i')) for x in ops[54*(t-133):54*(t-132)]]
        # Both drivers call publish before finish and append the publish log last.
        if t==144:order.extend([('publish',None),('finish',0)])
        ck([(x['op'],x.get('i')) for x in samples]==order,'order')
        end=0;elapsed=collections.Counter()
        for x in samples:
            l=x['before'];h=x['after'];ck(end<=l['wall_ns']<=h['wall_ns'],'overlap');end=h['wall_ns']
            d=totals[x['op']];d['calls']+=1
            for k in ('driver_cpu_ns','wall_ns'):d[k]+=h[k]-l[k]
            for k in ('rchar','wchar','read_bytes','write_bytes'):d[k]+=h['proc_io'][k]-l['proc_io'][k]
            elapsed[x['op']]+=h['wall_ns']-l['wall_ns']
        recover=round(tm['run_recover_s']*1e9)
        rest=wall-recover-sum(elapsed.values());ck(rest>=0,'account')
        ticks.append(dict(tick=t,base_ns=base,v2_ns=wall,recover_ns=recover,other_ns=rest,
                          pair_ns=elapsed['confirmUnit']+elapsed['observe'],leases=r['leases']))
    total=lambda k:sum(x[k] for x in ticks)
    b=total('base_ns');w=total('v2_ns')
    ck(b==3394208079789 and w==1007658916336,'wall sum')
    return dict(subject='a7b06d646aadf4eec407b094bda6c9483451e785',byte_equal=['ledger.db','group-08.pack','operations.jsonl'],
      paired_advances=204,recovered_from_pack=len(missing),op_samples=totals,ticks=ticks,
      speedup=b/w,wall_drop_percent=100*(1-w/b),faster_ticks=sum(t['base_ns']>t['v2_ns'] for t in ticks),
      confirm_observe_percent=100*total('pair_ns')/w,recover_ns=total('recover_ns'),other_ns=total('other_ns'),
      pair_rchar=totals['confirmUnit']['rchar']+totals['observe']['rchar'],final=last)
if __name__=='__main__':print(json.dumps(run(*map(Path,sys.argv[1:])),indent=2,sort_keys=True))
