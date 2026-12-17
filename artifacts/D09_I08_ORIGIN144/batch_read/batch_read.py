"""I08 read-only batched archive access; not a recovery or live authority replacement."""
import gzip,hashlib,io,json,os,pathlib,shutil,sqlite3,struct,sys,tempfile,time,zipfile
P=pathlib.Path
H=lambda b:hashlib.sha256(b).hexdigest()
ROOT='a13d7ab292472a052714c68fcac44728dc0649da00778eabc036463579219636'
DB='b0570b4d68f911ec46cf58b32500d915a753278cf1cef3576a76dd7a17be5b69'
CAT='1cab21daf71e35327754aa2b181da1c9c22c267c4aaea8dd158e7788fac31905'
STORE='39d8d3e5ae835972782791ff68b70725bf3f2f8f3ce947ae468f484c21cdcc03'
def need(ok,msg):
    if not ok:raise ValueError(msg)
def Hfile(p):
    with p.open('rb') as f:return hashlib.file_digest(f,'sha256').hexdigest()
def member_names(lo):
    hi=lo+16
    return [f'segments/{lo:012d}-{hi:012d}.json',f'segments/{lo:012d}-{hi:012d}.jsonl.gz']+[f'obs/{i:012d}.unit' for i in range(lo,hi+1)]
class Reader:
    def __init__(self,seals,cache):self.s=seals;self.cache=cache
    def guard(self):need(self.s.valid(),'lease/path identity')
    def read_one(self,g,n):
        fd,start,rows=self.cache[g];o,size,h=rows[n];b=os.pread(fd,size,start+o);need(len(b)==size and H(b)==h,'object identity');return b
    def single(self,g,n):self.guard();b=self.read_one(g,n);self.guard();return b
    def batch(self,lo):
        need(type(lo) is int and 1<=lo<=2432 and (lo-1)%17==0,'complete tick range')
        g=(lo-1)//272;names=member_names(lo);self.guard();out=[self.read_one(g,n) for n in names];self.guard();return out

def main(core,m5,pkg):
    # Original archive nesting is transport only; each actual pack is pinned below.
    inputs={str(p.name):Hfile(p) for p in (core,m5)}
    need(inputs[core.name]=='385970665b036913e641de5d1a0423f0d15a8169d7f46392e9a412df520f2abf' and inputs[m5.name]=='e8a13146289e9aabc1bd39d7e67314b17c4bea18a42c25827a540b5ddc42a766','core pins')
    with tempfile.TemporaryDirectory() as td:
        t=P(td);z=zipfile.ZipFile(core)
        while 'packs/group-00.pack' not in z.namelist():
            a=[n for n in z.namelist() if n.endswith('.zip')];need(len(a)==1,'dependency nesting');old=z;z=zipfile.ZipFile(io.BytesIO(old.read(a[0])));old.close()
        cat=z.read('packs/catalog.json');need(H(cat)==CAT,'catalog pin');groups={x['group']:x['sha256'] for x in json.loads(cat)['groups']}
        need(set(groups)==set(range(8)),'catalog extent')
        for g in groups:(t/f'g{g}').write_bytes(z.read(f'packs/group-{g:02d}.pack'))
        z.close()
        raw=lambda n:gzip.decompress((pkg/'delta'/(n+'.gz')).read_bytes())
        (t/'g8').write_bytes(raw('integrated/packs/group-08.pack'));db=raw('integrated/authority/ledger.db');need(H(db)==DB,'database pin');(t/'db').write_bytes(db)
        c=sqlite3.connect((t/'db').as_uri()+'?mode=ro&immutable=1',uri=True)
        need(c.execute('pragma integrity_check').fetchone()==('ok',) and c.execute('select u,a,rev from runs').fetchone()==(2448,2448,5040),'terminal authority')
        need(c.execute('select g,pin from publication_base').fetchall()==[(6,groups[6])],'base pin');prior=groups[6];pub={}
        for g,b,h in c.execute('select g,record,digest from publication order by g'):
            r=json.loads(b);need(g in (7,8) and H(b)==h and r['prior']==prior and r['root']==ROOT and r['group']==g,'publication chain');prior=h;pub[g]=r
            if g==7:need(groups[g]==r['pack_sha256'],'catalog publication equality')
            groups[g]=r['pack_sha256']
        need(set(pub)=={7,8},'publication extent')
        units={i:(h,b,z) for i,h,b,z in c.execute('select i,h,b,z from units')};obs={i:(h,u) for i,h,u in c.execute('select i,h,unit from obs')};issued=dict((i,(u,s)) for i,u,s in c.execute('select i,unit,side from issued'));archives={i:(m,h) for i,m,h in c.execute('select i,m,h from archives')};c.close()
        need(set(units)==set(range(2449)) and set(obs)==set(issued)==set(range(1,2449)) and set(archives)==set(range(0,2449,17)),'authority coverage')
        need(units[0][0]==units[0][2]==ROOT,'root anchor')
        with zipfile.ZipFile(m5) as z:src=z.read('engineering/d09/m3/store.py')
        need(H(src)==STORE,'lease implementation pin');ns={};exec(compile(src,'store.py','exec'),ns);s=ns['Sealed']();cache={}
        try:
            for g,h in sorted(groups.items()):
                p=t/f'g{g}';s.seal_bytes(p,h);fd,_,_,_,size=s.files[str(p)];hdr=os.pread(fd,16,0);need(hdr[:8]==b'ASMPACK1','magic');n=struct.unpack('>Q',hdr[8:])[0];need(0<n<=1000000,'index size');head=os.pread(fd,n,16);idx=json.loads(head);need(idx['group']==g,'index group');rows={};off=0
                for name,o,k,d in idx['rows']:
                    need(name not in rows and o==off and 0<k<=4*1024*1024 and len(d)==64,'extent');rows[name]=(o,k,d);off+=k
                need(size==16+n+off and set(rows)=={x for lo in range(g*272+1,(g+1)*272+1,17) for x in member_names(lo)},'pack coverage')
                if g in pub:need(H(head)==pub[g]['index_sha256'] and size==pub[g]['bytes'],'publication index')
                cache[g]=(fd,16+n,rows)
            r=Reader(s,cache);r.guard();records=[];timing=[]
            for mode in ('single','batch','batch'):
                start=time.perf_counter();checks=s.checks;digest=hashlib.sha256();count=total=peak=0;prev=ROOT
                for lo in range(1,2449,17):
                    names=member_names(lo);g=(lo-1)//272;bs=[r.single(g,n) for n in names] if mode=='single' else r.batch(lo);count+=len(bs);total+=sum(map(len,bs));peak=max(peak,sum(map(len,bs)))
                    for b in bs:digest.update(bytes.fromhex(H(b)))
                    meta,body,*ob=bs;m=json.loads(meta);hi=lo+16;need(archives[hi]==(meta,H(meta)) and (m['first'],m['last'])==(lo,hi) and m['previous']==prev and m['firstBefore']==units[lo-1][2] and m['previousSegment']==archives[lo-1][1],'archive authority')
                    plain=gzip.decompress(body);need(H(plain)==m['sha256'] and len(plain)==m['bytes'],'segment body');rr=plain.splitlines(keepends=True);need(len(rr)==17,'segment count')
                    for i,b,o in zip(range(lo,hi+1),rr,ob):
                        x=json.loads(b);uh=H(b);oh=H(o);a=json.loads(o);need(x['index']==i and x['prev']==prev and (uh,x['before'],x['after'])==units[i] and x['before']==units[i-1][2] and obs[i]==(oh,uh) and issued[i]==(uh,oh) and a['index']==i and a['unit']==uh and a['root']==ROOT and a['before']==x['before'] and a['after']==x['after'] and a['run']==x['run'],'unit/observation authority');prev=uh
                    need(prev==m['lastDigest'] and units[hi][2]==m['lastState'],'archive terminal')
                need(prev==units[2448][0],'final head');records.append(dict(objects=count,bytes=total,peak_batch_bytes=peak,sha256=digest.hexdigest(),metadata_checks=s.checks-checks));timing.append(dict(mode=mode,seconds=time.perf_counter()-start))
            need(records[0]['sha256']==records[1]['sha256']==records[2]['sha256'] and records[1]==records[2],'repeat equivalence');neg={}
            def reject(label,fn):
                try:fn()
                except (ValueError,KeyError):neg[label]=True
                else:raise ValueError('accepted '+label)
            reject('partial_tick',lambda:r.batch(2));reject('past_terminal',lambda:r.batch(2449));reject('wrong_member',lambda:r.single(0,'absent'))
            fd,base,rows=cache[0];name=member_names(1)[0];o,n,h=rows[name];rows[name]=(o,n,'0'*64)
            try:reject('wrong_member_hash',lambda:r.batch(1))
            finally:rows[name]=(o,n,h)
            # Change an unrelated pack pathname during a batch, using temporary copies only.
            q=t/'g8';saved=t/'saved';original=r.read_one;done=[False]
            def swap(g,n):
                b=original(g,n)
                if not done[0]:q.rename(saved);q.write_bytes(b'wrong inode');done[0]=True
                return b
            r.read_one=swap
            try:reject('unrelated_pack_replacement_during_batch',lambda:r.batch(1))
            finally:
                r.read_one=original
                if done[0]:q.unlink();saved.rename(q)
            bad=t/'bad';shutil.copyfile(t/'g0',bad)
            with bad.open('r+b') as f:f.seek(-1,2);v=f.read(1);f.seek(-1,2);f.write(bytes([v[0]^1]))
            reject('tampered_pack_bytes',lambda:s.seal_bytes(bad,groups[0]))
            r.guard();need(all(Hfile(t/f'g{g}')==h for g,h in groups.items()) and Hfile(t/'db')==DB,'source preservation')
        finally:s.clear()
        need(all(Hfile(p)==inputs[p.name] for p in (core,m5)),'core unchanged')
        return dict(status='READ_ONLY_BATCH_CANDIDATE_WAIT_D',source_commit='27ee7aebeece421f336728a28b19ae16e36f2823',groups=9,units=2448,segments=144,records=records,negative=neg,source_preserved=True,new_advances=0,new_authority_transactions=0,new_reference=0),timing
if __name__=='__main__':
    result,timing=main(*(P(x).resolve() for x in sys.argv[1:]));print(json.dumps(result,sort_keys=True,indent=2));print(json.dumps(timing),file=sys.stderr)
