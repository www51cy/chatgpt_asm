"""W06 derived control-path certificate; read-only archived evidence, no machine step.
Input gzip files are exact remote science_inheritance artifacts. Frozen ROM identity
is checked against unified_manifest.json; full ROM execution is not performed.
"""
import argparse,collections,csv,gzip,hashlib,io,json
from pathlib import Path
H=lambda x:hashlib.sha256(x).hexdigest()
def gz(p):return json.loads(gzip.decompress(p.read_bytes()))
def decode(word):
    a,b,c,d=word; op=3*a+b; arg=3*c+d
    # ROM norm1 maps all READ words to code 9; op6 and op8 are unmodified.
    if op==1:return (1,0)
    assert op in (6,8)
    return op,arg
def nextpc(pc,word):
    op,arg=decode(word)
    return (pc+1+(arg if op==8 else 0))%11

def verify(p):
    sf=p/'W06_SCIENCE.json.gz'; wf=p/'W04_W06_SELFWRITE.json.gz'; ef=p/'W06_STATE_EFFECT.json.gz'
    s,w,e=map(gz,(sf,wf,ef)); u=json.loads((p/'unified_manifest.json').read_text())
    ref=json.loads((p/'W06_ACCEPTANCE.json').read_text()); rom=(p/'d04_isa_rom.js').read_bytes(); composition=(p/'d04_composition.js').read_bytes()
    assert H(rom)==u['candidate_files_sha256']['d04_isa_rom.js']=='4830fe66b82cac7220ba77bfbd22d7ffddbb71f2589a531b491d4c61e11e9143'
    assert H(composition)==u['candidate_files_sha256']['d04_composition.js']=='d4d0274d1670501e62663bab2ff8e53b5952109015df2e24773ca691f6ff6441'
    assert b"label('norm1');mov('code',9);go('norm_done')" in rom
    assert b"emit('ADD','pc','pc',1);emit('MOD','pc','pc',11)" in rom
    assert b"if(o>=7){" in rom and b"if(o===7){ld('x','a','r0');br('x','advance')}" in rom and b"emit('ADD','pc','pc','arg');emit('MOD','pc','pc',11)" in rom
    assert s['manifest']==w['manifest']==e['manifest']==ref['manifestSHA256'] and s['rawSHA']==w['rawSHA']==e['rawSHA']==ref['receipt']['rawSHA'] and s['units']==w['units']==e['units']==417792
    fs=s['postbirthFetches']; assert all(x['handle']==[1,1] for x in fs)
    byunit={x['unit']:i for i,x in enumerate(fs)}; assert len(byunit)==len(fs)
    candidates=[c for c in w['selfProgramCandidates'] if c['writeUnit']>348160]; assert len(candidates)==3
    rows=[]; witnesses=[]
    for c in candidates:
        assert c['terminal']=='fetched' and c['observedWordEqual'] and c['allFourObservedContinuity'] and not c['intervening']
        f=c['fetch']['event']; i=byunit[c['fetch']['unit']]; a,b=fs[i:i+2]; assert a['word']==c['after']==f['word'] and a['pc']==c['pc'] and f['arg']==decode(a['word'])[1] and f['result']==a['result']=='advance'
        assert b['unit']-a['unit']==17 and b['tick']-a['tick']==1 and b['pc']==nextpc(a['pc'],a['word'])
        witnesses.append(dict(writeUnit=c['writeUnit'],writeTick=c['tick'],cell=c['cell'],pc=c['pc'],before=c['before'],after=c['after'],fullDecodeBefore=decode(c['before']),fullDecodeAfter=decode(c['after']),fetchUnit=a['unit'],nextFetchUnit=b['unit'],oldWordControlProjection=nextpc(a['pc'],c['before']),newWordControlProjection=nextpc(a['pc'],a['word']),actualNextFetchedPC=b['pc']))
    assert [x['fullDecodeBefore']==x['fullDecodeAfter'] for x in witnesses]==[True,False,False]
    # Pre-change natural positive control: prior op6/arg7 really fetched PC2 next.
    i=byunit[354176]; prior=[(a,b) for a,b in zip(fs[:i],fs[1:i+1]) if 353598<=a['unit']<354142 and a['pc']==1 and decode(a['word'])==(6,7)]
    assert prior and all(a['result']=='advance' and b['pc']==2 and b['unit']-a['unit']==17 for a,b in prior)
    loops=[]
    for start,end,pattern in [(354176,354312,[1,9,10,0]),(354312,368184,[1,10,0])]:
        lo,hi=byunit[start],byunit[end]; obs=fs[lo:hi]; assert len(obs)%len(pattern)==0
        for j,x in enumerate(obs):
            assert x['pc']==pattern[j%len(pattern)] and x['result']=='advance'
            assert x['unit']==start+17*j
            if x['pc']==1:assert nextpc(1,x['word'])==pattern[1]
            rows.append([start,j,x['unit'],x['tick'],x['pc'],''.join(map(str,x['word'])),x['result']])
        rec=[x for x in e['records'] if start<=x['unit']<end]; candidates_w=[x for x in w['writes'] if start<=x['unit']<end]
        assert [x['unit'] for x in rec]==[x['unit'] for x in candidates_w]
        for a,b in zip(rec,candidates_w):assert a['write']==b['write'] and a['fetch']==b['fetch'] and a['before']==b['pre'] and a['after']==b['post']
        writes={x['unit']:x for x in rec}
        assert set(writes)=={x['unit'] for x in obs if x['word'][:2]==[0,2]}
        changed=[x for x in rec if x['write']['old']!=x['write']['value']]
        if start==354312:
            assert len(obs)==816 and len(rec)==487 and not changed
            assert all(x['target']==[1,1] and x['write']['k']==55 and not any(y['bytes'] for y in x['history']) and {y['field'] for y in x['fields']}=={'G.slot_cursor','G.work_remaining','1.pc'} for x in rec)
            assert all(x['receipt']['fee']==4096 and x['receipt']['cost']==126 for x in rec)
            assert fs[hi]['pc']==1 and fs[hi]['word']==[0,2,2,2] and fs[hi]['result']=='soft_fault'
        loops.append(dict(start=start,endExclusive=end,firstTick=obs[0]['tick'],lastTick=obs[-1]['tick'],pcPattern=pattern,cycles=len(obs)//len(pattern),fetches=len(obs),writeCount=len(rec),changedMaterialWrites=len(changed),writeCredit=sum(x['receipt']['fee']+x['receipt']['cost'] for x in rec),writeHistoryFee=sum(x['receipt']['fee'] for x in rec),writeCountsByPC=dict(collections.Counter(str(x['fetch']['pc']) for x in rec)),endFetch=fs[hi]))
    # falsify opcode-only equality and old-path predictions on actual observed successors.
    assert witnesses[2]['fullDecodeBefore'][0]==witnesses[2]['fullDecodeAfter'][0] and witnesses[2]['oldWordControlProjection']!=witnesses[2]['actualNextFetchedPC']
    assert len(rows)==824
    return dict(manifest=s['manifest'],rawSHA=s['rawSHA'],units=s['units'],sourceSHA256={x.name:H(x.read_bytes()) for x in (sf,wf,ef)},romSHA256=H(rom),compositionSHA256=H(composition),witnesses=witnesses,priorActualOp6Control=[dict(unit=a['unit'],nextUnit=b['unit'],nextPC=b['pc']) for a,b in prior],loops=loops,negativeOpcodeOnlyIdentityRejected=True,boundary='Observed next FETCH and frozen ROM local control projection; no matched counterfactual execution. Repeated fetched words do not establish invisible intermediate write identity. Only successful WRITE committed boundaries assessed; other instructions and other residents may change state. Loop is neither full-state recurrence nor productive recursive accumulation.'),rows
if __name__=='__main__':
    ap=argparse.ArgumentParser();ap.add_argument('--dir',type=Path,default=Path(__file__).resolve().parent);a=ap.parse_args(); r,rows=verify(a.dir)
    out=io.StringIO(newline=''); csv.writer(out,lineterminator='\n').writerows([['loop_start','ordinal','unit','tick','pc','word','result']]+rows); data=out.getvalue().encode(); r['csvSHA256']=H(data)
    (a.dir/'W06_CONTROL_PATH.csv.gz').write_bytes(gzip.compress(data,mtime=0)); (a.dir/'W06_CONTROL_PATH_VERIFIED.json').write_text(json.dumps(r,indent=2)+'\n'); print(json.dumps(r,indent=2))
