import zipfile, pathlib, gzip, hashlib, json, lzma
from codec import *
D=pathlib.Path(__file__).resolve().parent
src=pathlib.Path('/mnt/data')
z=zipfile.ZipFile(src/'ASM_M7_TE_STOPPED132_DELTA.zip');old=zipfile.ZipFile(src/'ASM_M7_TC_LIVE131_STOPPED_complete_CORE.zip');closed=zipfile.ZipFile(src/'ASM_M7_TD_CLOSED2227_DELTA.zip')
need(H((src/'ASM_M7_TE_STOPPED132_DELTA.zip').read_bytes())=='5d1f0c5444c4c142b653912faa60a7602e9ccbb11e7879bc4d148ba62adc13cd','delta identity')
need(z.testzip() is None,'zip crc');m={n:h for h,n in (line.split('  ',1) for line in z.read('RAW_SHA256SUMS').decode().splitlines())};need(len(m)==48,'manifest')
def raw(z,n):return gzip.decompress(z.read('delta/'+n+'.gz'))
for n,h in m.items():need(H(raw(z,n))==h,n)
ci=json.loads(closed.read('inventory.json'));need(H(closed.read('inventory.json'))=='bdeab7300cfa7a3794d275f22f23a1bb400f6aed87ee572a692df0b154833a88','old inv')
newinv=dict(source=ci['files'],source_dirs=ci['dirs'],files=ci['files']|m,dirs=sorted(ci['dirs']+['integrated/writer/m3-active-nzmsa1ji']),changed=sorted(m),added_dirs=['integrated/writer/m3-active-nzmsa1ji'])
inv=(json.dumps(newinv,sort_keys=True,indent=2)+'\n').encode();need(inv==z.read('inventory.json'),'exact inventory')
base_db=raw(closed,'integrated/authority/ledger.db');db=raw(z,'integrated/authority/ledger.db');need(H(base_db)==ci['files']['integrated/authority/ledger.db'],'base DB')
patch=encode_db(base_db,db);need(decode_db(base_db,patch)==db,'exact db')
parts={'db.xz':patch,'units.xz':framed([raw(z,f'plain/{i:012d}.unit') for i in range(2228,2245)])}
obs={}
for i in range(2228,2241):
 n=f'integrated/writer/obs/{i:012d}.unit';p=f'integrated/writer/obs/{i-17:012d}.unit';a=raw(old,p);b=raw(z,n);need(H(a)==ci['files'][p],'old obs '+p);x=encode_obs(a,b);need(decode_obs(a,x)==b,'exact obs '+n);obs[i]=x
parts['obs-small.xz']=framed([v for i,v in obs.items() if i not in (2232,2238)]);parts['obs-2232.xz']=obs[2232];parts['obs-2238.xz']=obs[2238]
for n,b in parts.items():
 compressed=lzma.compress(b,preset=9);(D/n).write_bytes(compressed);need(lzma.decompress(compressed)==b,'compression');print(n,len(compressed),H(compressed))
print('inventory',H(inv));print('total compressed',sum((D/n).stat().st_size for n in parts))
