"""I08 read-only EOF audit: verify original segment hashes, W11 raw prefix,
all W12-W17 state/row links, immutable resident bits/history, and terminal seal.
No machine import or transition execution."""
import base64,collections,gzip,hashlib,json,sys
from pathlib import Path
H=lambda b:hashlib.sha256(b).hexdigest()
J=lambda x:json.dumps(x,ensure_ascii=False,separators=(',',':')).encode()
W11='75a658eb35a314df9175b7e6c476654751ea4924b9f876efc8412f21358132d9'
EOF='1423100edcc4d09fb661786d9353d8a4103e574f03952faff9025a4e79a383b8'
START=765952
END=1164297
def need(x,msg):
    if not x: raise ValueError(msg)
def main(data,out):
    d=Path(data)
    def manifest(sha):
        raw=(d/'manifests'/f'{sha}.json').read_bytes()
        need(H(raw)==sha,'manifest hash')
        return json.loads(raw)
    m=manifest(EOF);cur=m;chain=[]
    while True:
        chain.append(cur)
        if cur['units']==START: break
        cur=manifest(cur['previous'])
    need(len(chain)==7 and m['units']==END and cur==manifest(W11),'manifest chain')
    chain.reverse()
    for a,b in zip(chain,chain[1:]):
        sa,sb=a['proof']['seal'],b['proof']['seal']
        need(sa['auth']==sb['auth'] and sa['code']==sb['code'] and sa['state']['identity']==sb['state']['identity'] and sa['state']['root']==sb['state']['root'],'frozen binding')
        need(b['proof']['seal']['first']==a['units']+1 and sb['prev']==a['anchor'],'window boundary')
        x={f['path']:f for f in a['files']};y={f['path']:f for f in b['files']}
        need(len(x)==len(a['files']) and len(y)==len(b['files']) and x.keys()<=y.keys(),'manifest paths')
        need([k for k in x if x[k]!=y[k]]==['store/authority/ledger.db'],'immutable old files')
    byend={z['units']:z for z in chain}; ident=m['proof']['seal']['state']['identity']
    rawhash=hashlib.sha256(); n=0;seg=0; prev=None; state=None; resident=None; hist=None; counts=collections.Counter();windows=[];windowcounts=collections.Counter();edges=0
    def view(row):
        p=row['state'];b=base64.b64decode(p['image'],validate=True)
        need(len(b)==2079 and H(b)==p['digest'],'packet digest')
        need(b[:64].hex()=='c21372a96d111d01d169c5c4db7f62de46b9aa43527e1508687fcf2e996815f7'+ident['tape'],'packet header')
        bus=int.from_bytes(b[64:543],'little')
        slots=[(bus>>(2665+387*j))&((1<<387)-1) for j in range(3)]
        statuses=[[(x&((1<<32)-1)),(x>>32)&3] for x in slots]
        need(statuses==[[2,0],[1,0],[1,0]],'nonempty or changed epoch')
        for x in slots:
            need(all((x>>(34+2*k))&3==3 for k in range(92)),'nonhole')
            need((x>>240)&((1<<82)-1)==0,'resident relation')
        return slots,b[543:],statuses
    for f in sorted((f for f in m['files'] if f['path'].startswith('store/writer/segments/') and f['path'].endswith('.jsonl.gz')),key=lambda f:f['path']):
        parts=[]
        for h in f['chunks']:
            z=(d/'objects'/h).read_bytes();need(H(z)==h,'object');parts.append(z)
        z=b''.join(parts);need(len(z)==f['size'] and H(z)==f['sha'],'segment file')
        data=gzip.decompress(z);rawhash.update(data);lines=data.splitlines(keepends=True)
        begin=n+1;n+=len(lines);seg+=1
        need(f['path'].endswith(f'{begin:012d}-{n:012d}.jsonl.gz'),'segment range')
        if n==START:
            line=lines[-1];r=json.loads(line);need(r['index']==START and H(J(r['state']))==r['after'],'W11 endpoint state')
            need(r['state']['identity']==ident and r['state']['digest']==cur['proof']['seal']['state']['image'],'W11 image')
            prev=H(line);state=r['after'];resident,hist,_=view(r)
        elif begin>START:
            need(prev is not None,'W11 anchor')
            for i,line in enumerate(lines,begin):
                r=json.loads(line)
                need(r['index']==i and r['prev']==prev and r['before']==state,'suffix chain')
                need(r['state']['identity']==ident and r['engine']==ident['engine'] and r['run']==ident['run'] and r['format']==ident['journal'],'identity')
                state=H(J(r['state']));need(state==r['after'],'state digest');prev=H(line)
                slots,h,ss=view(r)
                need(slots==resident and h==hist,'resident bits/history changed')
                need(r['events']==[dict(ordinal=0,op='SLOTS',before=ss,after=ss)],'unexpected event')
                counts['SLOTS']+=1;windowcounts['SLOTS']+=1;edges+=1
        if n in byend:
            mm=byend[n];need(rawhash.hexdigest()==mm['proof']['rawSHA'],'raw prefix SHA')
            need(r['state']['digest']==mm['proof']['seal']['state']['image'],'end image')
            windows.append(dict(unit=n,rawSHA=rawhash.hexdigest(),image=r['state']['digest'],segments=seg,events=dict(windowcounts),globals=mm['proof']['seal']['state']['globals']))
            windowcounts.clear()
    need(n==END and edges==END-START and len(windows)==7,'range')
    final=m['proof']['seal'];need(final['status']=='COMPLETED_EOF' and final['state']['globals']['terminal']==1 and final['state']['globals']['phase']==7 and final['state']['globals']['tick_cursor']==68488,'EOF')
    result=dict(sourceManifest=EOF,priorManifest=W11,units=n,segments=seg,verifiedTailRows=edges,rawSHA=rawhash.hexdigest(),counts=dict(counts),unchangedResidentBitsPerRow=1161,unchangedResidentHistoryBytesPerRow=len(hist),endpointSlots=ss,windowBoundaries=windows,finalImage=r['state']['digest'],finalRowHash=prev,boundary='Actual immutable W11 prefix and EOF archived suffix; complete raw hash and all suffix rows inspected, no new physical step, no matched counterfactual.')
    Path(out).write_text(json.dumps(result,indent=2)+'\n');print(json.dumps(result))
if __name__=='__main__':main(*sys.argv[1:])
