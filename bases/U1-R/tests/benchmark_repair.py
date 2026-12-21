"""Optional host benchmark against a checkout of pre-repair d226a16c."""
import argparse,hashlib,json,pathlib,subprocess,sys
P=pathlib.Path(__file__).resolve().parent
ROOT=P.parents[2]
SRC=pathlib.Path('bases/U1-R/src')
MICRO=pathlib.Path('artifacts/D09_I08_ORIGIN144/unified/candidate/D04_MICROPROGRAM_CONTRACT.json')
CODE="""import sys,time,statistics
sys.path.insert(0,sys.argv[1]);import u1r
from u1r import state as st, physics as ph
from random import Random
rng=Random(42)
samples=[(tuple(rng.randrange(3) for _ in range(48)),65+i) for i in range(128)]
a=[];b=[]
for _ in range(3):
 w=u1r.World.from_base(st.World('compat',(st.free(0),)*3,0,(65,)*68488))
 t=time.perf_counter()
 for i in range(100):w=u1r.advance_state(w)
 a.append(time.perf_counter()-t)
 t=time.perf_counter()
 for c,v in samples:ph.widened(c,v)
 b.append(time.perf_counter()-t)
print(__import__('json').dumps({'empty_100_steps_s':statistics.median(a),'input_128_cases_s':statistics.median(b)}))"""
def main():
    parser=argparse.ArgumentParser()
    parser.add_argument('--baseline-root',type=pathlib.Path,required=True)
    arg=parser.parse_args()
    baseline=arg.baseline_root.resolve()
    pins=dict((p,h) for h,p in (line.split() for line in (ROOT/'artifacts/U1_R_UNIFIED/SINGLE_ENGINE_SHA256SUMS').read_text().splitlines()))
    for path in [*sorted((baseline/SRC/'u1r').glob('*.py')),baseline/MICRO]:
        rel=str(path.relative_to(baseline))
        if hashlib.sha256(path.read_bytes()).hexdigest()!=pins[rel]:raise ValueError('baseline source identity: '+rel)
    if len(list((baseline/SRC/'u1r').glob('*.py')))!=7:raise ValueError('baseline module count')
    def execute(root):
        return json.loads(subprocess.check_output([sys.executable,'-I','-c',CODE,str(root/SRC)]))
    before=execute(baseline);after=execute(ROOT)
    print(json.dumps({'before':before,'after':after,'ratio':{k:before[k]/after[k] for k in before},
       'scope':'Median of three runs on same host, 100 synthetic empty-world steps with 68488-symbol tape; 128 fixed mixed input cases; no natural run. Host times not physical credit.'},indent=2))
if __name__=='__main__':main()
