"""Fresh-directory synthetic regression. The injected cuts are not CLI flags."""
from i08 import *
import resource,time,sqlite3
from unittest.mock import patch
from types import SimpleNamespace
from d04_version_edges import unpack,observe
assert __debug__
EPOCH='D09delivery4'
def execute(folder,run,op,i=0,cut=None):
    s=System(folder,run,EPOCH,op=='configure')
    try: return s.act(op,i,cut)
    finally: s.close()

def run_arm(base,run):
    started=time.monotonic()
    folder=base/run
    w=folder/'writer'
    log=[]
    def call(op,i=0,want=None):
        r=execute(folder,run,op,i)
        if want: assert r['status']==want,(op,i,r)
        log.append([op,i,r['status'],*[r['token'][k] for k in ['u','a','v']]])
        return r
    def reject(op,i,msg):
        try: call(op,i)
        except Exception as e:
            assert msg in str(e),(op,e)
            log.append([op,i,'REJECT',msg])
        else: raise AssertionError(op)
    def kill(op,i,when):
        p=subprocess.run([sys.executable,__file__,'cut',folder,run,op,str(i),when])
        assert p.returncode==-9,p.returncode
        log.append([op,i,'SIGKILL',when])
    call('configure',want='READY')
    try: System(folder,run,'wrongEpoch')
    except ValueError as e: assert 'epoch' in str(e)
    else: raise AssertionError()
    reject('advance',2,'sequence')
    with patch('i08.os.statvfs',return_value=SimpleNamespace(f_bavail=0,f_frsize=4096,f_favail=0)):
        call('recover',want='RESOURCE_LIMIT')
        reject('advance',1,'RESOURCE_LIMIT')
    assert not list((w/'units').iterdir())
    for i in range(1,8):
        call('advance',i,'PENDING_CONFIRM')
        if i==3:
            call('recover',want='PENDING_CONFIRM')
            reject('advance',i,'PENDING_CONFIRM')
            kill('confirmUnit',i,'before')
            assert call('recover',want='PENDING_CONFIRM')['token']['u']==2
            kill('confirmUnit',i,'after')
            assert call('recover',want='OBSERVATION_INCOMPLETE')['token']['u']==3
        a=call('confirmUnit',i,'OBSERVATION_INCOMPLETE')
        if i==3:
            assert call('confirmUnit',i)==a
            reject('advance',4,'OBSERVATION_INCOMPLETE')
            p=w/'obs'/name(i)
            b=p.read_bytes()
            p.write_bytes(b+b' ')
            reject('observe',i,'issued identity')
            p.unlink();put(p,b)
            kill('observe',i,'after')
        ack=call('observe',i,'READY' if i<7 else 'BUDGET_END')
        assert ack['receipt']['binding'][1]==a['token']['unit']
        if i==3: assert call('observe',i)==ack
        if i in (4,7):
            call('packSegment',i)
            reject('reclaim',i,'unconfirmed archive')
            call('confirmArchive',i)
            call('reclaim',i)
            call('reclaim',i)
            assert not list((w/'units').glob('*.unit'))
        if i==4:
            p=w/'obs'/name(1)
            p.rename(base/'held')
            call('recover',want='OBSERVATION_INCOMPLETE')
            reject('advance',5,'OBSERVATION_INCOMPLETE')
            (base/'held').rename(p)
            p=next((w/'segments').glob('*.gz'))
            data=p.read_bytes();p.write_bytes(data[:-5])
            reject('advance',5,'end-of-stream')
            p.unlink();put(p,data)
            assert not (w/'units'/name(5)).exists()
            call('recover',want='READY')
    final=call('finish',want='BUDGET_END')
    reject('advance',8,'index')
    # No comparison oracle is supplied to the writer.
    root=(w/'root').read_bytes()
    rows=[call('receipt',i)['row'] for i in range(1,8)]
    archive=root+b'\n'+b''.join(J(x)+b'\n' for x in rows)
    assert archive==gzip.decompress((D3/(run+'.jsonl.gz')).read_bytes())
    units=[]
    for i,x in enumerate(rows,1):
        side=(w/'obs'/name(i)).read_bytes()
        assert side==gzip.decompress((D3/f'{run}-{i}.gz').read_bytes())
        units.append(dict(index=i,unit=H(J(x)+b'\n'),observation=H(side),state=x['after'],**x['receipt']))
    head=dict(index=7,digest=final['token']['unit'],state=rows[-1]['after'])
    versions=observe(json.loads(root),rows,head,lambda x:None)
    matrix=unpack(rows[-1]['state'])[0][2]
    assert len(matrix)==92 and matrix[80]==int(run=='d3-cf')
    # Conflict injection on a retained alternate copy after normal budget completion.
    put(w/'alternate'/name(1),(w/'obs'/name(1)).read_bytes()+b' ')
    call('conflict',1,'CONFLICT')
    call('recover',want='CONFLICT')
    assert call('observe',1,'CONFLICT')['receipt']['status']=='OK'
    reject('finish',0,'incomplete')
    db=(folder/'authority/ledger.db').read_bytes()
    (base/(run+'.db.gz')).write_bytes(gzip.compress(db,mtime=0))
    conn=sqlite3.connect(':memory:');conn.deserialize(db)
    q=conn.execute
    assert q('pragma integrity_check').fetchone()==('ok',)
    assert q('select u,a,rev from runs').fetchone()==(7,7,17)
    assert q('select count(*) from requests').fetchone()==(17,)
    assert q('select count(*) from conflicts').fetchone()==(1,)
    assert q('select count(*) from obs').fetchone()==(7,)
    return dict(run=run,log=log,units=units,archive=H(archive),versions=versions,matrix=matrix,
        finished=final,db=H(db),authorityBytes=len(db),writerBytes=sum(p.stat().st_size for p in w.rglob('*') if p.is_file()),
        seconds=round(time.monotonic()-started,3))
def main(dest):
    dest.mkdir(mode=0o700)
    try: config('D04-origin-200-v1')
    except ValueError: pass
    else: raise AssertionError()
    results={'scope':'SYNTHETIC_ONLY','spec':SPEC,'naturalRejected':True,'arms':[]}
    for cmd,ref in [(['node','recheck_system_revision.js'],'rechecked_system_revision.json'),
                    ([sys.executable,'recheck_observation.py'],'rechecked_observation.json')]:
        got=json.loads(subprocess.check_output(cmd,cwd=REPO/'design'))
        assert got==json.loads((REPO/'design'/ref).read_bytes())
        results[ref]=got
    for run in ['d3-sham','d3-cf']:
        arm=run_arm(dest,run)
        results['arms'].append(arm)
        print(run,arm['seconds'],arm['finished'],flush=True)
    assert [i for i,(x,y) in enumerate(zip(*(a['matrix'] for a in results['arms']))) if x!=y]==[80]
    results['maxRSSKiB']=[resource.getrusage(i).ru_maxrss for i in (0,-1)]
    (dest/'result.json').write_text(json.dumps(results,indent=2)+'\n')
if __name__=='__main__':
    if sys.argv[1]=='cut': execute(Path(sys.argv[2]),*sys.argv[3:5],int(sys.argv[5]),sys.argv[6])
    else: main(Path(sys.argv[1]).resolve())
