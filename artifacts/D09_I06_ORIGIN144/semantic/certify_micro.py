"""I-07 Work-1: certify all 2448 real micro-action histories once each with current fixed checker.

Read-only: consumes original M5 zip, original g8 pack, fixed terminal DB and fixed
M5/m7tc/m7tail checker configuration. Extracts nothing into source trees; output
records are derived under the requested directory.
"""
import collections,csv,gzip,hashlib,json,pathlib,resource,sqlite3,struct,sys,tempfile,time,zipfile
H=lambda b:hashlib.sha256(b).hexdigest()
J=lambda x:json.dumps(x,ensure_ascii=False,separators=(',',':')).encode()
M5='e8a13146289e9aabc1bd39d7e67314b17c4bea18a42c25827a540b5ddc42a766'
ROOT='a13d7ab292472a052714c68fcac44728dc0649da00778eabc036463579219636'
DB='b0570b4d68f911ec46cf58b32500d915a753278cf1cef3576a76dd7a17be5b69'
PACK='6499246edbf92071fc93aa65c6b5a11544efbb12f47080e4cb87766afb813771'
EDGE='0efc900c0948e9e8aa934d17b73fc20bf7307a75cb3a809af7b1272638454a8d'
ADAPTER='f46f613bdb18621f5a630d1a578bd29340fdb632fe5292b807fa09d765b01148'
SCHEMA='D09-rom-word-v1'
REPO=pathlib.Path('/root/chatgpt_asm')
PKG=REPO/'artifacts/D09_M7_TAIL_ADMISSION_PREREG/m7tg_2448'
DEP=pathlib.Path('/tmp/d09_m7te_audit')
assert H((DEP/'m7tc/closure.py').read_bytes())=='c8893a78a6044180bfe99d5807dee1a8743cc501aa6d0f6fdaebf5588ec7f9cd'
M5ZIP=pathlib.Path('/tmp/ASM_M5_ORIGIN128_complete_CORE.zip')
OUT=pathlib.Path(__file__).resolve().parent

def gz_write(path,data):
    path.write_bytes(gzip.compress(data,mtime=0,compresslevel=9))

def main():
    assert __debug__
    sys.dont_write_bytecode=True
    t_start=time.monotonic()
    assert H(M5ZIP.read_bytes())==M5 and H((DEP/'m7tc/closure.py').read_bytes())=='c8893a78a6044180bfe99d5807dee1a8743cc501aa6d0f6fdaebf5588ec7f9cd'
    assert H((DEP/'m7tail/tail.py').read_bytes())=='e1b23cdf870be02eb3db2d416d620863181844f14700dfd6876a5ac0ea0f0552'
    assert H((REPO/'design/d04_version_edges.py').read_bytes())==EDGE
    # original g8 pack and terminal DB
    packraw=gzip.decompress((PKG/'delta/integrated/packs/group-08.pack.gz').read_bytes())
    assert H(packraw)==PACK and packraw[:8]==b'ASMPACK1'
    size=struct.unpack('>Q',packraw[8:16])[0];index=json.loads(packraw[16:16+size]);data={};off=0
    for name,pos,n,h in index['rows']:
        b=packraw[16+size+pos:16+size+pos+n]
        assert pos==off and len(b)==n and H(b)==h and name not in data
        data[name]=b;off+=n
    assert 16+size+off==len(packraw)
    dbr=gzip.decompress((PKG/'delta/integrated/authority/ledger.db.gz').read_bytes());assert H(dbr)==DB

    rows={}
    with zipfile.ZipFile(M5ZIP) as z:
        rootraw=z.read('run/integrated/writer/root');root=json.loads(rootraw)
        assert H(rootraw)==ROOT and J(root)==rootraw
        for i in range(1,2177):
            b=z.read(f'run/plain/{i:012d}.unit');x=json.loads(b)
            assert J(x)+b'\n'==b and x['index']==i
            rows[i]=[b,z.read(f'run/integrated/writer/obs/{i:012d}.unit')]
    for i in range(2177,2449):
        lo=2177+((i-2177)//17)*17;seg=data[f'segments/{lo:012d}-{lo+16:012d}.jsonl.gz']
        if i==lo:
            for b in gzip.decompress(seg).splitlines():
                b=b+b'\n';x=json.loads(b);assert J(x)+b'\n'==b;rows[x['index']]=[b,None]
        # alternative per-member obs name from g8
        rows[i][1]=data[f'obs/{i:012d}.unit']
    assert len(rows)==2448 and all(rows[i][1] is not None for i in rows)

    with tempfile.TemporaryDirectory(prefix='d09_cert_') as td:
        t=pathlib.Path(td)
        # fresh read-only M5 extraction for configured checker
        m5dir=t/'m5';m5dir.mkdir()
        with zipfile.ZipFile(M5ZIP) as z:z.extractall(m5dir)
        # original DB copy and integrity/bindings
        dbf=t/'ledger.db';dbf.write_bytes(dbr)
        db=sqlite3.connect(dbf.as_uri()+'?mode=ro&immutable=1',uri=True)
        assert db.execute('pragma integrity_check').fetchone()==('ok',)
        dbunits={i:(h,b,a) for i,h,b,a in db.execute('select i,h,b,z from units')}
        dbobs={i:(h,u) for i,h,u in db.execute('select i,h,unit from obs')}
        dbissued={i:(u,s) for i,u,s in db.execute('select i,unit,side from issued')}
        assert len(dbunits)==2449 and len(dbobs)==len(dbissued)==2448
        assert dbunits[0][0]==ROOT and db.execute('select u,a,rev from runs').fetchone()==(2448,2448,5040)
        db.close()
        # fixed checker configuration, current effective M7-T-C/T-G semantics
        sys.path.insert(0,str(DEP/'m7tc'));import closure as c
        m,cls,_,_=c.configure(m5dir);c.check(m,cls);m.reset()
        assert m.BUDGET==m.m1.BUDGET==2448 and m.WIDTH==17 and m.BOUNDARY_POINTS==(2176,2193,2448)
        assert getattr(m.m1.ports,'ADAPTER',None)==ADAPTER,getattr(m.m1.ports,'ADAPTER',None)
        sdir=t/'sidecars';sdir.mkdir()
        prev=root
        records=[];reslog=[];failures=[];total=collections.Counter()
        cov_rows=[]
        for i in range(1,2449):
            t0=time.monotonic();rec={'index':i};ok=True;errs=[]
            try:
                b,raw_obs=rows[i];x=json.loads(b);z=json.loads(raw_obs)
                assert J(x)+b'\n'==b and J(z)==raw_obs
                uh=H(b);oh=H(raw_obs)
                assert dbunits[i]==(uh,x['before'],x['after'])
                assert dbissued[i]==(uh,oh) and dbobs[i]==(oh,uh)
                assert x['before']==H(J(prev))
                assert x['after']==H(J(x['state']))
                metaok=dict(schema=SCHEMA,adapter=ADAPTER,root=ROOT,run=x['run'],index=i,
                            unit=uh,before=H(J(prev)),after=H(J(x['state'])),part='all')
                for k,v in metaok.items():assert z[k]==v,(k,z[k],v)
                prev_before=H(J(prev))
                pp=sdir/f"{x['run']}-{i}.gz"
                pp.write_bytes(gzip.compress(raw_obs,mtime=0))
                token=dict(z,file=pp.name,sha256=oh,steps=len(z['steps']))
                r=m.m1.ports.check(sdir,token,b,prev,ROOT,'ORIGIN_LIVE')
                assert isinstance(r,dict)
                steps=z['steps'];op=collections.Counter(s[1] for s in steps)
                acc=collections.Counter(e[0] for s in steps for e in s[3])
                ev=collections.Counter(e['op'] for e in x['events'])
                nacc=sum(acc.values())
                for k,v in op.items():total['opcodes:'+str(k)]+=v
                for k,v in acc.items():total['access:'+str(k)]+=v
                for k,v in ev.items():total['event:'+str(k)]+=v
                total['steps']+=steps.__len__();total['events']+=len(x['events'])
                total['accesses']+=nacc;total['words']+=r['words'];total['ports']+=r['ports'];total['links']+=len(r['links'])
                rec.update(run=x['run'],tick=x['tick'],phase=x['phase'],slot=x['slot'],
                           unit_sha256=uh,sidecar_sha256=oh,unit_bytes=len(b),sidecar_bytes=len(raw_obs),
                           before_sha256=x['before'],after_sha256=x['after'],
                           receipt=x.get('receipt'),
                           events=len(x['events']),event_ops=dict(ev),
                           steps=len(steps),micro_opcodes=dict(op),accesses=nacc,
                           access_kinds=dict(acc),words=r['words'],ports=r['ports'],links=len(r['links']),
                           coverage={'canonical_unit':True,'canonical_sidecar':True,'db_units':True,
                                     'db_issued':True,'db_obs':True,'state_chain':True,
                                     'metadata':True,'checker_words_ports_links':True,'checker_events':True},
                           status='CERTIFIED',open_obligations=['full_control_resource_dependency_semantics',
                              'cross_original_deduplication','I2_complete'])
                prev=x['state']
                cov_rows.append([i,x['run'],x['tick'],x['phase'],x['slot'],uh,oh,x['before'],x['after'],
                                 len(x['events']),json.dumps(dict(ev),sort_keys=True,separators=(',',':')),
                                 len(steps),nacc,json.dumps(dict(op),sort_keys=True,separators=(',',':')),
                                 json.dumps(dict(acc),sort_keys=True,separators=(',',':')),
                                 r['words'],r['ports'],len(r['links']),'CERTIFIED',
                                 'OPEN:control_resource_dependency;OPEN:cross_original_dedup;OPEN:I2'])
            except Exception as e:
                ok=False;errs.append(type(e).__name__+': '+str(e))
                rec={**rec,'status':'FAILED','error':errs,'open_obligations':['unit_not_certified']}
                failures.append({'index':i,'error':errs})
                cov_rows.append([i]+['']*17+['FAILED',errs[0]])
                # keep prev only if canonical state available
                try:
                    x=json.loads(rows[i][0]);prev=x['state']
                except Exception:pass
            records.append(rec)
            reslog.append({'index':i,'wall_seconds':round(time.monotonic()-t0,9),
                           'rss_kib':resource.getrusage(resource.RUSAGE_SELF).ru_maxrss})
        assert not m.WORKER_CALLS,'unexpected advance worker calls'
        # deterministic outputs
        jl=b''.join(J(r)+b'\n' for r in records)
        gz_write(OUT/'micro_certification.jsonl.gz',jl)
        (OUT/'micro_certification_resources.jsonl').write_bytes(b''.join(J(r)+b'\n' for r in reslog))
        with (OUT/'micro_certification_coverage.csv').open('w',newline='') as f:
            w=csv.writer(f);w.writerow(['index','run','tick','phase','slot','unit_sha256','sidecar_sha256',
                'before_sha256','after_sha256','events','event_ops','steps','accesses','micro_opcodes','access_kinds',
                'words','ports','links','status','open_obligations']);w.writerows(cov_rows)
        summary={'schema':'D09-I06-micro-certification-v1','source_commit':__import__('subprocess').check_output(['git','rev-parse','HEAD'],cwd=REPO).decode().strip(),
                 'm5_zip_sha256':M5,'pack_sha256':PACK,'terminal_db_sha256':DB,'root':ROOT,
                 'observer_adapter_sha256':ADAPTER,
                 'checker_program':('engineering/d09/multi/access.py (sha256 889a9fb21ac0d83c7affb83e25315c11c0d3ed7e1f876857685d56e23fc92a77) '
                                    'configured via m7tc/closure.py (sha256 c8893a78a6044180bfe99d5807dee1a8743cc501aa6d0f6fdaebf5588ec7f9cd) '
                                    'and engineering/d09/m4/run_origin64.py (sha256 3d4f04172a9b561d740bf79ca88e4a782abe8f94e39ebc75084e671c9e82a0c5) '
                                    'with START=0, kind=ORIGIN_LIVE, real tape design/d04_origin_tape.le21.gz '
                                    '(sha256 cdee7601150cea51c5c996023358e69bcc61d29b44c791420303b0a86c24a5cd, '
                                    'decompressed sha256 85d4f67ddd1a48f326b8fd38b3c4855cac41b8ca210f4bd9966347f3cf13cc11, 68488 words) '
                                    'and engineering/d09/m3/m3.py (sha256 2a266a303923baba9f300187f1c196fae3305ff89c50c84bb3e92f02995e8d1c)'),
                 'configured_BUDGET':m.BUDGET,'configured_WIDTH':m.WIDTH,'configured_BOUNDARY_POINTS':list(m.BOUNDARY_POINTS),
                 'units_attempted':len(records),'units_certified':len(records)-len(failures),'failures':failures,
                 'totals':dict(sorted(total.items())),
                 'artifacts':{'micro_certification.jsonl':{'bytes':len(jl),'sha256':H(jl),'stored_as':'micro_certification.jsonl.gz',
                             'gz_bytes':(OUT/'micro_certification.jsonl.gz').stat().st_size,'gz_sha256':H((OUT/'micro_certification.jsonl.gz').read_bytes())},
                             'micro_certification_coverage.csv':{'bytes':(OUT/'micro_certification_coverage.csv').stat().st_size,
                             'sha256':H((OUT/'micro_certification_coverage.csv').read_bytes())}},
                 'open_obligations':['full_control_register_resource_semantics','cross_original_deduplication','I2_complete','new_advances_0'],
                 'new_advances':0,'new_authority_transactions':0,'new_reference':0}
        sb=(json.dumps(summary,sort_keys=True,indent=2)+'\n').encode()
        (OUT/'micro_certification_summary.json').write_bytes(sb)
        run={'schema':'D09-I06-micro-certification-run-v1','deterministic_summary_sha256':H(sb),
             'wall_seconds':round(time.monotonic()-t_start,6),
             'maxrss_kib':resource.getrusage(resource.RUSAGE_SELF).ru_maxrss,
             'unit_wall_seconds_sum':round(sum(r['wall_seconds'] for r in reslog),6),
             'nondeterministic_artifacts':{'micro_certification_resources.jsonl':{
                 'bytes':(OUT/'micro_certification_resources.jsonl').stat().st_size,
                 'sha256':H((OUT/'micro_certification_resources.jsonl').read_bytes())}}}
        (OUT/'micro_certification_run.json').write_bytes((json.dumps(run,sort_keys=True,indent=2)+'\n').encode())
        print(json.dumps({'units_certified':summary['units_certified'],'failures':len(failures),
                          'wall_seconds':run['wall_seconds'],'maxrss_kib':run['maxrss_kib'],
                          'summary_sha256':H(sb),
                          'totals':dict(sorted(total.items()))},sort_keys=True))
        assert not failures
if __name__=='__main__':
    if not __debug__:raise RuntimeError('verification requires assertions')
    main()
