"""Read-only exact natural PC2 history, no machine import/advance.
Use the previously certified packet codec and an immutable manifest.
"""
import json,gzip,hashlib,sys
from pathlib import Path
from collections import Counter
from cloud_scan import packet,J,H,need
BIRTH=38128
ACTOR=(1,1)
PC=2
CELL=56
def main(datadir,manifest_sha,out,expected):
    data=Path(datadir);mraw=(data/'manifests'/f'{manifest_sha}.json').read_bytes()
    need(H(mraw)==manifest_sha,'manifest')
    m=json.loads(mraw);files={x['path']:x for x in m['files']}
    def get(path):
        f=files[path];parts=[]
        for h in f['chunks']:
            b=(data/'objects'/h).read_bytes();need(H(b)==h,'obj')
            parts.append(b)
        z=b''.join(parts);b=z if path.endswith('.gz') else gzip.decompress(z)
        need(len(b)==f['size'] and H(b)==f['sha'],'file')
        return b
    root=json.loads(get('store/writer/root')); ids=root['identity']
    a=packet(root);prev=state=H(J(root));rawhash=hashlib.sha256();n=0
    changes=[];fetches=[];refs=[];birth=None;lost=None
    for path in sorted(k for k in files if k.startswith('store/writer/segments/') and k.endswith('.jsonl.gz')):
      for line in gzip.decompress(get(path)).splitlines(keepends=True):
        n+=1; row=json.loads(line);rawhash.update(line)
        need(row['index']==n and row['prev']==prev and row['before']==state,'chain')
        need(row['state']['identity']==ids and row['engine']==ids['engine'] and row['format']==ids['journal'] and row['run']==ids['run'],'identity')
        state=H(J(row['state']));need(state==row['after'],'state');prev=H(line)
        if n<BIRTH:continue
        b=packet(row['state']);ev=row['events']
        if n==BIRTH:
          need(b[1]['epoch']==1 and b[1]['status']==2,'natural birth')
          birth=dict(unit=n,tick=row['tick'],word=b[1]['cells'][CELL:CELL+4])
          a=b;continue
        if a[1]['epoch']!=1 or a[1]['status']==0:
          if lost is None:lost=n-1
          a=b;continue
        old=a[1]['cells'][CELL:CELL+4];new=b[1]['cells'][CELL:CELL+4]
        material=[e for e in ev if e['op']=='MATERIAL' and e['j']==1]
        actual=[[CELL+k,x,y] for k,(x,y) in enumerate(zip(old,new)) if x!=y]
        logged=[z for e in material for z in e['cells'] if CELL<=z[0]<CELL+4]
        need(actual==logged,'word postimage')
        writes=[e for e in ev if e['op']=='WRITE' and e['j']==1 and CELL<=e['k']<CELL+4]
        if old!=new or writes:
          changes.append(dict(unit=n,tick=row['tick'],phase=row['phase'],slot=row['slot'],before=old,after=new,material=logged,writes=writes,events=[e for e in ev if e['op'] in ('FETCH','WRITE','MATERIAL','STATUS')]))
        for e in [e for e in ev if e['op']=='FETCH' and e['slot']==1 and e['pc']==PC]:
          need(a[1]['status']==2 and old==e['word'],'fetch word')
          op=3*old[0]+old[1]
          reads=[z for z in ev if z['op']=='READ' and z['slot']==1]
          w=[z for z in ev if z['op']=='WRITE' and z['slot']==1]
          if op==1 and e['result']=='advance':
            need(len(reads)==1 and not w and not e['extended'] and e['arg']==0,'real READ receipt')
            q=reads[0];need(q['value']==a[q['j']]['cells'][q['k']],'read source')
          elif op==2 and e['result']=='advance':need(len(w)==1 and not reads,'real WRITE receipt')
          fetches.append(dict(unit=n,tick=row['tick'],word=old,op=op,arg=e['arg'],result=e['result'],reads=reads,writes=w,latestWordChange=changes[-1]['unit'] if changes and changes[-1]['unit']<n else (changes[-2]['unit'] if len(changes)>1 else BIRTH)))
        a=b
    token=m['proof']['seal']['state']['token']
    need(n==int(expected)==token['u']==m['units'] and prev==token['unit'] and rawhash.hexdigest()==m['proof']['rawSHA'],'external endpoint')
    need(row['state']['digest']==m['proof']['seal']['state']['image'],'endpoint')
    pivot=76447
    post=[e for e in fetches if e['unit']>pivot]
    runs=[]
    for e in post:
      key=[e['word'],e['op'],e['arg'],e['result']]
      if not runs or key!=runs[-1]['key']:runs.append(dict(key=key,first=e['unit'],last=e['unit'],firstTick=e['tick'],lastTick=e['tick'],count=1))
      else:runs[-1].update(last=e['unit'],lastTick=e['tick'],count=runs[-1]['count']+1)
    summary=dict(manifest=manifest_sha,units=n,rawSHA=rawhash.hexdigest(),birth=birth,actor=list(ACTOR),pc=PC,wordChanges=changes,fetches=fetches,postPivotRuns=runs,postPivotCounts=dict(Counter(str(e['op'])+':'+e['result'] for e in post)),lost=lost,scope='Exact recorded value-changing MATERIAL and explicit WRITE only; same-value unlogged GATE is not excluded. Actual successful READ is checked against source value. No independent intervention or descendant contribution proven.')
    Path(out).write_text(json.dumps(summary,separators=(',',':'))+'\n')
    print(json.dumps({k:v for k,v in summary.items() if k not in ('fetches','wordChanges')}))
if __name__=='__main__':main(*sys.argv[1:])

