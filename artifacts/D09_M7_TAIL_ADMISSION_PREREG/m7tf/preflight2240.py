"""Read-only preflight for the actual interrupted 2240 scene, not run authorization."""
import hashlib,json,resource,shutil,sqlite3,sys,tempfile
from pathlib import Path
H=lambda b:hashlib.sha256(b).hexdigest()
INV='0e9538808be0239ab5db150d944aa39162cb343cea3b1e973da3fda4288dbf4d'
DB='eac170968250cd1f63e721b80dc5235000493d26e00441e94e673ebfe216dd53'
ROOT_DB='ceeae690172d8006eaa3fa2553769b9686e4606a9b127a966848bc46fb88feee'
REF='6ed7b9bd2c6079bac85e0bedbf816951b1a81171b6d064a15879e1d7139bedde'
RESIDUE='m3-active-nzmsa1ji'

def need(b,s):
    if not b:raise ValueError(s)
def inv(p):return {str(f.relative_to(p)):H(f.read_bytes()) for f in p.rglob('*') if f.is_file()}
def dirs(p):return sorted(str(f.relative_to(p)) for f in p.rglob('*') if f.is_dir())
def main(root,source,evidence):
    raw=(evidence/'inventory.json').read_bytes();need(H(raw)==INV,'inventory identity');idx=json.loads(raw)
    need(len(idx['files'])==2359 and inv(source)==idx['files'] and dirs(source)==idx['dirs'],'exact source')
    need(idx['files']['integrated/authority/ledger.db']==DB and idx['source']['integrated/authority/ledger.db']==ROOT_DB,'DB identity')
    need(H((source/'tail-reference-132.json').read_bytes())==REF,'original reference');ref=json.loads((source/'tail-reference-132.json').read_bytes())
    need(shutil.disk_usage(root).free>=12*1024**3 and resource.getrlimit(resource.RLIMIT_NOFILE)[1]>=512,'resource guard')
    resource.setrlimit(resource.RLIMIT_NOFILE,(512,resource.getrlimit(resource.RLIMIT_NOFILE)[1]))
    sys.path.insert(0,str(root/'m7tc'));import closure as c
    sys.path.insert(0,str(root/'m5/design'));m,base,_,_=c.configure(root/'m5',allow_advance=False);m.reset()
    class ReadOnly(base):
        def act(self,op,i=0,cut=None):
            need((op,i,cut)==('recover',0,None),'READ_ONLY_RECOVER');return super().act(op,i,cut)
        def inspect(self,go=False):
            need(not go,'NO_ADVANCE');return super().inspect(False)
        def publish(self,*a,**kw):raise ValueError('NO_PUBLICATION')
    with tempfile.TemporaryDirectory(prefix='m7te_2240_') as tmp:
        w=Path(tmp)/'work';shutil.copytree(source,w);need(inv(w)==idx['files'],'copy identity');a=ReadOnly(w/'integrated')
        try:
            try:a.act('recover')
            except ValueError as e:need(str(e)=='PRESERVED_ACTIVE_RESIDUE',str(e));rejection=str(e)
            else:raise ValueError('residue accepted')
            old=list(a.w.glob('m3-active-*'));need(len(old)==1 and old[0].name==RESIDUE and old[0].is_dir() and not old[0].is_symlink() and not list(old[0].iterdir()),'residue identity')
            old[0].rename(a.w/('preserved-'+RESIDUE));c.t.p.syncdir(a.w)
            r=a.act('recover');need(r['status']=='OBSERVATION_INCOMPLETE' and tuple(r['token'][k] for k in ('u','a','v'))==(2240,2227,4610),'recover status')
            need(a.l.history()==[(w/'plain'/m.name(i)).read_bytes() for i in range(1,2241)],'full actual history')
            need(not a._obs_complete() and a.l.one('select count(*) from obs')==(2239,),'observation incomplete')
            need(a.l.one('select count(*) from requests')==(4610,) and a.l.one('select count(*) from conflicts')==(0,),'authority')
            future=[H((w/'plain'/m.name(i)).read_bytes()) for i in range(2241,2245)]
            need(future[-1]==ref['head']['digest'] and all(not (a.w/'units'/m.name(i)).exists() for i in range(2241,2245)),'reference-only distinction')
            need(a.worker_head['index']==2240 and a.worker_head['digest']==idx['files']['plain/000000002240.unit'],'actual head')
            negative={}
            for op,i in [('advance',2241),('observe',2240),('packSegment',2240)]:
                try:a.act(op,i)
                except ValueError as e:negative[op]=str(e)
                else:raise ValueError('unauthorized operation')
            need(not any(x['kind']=='advance' for x in m.WORKER_CALLS),'zero advance')
            out=dict(status='READ_ONLY_2240_OBSERVATION_INCOMPLETE',token=r['token'],head=a.worker_head,leases=len(a.seals),history_rows=2240,confirmed_observations=2239,requests=4610,reference_only=[2241,2242,2243,2244],reference_only_sha256=future,negative=negative,old_residue_rejection=rejection,quarantined=RESIDUE,worker_calls={k:sum(x['kind']==k for x in m.WORKER_CALLS) for k in sorted({x['kind'] for x in m.WORKER_CALLS})},new_advances=0,new_authority_transactions=0)
        finally:a.close()
        need(inv(w)==idx['files'] and inv(source)==idx['files'] and dirs(source)==idx['dirs'],'preserve original files')
        need(set(dirs(w))-set(idx['dirs'])=={'integrated/writer/preserved-'+RESIDUE} and set(idx['dirs'])-set(dirs(w))=={'integrated/writer/'+RESIDUE},'only isolated empty dir renamed')
    out['source_and_copy_files']=2359;print(json.dumps(out,sort_keys=True,indent=2))
if __name__=='__main__':main(*(Path(x).resolve() for x in sys.argv[1:]))
