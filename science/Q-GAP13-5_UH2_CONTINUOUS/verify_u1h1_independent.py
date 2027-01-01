#!/usr/bin/env python3
"""D static ledger audit, no machine import, replay or native transitions."""
import gzip, hashlib,json, subprocess, sys
from pathlib import Path
ROOT=Path(__file__).resolve().parents[2]
A=ROOT/'artifacts/U1H1_HISTORICAL_EFFECTIVE_MECHANISM_ORIGIN_AND_ACCUMULATION_LOSS'
CODE=A/'u1h1_forensics_checker.py'
assert hashlib.sha256(CODE.read_bytes()).hexdigest()=='c1544a881adbacd7f0060311f201aa9b0ff5359d889238f22a02d5c73e7189fb'
raw=subprocess.check_output([sys.executable,'-I',str(CODE)])
assert raw==(A/'u1h1_result.json').read_bytes()
p=json.loads(raw); assert p['evidence_pins']['ok']
rows={v:[json.loads(l) for l in gzip.open(ROOT/f'artifacts/U1_R_{v}/world.jsonl.gz','rt')] for v in ('G0','G1')}
def base(r,v):return r['image']['base']['rows'] if v=='G1' else r['image']['rows']
def identity_window(v,start,end):
    rs=rows[v][start:end+1]
    assert len({(r['segment'],r['source_boundary'],r['profile']) for r in rs})==1
    assert all(x['after']==y['before'] and y['tick']==x['tick']+1 for x,y in zip(rs,rs[1:]))
    return len(rs)-1
a={};b={}
for v in ('G0','G1'):
    rs=rows[v]
    a[v]={'continuous_edges':identity_window(v,296,303),'word_pre_4449':rs[296]['pre_rel'][0][9:13],
        'word_after_4449':base(rs[296],v)[0][9:13],'word_pre_4450':rs[297]['pre_rel'][0][9:13],
        'source_writes':[x for x in rs[296]['accepted'] if x['actor']==0 and x['address']==36 and x['kind']=='WRITE'],
        'set0_reads_writes':[x for x in rs[297]['accepted'] if x['kind']=='SET0' and x['actor']==0],
        'halt':[x for x in rs[297]['accepted'] if x['kind']=='HALT' and x['actor']==0],
        'p0_by_tick':[[r['tick'],base(r,v)[0][2]] for r in rs[297:304]],
        'offered_after_halt':[len(r['offered']) for r in rs[298:304]],
        'accepted_after_halt':[len(r['accepted']) for r in rs[298:304]],
        'firstfill_4450':rs[297]['firstfill'],'child_material_4450':base(rs[297],v)[2][9:11]}
    assert all(q==17 for _,q in a[v]['p0_by_tick'])
    assert not any(a[v]['accepted_after_halt'])
    assert all([[0,9],1] in x['reads'] for x in a[v]['set0_reads_writes'])
    b[v]={'continuous_edges':identity_window(v,240,247),'register_and_material_by_tick':[[r['tick'],base(r,v)[0][4],base(r,v)[1][9]] for r in rs[240:248]],
          'firstfill_355':rs[242]['firstfill']}
    assert b[v]['firstfill_355']==[[1,0,2]]
r=rows['G1']
a['G1']['H_P0_after_halt']=[[x['tick'],x['image']['history'][0][2]] for x in r[297:304]]
b['G1']['history_and_activation']=[]
for x in r[242:248]:
    b['G1']['history_and_activation'].append({'tick':x['tick'],'H_child':x['image']['history'][1][9],
       'base_child':base(x,'G1')[1][9],'delta_child':[z for z in x['delta'] if z[0]==[1,9]],
       'activation56':[z for z in x['activation'] if z[:2]==[0,56]],
       'accepted56':[{k:z[k] for k in ('reads','writes')} for z in x['accepted'] if z['actor']==0 and z['address']==56]})
x=b['G1']['history_and_activation'][2]
assert x['tick']==357 and x['activation56']==[[0,56,[[[1,9],2,1]],True]]
assert x['accepted56'][0]['writes']==[[[1,9],1]]
assert b['G1']['history_and_activation'][1]['H_child']==2
assert b['G1']['register_and_material_by_tick'][2]==[355,1,2]
assert b['G0']['register_and_material_by_tick']==b['G1']['register_and_material_by_tick']
res=json.loads((ROOT/'artifacts/U1_R_G1/result.json').read_text())
w=[w for w in res['witnesses'] if w['profile']=='compat' and w['tick']==356 and w['field']==[0,4]]
assert len(w)==1 and w[0]['actual']==1 and w[0]['reverted']==2
assert a['G0']['firstfill_4450']!=a['G1']['firstfill_4450']
print(json.dumps({'reviewed_commit':'13c85aad4653061a88ca815ee1a0575e00076331','published_bytes_equal':True,'pins':len(p['evidence_pins']['files']),
 'A':a,'B':b,'B_existing_witness_356':w,'native_calls':0,
 'scope':'Static exact archived windows; no new matched intervention; activation/target same-value write not independent productive old-value reuse; no future beyond-window extinction claim'},ensure_ascii=False,indent=2,sort_keys=True))
