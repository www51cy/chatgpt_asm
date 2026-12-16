"""One bounded cut/recover/publish phase per invocation; all copies independent."""
import sys, subprocess, json, shutil
from pathlib import Path
import reclaim_boundary as c
import pack16 as p
repo,packs,base=map(lambda x:Path(x).resolve(),sys.argv[1:4]);base.mkdir(exist_ok=True)
prog=Path(__file__).with_name('reclaim_boundary.py');arm,phase=sys.argv[4:6];home=base/arm

def call(home,op,*args,ok=True):
    z=subprocess.run([sys.executable,str(prog),op,str(repo),str(home),*args],capture_output=True,text=True)
    if ok:
        assert z.returncode==0,z.stderr
        return json.loads(z.stdout)
    assert z.returncode!=0,z.stdout
    return {'returncode':z.returncode,'error':z.stderr.splitlines()[-1]}

def dump(name,obj):
    p.durable(base/name,json.dumps(obj,indent=2).encode()+b'\n');print(name,json.dumps(obj,separators=(',',':')),flush=True)

def cut(where):
    z=subprocess.run([sys.executable,str(prog),'publish',str(repo),str(home),where],capture_output=True,text=True)
    assert z.returncode==-9,(z.returncode,z.stdout,z.stderr)
    stage=(home/'packs'/c.STAGE).exists();final=(home/'packs'/c.LAST).exists();committed=c.marker(home/'packs');loose=len(c.loose_inventory(home/'writer'))
    expect={'stage':(False,304,True,False),'pack':(False,304,False,True),'commit':(True,304,False,True),'half':(True,152,False,True)}[where]
    assert (committed,loose,stage,final)==expect
    assert not list((home/'writer').glob('m3-active-*')) and p.filehash(home/'authority/ledger.db')==p.DB
    dump(arm+'_'+where+'_cut.json',dict(kill_returncode=-9,stage=stage,group=final,committed=committed,loose=loose,ledger=p.DB,new_machine_advances=0))

def negative(home):
    neg=base/(arm+'_neg');shutil.copytree(home,neg);w=neg/'writer';out=neg/'packs';target=out/c.LAST;results={}
    target.rename(out/'retained.pack');results['committed_group_missing_with_all_loose']=call(neg,'recover',ok=False);(out/'retained.pack').rename(target)
    n=next(iter(sorted(c.NAMES)));q=w/n;orig=q.read_bytes();q.write_bytes(bytes([orig[0]^1])+orig[1:]);results['duplicate_conflict']=call(neg,'recover',ok=False);q.write_bytes(orig)
    mp=out/c.MARK;raw=mp.read_bytes();mp.write_bytes(raw+b' ');results['marker_tamper']=call(neg,'recover',ok=False);mp.write_bytes(raw)
    assert p.filehash(neg/'authority/ledger.db')==p.DB;dump(arm+'_negative.json',results)

if phase=='prepare':c.prepare(repo,packs,home)
elif phase.startswith('cut-'):cut(phase[4:])
elif phase=='negative':negative(home)
else:
    r=call(home,phase);dump(arm+'_'+phase+'.json',r)
    if phase in ('publish','final'):
        assert r['after']['committed'] and r['after']['loose']==0 and r['after']['leases']==8
        assert p.filehash(home/'packs'/c.LAST)==c.LAST_SHA and p.filehash(home/'authority/ledger.db')==p.DB
