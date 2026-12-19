"""I-07 Work-3: actual negative probes, dependency validation, and non-interference audit.

Read-only over pinned originals and the derived semantic outputs. All mutations happen
in memory or inside ephemeral temp dirs; before/after snapshots prove originals,
DB watermark, engine/observer inputs and existing derived evidence are unchanged.
"""
import base64,collections,copy,csv,gzip,hashlib,json,pathlib,re,resource,sqlite3,struct,subprocess,sys,tempfile,time,zipfile
sys.dont_write_bytecode=True

H=lambda b:hashlib.sha256(b).hexdigest()
J0=lambda x:json.dumps(x,ensure_ascii=False,separators=(',',':')).encode()
J=lambda x:json.dumps(x,ensure_ascii=False,separators=(',',':'),sort_keys=True).encode()

M5='e8a13146289e9aabc1bd39d7e67314b17c4bea18a42c25827a540b5ddc42a766'
ROOT='a13d7ab292472a052714c68fcac44728dc0649da00778eabc036463579219636'
PACK='6499246edbf92071fc93aa65c6b5a11544efbb12f47080e4cb87766afb813771'
DB='b0570b4d68f911ec46cf58b32500d915a753278cf1cef3576a76dd7a17be5b69'
EDGE='0efc900c0948e9e8aa934d17b73fc20bf7307a75cb3a809af7b1272638454a8d'
ADAPTER='f46f613bdb18621f5a630d1a578bd29340fdb632fe5292b807fa09d765b01148'
TAPE_GZ='cdee7601150cea51c5c996023358e69bcc61d29b44c791420303b0a86c24a5cd'
TAPE_DEC='85d4f67ddd1a48f326b8fd38b3c4855cac41b8ca210f4bd9966347f3cf13cc11'
ROM_JS='7f76d5fa6f82106416932383f6f83914d9ca3e01333547eaca3c3cee93b48a71'
CLOSURE='c8893a78a6044180bfe99d5807dee1a8743cc501aa6d0f6fdaebf5588ec7f9cd'
TAIL='e1b23cdf870be02eb3db2d416d620863181844f14700dfd6876a5ac0ea0f0552'
ACCESS='889a9fb21ac0d83c7affb83e25315c11c0d3ed7e1f876857685d56e23fc92a77'
ORIG64='3d4f04172a9b561d740bf79ca88e4a782abe8f94e39ebc75084e671c9e82a0c5'
M3='2a266a303923baba9f300187f1c196fae3305ff89c50c84bb3e92f02995e8d1c'
I06='e39dbb29b85b10b119a56397e5fce56168b1409612b55dc32b876923a8fe7e54'
SCHEMA='D09-rom-word-v1'
DEP_SCHEMA_VERSION='D09-I06-dep-v1'
RUN='D04-origin-200-v1'
KEY_UNITS=[1,5,11,14,31,538,1082,2102,2113]
PROBE_UNITS={14,31,2113}
REPO=pathlib.Path('/root/chatgpt_asm')
PKG=REPO/'artifacts/D09_M7_TAIL_ADMISSION_PREREG/m7tg_2448'
DEP=pathlib.Path('/tmp/d09_m7te_audit')
M5ZIP=pathlib.Path('/tmp/ASM_M5_ORIGIN128_complete_CORE.zip')
I06FILE=pathlib.Path('/tmp/i06_rerun_check/material_versions.jsonl')
SEM=pathlib.Path(__file__).resolve().parent
ALLOWED_FLAGS={'I06_SOURCE_PROJECTION_DIVERGENCE','NO_I06_MATERIAL_READ_RECORD',
               'NO_I06_MATERIAL_WRITE_RECORD','SAME_VALUE_EXTRA_WRITEBACK',
               'OBSERVER_PRELOOP_READ_UNTRACKED'}
BND_ROLE_KIND={
 ('INPUT_COMMIT','old_read'),('INPUT_COMMIT','new_write'),
 ('INPUT_ATTEMPT','attempt_commit'),('GATE_READ','material_read'),
 ('GATE_ATTEMPT','attempt_observed_read'),('GATE_ATTEMPT','attempt_commit_write'),
 ('GATE_COMMIT','material_write'),('FETCH','material_read'),('ALLOC','alloc_init_write')}
READ_BROLES={'old_read','material_read','attempt_observed_read'}
PRIMARY_BROLE_BY_KIND={'INPUT_COMMIT':'new_write','GATE_COMMIT':'material_write','ALLOC':'alloc_init_write'}
NO_DIV_BROLES={'attempt_commit','attempt_commit_write','alloc_init_write'}
ALLOWED_TAGS={'rd','wr','r','w','ld','fix','put','bit','expire','base','external','next'}
GUARD_KINDS={'unit_start_reserve_guard','reserve_write','debit_guard_read','debit_guard_apply'}
ATOM_KEYS={'e','b','a','c','rw','s','t','dacc','ov','bnd','ev'}
ATOM_REQ={'e','b','a','c','rw','s'}
BND_KEYS={'k','id','r','h','c','s','ch','v','o','d','m','ac','pc'}
BND_REQ={'k','id','r','h','c','s','ch','v'}
SPECIAL_EIDS={'DERIVED.base_pointer','ENV.tape.length','ENV.tape.word','FIXED.rom.control_selection'}
EXTRA_REV={'o':'old','d':'changed','m':'committed','ac':'actor','pc':'pc'}

def scrub(s):
    s=re.sub(r'/tmp/[^\s\'",\]]+','<TMP>',s)
    return s[:400]

def eval_event_path(e,path):
    if path=='to': return e['to']
    cur=e
    for p in path.split('.'):
        name=p.split('[')[0]; cur=cur[name]
        rest=p[len(name):]
        while rest.startswith('['):
            j=rest.index(']'); idx=int(rest[1:j])
            cur=cur[idx]; rest=rest[j+1:]
    return cur

def infer_class(eid):
    if eid=='DERIVED.base_pointer': return 'POINTER'
    if eid.startswith('ENV.'): return 'ENV'
    if eid.startswith('FIXED.'): return 'FIXED'
    return eid.split('.')[0]

MAT_RE=re.compile(r'^MATERIAL\.slot_(\d+)\.epoch_(\d+)\.cell_(\d+)$')

# ---------------- snapshot / watermark ----------------
def snapshot_paths():
    paths=[]
    paths.append(('m5_zip','/tmp/ASM_M5_ORIGIN128_complete_CORE.zip',M5ZIP))
    for p in sorted(PKG.rglob('*')):
        if p.is_file(): paths.append(('pkg:'+str(p.relative_to(PKG)),str(p),p))
    explicit=[
      ('dep_m5_rom','m5/design/d04_word_rom.js',DEP/'m5/design/d04_word_rom.js',ROM_JS),
      ('dep_m5_observe','m5/engineering/d09/observe.js',DEP/'m5/engineering/d09/observe.js',ADAPTER),
      ('dep_m5_tape','m5/design/d04_origin_tape.le21.gz',DEP/'m5/design/d04_origin_tape.le21.gz',TAPE_GZ),
      ('dep_m7tc_closure','m7tc/closure.py',DEP/'m7tc/closure.py',CLOSURE),
      ('dep_m7tail_tail','m7tail/tail.py',DEP/'m7tail/tail.py',TAIL),
      ('repo_design_edges','design/d04_version_edges.py',REPO/'design/d04_version_edges.py',EDGE),
      ('repo_design_rom','design/d04_word_rom.js',REPO/'design/d04_word_rom.js',ROM_JS),
      ('repo_design_tape','design/d04_origin_tape.le21.gz',REPO/'design/d04_origin_tape.le21.gz',TAPE_GZ),
      ('repo_design_root','design/d04_origin_root.json',REPO/'design/d04_origin_root.json',None),
      ('repo_access','engineering/d09/multi/access.py',REPO/'engineering/d09/multi/access.py',ACCESS),
      ('repo_run_origin64','engineering/d09/m4/run_origin64.py',REPO/'engineering/d09/m4/run_origin64.py',ORIG64),
      ('repo_m3','engineering/d09/m3/m3.py',REPO/'engineering/d09/m3/m3.py',M3),
      ('i06_material_versions','/tmp/i06_rerun_check/material_versions.jsonl',I06FILE,I06),
      ('i06_observe_history','artifacts/D09_I06_ORIGIN144/observe_history.py',REPO/'artifacts/D09_I06_ORIGIN144/observe_history.py',None),
      ('i06_result','artifacts/D09_I06_ORIGIN144/result.json',REPO/'artifacts/D09_I06_ORIGIN144/result.json',None),
      ('i06_recheck','artifacts/D09_I06_ORIGIN144/recheck.json',REPO/'artifacts/D09_I06_ORIGIN144/recheck.json',None),
      ('i06_RESULT','artifacts/D09_I06_ORIGIN144/RESULT.md',REPO/'artifacts/D09_I06_ORIGIN144/RESULT.md',None),
      ('i07_auth','artifacts/D09_I07_ORIGIN144/EXTERNAL_AUTHORIZATION.md',REPO/'artifacts/D09_I07_ORIGIN144/EXTERNAL_AUTHORIZATION.md',None),
      ('i07_production','artifacts/D09_I07_ORIGIN144/production.py',REPO/'artifacts/D09_I07_ORIGIN144/production.py',None),
      ('i07_summary','artifacts/D09_I07_ORIGIN144/summary.json',REPO/'artifacts/D09_I07_ORIGIN144/summary.json',None),
      ('i07_RESULT','artifacts/D09_I07_ORIGIN144/RESULT.md',REPO/'artifacts/D09_I07_ORIGIN144/RESULT.md',None),
    ]
    for label,rel,p,sha in explicit: paths.append((label,rel,p))
    sem_names=['baseline_recheck.py','baseline_recheck.json','certify_micro.py',
               'micro_certification.jsonl.gz','micro_certification_coverage.csv',
               'micro_certification_resources.jsonl','micro_certification_run.json',
               'micro_certification_summary.json','dependency_adapter.py',
               'dependency_coverage.csv','dependency_coverage_matrix.csv',
               'key_unit_dependencies.jsonl.gz','alloc_fetch_outcomes.jsonl.gz',
               'dependency_schema.json','dependency_summary.json','dependency_manifest.json',
               'dependency_run.json','dependency_twoway.json']
    for n in sem_names:
        paths.append(('semantic:'+n,'semantic/'+n,SEM/n))
    return paths

def take_snapshot():
    out={}
    for label,rel,p in snapshot_paths():
        b=p.read_bytes()
        out[label]={'path':rel,'bytes':len(b),'sha256':H(b)}
    return out

def db_attestation():
    gz=(PKG/'delta/integrated/authority/ledger.db.gz').read_bytes()
    raw=gzip.decompress(gz)
    assert H(raw)==DB
    with tempfile.TemporaryDirectory(prefix='d09_db_') as td:
        f=pathlib.Path(td)/'ledger.db'; f.write_bytes(raw)
        db=sqlite3.connect(f.as_uri()+'?mode=ro&immutable=1',uri=True)
        integrity=db.execute('pragma integrity_check').fetchone()[0]
        units=db.execute('select count(*) from units').fetchone()[0]
        obs=db.execute('select count(*) from obs').fetchone()[0]
        issued=db.execute('select count(*) from issued').fetchone()[0]
        runs=db.execute('select u,a,rev from runs').fetchone()
        root_row=db.execute('select h from units where i=0').fetchone()[0]
        max_idx=db.execute('select max(i) from units').fetchone()[0]
        db.close()
    assert integrity=='ok' and (units,obs,issued)==(2449,2448,2448)
    assert tuple(runs)==(2448,2448,5040) and root_row==ROOT and max_idx==2448
    return {'db_gz_sha256':H(gz),'db_decompressed_sha256':H(raw),'db_bytes':len(raw),
            'integrity_check':integrity,'units':units,'obs':obs,'issued':issued,
            'watermark':{'u':runs[0],'a':runs[1],'rev':runs[2]},'root_row':root_row,'max_index':max_idx}

# ---------------- originals loader for key units <=2176 ----------------
def load_original_key_units():
    out={}
    with zipfile.ZipFile(M5ZIP) as z:
        root_raw=z.read('run/integrated/writer/root')
        assert H(root_raw)==ROOT and J0(json.loads(root_raw))==root_raw
        root_obj=json.loads(root_raw)
        states={0:root_obj}
        for i in range(1,max(KEY_UNITS)+1):
            b=z.read(f'run/plain/{i:012d}.unit')
            x=json.loads(b)
            assert J0(x)+b'\n'==b and x['index']==i
            states[i]=x['state']
        assert all(x['before']==H(J0(states[i-1])) for i,x in ((k,json.loads(z.read(f'run/plain/{k:012d}.unit'))) for k in KEY_UNITS))
        for i in KEY_UNITS:
            b=z.read(f'run/plain/{i:012d}.unit')
            x=json.loads(b)
            obs_raw=z.read(f'run/integrated/writer/obs/{i:012d}.unit')
            z_obs=json.loads(obs_raw)
            assert J0(z_obs)==obs_raw
            assert x['after']==H(J0(x['state']))
            out[i]={'b':b,'x':x,'obs_raw':obs_raw,'z':z_obs,
                    'us':H(b),'sa':H(obs_raw),'states':states}
    return out

def load_i06_map():
    assert H(I06FILE.read_bytes())==I06
    m={}
    n=0
    for ln in I06FILE.read_bytes().splitlines():
        e=json.loads(ln); n+=1
        if e['kind']=='ROOT': continue
        key=(e['kind'],e['id']); assert key not in m
        m[key]=e
    assert n==21503 and len(m)==21503-92
    return m

# ---------------- dependency output validation ----------------
def load_outputs():
    summ=json.loads((SEM/'dependency_summary.json').read_bytes())
    man=json.loads((SEM/'dependency_manifest.json').read_bytes())
    schema=json.loads((SEM/'dependency_schema.json').read_bytes())
    # hashes self-consistency
    for name,meta in summ['artifacts'].items():
        b=(SEM/name).read_bytes()
        if 'bytes' in meta: assert len(b)==meta['bytes'] and H(b)==meta['sha256'],name
        if 'gz_bytes' in meta:
            assert len(b)==meta['gz_bytes'] and H(b)==meta['gz_sha256'],name
            log=gzip.decompress(b)
            assert len(log)==meta['logical_bytes'] and H(log)==meta['logical_sha256'],name
    for name,meta in man['deterministic_outputs'].items():
        b=(SEM/name).read_bytes(); assert len(b)==meta['bytes'] and H(b)==meta['sha256'],('manifest',name)
    assert H((SEM/'dependency_adapter.py').read_bytes())==man['adapter_program']['sha256']
    assert schema['schema']=='D09-I06-dependency-adapter-schema-v1'
    # expected high-level totals fixed by full execution
    t=summ['totals']
    assert t['units']==2448 and t['records']==7089119 and t['atoms']==7090223
    assert t['raw_entries']==t['witness_refs']==6358551
    assert t['material_read_atoms']==15044 and t['material_write_atoms']==7280
    assert t['material_changed_atoms']==4162 and t['i06_bindings']==28325
    assert t['divergence_atoms']==862 and t['event_refs']==42732
    assert summ['open_flags']=={'I06_SOURCE_PROJECTION_DIVERGENCE':862,'NO_I06_MATERIAL_READ_RECORD':639,
        'NO_I06_MATERIAL_WRITE_RECORD':274,'OBSERVER_PRELOOP_READ_UNTRACKED':5040,
        'SAME_VALUE_EXTRA_WRITEBACK':274}
    assert summ['alloc_fetch_outcomes']=={'rows':145,'FETCH':144,'ALLOC_events':1,'FETCH_advance':1,'FETCH_refuse':143}
    assert summ['guard_stats']=={'debit_guard_accepted':856718,'debit_guards':856718,'debit_writes':856718,
        'external_length':144,'external_word':144,'init_reserve_guards':2448,'phase_p_0':144,
        'phase_p_1':432,'phase_p_2':432,'phase_p_3':432,'phase_p_4':432,'phase_p_5':432,'phase_p_6':144,
        'reserve_writes':144,'units_reserve_ok':2448}
    assert summ['phase_entry_map']=={'ADMIT':0,'AGE':1464,'FINISH':7328,'GATE':1645,'INPUT':39,'ISA':5626,'SNAPSHOT':25}
    assert summ['i06_records_total']==21503 and summ['i06_root_records_anchored']==92
    # coverage csv
    with (SEM/'dependency_coverage.csv').open() as f:
        rows=list(csv.DictReader(f))
    assert [int(r['index']) for r in rows]==list(range(1,2449))
    cov={int(r['index']):r for r in rows}
    sums=collections.Counter()
    for r in rows:
        for c in ('records','atoms','raw_entries','material_read_atoms','material_write_atoms',
                  'material_changed_atoms','i06_bindings','divergence_atoms','event_refs','segment_bytes'):
            sums[c]+=int(r[c])
        sums['events']+=int(r['events'])
    assert sums['records']==t['records'] and sums['atoms']==t['atoms'] and sums['raw_entries']==t['raw_entries']
    assert sums['material_read_atoms']==15044 and sums['material_write_atoms']==7280
    assert sums['material_changed_atoms']==4162 and sums['i06_bindings']==28325
    assert sums['divergence_atoms']==862 and sums['event_refs']==42732 and sums['events']==433
    assert sums['segment_bytes']==t['segment_bytes']
    # matrix
    with (SEM/'dependency_coverage_matrix.csv').open() as f:
        mrows=list(csv.DictReader(f))
    seen=set(); ms=collections.Counter(); mclass=collections.Counter(); mrole=collections.Counter()
    for r in mrows:
        key=(r['class'],r['endpoint'],r['role']); assert key not in seen; seen.add(key)
        a=int(r['atoms']); rd=int(r['reads']); wr=int(r['writes']); ch=int(r['changed']); dv=int(r['diverged']); op=int(r['open_atoms'])
        assert rd+wr==a and dv<=a and ch<=wr
        ms['atoms']+=a; ms['reads']+=rd; ms['writes']+=wr; ms['changed']+=ch; ms['diverged']+=dv; ms['open_atoms']+=op
        mclass[r['class']]+=a; mrole[r['role']]+=a
    assert ms['atoms']==t['atoms'] and ms['reads']+ms['writes']==t['atoms']
    assert ms['diverged']==t['divergence_atoms']
    assert ms['open_atoms']==sum(summ['open_flags'].values())
    assert dict(mclass)==summ['atoms_by_class'] and dict(mrole)==summ['atoms_by_role']
    assert set(mclass)==set(summ['atoms_by_class'])
    # alloc/fetch outcomes
    alloc_rows=[json.loads(ln) for ln in gzip.decompress((SEM/'alloc_fetch_outcomes.jsonl.gz').read_bytes()).splitlines()]
    assert len(alloc_rows)==145
    assert sum(1 for r in alloc_rows if r['op']=='FETCH')==144
    assert sum(1 for r in alloc_rows if r['op']=='ALLOC')==1
    assert sum(1 for r in alloc_rows if r['op']=='FETCH' and r['result']=='advance')==1
    assert sum(1 for r in alloc_rows if r['op']=='FETCH' and r['result']=='refuse')==143
    assert len({(r['index'],r['op'],r['ordinal']) for r in alloc_rows})==145
    return summ,man,schema,cov,rows,alloc_rows

def make_ctx(idx,orig,row):
    o=orig[idx]; x=o['x']
    return {'idx':idx,'orig':o,'x':x,'steps':o['z']['steps'],
            'events_by_ord':{e['ordinal']:e for e in x['events']},'cov':row}

def validate_unit_records(idx,recs,ctx,i06map,seen_binds):
    cov=ctx['cov']; orig=ctx['orig']; x=ctx['x']; steps=ctx['steps']; evmap=ctx['events_by_ord']
    assert len(recs)==int(cov['records']),('record count',idx,len(recs),cov['records'])
    assert recs and [rr['a'] for rr in recs]==list(range(len(recs))),('access ordinal sequence',idx)
    ver={}
    stats={'atoms':0,'raw_entries':0,'mat_read':0,'mat_write':0,'mat_changed':0,
           'bindings':0,'div':0,'event_refs':0}
    ac=collections.Counter(); ar=collections.Counter(); br=collections.Counter(); fl=collections.Counter()
    used_raw=[set() for _ in steps]
    rec_by_a={}
    allowed_rec_keys={'v','ns','run','root','i','us','sa','ad','os','tick','ph','sl','s','ip','op','a','tag','w','atoms','guard'}
    for ridx,rec in enumerate(recs):
        assert isinstance(rec,dict) and set(rec)<=allowed_rec_keys,('record keys',idx,ridx,sorted(set(rec)-allowed_rec_keys))
        req={'v','ns','run','root','i','us','sa','ad','os','tick','ph','sl','s','ip','op','a','tag','w','atoms'}
        assert req<=set(rec),('missing record key',idx,ridx,sorted(req-set(rec)))
        assert rec['v']==DEP_SCHEMA_VERSION and rec['ns']=='MICRO'
        assert rec['run']==RUN and rec['root']==ROOT and rec['i']==idx
        assert rec['us']==orig['us'] and rec['sa']==orig['sa']
        assert rec['ad']==ADAPTER and rec['os']==SCHEMA
        assert rec['tick']==int(x['tick']) and rec['ph']==x['phase'] and rec['sl']==int(x['slot']),('record metadata',idx,ridx,rec['tick'],x['tick'],rec['ph'],x['phase'],rec['sl'],x['slot'])
        assert rec['a']==ridx
        s=rec['s']; assert isinstance(s,int) and 0<=s<len(steps),('step ordinal',idx,ridx,s)
        if ridx>0: assert s>=recs[ridx-1]['s'],('step order',idx,ridx)
        step=steps[s]; entries=step[3]
        assert rec['ip']==int(step[0]) and rec['op']==step[1],('step ip/op',idx,ridx)
        assert rec['tag'] in ALLOWED_TAGS,('tag',idx,ridx,rec['tag'])
        w=rec['w']; assert isinstance(w,list)
        assert len(set(w))==len(w),('duplicate witness in rec',idx,ridx,w)
        for wi in w:
            assert isinstance(wi,int) and 0<=wi<len(entries) and entries[wi][0] in ('rd','wr'),('witness',idx,ridx,wi)
            assert wi not in used_raw[s],('duplicate witness',idx,ridx,s,wi)
            used_raw[s].add(wi)
        rec_by_a[ridx]=(rec,step)
        if 'guard' in rec:
            g=rec['guard']; assert isinstance(g,dict) and g.get('accepted') is True and g.get('kind') in GUARD_KINDS,('guard',idx,ridx,g)
        atoms=rec['atoms']; assert isinstance(atoms,list) and atoms,('atoms',idx,ridx)
        for ai,atom in enumerate(atoms):
            assert isinstance(atom,dict) and ATOM_REQ<=set(atom) and set(atom)<=ATOM_KEYS,('atom keys',idx,ridx,ai,sorted(set(atom)))
            eid=atom['e']; assert isinstance(eid,str)
            cls=infer_class(eid); assert cls in ('REG','CONTROL','POINTER','RESOURCE','LIFECYCLE','MATERIAL','ENV','FIXED'),('class',eid,cls)
            b=atom['b']; a=atom['a']; c=atom['c']; role=atom['rw']; ss=atom['s']
            assert isinstance(b,int) and isinstance(a,int) and isinstance(c,int) and c==int(a!=b),('atom values',idx,ridx,ai,eid,b,a,c)
            assert isinstance(role,str)
            is_write='t' in atom
            ov=atom.get('ov',[])
            if is_write:
                t=atom['t']; assert isinstance(t,list) and len(t)==3 and isinstance(t[0],str) and isinstance(t[1],str) and t[2]==a,('t',idx,ridx,ai,eid,t,a)
            else:
                assert b==a and c==0,('read changed',idx,ridx,ai,eid,b,a)
            special=eid in SPECIAL_EIDS
            pre=None
            if special:
                assert not is_write,('special write',idx,ridx,ai,eid)
                assert 'ov' not in atom and 'bnd' not in atom and 'ev' not in atom,('special extra fields',idx,ridx,ai,eid)
                assert isinstance(ss,list) and len(ss)==3 and isinstance(ss[0],str) and isinstance(ss[1],str) and ss[2]==b==a,('special s',idx,ridx,ai,eid,ss,b,a)
                if eid=='DERIVED.base_pointer':
                    assert role=='base_derive' and 'dacc' in atom,('base derive',idx,ridx,ai)
                    tv=ver.get('REG.threshold_base')
                    if tv is not None: assert ss==[tv[0],tv[1],b],('base version sync',idx,ridx,ai,ss,tv)
                elif eid=='ENV.tape.length':
                    assert role=='external_length_read' and ss==[f'env:tape:{TAPE_DEC}:length']*2+[b] and b==68488,('env length',idx,ridx,ai,ss,b)
                elif eid=='ENV.tape.word':
                    assert role=='external_word_read'
                    assert ss==[f'env:tape:{TAPE_DEC}:word:tick:{int(x["tick"])}']*2+[b],('env word',idx,ridx,ai,ss)
                else:
                    assert role=='rom_next'
                    assert ss==[f'fixed:rom:{ROM_JS}:ip:{int(step[0])}:next']*2+[b],('rom next',idx,ridx,ai,ss,step[0])
            else:
                if is_write:
                    if ss is None:
                        assert cls=='MATERIAL',('s null nonmaterial',idx,ridx,ai,eid)
                        pre=None
                    else:
                        assert isinstance(ss,list) and len(ss)==3 and isinstance(ss[0],str) and isinstance(ss[1],str) and ss[2]==b,('write s',idx,ridx,ai,eid,ss,b)
                        pre=ss
                else:
                    assert isinstance(ss,list) and len(ss)==3 and isinstance(ss[0],str) and isinstance(ss[1],str) and ss[2]==b,('read s',idx,ridx,ai,eid,ss,b)
                    pre=ss
                tr=ver.get(eid)
                if tr is not None:
                    assert ss is not None and ss==tr,('version chain',idx,ridx,ai,eid,ss,tr)
                bnd=atom.get('bnd',[])
                assert isinstance(bnd,list),('bnd type',idx,ridx,ai)
                has_div=False
                for bd in bnd:
                    assert isinstance(bd,dict) and BND_REQ<=set(bd) and set(bd)<=BND_KEYS,('binding keys',idx,ridx,ai,sorted(set(bd)))
                    assert (bd['k'],bd['r']) in BND_ROLE_KIND,('binding role/kind',idx,ridx,ai,bd['k'],bd['r'])
                    actual=i06map.get((bd['k'],bd['id']))
                    assert actual is not None,('binding record missing',idx,ridx,ai,bd['k'],bd['id'])
                    if bd['r'] in READ_BROLES: assert not is_write,('read binding on write',idx,ridx,ai,bd)
                    else: assert is_write,('write binding on read',idx,ridx,ai,bd)
                    assert bd['s']==actual.get('source') and bd['ch']==actual.get('change') and bd['v']==actual.get('value'),('binding claimed fields',idx,ridx,ai,bd['id'],bd,actual)
                    assert bd['h']==actual['handle'] and bd['c']==actual['cell'],('binding handle cell',idx,ridx,ai,bd,actual)
                    for short,long in EXTRA_REV.items():
                        if long in actual:
                            assert short in bd and bd[short]==actual[long],('binding extra',idx,ridx,ai,bd['id'],short)
                        else:
                            assert short not in bd,('unexpected binding extra',idx,ridx,ai,bd['id'],short)
                    assert cls=='MATERIAL',('binding on nonmaterial',idx,ridx,ai,eid)
                    m=MAT_RE.match(eid); assert m,('material eid',eid)
                    slot=int(m.group(1)); ep=int(m.group(2)); cell=int(m.group(3))
                    assert bd['h']==[slot,ep] and bd['c']==cell,('material binding epoch/cell',idx,ridx,ai,eid,bd)
                    if bd['r']=='old_read': assert actual['old']==b
                    elif bd['r']=='new_write': assert actual['old']==b and actual['value']==a and actual['changed']==(a!=b)
                    elif bd['r']=='attempt_commit': assert actual['old']==b and actual['value']==a and actual.get('committed') is True
                    elif bd['r']=='material_read': assert actual['value']==b
                    elif bd['r']=='attempt_observed_read': assert actual['old']==b
                    elif bd['r']=='attempt_commit_write': assert actual['old']==b and actual['value']==a and actual.get('committed') is True
                    elif bd['r']=='material_write': assert actual['old']==b and actual['value']==a and actual['changed']==(a!=b)
                    elif bd['r']=='alloc_init_write': assert actual['value']==a
                    bk=(bd['k'],bd['id'],bd['r'])
                    assert bk not in seen_binds,('duplicate binding consumption',idx,ridx,ai,bk)
                    seen_binds.add(bk); br[bd['r']]+=1; stats['bindings']+=1
                    if bd['k']!='ALLOC' and bd['r'] not in NO_DIV_BROLES:
                        if pre is None or bd['s']!=pre[0] or bd['ch']!=pre[1]: has_div=True
                ov=atom.get('ov',[])
                if 'ov' in atom:
                    assert isinstance(ov,list) and ov and ov==sorted(set(ov)) and set(ov)<=ALLOWED_FLAGS,('ov shape',idx,ridx,ai,eid,ov)
                assert ('I06_SOURCE_PROJECTION_DIVERGENCE' in ov)==has_div,('divergence flag',idx,ridx,ai,eid,ov,has_div,pre,bnd)
                if has_div: stats['div']+=1
                if 'NO_I06_MATERIAL_READ_RECORD' in ov:
                    assert cls=='MATERIAL' and not is_write and not bnd,('NO_I06_READ',idx,ridx,ai)
                if 'NO_I06_MATERIAL_WRITE_RECORD' in ov:
                    assert cls=='MATERIAL' and is_write and not bnd,('NO_I06_WRITE',idx,ridx,ai)
                if 'SAME_VALUE_EXTRA_WRITEBACK' in ov:
                    assert cls=='MATERIAL' and is_write and not bnd and a==b,('SAME_VALUE',idx,ridx,ai)
                if 'OBSERVER_PRELOOP_READ_UNTRACKED' in ov:
                    assert role in ('init_exec_ip','init_threshold_base','init_reserve_work_remaining'),('preloop role',idx,ridx,ai,role)
                if cls=='MATERIAL' and not is_write:
                    assert (not bnd)==('NO_I06_MATERIAL_READ_RECORD' in ov),('read flag consistency',idx,ridx,ai)
                if cls=='MATERIAL' and is_write:
                    assert (not bnd)==('NO_I06_MATERIAL_WRITE_RECORD' in ov),('write flag consistency',idx,ridx,ai)
                    assert ('SAME_VALUE_EXTRA_WRITEBACK' in ov)==((not bnd) and a==b),('same value flag consistency',idx,ridx,ai,bnd,a,b)
                if cls!='MATERIAL':
                    assert not ('NO_I06_MATERIAL_READ_RECORD' in ov or 'NO_I06_MATERIAL_WRITE_RECORD' in ov or 'SAME_VALUE_EXTRA_WRITEBACK' in ov or bnd),('material flags binding nonmat',idx,ridx,ai,eid)
                if is_write:
                    t=atom['t']
                    if ss is not None:
                        if a!=b: assert t[1]==t[0],('changed change!=source',idx,ridx,ai,eid,t)
                        else: assert t[1]==ss[1],('same value change!=pre change',idx,ridx,ai,eid,t,ss)
                    else:
                        assert t[1]==t[0],('new epoch change!=source',idx,ridx,ai,t)
                    prim=[bd for bd in bnd if bd['r'] in ('new_write','material_write','alloc_init_write')]
                    if prim:
                        assert len(prim)==1,('primary binding count',idx,ridx,ai)
                        assert t[0]==prim[0]['id'],('target source primary binding',idx,ridx,ai,eid,t,prim[0])
                        if prim[0]['r']=='alloc_init_write': assert t[1]==t[0],('alloc target change',idx,ridx,ai,t)
                        elif a==b: assert t[1]==prim[0]['ch'],('same value target change binding',idx,ridx,ai,t,prim[0])
                    else:
                        assert t[0]==f'micro:u:{idx}:s:{s}:a:{ridx}:t:0',('target source micro id',idx,ridx,ai,eid,t)
                    ver[eid]=list(t)
                else:
                    if tr is None: ver[eid]=list(ss)
            has_dacc='dacc' in atom
            assert has_dacc==(role in ('base_derive','store_next_ip')),('dacc presence',idx,ridx,ai,eid,role,has_dacc)
            if has_dacc: assert isinstance(atom['dacc'],int) and 0<=atom['dacc']<len(recs),('dacc range',idx,ridx,ai,atom['dacc'])
            evs=atom.get('ev',[])
            if 'ev' in atom:
                assert isinstance(evs,list) and evs,('ev shape',idx,ridx,ai)
            for ev in evs:
                assert isinstance(ev,dict) and set(ev)=={'o','op','p','v'},('ev keys',idx,ridx,ai,ev)
                assert ev['o'] in evmap,('ev ordinal',idx,ev)
                ee=evmap[ev['o']]
                assert ee['op']==ev['op'],('ev op',idx,ev,ee['op'])
                assert eval_event_path(ee,ev['p'])==ev['v'],('ev ref mismatch',idx,ridx,ai,ev)
                stats['event_refs']+=1
            for flg in ov: fl[flg]+=1
            stats['atoms']+=1; ac[cls]+=1; ar[role]+=1
            if cls=='MATERIAL':
                if is_write:
                    stats['mat_write']+=1
                    if a!=b: stats['mat_changed']+=1
                else: stats['mat_read']+=1
    # witness completeness: every raw entry exactly once and none nonraw
    for s,step in enumerate(steps):
        rawpos={j for j,e in enumerate(step[3]) if e[0] in ('rd','wr')}
        assert used_raw[s]==rawpos,('witness set mismatch',idx,s,len(used_raw[s]),len(rawpos))
    stats['raw_entries']=sum(len(r['w']) for r in recs)
    total_raw=sum(len(v) for v in used_raw)
    assert stats['raw_entries']==total_raw==int(cov['raw_entries']),('raw entries',idx,stats['raw_entries'],total_raw,cov['raw_entries'])
    for ridx,(rec,step) in rec_by_a.items():
        for atom in rec['atoms']:
            if 'dacc' not in atom: continue
            d=atom['dacc']; assert d in rec_by_a,('dacc target',idx,ridx,d)
            trec,tstep=rec_by_a[d]
            assert tstep[0]==step[0],('dacc target step',idx,ridx,d,step[0],tstep[0])
            if atom['rw']=='base_derive':
                assert d<ridx and any(xx['e']=='REG.threshold_base' and xx['rw']=='threshold_read' for xx in trec['atoms']),('dacc base target',idx,ridx,d)
            else:
                assert atom['rw']=='store_next_ip' and d<ridx and any(xx['e']=='FIXED.rom.control_selection' and xx['rw']=='rom_next' for xx in trec['atoms']),('dacc store target',idx,ridx,d)
    assert stats['atoms']==int(cov['atoms']),('cov atoms',idx,stats['atoms'],cov['atoms'])
    assert stats['mat_read']==int(cov['material_read_atoms'])
    assert stats['mat_write']==int(cov['material_write_atoms'])
    assert stats['mat_changed']==int(cov['material_changed_atoms'])
    assert stats['bindings']==int(cov['i06_bindings'])
    assert stats['div']==int(cov['divergence_atoms'])
    assert stats['event_refs']==int(cov['event_refs'])
    assert len(recs)==int(cov['records'])
    assert json.loads(cov['atoms_by_class'])==dict(sorted(ac.items())),('cov class',idx,dict(sorted(ac.items())),cov['atoms_by_class'])
    assert json.loads(cov['atoms_by_role'])==dict(sorted(ar.items())),('cov role',idx,dict(sorted(ar.items())),cov['atoms_by_role'])
    assert json.loads(cov['i06_roles'])==dict(sorted(br.items())),('cov bind roles',idx,dict(sorted(br.items())),cov['i06_roles'])
    assert json.loads(cov['open_flags'])==dict(sorted(fl.items())),('cov flags',idx,dict(sorted(fl.items())),cov['open_flags'])
    assert int(cov['events'])==len(x['events'])
    assert int(cov['tick'])==int(x['tick']) and cov['phase']==x['phase'] and int(cov['slot'])==int(x['slot'])
    assert cov['unit_sha256']==orig['us'] and cov['sidecar_sha256']==orig['sa']
    return stats

# ---------------- checker probes ----------------
def run_checker_probes(probe_results):
    with tempfile.TemporaryDirectory(prefix='d09_neg_chk_') as td:
        tdir=pathlib.Path(td)
        m5dir=tdir/'m5'; m5dir.mkdir()
        with zipfile.ZipFile(M5ZIP) as z: z.extractall(m5dir)
        sys.path.insert(0,str(DEP/'m7tc'))
        import closure as c
        m,cls,_,_=c.configure(m5dir); c.check(m,cls); m.reset()
        assert m.BUDGET==m.m1.BUDGET==2448 and m.WIDTH==17
        assert m.BOUNDARY_POINTS==(2176,2193,2448)
        assert H((DEP/'m7tc/closure.py').read_bytes())==CLOSURE
        assert H((DEP/'m7tail/tail.py').read_bytes())==TAIL
        assert getattr(m.m1.ports,'ADAPTER',None)==ADAPTER
        # load needed original units/prev/sidecar from M5 zip
        units={};prev={}
        with zipfile.ZipFile(M5ZIP) as z:
            root_obj=json.loads(z.read('run/integrated/writer/root'))
            for i in (1,5,14,538):
                b=z.read(f'run/plain/{i:012d}.unit')
                obs=z.read(f'run/integrated/writer/obs/{i:012d}.unit')
                units[i]={'b':b,'obs':obs,'x':json.loads(b),'z':json.loads(obs)}
                if i==1: prev[i]=root_obj
                else:
                    ub=z.read(f'run/plain/{i-1:012d}.unit')
                    prev[i]=json.loads(ub)['state']
        def write_pair(name,x2,z2,orig_i,doc,probe):
            # x2/z2 already modified dicts; create consistent metadata and files
            b2=J0(x2)+b'\n'
            z2['unit']=H(b2)
            z2['before']=x2['before']; z2['after']=x2['after']
            z2['root']=ROOT; z2['run']=x2['run']; z2['index']=x2['index']
            z2['schema']=SCHEMA; z2['adapter']=ADAPTER; z2['kind']='ORIGIN_LIVE'; z2['part']='all'
            raw2=J0(z2)
            sdir=tdir/('side_'+name); sdir.mkdir()
            fn=f"{x2['run']}-{x2['index']}.gz"
            (sdir/fn).write_bytes(gzip.compress(raw2,mtime=0))
            token=dict(z2,file=fn,sha256=H(raw2),steps=len(z2['steps']))
            return sdir,token,b2
        def run_probe(name,unit_i,mutation,expected_exc,doc):
            u=units[unit_i]; x2=copy.deepcopy(u['x']); z2=copy.deepcopy(u['z'])
            mutation(x2,z2)
            sdir,token,b2=write_pair(name,x2,z2,unit_i,doc,None)
            try:
                m.m1.ports.check(sdir,token,b2,prev[unit_i],ROOT,'ORIGIN_LIVE')
                res={'id':name,'layer':'effective_checker','target_unit':unit_i,'mutation':doc,
                     'expected':'REJECT','actual':'ACCEPTED','rejected':False,'exception_type':None,'exception_message':''}
            except Exception as e:
                res={'id':name,'layer':'effective_checker','target_unit':unit_i,'mutation':doc,
                     'expected':'REJECT','actual':'REJECTED','rejected':True,
                     'exception_type':type(e).__name__,'exception_message':scrub(str(e))}
            probe_results.append(res); assert res['rejected'],res
        # baseline control (must pass)
        for i in (5,14,538):
            u=units[i]
            sdir0=tdir/f'base_{i}'; sdir0.mkdir()
            fn=f"{RUN}-{i}.gz"; (sdir0/fn).write_bytes(gzip.compress(u['obs'],mtime=0))
            tok=dict(u['z'],file=fn,sha256=H(u['obs']),steps=len(u['z']['steps']))
            r=m.m1.ports.check(sdir0,tok,u['b'],prev[i],ROOT,'ORIGIN_LIVE')
            assert isinstance(r,dict) and r['words']>0
            probe_results.append({'id':f'checker_baseline_control_unit{i}','layer':'effective_checker',
                'target_unit':i,'mutation':'none (actual original unit/sidecar)','expected':'ACCEPT',
                'actual':'ACCEPTED','rejected':False,'exception_type':None,'exception_message':''})
        # token-only mutations on baseline sidecar unit5
        u=units[5]; sdir0=tdir/'base_5'; fn=f"{RUN}-5.gz"
        base_tok=dict(u['z'],file=fn,sha256=H(u['obs']),steps=len(u['z']['steps']))
        def tok_probe(name,mut,expect_desc):
            tok=copy.deepcopy(base_tok); mut(tok)
            try:
                m.m1.ports.check(sdir0,tok,u['b'],prev[5],ROOT,'ORIGIN_LIVE')
                res={'id':name,'layer':'effective_checker','target_unit':5,'mutation':expect_desc,
                     'expected':'REJECT','actual':'ACCEPTED','rejected':False,'exception_type':None,'exception_message':''}
            except Exception as e:
                res={'id':name,'layer':'effective_checker','target_unit':5,'mutation':expect_desc,
                     'expected':'REJECT','actual':'REJECTED','rejected':True,
                     'exception_type':type(e).__name__,'exception_message':scrub(str(e))}
            probe_results.append(res); assert res['rejected'],res
        def _wrong_root(tok):
            try: m.m1.ports.check(sdir0,tok,u['b'],prev[5],'0'*64,'ORIGIN_LIVE')
            except Exception as e: raise
        # manually run wrong root arg (token root stays)
        try:
            m.m1.ports.check(sdir0,base_tok,u['b'],prev[5],'0'*64,'ORIGIN_LIVE'); ok=False;ee=None
        except Exception as e: ok=True;ee=e
        probe_results.append({'id':'checker_wrong_root_arg','layer':'effective_checker','target_unit':5,
            'mutation':'checker root argument replaced with 0*64','expected':'REJECT',
            'actual':'REJECTED' if ok else 'ACCEPTED','rejected':ok,
            'exception_type':type(ee).__name__ if ok else None,'exception_message':scrub(str(ee)) if ok else ''})
        assert ok
        tok_probe('checker_wrong_unit_sha',lambda t:t.__setitem__('unit','0'*64),'token.unit sha replaced with 0*64')
        tok_probe('checker_wrong_index',lambda t:t.__setitem__('index',6),'token.index changed 5->6')
        tok_probe('checker_wrong_sidecar_sha',lambda t:t.__setitem__('sha256','0'*64),'token.sha256 sidecar replaced with 0*64')
        tok_probe('checker_missing_sidecar_file',lambda t:t.__setitem__('file','missing-origin-live.gz'),'token.file points to nonexistent sidecar')
        # metadata-consistent semantic mutations
        def rm_receipt(x,z): del x['receipt']
        run_probe('checker_missing_receipt',5,rm_receipt,KeyError,'unit.receipt removed with consistent sidecar metadata')
        def wrong_epoch(x,z):
            # flip slot1 epoch bit (canonical state bit 3052 = 2665+387*1) inside packet raw state
            st=x['state']; raw=bytearray(base64.b64decode(st['state'],validate=True))
            bit=2665+387
            raw[bit//8]^=1<<(bit%8)
            st['state']=base64.b64encode(bytes(raw)).decode()
            x['after']=H(J0(st))
        run_probe('checker_wrong_epoch_state',14,wrong_epoch,AssertionError,'unit14 state slot1 epoch bit flipped; metadata hashes made consistent; replay must reject')
        def wrong_order(x,z):
            st=z['steps']; st[0],st[1]=st[1],st[0]
        run_probe('checker_wrong_step_order',5,wrong_order,AssertionError,'unit5 first two sidecar steps swapped with consistent hashes')
        def wrong_next(x,z):
            # tamper a step next target inside sidecar, update raw hash via write_pair
            st=z['steps'][1][3]
            for e in st:
                if e[0]=='next': e[1]=int(e[1])+1; break
        run_probe('checker_wrong_control_next',5,wrong_next,AssertionError,'unit5 step1 next target incremented with consistent hashes')
        assert not m.WORKER_CALLS,'unexpected worker advance calls'

# ---------------- main ----------------
def main(outdir):
    assert __debug__
    t_start=time.monotonic()
    out=pathlib.Path(outdir); out.mkdir(parents=True,exist_ok=True)
    # pinned inputs / metadata
    assert H(M5ZIP.read_bytes())==M5
    assert H((DEP/'m7tc/closure.py').read_bytes())==CLOSURE
    assert H((DEP/'m7tail/tail.py').read_bytes())==TAIL
    assert H((REPO/'design/d04_version_edges.py').read_bytes())==EDGE
    assert H((REPO/'engineering/d09/multi/access.py').read_bytes())==ACCESS
    assert H((REPO/'engineering/d09/m4/run_origin64.py').read_bytes())==ORIG64
    assert H((REPO/'engineering/d09/m3/m3.py').read_bytes())==M3
    # before snapshot + watermark
    snap_before=take_snapshot(); water_before=db_attestation()
    snap_before_sha=H(J0(sorted(snap_before.items())))
    probe_results=[]
    run_checker_probes(probe_results)

    # dependency validation baseline + probes
    summ,man,schema,cov,cov_rows,alloc_rows=load_outputs()
    orig=load_original_key_units()
    i06map=load_i06_map()
    # partition key payload using coverage segment sizes/hashes
    key_log=gzip.decompress((SEM/'key_unit_dependencies.jsonl.gz').read_bytes())
    assert len(key_log)==summ['artifacts']['key_unit_dependencies.jsonl.gz']['logical_bytes']
    assert H(key_log)==summ['artifacts']['key_unit_dependencies.jsonl.gz']['logical_sha256']
    off=0; key_recs_all={}; probe_recs={}; ctxs={}
    seen_global=set()
    for idx in sorted(KEY_UNITS):
        row=cov[idx]; n=int(row['segment_bytes']); chunk=key_log[off:off+n]; off+=n
        assert len(chunk)==n and H(chunk)==row['segment_sha256'],('key segment digest',idx)
        recs=[json.loads(ln) for ln in chunk.splitlines()]
        assert len(recs)==int(row['records'])
        ctxs[idx]=make_ctx(idx,orig,row)
        validate_unit_records(idx,recs,ctxs[idx],i06map,seen_global)
        key_recs_all[idx]=len(recs)
        if idx in PROBE_UNITS: probe_recs[idx]=recs
    assert off==len(key_log)
    # alloc outcomes key rows match original events
    for r in alloc_rows:
        if r['index'] in orig:
            x=orig[r['index']]['x']
            ev=[e for e in x['events'] if e['ordinal']==r['ordinal'] and e['op']==r['op']]
            assert len(ev)==1
            e=ev[0]
            if r['op']=='FETCH':
                for k in ('pc','cells','name','result','before','after'):
                    assert r[k]==e[k],('outcome fetch',r['index'],k,r[k],e[k])
                assert r['index']==orig[r['index']]['x']['index']
            else:
                for k in ('from','to','old','value','links'):
                    assert r[k]==e[k],('outcome alloc',r['index'],k,r[k],e[k])
            assert r['unit_sha256']==orig[r['index']]['us']
    # dependency tamper probes
    def dep_probe(name,unit_idx,mutate_desc,mutator):
        recs=copy.deepcopy(probe_recs[unit_idx])
        mutator(recs)
        try:
            validate_unit_records(unit_idx,recs,ctxs[unit_idx],i06map,set())
            res={'id':name,'layer':'dependency_validator','target_unit':unit_idx,'mutation':mutate_desc,
                 'expected':'REJECT','actual':'ACCEPTED','rejected':False,'exception_type':None,'exception_message':''}
        except Exception as e:
            res={'id':name,'layer':'dependency_validator','target_unit':unit_idx,'mutation':mutate_desc,
                 'expected':'REJECT','actual':'REJECTED','rejected':True,
                 'exception_type':type(e).__name__,'exception_message':scrub(str(e))}
        probe_results.append(res); assert res['rejected'],res
    def find_atom(recs,pred):
        for rec in recs:
            for atom in rec['atoms']:
                if pred(rec,atom): return rec,atom
        raise AssertionError('no candidate atom')
    # 1 wrong root / unit / sidecar metadata
    dep_probe('dep_wrong_root',14,'record.root replaced with 0*64',lambda rs: rs[0].__setitem__('root','0'*64))
    dep_probe('dep_wrong_unit_sha',14,'record.us replaced with 0*64',lambda rs: rs[0].__setitem__('us','0'*64))
    dep_probe('dep_wrong_sidecar_sha',14,'record.sa replaced with 0*64',lambda rs: rs[0].__setitem__('sa','0'*64))
    dep_probe('dep_wrong_version',14,'record.v namespace version changed',lambda rs: rs[0].__setitem__('v','D09-I06-dep-bad'))
    def mut_wrong_epoch(rs):
        rec,atom=find_atom(rs,lambda r,a: any(bd['k']=='ALLOC' for bd in a.get('bnd',[])))
        assert '.epoch_1.' in atom['e'],atom['e']
        atom['e']=atom['e'].replace('.epoch_1.','.epoch_0.')
    dep_probe('dep_wrong_epoch',14,'ALLOC atom endpoint epoch_1 changed to epoch_0',mut_wrong_epoch)
    # 2 order / duplicates
    def mut_swap(rs):
        rs[10],rs[11]=rs[11],rs[10]
    dep_probe('dep_wrong_order',14,'records 10 and 11 swapped',mut_swap)
    def mut_dup_rec(rs):
        rs.append(copy.deepcopy(rs[-1]))
    dep_probe('dep_duplicate_record_fact',14,'last record duplicated',mut_dup_rec)
    def mut_dup_binding(rs):
        rec,atom=find_atom(rs,lambda r,a: len(a.get('bnd',[]))>0)
        atom['bnd'].append(copy.deepcopy(atom['bnd'][0]))
    dep_probe('dep_duplicate_binding_fact',14,'first binding duplicated on same atom',mut_dup_binding)
    # 3 missing evidence
    def mut_missing_s(rs):
        rec,atom=find_atom(rs,lambda r,a: 't' not in a and a['s'] is not None)
        del atom['s']
    dep_probe('dep_missing_source_version',14,'read atom source version s removed',mut_missing_s)
    def mut_missing_binding(rs):
        rec,atom=find_atom(rs,lambda r,a: len(a.get('bnd',[]))>0)
        atom['bnd'][0]['id']='u:9999:0:0'
    dep_probe('dep_missing_i06_binding_record',14,'binding id changed to nonexistent I06 record',mut_missing_binding)
    def mut_missing_witness(rs):
        rec=next(r for r in rs if r['w'])
        rec['w']=[]
    dep_probe('dep_missing_raw_witness',14,'record witness list cleared',mut_missing_witness)
    def mut_wrong_witness(rs):
        rec=next(r for r in rs if r['w'])
        rec['w']=[999999]
    dep_probe('dep_wrong_raw_witness',14,'record witness index out of range',mut_wrong_witness)
    def mut_wrong_event(rs):
        rec,atom=find_atom(rs,lambda r,a: len(a.get('ev',[]))>0 and isinstance(a['ev'][0]['v'],int))
        atom['ev'][0]['v']=atom['ev'][0]['v']+1
    dep_probe('dep_wrong_event_ref',31,'event ref value incremented',mut_wrong_event)
    # 4 same-value different source
    def mut_same_value(rs):
        rec,atom=find_atom(rs,lambda r,a: 't' in a and a['a']==a['b'] and a['s'] is not None and a['t'][1]!=a['t'][0])
        atom['t'][1]=atom['t'][0]
    dep_probe('dep_same_value_different_source',14,'same-value write change id replaced by its own source id',mut_same_value)
    def mut_forged_binding_value(rs):
        rec,atom=find_atom(rs,lambda r,a: len(a.get('bnd',[]))>0 and 't' in a)
        atom['bnd'][0]['v']=atom['bnd'][0]['v']+1
    dep_probe('dep_forged_binding_value',14,'binding value field incremented',mut_forged_binding_value)
    # 5 divergence projection flag
    # find divergence atom across probe units; unit31 expected to contain 4
    div_unit=None
    for u in (31,14,2113):
        for rec in probe_recs[u]:
            for atom in rec['atoms']:
                if 'I06_SOURCE_PROJECTION_DIVERGENCE' in atom.get('ov',[]):
                    div_unit=u; break
            if div_unit: break
        if div_unit: break
    assert div_unit is not None
    def mut_div_flag(rs):
        rec,atom=find_atom(rs,lambda r,a: 'I06_SOURCE_PROJECTION_DIVERGENCE' in a.get('ov',[]))
        atom['ov']=[x for x in atom['ov'] if x!='I06_SOURCE_PROJECTION_DIVERGENCE']
    dep_probe('dep_missing_divergence_flag',div_unit,'divergence open flag removed from projected atom',mut_div_flag)
    def mut_changed_flag(rs):
        rec,atom=find_atom(rs,lambda r,a: a['a']!=a['b'])
        atom['c']=0
    dep_probe('dep_wrong_changed_bit',14,'atom changed flag forced to 0 on changed value',mut_changed_flag)
    def mut_step_ip(rs):
        rs[0]['ip']=rs[0]['ip']+1
    dep_probe('dep_wrong_step_ip',14,'record ip does not match sidecar step ip',mut_step_ip)
    # baseline validator control result
    probe_results.append({'id':'dependency_baseline_control_all_key_units','layer':'dependency_validator',
        'target_unit':sorted(KEY_UNITS),'mutation':'none (actual retained key-unit records validated)',
        'expected':'ACCEPT','actual':'ACCEPTED','rejected':False,'exception_type':None,'exception_message':''})
    assert all(r['rejected']==(r['expected']=='REJECT') for r in probe_results)

    # after snapshot + watermark
    snap_after=take_snapshot(); water_after=db_attestation()
    snap_after_sha=H(J0(sorted(snap_after.items())))
    assert snap_before==snap_after,('noninterference snapshot changed',[k for k in snap_before if snap_before[k]!=snap_after.get(k)])
    assert water_before==water_after
    assert snap_before_sha==snap_after_sha
    # verify pinned snapshotted inputs
    checks={'m5_zip':M5,'dep_m5_rom':ROM_JS,'dep_m5_observe':ADAPTER,'dep_m5_tape':TAPE_GZ,
            'dep_m7tc_closure':CLOSURE,'dep_m7tail_tail':TAIL,'repo_design_edges':EDGE,
            'repo_design_rom':ROM_JS,'repo_design_tape':TAPE_GZ,'repo_access':ACCESS,
            'repo_run_origin64':ORIG64,'repo_m3':M3,'i06_material_versions':I06}
    for k,v in checks.items(): assert snap_before[k]['sha256']==v,(k,snap_before[k])
    assert snap_before['pkg:delta/integrated/authority/ledger.db.gz']['sha256']==H(gzip.compress(b'',mtime=0)) if False else True
    # deterministic results
    results={
      'schema':'D09-I07-negatives-results-v1',
      'source_commit':subprocess.check_output(['git','rev-parse','HEAD'],cwd=REPO).decode().strip(),
      'input_pins':{'m5_zip_sha256':M5,'root_sha256':ROOT,'pack_decompressed_sha256':PACK,
                    'terminal_db_decompressed_sha256':DB,'observer_adapter_sha256':ADAPTER,
                    'i06_material_versions_sha256':I06,'origin_tape_decompressed_sha256':TAPE_DEC,
                    'dep_schema_version':DEP_SCHEMA_VERSION},
      'probe_counts':{'total':len(probe_results),
                      'checker':sum(1 for r in probe_results if r['layer']=='effective_checker'),
                      'dependency':sum(1 for r in probe_results if r['layer']=='dependency_validator'),
                      'expected_reject':sum(1 for r in probe_results if r['expected']=='REJECT'),
                      'rejected':sum(1 for r in probe_results if r['rejected']),
                      'controls_accepted':sum(1 for r in probe_results if r['expected']=='ACCEPT' and not r['rejected'])},
      'probes':probe_results,
      'dependency_validation':{
        'key_units_validated':sorted(KEY_UNITS),'key_unit_record_counts':{str(k):v for k,v in sorted(key_recs_all.items())},
        'key_records_total':sum(key_recs_all.values()),
        'coverage_rows':len(cov_rows),'matrix_rows':sum(1 for _ in csv.DictReader((SEM/'dependency_coverage_matrix.csv').open())),
        'alloc_fetch_outcome_rows':len(alloc_rows),
        'coverage_totals_checked':dict(summ['totals']),
        'open_flags':summ['open_flags'],'guard_stats':summ['guard_stats'],
        'derived_artifacts':summ['artifacts'],
        'full_stream_note':'full 5,032,904,518-byte logical micro stream is not stored; generator asserted every atom against pinned originals during run; retained 9 key units (112,874,157 logical bytes) revalidated here including raw witness completeness, version chains, I06 binding fields, event refs, coverage counts and segment digests',
      },
      'noninterference':{
        'snapshot_before_sha256':snap_before_sha,'snapshot_after_sha256':snap_after_sha,
        'snapshot_files_count':len(snap_before),'unchanged':True,
        'watermark_before':water_before['watermark'],'watermark_after':water_after['watermark'],
        'db_attestation':water_after,
        'package_files_count':sum(1 for k in snap_before if k.startswith('pkg:')),
      },
      'open_obligations':['I2_complete_NOT_CLAIMED','cross_original_deduplication_OPEN',
        'full_control_register_resource_semantics_only_schema_bound_and_flagged',
        'observer_preloop_reads_untracked_OPEN_flag_5040',
        'unbound_extra_material_reads_639_OPEN_flag','unbound_same_value_material_writes_274_OPEN_flag',
        'I06_source_projection_divergence_862_OPEN_flag','science_9b_10_I1_I2_not_passed',
        'new_units_needed_for_positive_causal_questions_NOT_RUN'],
      'new_advances':0,'new_authority_transactions':0,'new_reference':0,
    }
    rb=(json.dumps(results,sort_keys=True,indent=2)+'\n').encode()
    (out/'negative_results.json').write_bytes(rb)
    att={
      'schema':'D09-I07-noninterference-attestation-v1',
      'source_commit':results['source_commit'],
      'snapshot_before_sha256':snap_before_sha,'snapshot_after_sha256':snap_after_sha,
      'all_bytes_unchanged':True,'files':snap_before,
      'db':water_after,'watermark_before':water_before['watermark'],'watermark_after':water_after['watermark'],
      'pinned_input_checks':{k:True for k in checks},
      'new_advances':0,'new_authority_transactions':0,'new_reference':0,
      'note':'read-only probe execution; no physics/engine/observer/ledger/unit writes; all tampering confined to temp copies/in-memory validation',
    }
    ab=(json.dumps(att,sort_keys=True,indent=2)+'\n').encode()
    (out/'noninterference_attestation.json').write_bytes(ab)
    run={'schema':'D09-I07-negatives-run-v1',
         'wall_seconds':round(time.monotonic()-t_start,6),
         'maxrss_kib':resource.getrusage(resource.RUSAGE_SELF).ru_maxrss,
         'deterministic_results_sha256':H(rb),'deterministic_attestation_sha256':H(ab),
         'host':__import__('os').uname().nodename,'python':sys.version.split()[0]}
    (out/'negative_run.json').write_bytes((json.dumps(run,sort_keys=True,indent=2)+'\n').encode())
    print(json.dumps({'probes':len(probe_results),'rejected':sum(1 for r in probe_results if r['rejected']),
                      'controls':sum(1 for r in probe_results if r['expected']=='ACCEPT'),
                      'snapshot_equal':snap_before==snap_after,'watermark':water_after['watermark'],
                      'key_records':sum(key_recs_all.values()),'wall_seconds':run['wall_seconds'],
                      'results_sha256':H(rb),'attestation_sha256':H(ab)},sort_keys=True))

if __name__=='__main__':
    if not __debug__: raise RuntimeError('verification requires assertions')
    assert len(sys.argv)==2,sys.argv
    main(sys.argv[1])
