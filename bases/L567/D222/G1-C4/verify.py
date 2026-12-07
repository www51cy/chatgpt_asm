import json,tempfile,csv
from pathlib import Path
from run_l567 import *
(R/'results').mkdir(parents=True,exist_ok=True)
verify_base(); f=json.loads((R/'fixtures/worlds.json').read_text());summary=[]
for w in f['worlds']:
    assert sha(w['tape'].encode())==w['sha']
    a,ap=replay(w['tape']); b,bp=replay(w['tape'],'reference')
    # Historical prefix hash uses ASCII default; all snapshot data are numeric.
    assert canonical(result(a,ap))==canonical(result(b,bp))==canonical(w['expected']),w['id']
    with tempfile.TemporaryDirectory() as tmp:
        out=Path(tmp)/'observed'; c,cp=write_run(w['tape'],'candidate',out)
        assert canonical(result(c,cp))==canonical(result(a,ap))
        with (out/'memory.csv').open(encoding='utf-8-sig',newline='') as s:
            n=sum(1 for r in csv.DictReader(s))
        m=json.loads((out/'manifest.json').read_text());assert all(sha((out/k).read_bytes())==h for k,h in m['files'].items())
    summary.append(dict(id=w['id'],ticks=a._next_tick,births=sum(e[0]=='BIRTH' for e in a.events),matrix_rows=n,dual_formula=True,historical=True,observer=True))
    print(summary[-1],flush=True)
(R/'results/verification.json').write_bytes(canonical(summary));print('PASS',len(summary))
