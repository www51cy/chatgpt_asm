"""Reproduce the confirmed public-interface defects without natural computation."""
import collections,copy,json,os,pathlib,shutil,subprocess,sys,tempfile
from dataclasses import replace
if not __debug__:raise RuntimeError('acceptance requires enabled assertions')
P=pathlib.Path(__file__).resolve().parent
ROOT=P.parents[2]
SRC=P.parent/'src'
sys.path.insert(0,str(SRC))
import u1r
from u1r import continuity as co,state as st,relations as rel,transition as tr,physics as ph
from u1r.observe import observe_history

def reject(fn):
    try:fn()
    except ValueError:return
    raise AssertionError('missing ValueError')

def run():
    counts=collections.Counter()
    r=list(st.free(1));r[st.S]=2;r[st.M:st.BORN]=[0]*92;r[st.M+48:st.M+52]=[0,1,0,0]
    b=st.World('compat',(tuple(r),st.free(0),st.free(0)),0,(st.ABSENT,))
    X,*_,offered,_cost=tr.prepare(b)
    a=next(x for x in offered if x.actor==0 and x.address==48)
    assert rel.compose(X,[a],0,base=b)[1]==(a,)
    bads=[replace(a,actor=False),replace(a,actor=0.0),replace(a,address=48.0),
          replace(a,word=tuple(bool(v) for v in a.word)),replace(a,word=list(a.word)),
          replace(a,reads=(((False,st.S),2),)+a.reads[1:]),replace(a,writes=((a.writes[0][0],False),))]
    for bad in bads:
        reject(lambda:rel.compose(X,[bad],0,base=b));counts['noncanonical_relation_rejected']+=1
    badrows=st.patch(X,{(0,st.R0):1})
    fake=list(X[0]);fake[st.R0]=False;fake=(tuple(fake),*X[1:])
    for args in [(X,[],False),(X,[],0.0),(fake,[],0),(badrows,[],0),(X,None,0),(X,[a,a],0)]:
        reject(lambda:rel.compose(*args,base=b));counts['invalid_composition_boundary_rejected']+=1

    for wrong in (None,(),{},object()):
        reject(lambda:u1r.World.from_base(wrong));counts['invalid_base_factory_rejected']+=1
    w=u1r.World.from_base(b);law=co.physics_id();pin=w.digest()
    end,recs,events,head=co.generate(w,pin,law,1)
    rec=recs[0]
    # Changing a relation observation dictionary cannot mutate other projections
    # or the original physical relation in Trace.
    after,*trace=tr.evolve_history(w)
    e=observe_history(w,after,trace)
    original=copy.deepcopy(e)
    e['offered'][0]['actor']='changed'
    assert observe_history(w,after,trace)==original
    assert e['activated']==original['activated'] and e['accepted']==original['accepted']
    counts['observation_independent_projection']+=1
    extended=[rec,{**rec,'previous':head,'tick':1,'cursor':1,'before':rec['after']}]
    for f in [lambda:co.generate(None,pin,law,1),lambda:co.generate(w,pin,law,True),
              lambda:co.replay(w,pin,law,None,head),lambda:co.replay(w,pin,law,extended,head),
              lambda:co.replay(w,pin,law,[rec],None),lambda:co.replay(w,pin,law,[{'junk':1}],head)]:
        reject(f);counts['bad_replay_input_rejected']+=1
    at_max=u1r.World.from_base(replace(b,tick=2**64-1))
    reject(lambda:co.generate(at_max,at_max.digest(),law,1));counts['overflow_replay_rejected']+=1
    with tempfile.TemporaryDirectory() as td:
        folder=pathlib.Path(td);path=folder/'receipt'
        for invalid in [None,[],{'junk':1},{**rec,'tick':True},{**rec,'cursor':-1},
                          {**rec,'event':'g'*64},{**rec,'extra':0},{**rec,'schema':1}]:
            reject(lambda:co.publish(path,invalid));assert not path.exists();counts['invalid_publish_rejected']+=1
            path.write_bytes(st.enc(invalid));reject(lambda:co.read(path));path.unlink();counts['invalid_read_rejected']+=1
        for data in [b'\xff',b'{}',st.enc(rec)+b'\n',b'x'*2049]:
            path.write_bytes(data);reject(lambda:co.read(path));path.unlink();counts['invalid_raw_receipt_rejected']+=1
        co.publish(path,rec);co.publish(path,rec);assert co.read(path)==rec
        assert co.replay(w,pin,law,[co.read(path)],head)==end
        assert len(list(folder.iterdir()))==1
        counts['durable_valid_roundtrip']+=1
        for kind in ('symlink','fifo','directory'):
            bad=folder/kind
            if kind=='symlink':bad.symlink_to(path)
            elif kind=='fifo':os.mkfifo(bad)
            else:bad.mkdir()
            reject(lambda:co.read(bad));reject(lambda:co.publish(bad,rec));counts['nonregular_read_publish_rejected']+=2
        assert not list(folder.glob('.receipt-*'))
    # Isolate real source bytes, then change source on disk AFTER import.
    for target in ('transition.py','continuity.py'):
        with tempfile.TemporaryDirectory() as td:
            root=pathlib.Path(td)
            for path in [*sorted((SRC/'u1r').glob('*.py')),ph.MICRO,ph.SHA_MICRO]:
                to=root/path.relative_to(ROOT);to.parent.mkdir(parents=True,exist_ok=True);shutil.copyfile(path,to)
            code=f"""import sys,pathlib
sys.path.insert(0,{str(root/SRC.relative_to(ROOT))!r})
from u1r import continuity as c
p=pathlib.Path(c.__file__).parent/{target!r}
old=c.physics_id();p.write_bytes(p.read_bytes()+b'\\n')
try:c.physics_id()
except ValueError:pass
else:raise AssertionError('changed disk source accepted')
"""
            subprocess.run([sys.executable,'-I','-c',code],check=True)
            counts['after_import_source_change_rejected']+=1
    print(json.dumps({'status':'BOUNDED_BOUNDARY_AUDIT_PASS','input_commit':'714baf1cd377062919e4a210046cf117dbf9c347','checks':dict(counts),'law':law,
        'boundary':'Trusted process and local single-writer fixture; not runtime attestation or natural-run authorization.'},sort_keys=True,indent=2))
if __name__=='__main__':run()
