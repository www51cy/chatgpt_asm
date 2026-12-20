"""Read-only exact full-image effect of actual post-birth successful WRITE units.
Frozen checkpoint codec; no engine import or transition.
"""
import json,gzip,base64,sys,hashlib
from pathlib import Path
from collections import Counter
from cloud_scan import packet,J,H,need
GLOBAL=[('phase',0,3),('tick_cursor',3,64),('input_scalar',67,21),('active_mask',88,243),('slot_cursor',331,8),('work_remaining',339,32),('terminal',371,3),('occupied_at_start_mask',374,243),('scratch',617,2048)]
SLOT=[('epoch',0,32),('status',32,2),('payload',34,184),('pc',218,4),('p0',222,7),('p1',229,7),('r0',236,2),('r1',238,2),('parent',240,41),('child',281,41),('fault',322,1),('born_tick',323,64)]
def difference(before,after):
    a,b=map(lambda x:base64.b64decode(x['image'],validate=True),(before,after))
    need(len(a)==len(b)==2079 and H(a)==before['digest'] and H(b)==after['digest'],'image hash')
    need(a[:64]==b[:64],'header')
    x,y=map(lambda v:int.from_bytes(v[64:543],'little'),(a,b))
    fields=[];mask=0
    for prefix,base,items in [('G',0,GLOBAL)]+[(str(j),2665+387*j,SLOT) for j in range(3)]:
      for name,k,w in items:
        k+=base;z=(1<<w)-1;u=(x>>k)&z;v=(y>>k)&z
        need(not(mask & (z<<k)),'overlap');mask|=z<<k
        if u!=v:fields.append(dict(field=prefix+'.'+name,before=str(u),after=str(v)))
    need((x^y)&~mask==0,'unmapped changed core bits')
    hist=[dict(slot=j,bytes=[[k,u,v] for k,(u,v) in enumerate(zip(a[543+j*512:1055+j*512],b[543+j*512:1055+j*512])) if u!=v]) for j in range(3)]
    return fields,hist
def main(datadir,manifest_sha,out):
    data=Path(datadir);raw=(data/'manifests'/f'{manifest_sha}.json').read_bytes();need(H(raw)==manifest_sha,'manifest')
    m=json.loads(raw);files={x['path']:x for x in m['files']}
    def get(path):
      f=files[path];pieces=[]
      for h in f['chunks']:
        z=(data/'objects'/h).read_bytes();need(H(z)==h,'object');pieces.append(z)
      z=b''.join(pieces);b=z if path.endswith('.gz') else gzip.decompress(z)
      need(len(b)==f['size'] and H(b)==f['sha'],'file')
      return b
    root=json.loads(get('store/writer/root'));ids=root['identity'];prev=state=H(J(root));prior=root;rh=hashlib.sha256();n=0;result=[]
    for path in sorted(k for k in files if k.startswith('store/writer/segments/') and k.endswith('.jsonl.gz')):
      for line in gzip.decompress(get(path)).splitlines(keepends=True):
        n+=1;row=json.loads(line);rh.update(line)
        need(row['index']==n and row['prev']==prev and row['before']==state,'chain')
        need(row['state']['identity']==ids and row['engine']==ids['engine'] and row['format']==ids['journal'] and row['run']==ids['run'],'identity')
        state=H(J(row['state']));need(state==row['after'],'state');prev=H(line)
        if n>38128:
          for e in [z for z in row['events'] if z['op']=='WRITE' and z['slot']==1]:
            a=packet(prior);b=packet(row['state'])
            if a[1]['epoch']!=1:continue
            j,k=e['j'],e['k'];need(a[j]['cells'][k]==e['old'] and b[j]['cells'][k]==e['value'],'WRITE material')
            f=[z for z in row['events'] if z['op']=='FETCH' and z['slot']==1];need(len(f)==1 and f[0]['result']=='advance','FETCH')
            fields,hist=difference(prior,row['state'])
            histlog=[z for z in row['events'] if z['op']=='HISTORY']
            need([x['slot'] for x in hist if x['bytes']]==[x['j'] for x in histlog],'history diff event')
            result.append(dict(unit=n,tick=row['tick'],fetch=f[0],write=e,target=[j,a[j]['epoch']],fields=fields,history=hist,historyEvents=histlog,receipt=row['receipt'],before=row['before'],after=row['after']))
        prior=row['state']
    tok=m['proof']['seal']['state']['token']
    need(n==765952==tok['u']==m['units'] and prev==tok['unit'] and rh.hexdigest()==m['proof']['rawSHA'] and row['state']['digest']==m['proof']['seal']['state']['image'],'external endpoint')
    groups={}
    for label,start,end in [('W02',69633,139264),('W03',139265,208896),('W04',208897,278528),('W05',278529,348160),('W06',348161,417792),('W07',417793,487424),('W08',487425,557056),('W09',557057,626688),('W10',626689,696320),('W11',696321,765952)]:
        rs=[r for r in result if start<=r['unit']<=end]
        groups[label]=dict(writes=len(rs),changedMaterial=sum(r['write']['old']!=r['write']['value'] for r in rs),changedHistory=sum(any(h['bytes'] for h in r['history']) for r in rs),changedHistoryBytes=sum(len(h['bytes']) for r in rs for h in r['history']),changedCoreFields=dict(Counter(x['field'] for r in rs for x in r['fields'])),changedFieldSets=dict(Counter('|'.join(x['field'] for x in r['fields']) for r in rs)),resourceFee=sum(r['receipt']['fee'] for r in rs),workDelta=sum(int(x['before'])-int(x['after']) for r in rs for x in r['fields'] if x['field']=='G.work_remaining'))
    report=dict(manifest=manifest_sha,units=n,rawSHA=rh.hexdigest(),groups=groups,records=result,boundary='Full checkpoint byte differences at committed unit boundaries: cannot exclude transient microstep effects, no matched counterfactual, no downstream functional certification.')
    Path(out).write_text(json.dumps(report,separators=(',',':'))+'\n');print(json.dumps(groups))
if __name__=='__main__':main(*sys.argv[1:])

