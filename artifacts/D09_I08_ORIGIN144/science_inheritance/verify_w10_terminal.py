"""Read-only W08/W09 terminal segment and matrix verification. Does not certify full history publication."""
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
a,x,sa=terminal('W09');b,y,sb=terminal('W10')
assert H((P/'W09_manifest.json').read_bytes())==b['previous'] and a['anchor']==b['proof']['seal']['prev']
rows=[];summary=[]
for q,r in zip(x,y):
    same=q['epoch']==r['epoch'] and q['status']!=0 and r['status']!=0
    summary.append(dict(slot=q['slot'],prior={k:v for k,v in q.items() if k!='cells'},current={k:v for k,v in r.items() if k!='cells'},sameResident=same,priorNonhole=sum(v!=3 for v in q['cells']),currentNonhole=sum(v!=3 for v in r['cells']),changedCells=sum(v!=w for v,w in zip(q['cells'],r['cells']))))
    rows.extend([[q['slot'],q['epoch'],r['epoch'],i,v,w,same] for i,(v,w) in enumerate(zip(q['cells'],r['cells']))])
out=io.StringIO(newline='');csv.writer(out,lineterminator='\n').writerows([['slot','prior_epoch','current_epoch','cell','W09','W10','same_resident']]+rows)
d=out.getvalue().encode();(P/'W10_TERMINAL_MATRIX.csv').write_bytes(d)
r=dict(prior=sa,current=sb,slots=summary,matrixRows=len(rows),matrixSHA=H(d),boundary='Slot comparison is not resident identity if released or epoch changed; endpoint alone does not prove chronological event or cause.')
(P/'W10_TERMINAL_VERIFIED.json').write_text(json.dumps(r,indent=2)+'\n');print(json.dumps(r))
