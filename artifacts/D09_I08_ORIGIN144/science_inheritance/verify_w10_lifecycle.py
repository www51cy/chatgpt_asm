"""Verify actual two natural lifecycle boundary transitions from raw sealed segments, zero steps."""
import base64,gzip,hashlib,json
from pathlib import Path
from cloud_scan import packet,J,H,need,decode
P=Path(__file__).resolve().parent
m=json.loads((P/'W10_manifest.json').read_bytes());fs={f['sha']:f for f in m['files']}
assert H((P/'W10_manifest.json').read_bytes())=='84fb98274e2bc6cb03dd247024d358c510fc50ed48cfadaf11afa63a6cb4f853'
assert H((P/'resident_machine.js').read_bytes())=='c21372a96d111d01d169c5c4db7f62de46b9aa43527e1508687fcf2e996815f7'
unified=json.loads((P/'unified_manifest.json').read_bytes())
for k in ('d04_composition.js','d04_isa_rom.js'):assert H((P/k).read_bytes())==unified['candidate_files_sha256'][k]
assert "if(R(G.occupied_at_start_mask[0]+l,1)||get(l,'status')!==0n)continue" in (P/'d04_composition.js').read_text()
def snap(r):
    p=packet(r['state']);raw=base64.b64decode(r['state']['image']);bus=int.from_bytes(raw[64:543],'little')
    for j,x in enumerate(p):x['bornTick']=(bus>>(2665+387*j+323))&((1<<64)-1);x['nonhole']=sum(v!=3 for v in x.pop('cells'))
    return dict(u=r['index'],tick=r['tick'],slots=p,occupiedMask=(bus>>374)&((1<<243)-1))
res=[]; segments=[]; prev=None
for n in (679729,680001,694961):
    raw=(P/f'W10_{n}.jsonl.gz').read_bytes();f=fs[H(raw)];assert f['chunks']==[H(raw)] and f['size']==len(raw) and f['path'].endswith(f'{n:012d}-{n+271:012d}.jsonl.gz')
    lines=gzip.decompress(raw).splitlines(keepends=True);assert len(lines)==272
    for i,line in enumerate(lines,n):
        r=json.loads(line);assert r['index']==i and H(J(r['state']))==r['after'];packet(r['state'])
        if prev and prev[0]['index']+1==i:assert r['prev']==prev[1] and r['before']==prev[0]['after']
        if i in (680008,695060):
            assert prev and prev[0]['index']==i-1
            before,after=snap(prev[0]),snap(r);events=r['events']
            s=[e for e in events if e['op']=='SLOTS'][0]
            assert s['before']==[[x['epoch'],x['status']] for x in before['slots']] and s['after']==[[x['epoch'],x['status']] for x in after['slots']]
            res.append(dict(unit=i,tick=r['tick'],phase=r['phase'],slot=r['slot'],before=before,after=after,events=events,priorRowSHA=prev[1],rowSHA=H(line),beforeStateSHA=r['before'],afterStateSHA=r['after']))
        prev=(r,H(line))
    segments.append(dict(path=f['path'],sha256=H(raw),rows=len(lines)))
a,b=res;assert a['tick']==40000 and a['phase']==3 and a['slot']==0
x,y=a['before']['slots'],a['after']['slots'];assert x[0]['bornTick']==0 and a['tick']-x[0]['bornTick']==40000 and x[0]['status'] in (2,3) and x[2]['status']==1 and decode(x[2]['parent'])==(0,1) and decode(x[0]['child'])==(2,1)
assert y[0]['status']==y[2]['status']==0 and y[1]['epoch']==x[1]['epoch']==1 and y[1]['status']==x[1]['status']
assert y[0]['nonhole']==y[2]['nonhole']==0
x,y=b['before']['slots'],b['after']['slots'];assert b['tick']==40885 and b['slot']==1 and x[0]['status']==x[2]['status']==0 and x[1]['status']==2 and b['before']['occupiedMask']&1==0
f=next(e for e in b['events'] if e['op']=='FETCH');assert f['word'][:2]==[0,0] and f['result']=='advance' and y[0]['epoch']==x[0]['epoch']+1==2 and y[0]['status']==1 and y[0]['nonhole']==0 and decode(y[0]['parent'])==(1,1) and decode(y[1]['child'])==(0,2)
assert y[0]['bornTick']==40885
out=dict(manifest=H((P/'W10_manifest.json').read_bytes()),units=m['units'],sourceHead='da6fd106c9940499a54c9507f7427105401d085e',segments=segments,transitions=res,ageReleaseTick=a['tick'],allocationTick=b['tick'],elapsedTicks=b['tick']-a['tick'],boundary='Actual occupancy and age conditions, two exact committed transitions, not a matched counterfactual. Release and natural descendant allocation are proven; successful birth and production material delivery are not.')
(P/'W10_LIFECYCLE_VERIFIED.json').write_text(json.dumps(out,indent=2)+'\n')
print('PASS',len(segments)*272,'rows',a['unit'],b['unit'],'elapsed',out['elapsedTicks'],'released material',a['before']['slots'][2]['nonhole'])
