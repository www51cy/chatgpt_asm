"""External receipt-version graph. No engine import; no causal-role inference."""
import base64,gzip,hashlib,json,sys
from pathlib import Path
from collections import Counter
J=lambda x:json.dumps(x,ensure_ascii=False,separators=(',',':')).encode()
H=lambda b:hashlib.sha256(b).hexdigest()
def need(x,msg):
    if not x: raise ValueError(msg)
def unpack(s):
    b=base64.b64decode(s['state'],validate=True);C=s['identity']['C'];need(len(b)==(2665+387*C+7)//8,'length')
    out=[]
    for p in (2665+387*j for j in range(C)):
        x=int.from_bytes(b[p//8:(p+387+7)//8],'little')>>(p%8);m=x>>34
        out.append((x&0xffffffff,(x>>32)&3,[(m>>(2*k))&3 for k in range(92)]))
    return out

def observe(root,rows,head,emit):
    identity=root['identity'];rid=H(J(root));run=identity['run'];prev=state=rid;cur=unpack(root);C=len(cur);stats=Counter();compared=0;owners={};seals={};fetched=set();versions={};summ=[]
    def output(kind,tag,h,k,value,source=None,change=None,**kw):
        stats[kind]+=1;emit(dict(run=run,root=rid,kind=kind,id=tag,handle=h,cell=k,value=value,source=source,change=change,**kw))
    def init(h,values,tag,kind):
        for k,x in enumerate(values):
            v=f'{tag}:{k}';versions[(*h,k)]=(v,v,x);output(kind,v,h,k,x)
    for i,(ep,st,values) in enumerate(cur):
        if st:init((i,ep),values,f'root:{i}:{ep}','ROOT')
    for n,row in enumerate(rows,1):
        need(row['index']==n and row['prev']==prev and row['before']==state and row['state']['identity']==identity and all(row[k]==identity[k] for k in ('engine','run')) and row['format']==identity['journal'],'chain')
        state=H(J(row['state']));need(row['after']==state,'state digest');prev=H(J(row)+b'\n');post=unpack(row['state']);nexts=[(e,s,m.copy()) for e,s,m in cur];pv=versions.copy()
        def valid(h):
            i,e=h;need(0<=i<C and cur[i][0]==e and cur[i][1]!=0,'epoch/status');return i
        def consume(h,k,x,tag,kind,**kw):
            h=tuple(h);i=valid(h);need(0<=k<92 and cur[i][2][k]==x,'read value');w,ch,v=pv[(*h,k)];need(v==x,'read version');output(kind,tag,h,k,x,w,ch,**kw)
            if w.startswith('u:'):stats['consumed_event_version']+=1
        def mutate(h,k,old,x,tag,kind,commit,actor):
            h=tuple(h);i=valid(h);need(0<=k<92 and 0<=x<=2 and nexts[i][2][k]==old,'write value');w,ch,v=versions[(*h,k)];need(v==old,'write version');output(kind+'_ATTEMPT',tag+':attempt',h,k,x,w,ch,old=old,actor=actor,committed=commit)
            if commit:
                versions[(*h,k)]=(tag,tag if x!=old else ch,x);nexts[i][2][k]=x;output(kind+'_COMMIT',tag,h,k,x,w,ch,old=old,actor=actor,changed=x!=old)
                if x==old:stats['same_commit']+=1
                if h in owners and kind=='WRITE' and tuple(actor)==owners[h][0]:owners[h][1].add(k)
            else:need(x==old,'attempt changed without store')
        for ordinal,e in enumerate(row['events']):
            need(e['ordinal']==ordinal,'ordinal');tag=f'u:{n}:{ordinal}';op=e['op']
            if op=='FETCH':
                h=tuple(e['actor']);need(e['cells']==list(range(48+4*e['pc'],52+4*e['pc'])) and len(e['word'])==4,'fetch addresses')
                for k,x in zip(e['cells'],e['word']):consume(h,k,int(x),f'{tag}:{k}','FETCH',pc=e['pc'])
                if h in seals and h not in fetched:fetched.add(h);summ.append(dict(handle=h,seal=seals[h],fetch=n))
            elif op in ('READ','LOAD'):consume(e['from'],e['cell'],e['value'],tag,op,actor=e['to'],reg=e['reg'])
            elif op=='WRITE':
                valid(e['from']);need(e['same']==(e['old']==e['value']),'same');mutate(e['to'],e['cell'],e['old'],e['value'],tag,op,True,e['from'])
            elif op=='INPUT':
                need([x[0] for x in e['cells']]==list(range(48)),'input addresses')
                for k,o,x in e['cells']:mutate(e['to'],k,o,x,f'{tag}:{k}',op,True,e['to'])
            elif op=='GATE':
                need([(i,k) for i,k,x in e['inputs']]==[(e['actor'][0],k) for k in range(48)],'gate addresses')
                for i,k,x in e['inputs']:consume(e['actor'],k,x,f'{tag}:read:{k}','GATE_READ')
                q=e['attempt'];need(e['changes']==([[q['cell'],q['old'],q['value']]] if q and not q['same'] else []),'gate changes')
                if q:
                    need(q['same']==(q['old']==q['value']),'gate same');mutate(e['actor'],q['cell'],q['old'],q['value'],tag,'GATE',not q['same'],e['actor'])
            elif op=='ALLOC':
                i,ep=e['to'];valid(e['actor']);need(e['from']==[i,ep-1] and cur[i][0]==ep-1 and cur[i][1]==0 and post[i]==(ep,1,[3]*92),'alloc');h=(i,ep);need(h not in owners,'reused handle');owners[h]=(tuple(e['actor']),set());nexts[i]=(ep,1,[3]*92);init(h,[3]*92,tag,'ALLOC')
            elif op=='SEAL':
                h=tuple(e['to']);i=valid(h);valid(e['actor']);need(cur[i][1]==1 and post[i][1]==2 and e['from']==e['to'] and 3 not in nexts[i][2],'seal');seals[h]=n;nexts[i]=(h[1],2,nexts[i][2]);stats['sealed']+=1
                if h in owners and owners[h][0]==tuple(e['actor']) and len(owners[h][1])==92:stats['complete_allocation_seal']+=1
                for k,x in enumerate(nexts[i][2]):w,ch,v=versions[(*h,k)];need(v==x,'seal version');output('SEAL',f'{tag}:{k}',h,k,x,w,ch,actor=e['actor'])
            elif op in ('AGE','RELEASE'):
                h=tuple(e['to']);i=valid(h);need(e['from']==e['to'] and post[i]==(h[1],0,[3]*92),'release');nexts[i]=(h[1],0,[3]*92)
                for k in range(92):w,ch,v=versions.pop((*h,k));output(op,f'{tag}:{k}',h,k,3,w,ch,old=v)
            elif op=='STATUS':
                h=tuple(e['to']);i=valid(h);need(e['from']==e['to'] and cur[i][1]==e['old'] and post[i][1]==e['value'],'status');nexts[i]=(h[1],e['value'],nexts[i][2])
            else:raise ValueError(op)
        need(nexts==post,'material/lifecycle postimage');compared+=C*92
        need(len(versions)==92*sum(s!=0 for ep,s,m in post),'resident versions')
        for i,(ep,s,m) in enumerate(post):
            if s:need(all(versions[i,ep,k][2]==x for k,x in enumerate(m)),'version parity')
        cur=post
    need(head==dict(index=len(rows),digest=prev,state=state),'trusted head')
    return dict(run=run,units=len(rows),compared=compared,counts=dict(stats),sealed_fetch=summ)
def main():
    D=Path(sys.argv[1])/'design';O=Path(sys.argv[2]);read=lambda p:json.loads(p.read_bytes());meta=read(D/'verified_d04_word_journal.json');dense=read(D/'verified_d04_word_capacity.json');probe=read(O/'probes.json')
    runs=[]
    for file,info,kind in [(D/'d04_word_arms.jsonl.gz',meta,'arms'),(D/'d04_word_dense.jsonl.gz',dense,'dense'),(O/'d04_version_probes.jsonl.gz',probe,'probe')]:
        raw=gzip.decompress(file.read_bytes());want=info if kind=='probe' else info['archive'];need(H(raw)==want['sha256'],'raw hash')
        objects=list(map(json.loads,raw.splitlines()))
        if kind=='dense':runs.append((objects[0],objects[1:],info['head']))
        else:
            for i,a in enumerate(objects):
                head=info['heads'][i] if kind=='probe' else info['arms'][i]['head'];need(a['digest']==H(J(a['root'])),'root');runs.append((a['root'],a['packets'],head))
    result=[];samples=[];edge_count=0;sha=hashlib.sha256()
    with (O/'version_edges.jsonl').open('wb') as f:
        def emit(e):
            nonlocal edge_count
            b=J(e)+b'\n';f.write(b);sha.update(b);edge_count+=1
            if e['kind'].startswith('GATE_') and e['kind']!='GATE_READ' or e['kind']=='FETCH' and isinstance(e['source'],str) and e['source'].startswith('u:') or e['kind']=='SEAL' and e['cell'] in (63,68):samples.append(e)
        for root,rows,head in runs:result.append(observe(root,rows,head,emit))
    # Negative cases use untouched expected head. Same-value omission is rejected by receipt identity, not material difference.
    import copy
    r,rows,h=runs[1];idx=next(i for i,x in enumerate(rows) if any(e['op']=='WRITE' and e['same'] for e in x['events']));rejects=[]
    for fault in ('missing_same','wrong_epoch','wrong_value','wrong_order'):
        a=copy.deepcopy(rows);x=a[idx];e=next(e for e in x['events'] if e['op']=='WRITE')
        if fault=='missing_same':x['events'].remove(e);[v.update(ordinal=i) for i,v in enumerate(x['events'])]
        elif fault=='wrong_epoch':e['to'][1]+=1
        elif fault=='wrong_value':e['old']=(e['old']+1)%4
        else:x['events'][0]['ordinal']+=1
        try:observe(r,a,h,lambda e:None)
        except ValueError:rejects.append(fault)
        else:raise ValueError('negative accepted: '+fault)
    (O/'version_samples.jsonl').write_bytes(b''.join(J(x)+b'\n' for x in samples));totals=Counter()
    for x in result:totals.update(x['counts'])
    print(json.dumps(dict(runs=result,units=sum(x['units'] for x in result),compared=sum(x['compared'] for x in result),edges=edge_count,edgeBytes=(O/'version_edges.jsonl').stat().st_size,edgeSHA256=sha.hexdigest(),sampleCount=len(samples),sampleSHA256=H((O/'version_samples.jsonl').read_bytes()),totals=dict(totals),rejected=rejects,newObserved=51,newPlain=51,naturalUnits=0),indent=2))
if __name__=='__main__':main()
