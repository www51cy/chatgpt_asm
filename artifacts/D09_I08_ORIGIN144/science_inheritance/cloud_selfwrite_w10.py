"""Original W04/W05/W06/W07/W08/W09 successful offspring WRITE and all subsequent self-program uses.
Read-only, frozen packet codec, no physical step. Match each explicit material mutation.
"""
import json,gzip,sys,hashlib
from pathlib import Path
from collections import Counter
from cloud_scan import packet,J,H,need
START=208897
ACTOR=(1,1)
def decode_word(w):
    op=3*w[0]+w[1];raw=3*w[2]+w[3]
    arg=0 if op in (0,1,4,5,7) else raw%2 if op==2 else [0,2,3][raw%3] if op==3 else raw
    # Only op/arg for op1/2/3 established from frozen decoder; other opcode arg unspecified.
    return [op,arg if op in (1,2,3) else None]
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
    root=json.loads(get('store/writer/root'));ids=root['identity']
    prev=state=H(J(root));a=packet(root);rh=hashlib.sha256();n=0;wr=[];pending=[];cands=[]
    for path in sorted(k for k in files if k.startswith('store/writer/segments/') and k.endswith('.jsonl.gz')):
      for line in gzip.decompress(get(path)).splitlines(keepends=True):
        n+=1;row=json.loads(line);rh.update(line)
        need(row['index']==n and row['prev']==prev and row['before']==state,'chain')
        need(row['state']['identity']==ids and row['engine']==ids['engine'] and row['format']==ids['journal'] and row['run']==ids['run'],'identity')
        state=H(J(row['state']));need(state==row['after'],'state');prev=H(line)
        if n<START-1:continue
        b=packet(row['state']);ev=row['events']
        if n==START-1:a=b;continue
        active=a[1]['epoch']==1 and a[1]['status']!=0
        if not active:
            for q in pending:q['terminal']='carrier absent'
            pending=[];a=b;continue
        # FETCH reads preimage, before same-unit WRITE.
        for f in [e for e in ev if e['op']=='FETCH' and e['slot']==1]:
          k=48+4*f['pc'];need(a[1]['cells'][k:k+4]==f['word'],'fetch word')
          for q in pending[:]:
            if q['pc']!=f['pc']:continue
            q['fetch']=dict(unit=n,tick=row['tick'],event=f,events=[e for e in ev if e['op'] in ('READ','WRITE','LOAD','STATUS')])
            q['observedWordEqual']=f['word']==q['after']
            q['allFourObservedContinuity']=not q['intervening']
            q['decodedAtUse']=decode_word(f['word'])
            q['terminal']='fetched';pending.remove(q)
        for q in pending:
          k=48+4*q['pc']
          for e in ev:
            if e['op']=='MATERIAL' and e['j']==1 and any(k<=z[0]<k+4 for z in e['cells']) or e['op']=='WRITE' and e['j']==1 and k<=e['k']<k+4:
              q['intervening'].append(dict(unit=n,event=e))
        for e in [v for v in ev if v['op']=='WRITE' and v['slot']==1]:
          j,k=e['j'],e['k'];need(a[j]['status']!=0 and a[j]['cells'][k]==e['old'] and b[j]['cells'][k]==e['value'],'write old/post')
          fs=[v for v in ev if v['op']=='FETCH' and v['slot']==1];need(len(fs)==1 and fs[0]['result']=='advance','same-unit fetch')
          rec=dict(unit=n,tick=row['tick'],fetch=fs[0],write=e,target=[j,a[j]['epoch']],pre=row['before'],post=row['after'])
          wr.append(rec)
          if j==1 and k>=48 and e['old']!=e['value']:
            pc=(k-48)//4;lo=48+4*pc
            bef=a[1]['cells'][lo:lo+4];aft=b[1]['cells'][lo:lo+4]
            q=dict(writeUnit=n,tick=row['tick'],cell=k,pc=pc,before=bef,after=aft,decodedBefore=decode_word(bef),decodedAfter=decode_word(aft),intervening=[],terminal='not fetched by endpoint')
            cands.append(q);pending.append(q)
        a=b
    token=m['proof']['seal']['state']['token']
    need(n==696320==token['u']==m['units'] and prev==token['unit'] and rh.hexdigest()==m['proof']['rawSHA'] and row['state']['digest']==m['proof']['seal']['state']['image'],'external endpoint')
    res=dict(manifest=manifest_sha,units=n,rawSHA=rh.hexdigest(),start=START,writes=wr,selfProgramCandidates=cands,counts=dict(writes=len(wr),selfWrites=sum(e['target']==[1,1] for e in wr),sameValue=sum(e['write']['old']==e['write']['value'] for e in wr),programWrites=sum(e['target']==[1,1] and e['write']['k']>=48 for e in wr),programChanged=len(cands),consumedWithoutObservedOverwrite=sum(e.get('terminal')=='fetched' and e.get('observedWordEqual') and e.get('allFourObservedContinuity') for e in cands)),scope='Only explicit WRITE and MATERIAL value changes, no invisible same-value GATE, no causal intervention. Non-1/2/3 decoded args unspecified.')
    Path(out).write_text(json.dumps(res,separators=(',',':'))+'\n')
    print(json.dumps(res['counts']))
if __name__=='__main__':main(*sys.argv[1:])

