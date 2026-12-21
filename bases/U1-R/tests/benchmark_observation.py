"""Optional reproducible host benchmark on pinned historical observations."""
import argparse,gzip,hashlib,json,pathlib,statistics,subprocess,sys,time
P=pathlib.Path(__file__).resolve().parent
ROOT=P.parents[2]
SRC=pathlib.Path('bases/U1-R/src')
ARCHIVE=ROOT/'artifacts/U1_R_G1/world.jsonl.gz'
def worker(root,archive):
    sys.path.insert(0,str(root/SRC))
    import u1r
    from u1r.transition import evolve_history
    from u1r.observe import observe_history
    rows=[json.loads(line) for line in gzip.decompress(archive.read_bytes()).splitlines()]
    probes=[]
    for i in range(0,len(rows),8):
        g=rows[i:i+8];a=g[0]
        w=u1r.World.from_base(u1r.BaseWorld(a['profile'],tuple(map(tuple,a['history'])),a['tick'],tuple(r['token'] for r in g)))
        for _ in g:
            after,*trace=evolve_history(w);probes.append((w,after,trace));w=after
    assert len(probes)==320
    samples=[]
    for _ in range(5):
        t=time.perf_counter()
        for i in range(12):
            for w,a,tr in probes:observe_history(w,a,tr,compact=True)
        samples.append(time.perf_counter()-t)
    return {'observations_per_sample':len(probes)*12,'median_s':statistics.median(samples),'samples_s':samples}
def main():
    if len(sys.argv)==4 and sys.argv[1]=='--worker':
        print(json.dumps(worker(pathlib.Path(sys.argv[2]),pathlib.Path(sys.argv[3]))));return
    p=argparse.ArgumentParser();p.add_argument('--baseline-root',type=pathlib.Path,required=True);a=p.parse_args()
    base=a.baseline_root.resolve()
    pins=json.loads((ROOT/'artifacts/U1_R_UNIFIED/cleanup_regression.json').read_text())['regression']['canonical_source_sha256']
    assert len(pins)==8
    for rel,sha in pins.items():
        if hashlib.sha256((base/rel).read_bytes()).hexdigest()!=sha:raise ValueError('baseline source identity: '+rel)
    def execute(root):
        return json.loads(subprocess.check_output([sys.executable,'-I',str(P/'benchmark_observation.py'),'--worker',str(root),str(ARCHIVE)]))
    old=execute(base);new=execute(ROOT)
    print(json.dumps({'input_commit':'714baf1cd377062919e4a210046cf117dbf9c347','before':old,'after':new,
        'speedup':old['median_s']/new['median_s'],'scope':'Five host timing samples, each 3840 compact observations of precomputed 320 archived transitions; excludes physical computation and is not physical credit.'},indent=2,sort_keys=True))
if __name__=='__main__':main()
