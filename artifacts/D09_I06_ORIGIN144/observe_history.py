"""I-06 bounded read-only projection from authenticated 2448-unit history, no engine import."""
import collections,csv,gzip,hashlib,json,pathlib,sqlite3,struct,sys,tempfile,zipfile
P=pathlib.Path
H=lambda b:hashlib.sha256(b).hexdigest()
J=lambda x:json.dumps(x,ensure_ascii=False,separators=(',',':')).encode()
M5='e8a13146289e9aabc1bd39d7e67314b17c4bea18a42c25827a540b5ddc42a766'
ROOT='a13d7ab292472a052714c68fcac44728dc0649da00778eabc036463579219636'
DB='b0570b4d68f911ec46cf58b32500d915a753278cf1cef3576a76dd7a17be5b69'
PACK='6499246edbf92071fc93aa65c6b5a11544efbb12f47080e4cb87766afb813771'
EDGE='0efc900c0948e9e8aa934d17b73fc20bf7307a75cb3a809af7b1272638454a8d'

def main(m5,pkg,design,out):
    assert H(m5.read_bytes())==M5 and H((design/'d04_version_edges.py').read_bytes())==EDGE
    assert not out.exists() and not out.is_relative_to(pkg) and not out.is_relative_to(design)
    out.mkdir()
    sys.path.insert(0,str(design));import d04_version_edges as v
    raw=lambda n:gzip.decompress((pkg/'delta'/(n+'.gz')).read_bytes())
    pack=raw('integrated/packs/group-08.pack');db=raw('integrated/authority/ledger.db')
    assert H(pack)==PACK and H(db)==DB and pack[:8]==b'ASMPACK1'
    size=struct.unpack('>Q',pack[8:16])[0];idx=json.loads(pack[16:16+size]);data={};off=0
    for name,pos,n,h in idx['rows']:
        b=pack[16+size+pos:16+size+pos+n];assert pos==off and len(b)==n and H(b)==h and name not in data;data[name]=b;off+=n
    assert 16+size+off==len(pack)
    with zipfile.ZipFile(m5) as z,tempfile.TemporaryDirectory() as d:
        rb=z.read('run/integrated/writer/root');root=json.loads(rb);assert H(rb)==ROOT and J(root)==rb
        rows=[z.read(f'run/plain/{i:012d}.unit') for i in range(1,2177)]
        rows.extend(b+b'\n' for lo in range(2177,2449,17) for b in gzip.decompress(data[f'segments/{lo:012d}-{lo+16:012d}.jsonl.gz']).splitlines())
        assert len(rows)==2448
        f=P(d)/'ledger.db';f.write_bytes(db);c=sqlite3.connect(f.as_uri()+'?mode=ro&immutable=1',uri=True)
        assert c.execute('pragma integrity_check').fetchone()==('ok',)
        units={i:(h,b,a) for i,h,b,a in c.execute('select i,h,b,z from units')};obs={i:(h,u) for i,h,u in c.execute('select i,h,unit from obs')};issued={i:(u,s) for i,u,s in c.execute('select i,unit,side from issued')}
        assert set(units)==set(range(2449)) and set(obs)==set(issued)==set(range(1,2449));assert units[0][0]==ROOT
        assert c.execute('select u,a,rev from runs').fetchone()==(2448,2448,5040);c.close()
        xs=[];events=collections.Counter();access=collections.Counter();opcodes=collections.Counter();steps=0;matrix_rows=0;nonordinal_ip_steps=0;repeated_ip_units=0
        with (out/'boundary.csv').open('w',newline='') as bf,(out/'matrix92.csv').open('w',newline='') as mf,(out/'events.jsonl').open('wb') as ef,(out/'coverage.csv').open('w',newline='') as cf:
            bwr=csv.writer(bf);mwr=csv.writer(mf);cwr=csv.writer(cf)
            bwr.writerow(['run','root','index','unit','before','after','tick','phase','slot','receipt_json'])
            mwr.writerow(['index','state_sha256','slot','epoch','status']+[f'cell{k}' for k in range(92)])
            cwr.writerow(['index','unit_sha256','sidecar_sha256','schema','adapter','step_count','access_count','raw_binding','causal_coverage'])
            def matrix(i,s,h):
                nonlocal matrix_rows
                for slot,(ep,st,values) in enumerate(v.unpack(s)):
                    mwr.writerow([i,h,slot,ep,st]+values);matrix_rows+=1
            matrix(0,root,ROOT)
            for i,b in enumerate(rows,1):
                x=json.loads(b);uh=H(b);assert J(x)+b'\n'==b and (uh,x['before'],x['after'])==units[i];xs.append(x)
                bwr.writerow([x['run'],ROOT,i,uh,x['before'],x['after'],x['tick'],x['phase'],x['slot'],J(x['receipt']).decode()]);matrix(i,x['state'],x['after'])
                for j,e in enumerate(x['events']):
                    assert e['ordinal']==j;events[e['op']]+=1;ef.write(J({'run':x['run'],'root':ROOT,'index':i,'unit':uh,'ordinal':j,'event':e})+b'\n')
                ob=z.read(f'run/integrated/writer/obs/{i:012d}.unit') if i<=2176 else data[f'obs/{i:012d}.unit']
                oh=H(ob);assert obs[i]==(oh,uh) and issued[i]==(uh,oh)
                o=json.loads(ob);assert o['index']==i and o['unit']==uh and o['before']==x['before'] and o['after']==x['after'] and o['root']==ROOT and o['run']==x['run'] and o['part']=='all'
                assert o['schema']=='D09-rom-word-v1' and o['adapter']=='f46f613bdb18621f5a630d1a578bd29340fdb632fe5292b807fa09d765b01148'
                count=0;ips=set();repeat=False
                for j,s in enumerate(o['steps']):
                    # step ordinal is array position j; s[0] is ROM IP, not ordinal.
                    assert isinstance(s[0],int) and isinstance(s[3],list)
                    nonordinal_ip_steps+=int(s[0]!=j);repeat|=s[0] in ips;ips.add(s[0]);opcodes[s[1]]+=1;steps+=1
                    for a in s[3]:access[a[0]]+=1;count+=1
                repeated_ip_units+=int(repeat)
                cwr.writerow([i,uh,oh,o['schema'],o['adapter'],len(o['steps']),count,'PASS','OPEN_CONTROL_RESOURCE_DEPENDENCY'])
        head={'index':2448,'digest':units[2448][0],'state':units[2448][2]};seen=set()
        with (out/'material_versions.jsonl').open('wb') as f:
            def emit(e):
                k=(e['root'],e['id']);assert k not in seen
                for key in ('source','change'):
                    if e.get(key) is not None:assert (e['root'],e[key]) in seen
                seen.add(k);f.write(J(e)+b'\n')
            result=v.observe(root,xs,head,emit)
        assert matrix_rows==2449*3 and result['compared']==2448*3*92
        artifacts={p.name:{'bytes':p.stat().st_size,'sha256':H(p.read_bytes())} for p in sorted(out.iterdir())}
        r={'status':'I06_MATERIAL_PROJECTION_LIMITED_WAIT_D','source_commit':'27ee7aebeece421f336728a28b19ae16e36f2823','m5_sha256':M5,'root':ROOT,'terminal_db_sha256':DB,'group8_pack_sha256':PACK,'observer_sha256':EDGE,'head':head,'units':len(xs),'sidecar_bindings':len(obs),'matrix_rows_including_root':matrix_rows,'raw_events':dict(events),'material_graph':result,'version_records':len(seen),'micro_steps_indexed':steps,'nonordinal_ip_steps':nonordinal_ip_steps,'repeated_ip_units':repeated_ip_units,'micro_accesses_indexed':sum(access.values()),'access_kinds':dict(access),'micro_opcodes':dict(opcodes),'artifacts':artifacts,'full_control_resource_causal_coverage':'OPEN','micro_action_semantic_recheck_this_program':False,'complete_autonomous_production':0,'new_advances':0,'new_authority_transactions':0,'new_reference':0}
        assert events['WRITE']==events['SEAL']==0
        print(json.dumps(r,sort_keys=True,indent=2))
if __name__=='__main__':
    if not __debug__:raise RuntimeError('verification requires assertions')
    main(*(P(a).resolve() for a in sys.argv[1:]))
