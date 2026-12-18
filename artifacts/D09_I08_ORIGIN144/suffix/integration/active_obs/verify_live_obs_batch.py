"""A finite real-history cut projection, no live runtime/advance. Usage:
 python verify_live_obs_batch.py INPUT_DIR M5_CORE --output result.json --timings timing.json
INPUT_DIR contains fixed source and logical originals identified in RESULT.md.
"""
import argparse, ast, collections, gzip, hashlib, json, os, pathlib, sqlite3, struct, tempfile, time, zipfile
from types import SimpleNamespace
from live_obs_batch import H, need, candidate_method, packed_verify, tail_source, build_for_resident
P=pathlib.Path
PINS={
'coordinator.py':'b8b50de15c8e1e9d138e50bc790ab4870e9a5c2932645c8bb9400590c917296b',
'm3.py':'2a266a303923baba9f300187f1c196fae3305ff89c50c84bb3e92f02995e8d1c',
'store.py':'39d8d3e5ae835972782791ff68b70725bf3f2f8f3ce947ae468f484c21cdcc03',
'tail.py':'e1b23cdf870be02eb3db2d416d620863181844f14700dfd6876a5ac0ea0f0552',
'integrate.py':'9d3d5da6a4dc7378e475ebdf9d762e4cbafe167ae8e86118aa337196efda8203',
'original_continue2244.py':'0b934ead5778346df56a04d1acda54917b28b3609c02ad0f01f86db6a0d1634b',
'catalog.json':'1cab21daf71e35327754aa2b181da1c9c22c267c4aaea8dd158e7788fac31905',
'db2244.db':'81aa9e4ecf69121fc76828f884d5ee9b41fbc0ab5f8d9ec504526c75c70356e0',
'db2448.db':'b0570b4d68f911ec46cf58b32500d915a753278cf1cef3576a76dd7a17be5b69',
}
def fhash(p):
    with open(p,'rb') as f:return hashlib.file_digest(f,'sha256').hexdigest()
def method(src,classname,methodname):
    tree=ast.parse(src)
    cls=next(x for x in tree.body if isinstance(x,ast.ClassDef) and x.name==classname)
    node=next(x for x in cls.body if isinstance(x,ast.FunctionDef) and x.name==methodname)
    return ast.get_source_segment(src,node)
def ro(path):return sqlite3.connect(path.resolve().as_uri()+'?mode=ro&immutable=1',uri=True)
def names(g):
    for lo in range(g*272+1,(g+1)*272+1,17):
        hi=lo+16
        for i in range(lo,hi+1):yield f'obs/{i:012d}.unit'
        yield f'segments/{lo:012d}-{hi:012d}.json'
        yield f'segments/{lo:012d}-{hi:012d}.jsonl.gz'
def main(inp,core):
    original={n:fhash(inp/n) for n in PINS};need(original==PINS,'fixed inputs')
    m5hash=fhash(core);need(m5hash=='e8a13146289e9aabc1bd39d7e67314b17c4bea18a42c25827a540b5ddc42a766','M5 archive')
    raw=gzip.decompress((inp/'tg-operations.jsonl.gz').read_bytes())
    need(H(raw)=='4846847d4075628545042ccd3a27ec6e18e0e9bf9421b1cb5e040b84c62b6524','operations')
    ops=[json.loads(s) for s in raw.splitlines()]
    need(len(ops)==650,'operation count')
    c0=ro(inp/'db2244.db');c=ro(inp/'db2448.db')
    need(c0.execute('pragma integrity_check').fetchone()==c.execute('pragma integrity_check').fetchone()==('ok',),'DB integrity')
    need(c0.execute('select u,a,rev from runs').fetchone()==(2244,2244,4620),'source')
    need(c.execute('select u,a,rev from runs').fetchone()==(2448,2448,5040),'terminal')
    rows_obs={i:(h,unit,rev) for i,h,unit,rev in c.execute('select i,h,unit,rev from obs')}
    rows_unit={i:(h,rev) for i,h,rev in c.execute('select i,h,rev from units')}
    actual_cuts=[]
    for i in range(2245,2449):
        a=[o for o in ops if o.get('i')==i and o['op'] in ('confirmUnit','observe')]
        need([o['op'] for o in a]==['confirmUnit','observe'],'observed pair order')
        ru,rv=[o['result'] for o in a]
        need(ru['status']=='OBSERVATION_INCOMPLETE' and rv['status']==('BUDGET_END' if i==2448 else 'READY'),'status')
        rev=ru['token']['v'];need(ru['token']['u']==rv['token']['u']==i and rv['token']['v']==rev+1,'actual rev')
        need(rows_unit[i][1]==rev and rows_obs[i][2]==rev+1 and all(rows_obs[j][2]<rev for j in range(1,i)),'as-of real cut')
        # Old controller inspect after confirmUnit, then inspect before observe. Each triggers incomplete path.
        actual_cuts.append((i,rev,ru['token']['a']))
    sources={}
    with zipfile.ZipFile(core) as z, tempfile.TemporaryDirectory() as td:
        t=P(td);cat=json.loads((inp/'catalog.json').read_bytes())
        ns={};exec(compile((inp/'store.py').read_text(),'store.py','exec'),ns);seals=ns['Sealed']()
        writer=t/'writer';(writer/'obs').mkdir(parents=True)
        cache={};total=0;all_hashes=hashlib.sha256()
        try:
            for g,rec in enumerate(cat['groups']):
                payload=[];idx=[];off=0
                for n in names(g):
                    b=z.read('run/integrated/writer/'+n);digest=H(b)
                    if n.startswith('obs/'):
                        i=int(P(n).name[:12]);need(rows_obs[i][0]==digest and rows_obs[i][1]==rows_unit[i][0],'actual observation DB')
                        total+=len(b);all_hashes.update(bytes.fromhex(digest))
                    idx.append([n,off,len(b),digest]);off+=len(b);payload.append(b)
                head=json.dumps(dict(group=g,rows=idx),sort_keys=True,separators=(',',':')).encode()
                p=t/rec['file'];p.write_bytes(b'ASMPACK1'+struct.pack('>Q',len(head))+head+b''.join(payload));need(fhash(p)==rec['sha256'],'original pack pin')
                seals.seal_bytes(p,rec['sha256']);cache[g]=(seals.files[str(p)][0],16+len(head),{n:(o,k,h) for n,o,k,h in idx})
            # Extract the actual effective old Tail observation method, and actual Mixed read/guard from pinned source.
            m3=(inp/'m3.py').read_text();tail=(inp/'tail.py').read_text()
            src=method(m3,'StreamingResident','_obs_complete')
            # AST source segment preserves indentation of body.
            import textwrap
            src=textwrap.dedent('    '+src)
            a="if i in self.obs_sealed and self.seals.check_path(p, h):"
            b="if i in self.obs_sealed and self.reader.packed(p):\n            require(H(self.reader.read(p))==h,'packed observation identity');continue\n        "+a
            need(src.count(a)==1 and "require(H(self.reader.read(p))==h,'packed observation identity');continue" in tail,'tail adapter')
            src=tail_source(src)
            oldns={'require':need,'H':H,'name':lambda i:f'{i:012d}.unit','Invalid':ns['Invalid']}
            exec(compile(src,'<original Tail._obs_complete>','exec'),oldns)
            old=oldns['_obs_complete']
            # Exercise the actual construction entry using exactly extracted base source backed by a file.
            baseline=textwrap.dedent('    '+method(m3,'StreamingResident','_obs_complete'))
            method_file=t/'base_method.py';method_file.write_text(baseline)
            base_ns=dict(oldns);exec(compile(baseline,str(method_file),'exec'),base_ns)
            base_cls=type('StreamingResident',(),{'_obs_complete':base_ns['_obs_complete']})
            live_cls=type('Tail',(base_cls,),{'_obs_complete':old})
            new=build_for_resident(SimpleNamespace(StreamingResident=base_cls),live_cls)
            intsrc=(inp/'integrate.py').read_text()
            rdns={'need':need,'p':SimpleNamespace(H=H),'os':os,'WIDTH':272}
            for n in ('guard','packed','read'):
                exec(compile(textwrap.dedent('    '+method(intsrc,'Mixed',n)),'<Mixed '+n+'>','exec'),rdns)
            Reader=type('Reader',(),{n:rdns[n] for n in ('guard','packed','read')})
            r=Reader();r.s=seals;r.w=writer;r.cache=cache;r.groups=dict(enumerate(cat['groups']))
            # As-of actual 2177 confirmUnit receipt: projection creates no authority state.
            u=2177
            rev=rows_unit[u][1]
            need(rows_obs[u][2]==rev+1,'actual first unobserved cut')
            rec=json.loads(c0.execute("select result from requests where op='unit' and id='confirmUnit-2177'").fetchone()[0])
            need(rec['token']['u']==u and rec['token']['v']==rev,'actual 2177 receipt')
            db=sqlite3.connect(':memory:')
            db.executescript('create table units(i integer primary key,h text);create table obs(i integer primary key,h text,unit text);')
            db.executemany('insert into units values(?,?)',[(i,h) for i,(h,v) in rows_unit.items() if 0<i<=u and v<=rev])
            db.executemany('insert into obs values(?,?,?)',[(i,h,un) for i,(h,un,v) in rows_obs.items() if i<=u and v<=rev])
            db.execute('pragma query_only=ON')
            ld=SimpleNamespace(one=lambda stmt,*ps:db.execute(stmt,ps).fetchone(),o=writer/'obs')
            def resident():
                return SimpleNamespace(l=ld,snap_u=u,snap_units={i:rows_unit[i][0] for i in range(1,u+1)},snap_obs={i:rows_obs[i][0] for i in range(1,u)},obs_sealed=set(range(1,u)),reader=r,seals=seals,_add=lambda *args:None)
            results=[];times=[]
            def run_pair(label):
                for mode,fn in [('original',old),('batch',new),('batch_repeat',new)]:
                    x=resident();before=(dict(x.snap_obs),set(x.obs_sealed));check=seals.checks;start=time.perf_counter()
                    result=fn(x);wall=time.perf_counter()-start
                    need(result is False and before==(x.snap_obs,x.obs_sealed),'real partial cut parity')
                    results.append(dict(label=label,mode=mode,leases=len(seals),result=result,checks=seals.checks-check,observations=u-1,content_bytes=total))
                    times.append(dict(label=label,mode=mode,seconds=wall))
            run_pair('actual_8_packs')
            # Extra lease-pressure sensitivity uses actual M5 originals, NOT real 2244 live loose state.
            pressure=t/'pressure';pressure.mkdir()
            for i in range(1,77):
                q=pressure/f'{i}.unit';q.write_bytes(z.read(f'run/integrated/writer/obs/{i:012d}.unit'));seals.seal_bytes(q,rows_obs[i][0])
            run_pair('84_lease_sensitivity_nonlive')
            # Fully confirmed real 2176 projection of the same ledger: exact old fast path.
            x=resident();x.snap_u=2176;checks=seals.checks
            need(old(x) is True and new(x) is True and seals.checks==checks,'complete prefix parity')
            neg={}
            def reject(label,fn):
                try:fn()
                except (ValueError,KeyError) as e:neg[label]=str(e)
                else:raise ValueError('accepted '+label)
            reject('wrong_effective_method',lambda:build_for_resident(SimpleNamespace(StreamingResident=base_cls),type('WrongTail',(base_cls,),{'_obs_complete':lambda self: True})))
            first=writer/'obs'/'000000000001.unit'
            reject('wrong_authority_digest',lambda:packed_verify(r,[(first,'0'*64)]))
            off,size,digest=cache[0][2]['obs/000000000001.unit']
            cache[0][2]['obs/000000000001.unit']=(off,size,'0'*64)
            try:reject('wrong_cached_member_digest',lambda:packed_verify(r,[(first,rows_obs[1][0])]))
            finally:cache[0][2]['obs/000000000001.unit']=(off,size,digest)
            # Replace an unrelated original pack namespace during batch; real Sealed detects at trailing guard.
            orig=os.pread;q=t/cat['groups'][7]['file'];saved=t/'saved';done=[False]
            def swap(fd,n,offset):
                v=orig(fd,n,offset)
                if not done[0]:q.rename(saved);q.write_bytes(b'wrong inode');done[0]=True
                return v
            os.pread=swap
            try:reject('unrelated_pack_replacement',lambda:packed_verify(r,[(first,rows_obs[1][0])]))
            finally:
                os.pread=orig
                if done[0]:q.unlink();saved.rename(q)
            r.guard()
            need(all(fhash(t/rec['file'])==rec['sha256'] for rec in cat['groups']),'pack original preservation')
            # Call count derives exact source controller (not measured live wall clock).
            ctl=z.read('engineering/d09/multi/controller.py').decode()
            need("status=self.inspect()" in ctl and "return dict(receipt=result,token=l.state(),status=self.inspect())" in ctl,'actual controller call sites')
            from collections import Counter
            low_calls=2*len(actual_cuts);packed_reads=low_calls*2176
            # Whole lease set at each missing-cut, based on confirmed archive + prior observations.
            # 8 packs, 4 initial loose ticks = 76 members; each new completed tick adds 19;
            # within active tick sealed observation count comes only from earlier units.
            old_checks=sum(2*2*2176*(84+19*((i-2245)//17)+(i-2245)%17) for i,_,_ in actual_cuts)
            batch_checks=sum(2*2*128*(84+19*((i-2245)//17)+(i-2245)%17) for i,_,_ in actual_cuts)
            out=dict(status='FINITE_PACKED_OBSERVATION_FALLBACK_CANDIDATE_WAIT_D',fixed_inputs=original,m5_sha256=m5hash,operations_log_sha256=H(raw),controller_sha256=H(ctl.encode()),pack_pins=[g['sha256'] for g in cat['groups']],packed_obs=2176,packed_obs_bytes=total,packed_obs_digest_chain=all_hashes.hexdigest(),observed_real_cuts=len(actual_cuts),actual_original_pair_order_verified=True,minimum_source_implied_fallback_calls=low_calls,packed_member_reads_and_bytes_per_original_path=dict(reads=packed_reads,bytes=packed_reads//2176*total),conditional_locator_checks=dict(original=old_checks,batch=batch_checks,assumption='84 initial leases +19 per completed new tick + confirmed earlier obs within current tick; two incomplete inspect calls per real confirm/observe pair; packed checks only; not measured live'),cut_projection=dict(u=u,rev=rev,status='actual receipt; read-only as-of SQL projection, not live authority'),measurements=results,complete_prefix_match=True,negative=neg,zeros=dict(advance=0,authority_transactions=0,reference=0),source_preserved=True)
            db.close()
            need({n:fhash(inp/n) for n in PINS}==original and fhash(core)==m5hash,'source preservation')
            return out,times
        except OSError:
            raise
        finally:
            seals.clear()
if __name__=='__main__':
    ap=argparse.ArgumentParser();ap.add_argument('input',type=P);ap.add_argument('core',type=P);ap.add_argument('--output',type=P,required=True);ap.add_argument('--timings',type=P,required=True);a=ap.parse_args()
    out,times=main(a.input,a.core)
    a.output.write_text(json.dumps(out,sort_keys=True,indent=2)+'\n');a.timings.write_text(json.dumps(times,sort_keys=True,indent=2)+'\n')
