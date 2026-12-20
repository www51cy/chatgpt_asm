"""Read-only W06/W07 terminal segment and matrix verification. Does not certify full history publication."""
import base64, csv, gzip, hashlib, io, json
from pathlib import Path
P=Path(__file__).resolve().parent
H=lambda b:hashlib.sha256(b).hexdigest()
J=lambda x:json.dumps(x,ensure_ascii=False,separators=(',',':')).encode()
def terminal(w):
    mb=(P/f'{w}_manifest.json').read_bytes(); m=json.loads(mb); raw=(P/f'{w}_terminal_segment.jsonl.gz').read_bytes(); u=m['units']; proof=m['proof']['seal']['state']; tok=proof['token']; fs=[f for f in m['files'] if f['path'].endswith(f'{u:012d}.jsonl.gz')];assert len(fs)==1 and fs[0]['sha']==H(raw) and fs[0]['size']==len(raw) and fs[0]['chunks']==[H(raw)]
    lines=gzip.decompress(raw).splitlines(keepends=True); assert len(lines)==272; prev=None; after=None
    for i,line in enumerate(lines,u-271):
        r=json.loads(line); st=r['state']; assert r['index']==i and st['identity']==proof['identity'] and r['engine']==st['identity']['engine'] and r['run']==st['identity']['run'] and r['format']==st['identity']['journal']; assert H(J(st))==r['after']; img=base64.b64decode(st['image'],validate=True); assert H(img)==st['digest'] and len(img)==2079; assert img[:64].hex()=='c21372a96d111d01d169c5c4db7f62de46b9aa43527e1508687fcf2e996815f7'+st['identity']['tape'];
        if prev is not None:assert r['prev']==prev and r['before']==after
        prev=H(line);after=r['after']
    assert prev==tok['unit'] and st['digest']==proof['image'] and tok['u']==tok['a']==u and proof['globals']['tick_cursor']*17==u and proof['globals']['phase']==0 and proof['globals']['scratch_zero']; bus=int.from_bytes(img[64:543],'little'); slots=[]
    for j in range(3):
        g=lambda k,n:(bus>>(2665+387*j+k))&((1<<n)-1); a=[g(34+2*k,2) for k in range(92)]; slots.append(dict(slot=j,epoch=g(0,32),status=g(32,2),pc=g(218,4),birthOrAllocationTick=g(323,64),parent=g(240,41),child=g(281,41),cells=a))
    return m,slots,dict(manifestSHA=H(mb),segmentSHA=H(raw),units=u,tick=u//17,terminalImageSHA=st['digest'],terminalRowSHA=prev,verifiedSegmentRows=len(lines),anchor=m['anchor'])
a,x,sa=terminal('W06');b,y,sb=terminal('W07');assert hashlib.sha256((P/'W06_manifest.json').read_bytes()).hexdigest()==b['previous'] and a['anchor']==b['proof']['seal']['prev']; assert a['proof']['seal']['state']['identity']==b['proof']['seal']['state']['identity'] and a['proof']['seal']['state']['root']==b['proof']['seal']['state']['root']; assert a['proof']['seal']['auth']==b['proof']['seal']['auth'] and a['proof']['seal']['code']==b['proof']['seal']['code']
rows=[]; summary=[]
for q,r in zip(x,y):
    assert q['slot']==r['slot'] and q['epoch']==r['epoch']; old=q['cells']; new=r['cells']; k=q['slot']; fill=[i for i,(v,w) in enumerate(zip(old,new)) if v==3 and w!=3]; unfill=[i for i,(v,w) in enumerate(zip(old,new)) if v!=3 and w==3]; updated=[i for i,(v,w) in enumerate(zip(old,new)) if v!=3 and w!=3 and v!=w];assert sum(v!=w for v,w in zip(old,new))==len(fill)+len(unfill)+len(updated)
    summary.append(dict(handle=[k,q['epoch']],priorStatus=q['status'],currentStatus=r['status'],priorPC=q['pc'],currentPC=r['pc'],priorNonhole=sum(v!=3 for v in old),currentNonhole=sum(v!=3 for v in new),newlyNonhole=fill,newlyHole=unfill,changedAlreadyFilled=updated,priorParent=q['parent'],currentParent=r['parent'],priorChild=q['child'],currentChild=r['child'],birthOrAllocationTick=r['birthOrAllocationTick'],remainingHoles=[i for i,v in enumerate(new) if v==3]))
    rows += [[k,q['epoch'],i,'content' if i<48 else 'program',v,w,'new_fill' if v==3 and w!=3 else 'new_hole' if v!=3 and w==3 else 'changed' if v!=w else 'unchanged'] for i,(v,w) in enumerate(zip(old,new))]
assert summary[2]['priorNonhole']==39 and summary[2]['currentNonhole']==75 and len(summary[2]['newlyNonhole'])==36 and not summary[2]['newlyHole'] and y[2]['status']==1 and y[2]['parent']==513 and y[0]['child']==517
out=io.StringIO(newline='');csv.writer(out,lineterminator='\n').writerows([['slot','epoch','cell','region','W06','W07','endpoint_difference']]+rows); d=out.getvalue().encode();(P/'W07_TERMINAL_MATRIX.csv').write_bytes(d)
r=dict(prior=sa,current=sb,slots=summary,matrixRows=len(rows),matrixSHA=H(d),boundary='Two independently fetched terminal segments verify internal 272-row hash chains and exact sealed endpoints. W07 stage is not equivalent to publication receipt. Endpoint differences do not establish intervening event counts, source-value identity or causal transfer. Three identical epoch handles, no complete second birth at terminal; full trajectory scan needed.')
(P/'W07_TERMINAL_VERIFIED.json').write_text(json.dumps(r,indent=2)+'\n');print(json.dumps(r))
