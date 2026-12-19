"""D09 delivery 3. Validate and export the fixed synthetic domains only."""
import csv,io,subprocess,shutil,tempfile
from ports import *
repo=Path(__file__).resolve().parents[2]
sys.path.insert(0,str(repo/'design'))
from d04_version_edges import unpack,observe
def export(d):
    subprocess.run([sys.executable,repo/'engineering/d09/check_archive.py',repo/'artifacts/D09_DELIVERY2'],check=True)
    idx=json.loads((d/'index.json').read_bytes())
    assert idx['adapter']==ADAPTER and idx['schema']==SCHEMA
    db=sqlite3.connect(':memory:')
    db.deserialize(gzip.decompress((d/'confirm.db.gz').read_bytes()))
    assert not list(db.execute('select * from stop'))
    assert db.execute('select count(*) from history').fetchone()==(14,)
    evidence={(t['run'],t['index']):t for t in idx['evidence']}
    required={('dense-word',i) for i in [1,2,245,488,731,974,1217]}|{(s,i) for s in ['d3-cf','d3-sham'] for i in range(1,8)}
    assert set(evidence)==required and len(idx['evidence'])==21
    tables={}
    def table(name,header):
        f=io.StringIO()
        tables[name]=f
        out=csv.writer(f,lineterminator='\n')
        out.writerow(header.split())
        return out.writerow
    event=table('events','run root unit digest ordinal op body_json')
    matrix=table('matrix','run root last slot epoch cell before after delta_mod3')
    link=table('links','run unit digest ordinal subindex sidecar step access')
    r=dict(scope='SYNTHETIC_ONLY',runs=[],checks={})
    def audit(data,head,expected,kind):
        assert H(data)==expected
        lines=data.splitlines(True)
        start=json.loads(lines[0])
        run=start['identity']['run']
        root=H(J(start))
        assert J(start)+b'\n'==lines[0]
        rows=[json.loads(b) for b in lines[1:]]
        allocations={}
        events={}
        detail=[]
        pre=start
        for i,x in enumerate(rows,1):
            b=lines[i]
            assert J(x)+b'\n'==b
            token=evidence.get((run,i))
            if token:
                if run!='dense-word':
                    assert db.execute('select root,unit,h from history where run=? and i=?',(run,i)).fetchone()==(root,H(b),token['sha256'])
                v=check(d,token,b,pre,root,kind)
                for ordinal,sub,k,j in v['links']:
                    link([run,i,H(b),ordinal,sub,token['sha256'],k,j])
                detail.append(dict(index=i,phase=x['phase'],**x['receipt'],words=v['words'],ports=v['ports'],links=len(v['links'])))
            for e in x['events']:
                op=e['op']
                ref=[i,H(b),e['ordinal']]
                events[op]=events.get(op,0)+1
                event([run,root,*ref,op,J(e).decode()])
                if op=='ALLOC':
                    allocations[tuple(e['to'])]=dict(handle=e['to'],owner=e['actor'],alloc=ref,initial=[3]*92,first={},last={},changed={},seal=None,fetch=None,release=None)
                h=tuple(e.get('to',e.get('actor',[])))
                o=allocations.get(h)
                if not o: continue
                if op=='WRITE' and not o['seal']:
                    k=e['cell']
                    if e['old']==3 and e['from']==o['owner']: o['first'][k]=ref
                    o['last'][k]=ref
                    if e['old']!=e['value']: o['changed'][k]=ref
                elif op=='SEAL' and e['actor']==o['owner'] and len(o['first'])==92:
                    o['seal']=[ref,x['after']]
                elif op=='FETCH' and o['seal'] and not o['fetch'] and i>o['seal'][0][0]:
                    o['fetch']=ref
                elif op in ('AGE','RELEASE'): o['release']=ref
            pre=x['state']
        # The original version tracker verifies every material postimage and handle.
        summary=observe(start,rows,head,lambda e:None)
        for j,(old,new) in enumerate(zip(unpack(start),unpack(pre))):
            ep,st,values=old
            assert ep==new[0] and st and new[1] # frozen domains only
            for k,(p,q) in enumerate(zip(values,new[2])):
                matrix([run,root,head['digest'],j,ep,k,p if p!=3 else 'HOLE',q if q!=3 else 'HOLE',(q-p)%3 if 3 not in (p,q) else ''])
        production=list(allocations.values())
        r['runs'].append(dict(name=run,kind=kind,root=root,head=head,events=events,versionCheck=summary,observed=detail,
            coverage='PARTIAL_REPLAY' if kind=='REPLAY_DERIVED' else 'ALL_SYNTHETIC_UNITS',
            production=production,complete=sum(bool(x['fetch']) for x in production),roleCandidates=[],roleEligibility='OPEN'))
        return rows
    dense=gzip.decompress((repo/'design/d04_word_dense.jsonl.gz').read_bytes())
    audit(dense,json.loads((repo/'design/verified_d04_word_capacity.json').read_bytes())['head'],
          'a8c82d1cf2611abce8f5bd1bc303a385e7a9d7365c39ec0b161a6edd6c551af6','REPLAY_DERIVED')
    src=(d/'source.json').read_bytes()
    pair=[]
    assert [a['arm_class'] for a in idx['runs']]==['SHAM','COUNTERFACTUAL']
    for i,a in enumerate(idx['runs']):
        run=a['identity']['run']
        data=gzip.decompress((d/(run+'.jsonl.gz')).read_bytes())
        p=json.loads(data.splitlines()[0])
        assert H(src)==a['source'] and H(J(p))==a['root'] and p['identity']==a['identity']
        origin=json.loads(src)
        assert {**origin['identity'],'run':run}==p['identity']
        bits=lambda x:int.from_bytes(base64.b64decode(x['state']),'little')
        assert bits(p)^bits(origin)==i<<(2665+236)
        rows=audit(data,a['head'],a['archive'],'SYNTHETIC_LIVE')
        e=rows[5]['events'][1]
        assert (e['op'],e['cell'],e['old'],e['value'],e['same'])==('WRITE',80,0,i,i==0)
        pair.append(e)
    r['pair']=pair
    r['scientific']=json.loads(subprocess.check_output(['node',Path(__file__).with_name('qualification.js')],input=J(r['runs'])))
    assert all(x['recursion']['accepted_rounds']==0 for x in r['scientific'])
    r['checks']['D03']=json.loads(subprocess.check_output(['node',repo/'design/recheck_system_revision.js']))['monitor']
    assert r['checks']['D03']['noInitialOrSourceVersion']['accepted_rounds']==0
    # Test the actual gate on an isolated copy. Never alter archived evidence.
    with tempfile.TemporaryDirectory() as tmp:
        w=Path(tmp)
        (w/'confirm.db').write_bytes(gzip.decompress((d/'confirm.db.gz').read_bytes()))
        run='d3-sham'
        on=w/(run+'-on');on.mkdir()
        bundle=gzip.decompress((d/(run+'.jsonl.gz')).read_bytes()).splitlines(True)
        parts=[evidence[run,i] for i in range(1,8)]
        for i,t in enumerate(parts,1):
            shutil.copyfile(d/t['file'],w/t['file'])
            (on/f'{i:012d}.unit').write_bytes(bundle[i])
        def probe():
            req=dict(index=7,parts=parts,root=H(bundle[0][:-1]),packet=bundle[0][:-1].decode())
            return subprocess.run([sys.executable,Path(__file__).with_name('ports.py'),w],input=J(req),capture_output=True).returncode
        assert probe()==0
        file=w/parts[0]['file']
        raw=file.read_bytes();file.unlink()
        assert probe()!=0
        file.write_bytes(raw[:-5])
        assert probe()!=0
        file.write_bytes(raw)
        assert probe()==0
        h=parts[0]['sha256'];parts[0]['sha256']='0'*64
        assert probe()!=0
        parts[0]['sha256']=h
        assert probe()!=0
        assert sqlite3.connect(w/'confirm.db').execute('select * from stop').fetchall()==[(run,)]
        r['checks']['gate']=['missing','truncated','conflict','locked_after_original_retry']
    for n,f in tables.items(): (d/(n+'.csv.gz')).write_bytes(gzip.compress(f.getvalue().encode(),mtime=0))
    (d/'result.json').write_text(json.dumps(r,indent=2)+'\n')
    for x in r['runs']:
        print(x['name'],x['events'],x['versionCheck']['compared'],{k:sum(v[k] for v in x['observed']) for k in ['cost','actions','words','ports','links']})
if __name__=='__main__':
    dest=Path(sys.argv[1])
    if len(sys.argv)==3:
        src=Path(sys.argv[2])
        for p in src.iterdir():
            if p.suffix in ('.gz','.json'): shutil.copyfile(p,dest/p.name)
        (dest/'confirm.db.gz').write_bytes(gzip.compress((src/'confirm.db').read_bytes(),mtime=0))
    export(dest)
