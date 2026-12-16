"""Reproduce two actual process-kill installation boundaries in a new directory."""
import sys,subprocess,json
from pathlib import Path
base,repo,packs=map(Path,sys.argv[1:]);base.mkdir();src=repo/'run';prog=Path(__file__).with_name('packed_authority.py');results={}
for cut in ('before','after'):
    d=base/cut;r=subprocess.run([sys.executable,str(prog),'install',str(src),str(packs),str(d),cut]);assert r.returncode==-9
    published=d.exists();staged=d.with_name(d.name+'.stage').exists();assert (published,staged)==((False,True) if cut=='before' else (True,False))
    target=d if published else d.with_name(d.name+'.stage');v=subprocess.run([sys.executable,str(prog),'verify',str(repo),str(src),str(target),'short'],capture_output=True,text=True)
    assert (v.returncode==0)==published
    direct=None
    if not published:
        probe="from pathlib import Path;import sys,packed_authority as b;m,c=b.configure(Path(sys.argv[1]));c(Path(sys.argv[2]))"
        dcheck=subprocess.run([sys.executable,'-c',probe,str(repo),str(target)],cwd=prog.parent,capture_output=True,text=True)
        assert dcheck.returncode!=0 and 'ValueError: not published' in dcheck.stderr
        direct=dict(returncode=dcheck.returncode,stderr=dcheck.stderr)
    results[cut]=dict(direct_constructor=direct,kill_returncode=r.returncode,published=published,stage_exists=staged,verify_returncode=v.returncode,verification=json.loads(v.stdout) if published else v.stderr)
print(json.dumps(results,indent=2))
