"""Read-only D06 discovery; no machine/step import. D04 field layout and §200 first-fill relation."""
import base64,collections,gzip,hashlib,json,sys
from pathlib import Path
H=lambda x:hashlib.sha256(x).hexdigest()
J=lambda x:json.dumps(x,ensure_ascii=False,separators=(',',':')).encode()
def need(x,msg):
    if not x: raise ValueError(msg)
def packet(p):
    raw=base64.b64decode(p['image'],validate=True)
    need(len(raw)==2079 and H(raw)==p['digest'],'image')
    need(raw[:64].hex()=='c21372a96d111d01d169c5c4db7f62de46b9aa43527e1508687fcf2e996815f7'+p['identity']['tape'],'header')
    bus=int.from_bytes(raw[64:543],'little')
    def get(j,k,w):return (bus>>(2665+387*j+k))&((1<<w)-1)
    out=[]
    for j in range(3):
        out.append(dict(epoch=get(j,0,32),status=get(j,32,2),cells=[get(j,34+2*k,2) for k in range(92)],parent=get(j,240,41),child=get(j,281,41)))
    return out
def handle(j,a):return (j,a[j]['epoch'])
def decode(h):return ((h>>1)&255,h>>9) if h&1 else None
def main(datadir,manifest_sha,out):
    data=Path(datadir);mraw=(data/'manifests'/f'{manifest_sha}.json').read_bytes()
    need(H(mraw)==manifest_sha,'manifest')
    m=json.loads(mraw);files={x['path']:x for x in m['files']}
    def get(path):
        f=files[path];parts=[]
        for h in f['chunks']:
            b=(data/'objects'/h).read_bytes();need(H(b)==h,'object');parts.append(b)
        z=b''.join(parts);b=z if path.endswith('.gz') else gzip.decompress(z)
        need(len(b)==f['size'] and H(b)==f['sha'],'file');return b
    root=json.loads(get('store/writer/root'));ids=root['identity']
    need(root['digest']==m['proof']['seal']['state']['root'],'root identity')
    a=packet(root);prev=state=H(J(root));rawhash=hashlib.sha256()
    history={};version={};births={};counts=collections.Counter();firstfills=[];fetches=[];candidates=[];changes=0;n=0;life=[];post_release_fetches=[];empty_tail=0;empty_start=None;empty_tail_counts=collections.Counter()
    def init(j,ref):
        h=handle(j,a);history[h]=dict(handle=h,owner=None,alloc=ref,fill={},seal=None,first_fetch=None,fetches=0,writes=0,offspring=0,release=None)
        for k in range(92):version[h,k]=ref
    for j in range(3):
        if a[j]['status']:init(j,'ROOT')
    paths=sorted(k for k in files if k.startswith('store/writer/segments/') and k.endswith('.jsonl.gz'))
    for path in paths:
      for line in gzip.decompress(get(path)).splitlines(keepends=True):
        n+=1;row=json.loads(line);rawhash.update(line)
        need(row['index']==n and row['prev']==prev and row['before']==state,'chain')
        need(row['state']['identity']==ids and row['engine']==ids['engine'] and row['format']==ids['journal'] and row['run']==ids['run'],'identity')
        state=H(J(row['state']));need(state==row['after'],'state');prev=H(line)
        b=packet(row['state']);events=row['events'];t=row['tick'];slot=row['slot']
        need([e['ordinal'] for e in events]==list(range(len(events))),'ordinal')
        s=[e for e in events if e['op']=='SLOTS'];need(len(s)==1,'SLOTS')
        need(s[0]['before']==[[v['epoch'],v['status']] for v in a] and s[0]['after']==[[v['epoch'],v['status']] for v in b],'slots')
        actual={j:[[k,x,y] for k,(x,y) in enumerate(zip(a[j]['cells'],b[j]['cells'])) if x!=y] for j in range(3)}
        logged={e['j']:e['cells'] for e in events if e['op']=='MATERIAL'}
        need(logged=={j:z for j,z in actual.items() if z},'material postimage')
        expected_status={j:(a[j]['status'],b[j]['status']) for j in range(3) if a[j]['status']!=b[j]['status']}
        need({e['j']:(e['from'],e['to']) for e in events if e['op']=='STATUS'}==expected_status,'status postimage')
        for e in events:
          op=e['op'];counts[op]+=1;ref=f"{n}:{e['ordinal']}"
          if op=='FETCH':
            j=e['slot'];h=handle(j,a);k=48+4*e['pc'];need(a[j]['status']==2 and a[j]['cells'][k:k+4]==e['word'],'fetch')
            x=history[h];x['fetches']+=1
            if x['first_fetch'] is None:x['first_fetch']=ref
            counts['FETCH_'+e['result']]+=1;counts['extended_fetch']+=int(e['extended'])
            if h in births:
              unchanged=all(version[h,z]==births[h]['versions'][z] for z in range(k,k+4))
              fetches.append(dict(handle=h,unit=n,tick=t,ordinal=e['ordinal'],pc=e['pc'],word=e['word'],version_unchanged=unchanged,result=e['result']))
          elif op in ('READ','WRITE','LOAD'):
            j=e.get('j',e['slot']);k=e['k'];need(a[j]['status']!=0 and a[j]['cells'][k]==(e['old'] if op=='WRITE' else e['value']),'access old')
            if op=='WRITE':
              need(b[j]['cells'][k]==e['value'],'write post')
              h=handle(j,a);actor=handle(e['slot'],a);history[actor]['writes']+=1
              old=e['old'];val=e['value']
              if old==3 and val!=3 and a[j]['status']==1:
                x=history[h];need(k not in x['fill'] and x['owner']==actor,'owner first-fill')
                f=dict(unit=n,tick=t,ordinal=e['ordinal'],actor=actor,target=h,cell=k,value=val)
                x['fill'][k]=ref;firstfills.append(f)
                if actor in births:
                  fs=[f0 for f0 in fetches[-1:] if f0['unit']==n and tuple(f0['handle'])==actor]
                  need(len(fs)==1,'first-fill fetch')
                  if fs[0]['version_unchanged'] and fs[0]['result']=='advance':
                    candidates.append(dict(f,fetch=fs[0]))
              # Same-value actual WRITE changes receipt identity; conservatively invalidate version.
              version[h,k]=ref
        if n>696320:
          transitions=[dict(slot=j,prior=dict(epoch=a[j]['epoch'],status=a[j]['status'],parent=a[j]['parent'],child=a[j]['child'],nonhole=sum(v!=3 for v in a[j]['cells'])),current=dict(epoch=b[j]['epoch'],status=b[j]['status'],parent=b[j]['parent'],child=b[j]['child'],nonhole=sum(v!=3 for v in b[j]['cells']))) for j in range(3) if (a[j]['epoch'],a[j]['status'],a[j]['parent'],a[j]['child'])!=(b[j]['epoch'],b[j]['status'],b[j]['parent'],b[j]['child'])]
          if any(z['prior']['epoch']!=z['current']['epoch'] or ((z['prior']['status']==0 or z['current']['status']==0) and z['prior']['status']!=z['current']['status']) or (z['prior']['status']==1 and z['current']['status']==2) for z in transitions):
            life.append(dict(unit=n,tick=t,phase=row['phase'],slot=slot,transitions=transitions,events=events,pre=row['before'],post=row['after']))
          for e in events:
            if e['op']=='FETCH' and handle(e['slot'],a)==(1,1):
              post_release_fetches.append(dict(unit=n,tick=t,fetch=e,preSlotStatuses=[[v['epoch'],v['status']] for v in a],postSlotStatuses=[[v['epoch'],v['status']] for v in b],events=[ev for ev in events if ev['op']!='SLOTS' and ev['op']!='MATERIAL']))
        for j in range(3):
          old,new=a[j],b[j];h=handle(j,b)
          if old['status']==0 and new['status']==1:
            need(new['epoch']==old['epoch']+1 and new['cells']==[3]*92,'empty allocation')
            owner=decode(new['parent']);need(owner==handle(slot,a),'allocation parent')
            need(decode(b[slot]['child'])==h,'reciprocal owner')
            history[h]=dict(handle=h,owner=owner,alloc=n,fill={},seal=None,first_fetch=None,fetches=0,writes=0,offspring=0,release=None)
            for k in range(92):version[h,k]=f'{n}:ALLOC'
            counts['ALLOC_empty']+=1
          elif old['status']==1 and new['status']==2:
            need(old['epoch']==new['epoch'] and 3 not in new['cells'],'seal complete')
            x=history[h];need(len(x['fill'])==92 and x['owner']==handle(slot,a),'all 92 owner fills')
            x['seal']=n;history[x['owner']]['offspring']+=1
            births[h]=dict(handle=h,owner=x['owner'],unit=n,tick=t,program=new['cells'][48:],versions=[version[h,k] for k in range(92)])
            counts['SEAL_complete']+=1
          elif old['status'] and not new['status']:
            history[handle(j,a)]['release']=n;counts['released']+=1
          for k,x,y in actual[j]:
            changes+=1
            if new['status'] and not(old['status']==0 and new['status']==1):
              # WRITE consumes explicit observed event; other change uses MATERIAL ordinal.
              if not any(e['op']=='WRITE' and e['j']==j and e['k']==k for e in events):
                version[h,k]=f'{n}:'+str(next(e['ordinal'] for e in events if e['op']=='MATERIAL' and e['j']==j))+f':{k}'
        if n>696320 and not any(z['status'] for z in b):
          if empty_start is None:empty_start=n
          empty_tail+=1
          for e in events:empty_tail_counts[e['op']]+=1
        elif empty_start is not None:raise ValueError('nonempty after extinction')
        a=b
    token=m['proof']['seal']['state']['token']
    need(n==token['u']==m['units'] and prev==token['unit'] and rawhash.hexdigest()==m['proof']['rawSHA'],'external endpoint')
    need(row['state']['digest']==m['proof']['seal']['state']['image'],'endpoint image')
    result=dict(emptyStart=empty_start,emptyTailUnits=empty_tail,emptyTailCounts=dict(empty_tail_counts),lifecycleW11=life,offspringFetchW11=post_release_fetches,manifest=manifest_sha,root=root['digest'],units=n,rawSHA=rawhash.hexdigest(),segments=len(paths),materialCellsCompared=n*3*92,materialChanges=changes,counts=dict(counts),lineage=list(history.values()),births=list(births.values()),firstfills=firstfills,postbirthFetches=fetches,bornVersionFirstfillCandidates=candidates,endpoint=[dict(handle=handle(j,a),status=a[j]['status'],nonhole=sum(k!=3 for k in a[j]['cells'])) for j in range(3)],boundary='Version unchanged is observed material-change and explicit-WRITE continuity; same-value GATE not explicitly visible. No causal counterfactual, role identity, functional preservation or 9b proof. No natural advance.')
    Path(out).write_text(json.dumps(result,ensure_ascii=False,separators=(',',':'))+'\n')
    print(json.dumps({k:v for k,v in result.items() if k not in ('firstfills','postbirthFetches','bornVersionFirstfillCandidates','births','lineage','lifecycleW11','offspringFetchW11')}))
if __name__=='__main__':main(*sys.argv[1:])

