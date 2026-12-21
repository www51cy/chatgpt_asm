"""Cold canonical U1-R import, production dependency closure, archived replay."""
if not __debug__:raise RuntimeError('acceptance requires enabled assertions; do not use -O')
import gzip, hashlib, importlib, json, pathlib, subprocess, sys, shutil, tempfile
P=pathlib.Path(__file__).resolve().parent
ROOT=P.parents[2]
SRC=P.parent/'src'
sys.path.insert(0,str(SRC))
import u1r
from u1r import state as st

def enc(x):return st.enc(x)
def sha(x):return hashlib.sha256(x).hexdigest()

def active_modules():
    return {n for n in sys.modules if n in ('u1r','world','g0a','g1','relations') or n.startswith(('u1r.','g0a.','g1.'))}

def run():
    expected={'u1r','u1r.state','u1r.physics','u1r.resources','u1r.relations','u1r.transition','u1r.observe'}
    assert active_modules()==expected,active_modules()
    for n in expected:
        p=pathlib.Path(sys.modules[n].__file__).resolve()
        assert p.is_relative_to(SRC/'u1r'),p
    assert u1r.World.__module__=='u1r.state'
    assert u1r.step.__module__=='u1r'
    assert u1r.advance_state.__module__=='u1r'
    assert not (SRC/'u1r.py').exists()
    # Real complete checkpoints and original event payload: no legacy imports.
    folder=ROOT/'artifacts/U1_R_G1'
    raw=(folder/'world.jsonl.gz').read_bytes()
    pins=dict((p,h) for h,p in (line.split() for line in (folder/'SHA256SUMS').read_text().splitlines()))
    assert sha(raw)==pins['artifacts/U1_R_G1/world.jsonl.gz']
    plain=gzip.decompress(raw)
    assert sha(plain)==pins['artifacts/U1_R_G1/world.jsonl']
    rows=[json.loads(l) for l in plain.splitlines()]
    assert len(rows)==320
    windows=0; ticks=0; restores=0
    for i in range(0,len(rows),8):
        group=rows[i:i+8];first=group[0]
        assert all((r['segment'],r['profile'],r['source_boundary'])==(first['segment'],first['profile'],first['source_boundary']) for r in group)
        base=u1r.BaseWorld(first['profile'],tuple(map(tuple,first['history'])),first['tick'],tuple(r['token'] for r in group))
        w=u1r.World.from_base(base)
        assert w.digest()==first['before']
        windows+=1
        for r in group:
            assert w.digest()==r['before']
            after,e=u1r.step(w)
            assert enc(e)==enc({k:r[k] for k in e})
            assert set(r)-set(e)=={'segment','source_boundary','original_admit','history_reset','prior_write_interventions'}
            assert after.digest()==r['after']
            assert u1r.World.restore(after.checkpoint())==after
            assert u1r.advance_state(w)==after
            w=after
            ticks+=1; restores+=1
        try:u1r.step(w)
        except EOFError:pass
        else:raise AssertionError('EOF not rejected')
    assert active_modules()==expected,active_modules()
    if sys.argv[1:]==['--canonical-only']:
        print(json.dumps({'windows':windows,'ticks':ticks,'restore':restores,'modules':sorted(active_modules())},sort_keys=True))
        return
    # Physically isolate the canonical source and its pinned dependency.
    # No R0/R1, G0 world.py, G0A or G1 source is installed in this root.
    with tempfile.TemporaryDirectory(prefix='u1r-canonical-') as tmp:
        isolated=pathlib.Path(tmp)
        for original in sorted((SRC/'u1r').glob('*.py'))+[P/'verify_single_engine.py',folder/'world.jsonl.gz',folder/'SHA256SUMS',ROOT/'artifacts/D09_I08_ORIGIN144/unified/candidate/D04_MICROPROGRAM_CONTRACT.json']:
            dst=isolated/original.relative_to(ROOT)
            dst.parent.mkdir(parents=True,exist_ok=True)
            shutil.copyfile(original,dst)
        assert not any((isolated/path).exists() for path in ('bases/U1-R/R0','bases/U1-R/R1','bases/U1-R/src/world.py','bases/U1-R/src/g0a','bases/U1-R/src/g1'))
        isolated_result=json.loads(subprocess.check_output([sys.executable,'-I',str(isolated/P.relative_to(ROOT)/'verify_single_engine.py'),'--canonical-only']))
        assert isolated_result=={'windows':windows,'ticks':ticks,'restore':restores,'modules':sorted(expected)}
    # Historical ports available only on explicit import; verify identity, not merely equality.
    import g0a,g1
    aliases=0
    for name in ('state','physics','relations','resources','transition','observe'):
        assert importlib.import_module('g0a.'+name) is importlib.import_module('u1r.'+name)
        aliases+=1
    assert g1.World is u1r.World and g1.transition is u1r.step and g1.advance_state is u1r.advance_state
    assert g0a.World is u1r.BaseWorld
    assert g0a.derive is u1r.relations.derive and g0a.compose is u1r.relations.compose
    # In a second cold process, the unchanged prior G0/G1 and causal verifier
    # must reproduce its entire archived result byte-for-byte, not a subset.
    previous=(ROOT/'artifacts/U1_R_UNIFIED/result.json').read_bytes()
    result=subprocess.check_output([sys.executable,'-I',str(P/'verify_unified.py')])
    assert result==previous
    report={'status':'BOUNDED_SINGLE_ENGINE_PASS','input_commit':'e2de1d6ca7f308988f61663782810b0b135d5e3a',
      'current_entry':'u1r.step','canonical_modules':sorted(expected),'legacy_imports_during_canonical_replay':[],
      'legacy_module_identity_aliases':aliases,'legacy_g1_api_identity':3,'legacy_g0_api_identity':3,
      'isolated_without_legacy_source':isolated_result,'cold_current_windows':windows,'cold_current_exact_ticks':ticks,'cold_current_restore_ticks':restores,
      'prior_regression_result_byte_identical':True,'prior_regression_result_sha256':sha(result),
      'prior_regression_counts':json.loads(result)['counts'],
      'boundary':'Same physical law and checkpoint schema; archived engineering replay, no new natural trajectory or scientific stage.',
      'canonical_source_sha256':{str(path.relative_to(ROOT)):sha(path.read_bytes()) for path in sorted((SRC/'u1r').glob('*.py'))}}
    print(json.dumps(report,indent=2,sort_keys=True))
if __name__=='__main__':run()
