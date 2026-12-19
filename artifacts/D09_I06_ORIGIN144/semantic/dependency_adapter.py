"""I-07 Work-2: executable I-06 material dependency adapter over all 2448 certified histories.

Read-only over original M5 zip / g8 pack / I06 material_versions export / design tape+ROM.
Builds actual micro-access dependency records with endpoint, slice, source/target version,
I06 material binding or explicit OPEN flag, event subrefs, guard/reserve evidence and
per-unit coverage/segment digests. No new advances/transactions/reference.
"""
import base64,bisect,collections,csv,gzip,hashlib,json,pathlib,resource,struct,sys,tempfile,time,zipfile

H=lambda b:hashlib.sha256(b).hexdigest()
J=lambda x:json.dumps(x,ensure_ascii=False,separators=(',',':'),sort_keys=True).encode()
J0=lambda x:json.dumps(x,ensure_ascii=False,separators=(',',':')).encode()
M64=(1<<64)-1
M=(1<<64)-1
K=19
UNIT=1<<19
LANE=0xffffffff<<19
I_BIT=2387  # work_remaining absolute bit start (word37 bits19..50)
M5='e8a13146289e9aabc1bd39d7e67314b17c4bea18a42c25827a540b5ddc42a766'
ROOT='a13d7ab292472a052714c68fcac44728dc0649da00778eabc036463579219636'
PACK='6499246edbf92071fc93aa65c6b5a11544efbb12f47080e4cb87766afb813771'
EDGE='0efc900c0948e9e8aa934d17b73fc20bf7307a75cb3a809af7b1272638454a8d'
ADAPTER='f46f613bdb18621f5a630d1a578bd29340fdb632fe5292b807fa09d765b01148'
TAPE_GZ='cdee7601150cea51c5c996023358e69bcc61d29b44c791420303b0a86c24a5cd'
TAPE_DEC='85d4f67ddd1a48f326b8fd38b3c4855cac41b8ca210f4bd9966347f3cf13cc11'
ROM_JS='7f76d5fa6f82106416932383f6f83914d9ca3e01333547eaca3c3cee93b48a71'
SCHEMA='D09-rom-word-v1'
I06='e39dbb29b85b10b119a56397e5fce56168b1409612b55dc32b876923a8fe7e54'
RUN='D04-origin-200-v1'
CAPS=[1024,32,2048,512,6144,1072,1024]
B_SLOT=2665; N_SLOT=387; C_SLOTS=3
W_RESERVE=4096+16384*C_SLOTS
REPO=pathlib.Path('/root/chatgpt_asm')
PKG=REPO/'artifacts/D09_M7_TAIL_ADMISSION_PREREG/m7tg_2448'
DEP=pathlib.Path('/tmp/d09_m7te_audit')
M5ZIP=pathlib.Path('/tmp/ASM_M5_ORIGIN128_complete_CORE.zip')
I06FILE=pathlib.Path('/tmp/i06_rerun_check/material_versions.jsonl')
KEY_UNITS={1,5,11,14,31,538,1082,2102,2113}
DEP_SCHEMA_VERSION='D09-I06-dep-v1'
EXTRA_SHORT={'old':'o','changed':'d','committed':'m','actor':'ac','pc':'pc'}

# ---------------- layout endpoints ----------------
# non-material registry: tuples (id, cls, start, length)
FIXED_EPS=[
 ('CONTROL.phase','CONTROL',2048,3),
 ('CONTROL.tick_cursor','CONTROL',2051,64),
 ('REG.input_scalar','REG',2115,21),
 ('CONTROL.active_mask','CONTROL',2136,243),
 ('POINTER.slot_cursor','POINTER',2379,8),
 ('RESOURCE.work_remaining','RESOURCE',2387,32),
 ('CONTROL.terminal','CONTROL',2419,3),
 ('RESOURCE.occupied_at_start_mask','RESOURCE',2422,243),
]
for i in range(30):
    FIXED_EPS.append((f'REG.scratch_word_{i}','REG',64*i,64))
FIXED_EPS.append(('REG.exec_ip','REG',1920,64))
FIXED_EPS.append(('REG.threshold_base','REG',1984,64))
for s in range(C_SLOTS):
    b=B_SLOT+N_SLOT*s
    FIXED_EPS += [
      (f'LIFECYCLE.slot_{s}.epoch','LIFECYCLE',b+0,32),
      (f'LIFECYCLE.slot_{s}.status','LIFECYCLE',b+32,2),
      (f'CONTROL.slot_{s}.pc','CONTROL',b+218,4),
      (f'CONTROL.slot_{s}.p0','CONTROL',b+222,7),
      (f'CONTROL.slot_{s}.p1','CONTROL',b+229,7),
      (f'CONTROL.slot_{s}.r0','CONTROL',b+236,2),
      (f'CONTROL.slot_{s}.r1','CONTROL',b+238,2),
      (f'CONTROL.slot_{s}.parent','CONTROL',b+240,41),
      (f'CONTROL.slot_{s}.child','CONTROL',b+281,41),
      (f'CONTROL.slot_{s}.fault','CONTROL',b+322,1),
      (f'LIFECYCLE.slot_{s}.born_tick','LIFECYCLE',b+323,64),
    ]
FIXED_EPS.append(('UNMAPPED.state_padding','UNMAPPED',3826,14))
# material templates (dynamic epoch endpoint ids)
MAT_EPS=[]
for s in range(C_SLOTS):
    b=B_SLOT+N_SLOT*s+34
    for k in range(92):
        MAT_EPS.append((s,k,b+2*k,2))
# full registry for range atomization
REG=[];
for eid,cls,st,ln in FIXED_EPS:
    REG.append({'id':eid,'cls':cls,'start':st,'len':ln,'slot':None,'k':None})
for s,k,st,ln in MAT_EPS:
    REG.append({'id':None,'cls':'MATERIAL','start':st,'len':ln,'slot':s,'k':k})
REG.sort(key=lambda x:x['start'])
REG_STARTS=[e['start'] for e in REG]
CLASS_BY_EP={e:'CONTROL' for e in []}
for eid,cls,st,ln in FIXED_EPS: CLASS_BY_EP[eid]=cls
CLASS_BY_EP['DERIVED.base_pointer']='POINTER'
CLASS_BY_EP['ENV.tape.length']='ENV'
CLASS_BY_EP['ENV.tape.word']='ENV'
CLASS_BY_EP['FIXED.rom.control_selection']='FIXED'
EP_META={eid:(cls,st,ln) for eid,cls,st,ln in FIXED_EPS}
MAT_META={(s,k):(st,ln) for s,k,st,ln in MAT_EPS}

def mat_eid(s,ep,k): return f'MATERIAL.slot_{s}.epoch_{ep}.cell_{k}'

def getbits_state(words,oldmap,start,length):
    v=0;sh=0;q=start;n=length
    while n>0:
        wi=q>>6;off=q&63;take=min(n,64-off)
        w=oldmap.get(wi,words[wi]) if oldmap is not None else words[wi]
        v |= ((w>>off)&((1<<take)-1))<<sh
        q+=take;n-=take;sh+=take
    return v

def getbits_plain(words,start,length):
    return getbits_state(words,None,start,length)

def image_words(raw):
    x=int.from_bytes(raw,'little')
    y=(x>>2665<<2665)|((x&((1<<617)-1))<<2048)|((x>>617)&((1<<2048)-1))
    return [(y>>i)&M64 for i in range(0,3840,64)]

def state_raw(pkt):
    if isinstance(pkt,dict): return base64.b64decode(pkt['state'],validate=True)
    return base64.b64decode(pkt,validate=True)

def state_words(pkt):
    return image_words(state_raw(pkt))

# ---------------- event refs ----------------
def eval_event_path(e,path):
    # supports a.b, a[i], a[i][j], word[i]
    if path=='to': return e['to']
    parts=path.split('.')
    cur=e
    for p in parts:
        # parse name[idx][idx2]...
        name=p.split('[')[0]
        cur=cur[name]
        rest=p[len(name):]
        while rest.startswith('['):
            j=rest.index(']'); idx=int(rest[1:j])
            cur=cur[idx]; rest=rest[j+1:]
    return cur

def make_ev(events_by_ord,ordinal,op,path,v):
    assert ordinal in events_by_ord,(ordinal,list(events_by_ord))
    e=events_by_ord[ordinal]
    assert e['op']==op,(e['op'],op)
    got=eval_event_path(e,path)
    assert got==v,(ordinal,op,path,got,v)
    return {'o':ordinal,'op':op,'p':path,'v':v}

# ---------------- I06 load ----------------
def load_i06():
    assert H(I06FILE.read_bytes())==I06
    recs=collections.defaultdict(list)
    allrecs=[]; seen=set()
    for ln in I06FILE.read_bytes().splitlines():
        e=json.loads(ln)
        assert e['root']==ROOT and e['run']==RUN
        key=(e['kind'],e['id'])
        assert key not in seen,('dup i06',key);seen.add(key)
        if e['kind']=='ROOT':
            assert e['id']==f"root:0:1:{e['cell']}" and e['handle']==[0,1] and e['source'] is None and e['change'] is None
            recs[0].append(e)
        else:
            u=int(e['id'].split(':')[1]); recs[u].append(e)
        allrecs.append(e)
    assert len(allrecs)==21503
    root=recs[0]
    assert len(root)==92 and sorted(r['cell'] for r in root)==list(range(92))
    return recs,root,allrecs

def build_unit_i06(recs):
    d={'kind':'none'}
    by=collections.defaultdict(list)
    for r in recs: by[r['kind']].append(r)
    if by.get('INPUT_COMMIT'):
        assert len(by['INPUT_COMMIT'])==48 and len(by['INPUT_ATTEMPT'])==48
        cm={r['cell']:r for r in by['INPUT_COMMIT']}
        am={r['cell']:r for r in by['INPUT_ATTEMPT']}
        assert sorted(cm)==list(range(48))==sorted(am)
        d={'kind':'input','commit':cm,'attempt':am}
    elif by.get('GATE_READ'):
        assert len(by['GATE_READ'])==48
        rm={r['cell']:r for r in by['GATE_READ']}
        assert sorted(rm)==list(range(48))
        assert len(by['GATE_ATTEMPT'])<=1 and len(by['GATE_COMMIT'])<=1
        d={'kind':'gate','read':rm,'attempt':by['GATE_ATTEMPT'][0] if by['GATE_ATTEMPT'] else None,
           'commit':by['GATE_COMMIT'][0] if by['GATE_COMMIT'] else None,
           'read_done':set(),'attempt_read_done':False,'commit_done':False,'attempt_write_done':False}
    elif by.get('FETCH'):
        assert len(by['FETCH'])==4
        fm={r['cell']:r for r in by['FETCH']}
        assert len(fm)==4
        al={r['cell']:r for r in by['ALLOC']}
        if by['ALLOC']: assert len(al)==92 and sorted(al)==list(range(92))
        d={'kind':'isa','fetch':fm,'alloc':al,'alloc_done':set(),'fetch_done':set()}
    else:
        assert not any(v for k,v in by.items() if v and k!='ROOT'),by
    return d

# ---------------- main adapter ----------------
def main(outdir,m5zip_path=None,pkg_path=None):
    assert __debug__
    sys.dont_write_bytecode=True
    t_start=time.monotonic()
    out=pathlib.Path(outdir); out.mkdir(parents=True,exist_ok=True)
    m5zip=pathlib.Path(m5zip_path) if m5zip_path is not None else M5ZIP
    pkg=pathlib.Path(pkg_path) if pkg_path is not None else PKG
    assert H(m5zip.read_bytes())==M5,('m5 zip sha',m5zip)
    assert H((REPO/'design/d04_version_edges.py').read_bytes())==EDGE
    assert H((DEP/'m5/design/d04_word_rom.js').read_bytes())==ROM_JS
    assert H((DEP/'m5/engineering/d09/observe.js').read_bytes())==ADAPTER
    assert H((DEP/'m5/design/d04_origin_tape.le21.gz').read_bytes())==TAPE_GZ
    tape_raw=gzip.decompress((DEP/'m5/design/d04_origin_tape.le21.gz').read_bytes())
    assert H(tape_raw)==TAPE_DEC and len(tape_raw)==205464
    tape_words=[int.from_bytes(tape_raw[i:i+3],'little') for i in range(0,len(tape_raw),3)]
    assert len(tape_words)==68488
    pack_gz=(pkg/'delta/integrated/packs/group-08.pack.gz').read_bytes()
    packraw=gzip.decompress(pack_gz)
    assert H(packraw)==PACK and packraw[:8]==b'ASMPACK1'
    size=struct.unpack('>Q',packraw[8:16])[0]
    index=json.loads(packraw[16:16+size]); pdata={}; off=0
    for name,pos,n,h in index['rows']:
        b=packraw[16+size+pos:16+size+pos+n]
        assert pos==off and len(b)==n and H(b)==h and name not in pdata
        pdata[name]=b; off+=n
    assert 16+size+off==len(packraw)
    pack_seghashes={}
    for name,b in pdata.items():
        if name.startswith('segments/'):
            pack_seghashes[name]=H(b)

    i06_recs,root_recs,i06_all=load_i06()

    # open zip; verify root
    with zipfile.ZipFile(m5zip) as z:
        root_raw=z.read('run/integrated/writer/root')
        assert H(root_raw)==ROOT and J0(json.loads(root_raw))==root_raw
        root_obj=json.loads(root_raw)
        assert list(root_obj.keys())==['identity','state']
        assert root_obj['identity']['run']==RUN

        # init words/versions from root state
        words=state_words(root_obj)
        assert len(words)==60
        # validate ROOT records against root slot0 cells
        for rr in root_recs:
            k=rr['cell']
            v=getbits_plain(words,B_SLOT+34+2*k,2)
            assert v==rr['value'],('root record value',k,v,rr['value'])
        # root state decoded values
        def root_field(st,ln): return getbits_plain(words,st,ln)
        ver={}
        for eid,cls,st,ln in FIXED_EPS:
            if cls=='UNMAPPED': continue
            v=root_field(st,ln)
            ver[eid]=[f'root_state:{ROOT}:{eid}',f'root_state:{ROOT}:{eid}',v]
        root_epochs=[]; root_status=[]
        for s in range(C_SLOTS):
            b=B_SLOT+N_SLOT*s
            ep=root_field(b,32); status=root_field(b+32,2)
            root_epochs.append(ep); root_status.append(status)
            for k in range(92):
                eid=mat_eid(s,ep,k); v=root_field(b+34+2*k,2)
                if s==0 and ep==1 and status==2:
                    rid=f'root:0:1:{k}'
                    rrec=[r for r in root_recs if r['cell']==k][0]
                    assert rrec['value']==v and rrec['handle']==[0,1]
                    ver[eid]=[rid,rid,v]
                else:
                    fid=f'root_free_state:{ROOT}:slot_{s}:epoch_{ep}:cell_{k}'
                    ver[eid]=[fid,fid,v]
        # ensure all slots only root valid slot0 epoch1 status2 or free epoch0 status0
        assert root_epochs==[1,0,0],root_epochs
        assert root_status[0]==2
        # trackers
        consumed=set()
        consumed_role_counts=collections.Counter()
        consumed_by_rec=collections.defaultdict(set)
        def consume(rec,role):
            key=(rec['kind'],rec['id'],role)
            assert key not in consumed,('double consume',key)
            consumed.add(key); consumed_role_counts[(rec['kind'],role)]+=1
            consumed_by_rec[(rec['kind'],rec['id'])].add(role)

        def micro_id(i,si,acc,ti):
            return f'micro:u:{i}:s:{si}:a:{acc}:t:{ti}'

        # global aggregates
        totals=collections.Counter()
        tag_counts=collections.Counter()
        class_counts=collections.Counter()
        role_counts=collections.Counter()
        flag_counts=collections.Counter()
        binding_role_counts=collections.Counter()
        endpoint_counts=collections.Counter()
        matrix=collections.defaultdict(lambda:[0,0,0,0,0,0]) # atoms,reads,writes,changed,diverged,open
        # per-unit coverage rows
        cov_rows=[]
        key_lines={}
        unit_events_rows=[]
        alloc_outcomes=[]
        phase_entry_map={}
        guard_stats=collections.Counter()
        divergence_units=collections.Counter()
        raw_witness_total=0

        # helper read unit plain/obs sequential
        seg_cache={}
        def get_unit_obs(i):
            nonlocal seg_cache
            if i<=2176:
                b=z.read(f'run/plain/{i:012d}.unit')
                ob=z.read(f'run/integrated/writer/obs/{i:012d}.unit')
                return b,ob
            else:
                lo=2177+((i-2177)//17)*17
                if lo not in seg_cache:
                    segname=f'segments/{lo:012d}-{lo+16:012d}.jsonl.gz'
                    raw=gzip.decompress(pdata[segname])
                    d={}
                    for ln in raw.splitlines():
                        b=ln+b'\n'; xx=json.loads(b); d[xx['index']]=b
                    seg_cache[lo]=d
                b=seg_cache[lo][i]
                ob=pdata[f'obs/{i:012d}.unit']
                return b,ob

        prev_state=root_obj

        # endpoint range overlap generator
        def overlaps(q,end):
            idx=bisect.bisect_right(REG_STARTS,q)-1
            if idx<0: idx=0
            while idx<len(REG) and REG[idx]['start']<end:
                ep=REG[idx]
                s=ep['start']; e=s+ep['len']
                if e>q and s<end:
                    yield ep
                idx+=1

        # main unit loop
        for i in range(1,2449):
            t0=time.monotonic()
            b,obs_raw=get_unit_obs(i)
            x=json.loads(b); z_obs=json.loads(obs_raw)
            ush=H(b); sah=H(obs_raw)
            # verify unit/sidecar metadata & state chain
            assert J0(x)+b'\n'==b
            assert x['index']==i and x['run']==RUN
            assert x['before']==H(J0(prev_state))
            assert x['after']==H(J0(x['state']))
            assert z_obs['schema']==SCHEMA and z_obs['adapter']==ADAPTER and z_obs['kind']=='ORIGIN_LIVE'
            assert z_obs['root']==ROOT and z_obs['run']==RUN and z_obs['index']==i
            assert z_obs['unit']==ush and z_obs['before']==x['before'] and z_obs['after']==x['after']
            assert z_obs['part']=='all'
            tick=int(x['tick']); phase_str=x['phase']; slot_cur=x['slot']
            # unit i06
            ud=build_unit_i06(i06_recs.get(i,[]))
            events=x['events']; events_by_ord={e['ordinal']:e for e in events}
            assert len(events_by_ord)==len(events)
            # events outcomes export
            for e in events:
                if e['op']=='FETCH':
                    alloc_outcomes.append({'index':i,'tick':tick,'phase':phase_str,'slot':slot_cur,'unit_sha256':ush,'ordinal':e['ordinal'],'op':'FETCH','pc':e['pc'],'word':e['word'],'cells':e['cells'],'name':e['name'],'result':e['result'],'before':e['before'],'after':e['after']})
                elif e['op']=='ALLOC':
                    alloc_outcomes.append({'index':i,'tick':tick,'phase':phase_str,'slot':slot_cur,'unit_sha256':ush,'ordinal':e['ordinal'],'op':'ALLOC','from':e['from'],'to':e['to'],'old':e['old'],'value':e['value'],'links':e['links']})
            # per-unit context
            u_ctx={
              'i':i,'tick':tick,'phase':phase_str,'slot':slot_cur,'ush':ush,'sah':sah,
              'events_by_ord':events_by_ord,'ud':ud,'acc':0,'step':-1,
              'atoms_by_class':collections.Counter(),'atoms_by_role':collections.Counter(),
              'mat_read':0,'mat_write':0,'mat_changed':0,'div_stat':0,'flags':collections.Counter(),
              'bindings':0,'bind_roles':collections.Counter(),'event_refs':0,
              'records':0,'raw_witness_refs':0,'atoms_total':0,
              'seg_hash':hashlib.sha256(),'seg_bytes':0,'key_records':[] if i in KEY_UNITS else None,
              'init_done':False
            }
            # verify before words correspond to current words
            before_words=state_words(prev_state)
            if words!=before_words:
                # find first diff for debugging
                for wi,(a,bw) in enumerate(zip(words,before_words)):
                    assert a==bw,('before words mismatch',i,wi,hex(a),hex(bw))
                assert False
            # capture unit_start values before init writes
            us_word32=words[32]; us_word37=words[37]
            us_p=us_word32&7
            us_cap=CAPS[us_p]
            us_head=us_word37
            us_sc=(us_head>>11)&255
            us_base=B_SLOT+N_SLOT*us_sc
            us_initial=W_RESERVE if us_p==0 else ((us_head&LANE)>>K)
            assert 0<=us_p<=6
            assert us_initial>=us_cap,('reserve fail',i,us_p,us_initial,us_cap)
            threshold_expected=M ^ (((us_initial-us_cap)<<K)|us_base)
            guard_stats['units_reserve_ok']+=1
            guard_stats[f'phase_p_{us_p}']+=1

            # helper emit record
            def emit_record(rec, atoms_extra_flags=None):
                # rec dict already has atoms
                u_ctx['records']+=1
                u_ctx['raw_witness_refs']+=len(rec.get('w') or [])
                rec['v']=DEP_SCHEMA_VERSION; rec['ns']='MICRO'
                rec['run']=RUN; rec['root']=ROOT
                rec['i']=i; rec['us']=ush; rec['sa']=sah
                rec['ad']=ADAPTER; rec['os']=SCHEMA
                rec['tick']=tick; rec['ph']=phase_str; rec['sl']=slot_cur
                line=J0(rec)+b'\n'
                u_ctx['seg_hash'].update(line); u_ctx['seg_bytes']+=len(line)
                if u_ctx['key_records'] is not None:
                    u_ctx['key_records'].append(line)
                return rec

            # atom helper; 'kind' 'read' or 'write'; bind_fn optional callback returning (bindings,target_src,flags,evs_list)
            def make_atom(eid,cls,b,a,role,kind,pre_ver,extra=None):
                atom={'e':eid,'b':b,'a':a,'c':int(a!=b),'rw':role}
                # version refs
                if kind=='read':
                    if cls!='DERIVED' and cls not in ('ENV','FIXED'):
                        assert pre_ver is not None,(i,eid,'read no pre')
                        assert pre_ver[2]==b,('read ver value mismatch',i,eid,pre_ver[2],b)
                    atom['s']=pre_ver
                else:
                    if cls not in ('DERIVED','ENV','FIXED'):
                        if pre_ver is not None:
                            assert pre_ver[2]==b,('write pre ver value mismatch',i,eid,pre_ver[2],b)
                    atom['s']=pre_ver
                if extra:
                    for kk,vv in extra.items():
                        if vv is not None: atom[kk]=vv
                return atom

            def finish_atom(rec, atoms, atom, kind, eid, cls, b, a, role):
                # counts + matrix
                u_ctx['atoms_total']+=1
                u_ctx['atoms_by_class'][cls]+=1
                u_ctx['atoms_by_role'][role]+=1
                class_counts[cls]+=1
                role_counts[role]+=1
                endpoint_counts[eid]+=1
                key=(cls,eid,role)
                m=matrix[key]; m[0]+=1
                if kind=='read': m[1]+=1
                else: m[2]+=1
                if b!=a: m[3]+=1
                if atom.get('ov'):
                    for fl in atom['ov']:
                        flag_counts[fl]+=1; u_ctx['flags'][fl]+=1
                        m[5]+=1
                    if 'I06_SOURCE_PROJECTION_DIVERGENCE' in atom['ov']:
                        u_ctx['div_stat']+=1; m[4]+=1
                if atom.get('bnd'):
                    for bd in atom['bnd']:
                        u_ctx['bindings']+=1; u_ctx['bind_roles'][bd['r']]+=1
                        binding_role_counts[bd['r']]+=1
                if atom.get('ev'):
                    u_ctx['event_refs']+=len(atom['ev'])
                atoms.append(atom)
                if cls=='MATERIAL':
                    if kind=='read': u_ctx['mat_read']+=1
                    else:
                        u_ctx['mat_write']+=1
                        if b!=a: u_ctx['mat_changed']+=1
                return atom

            # raw apply helper
            def apply_raws(raw_entries):
                oldmap={}
                for r in raw_entries:
                    tag=r[0]; wi=int(r[1]); old=int(r[2])
                    assert 0<=wi<len(words),(i,wi)
                    assert words[wi]==old,('raw old mismatch',i,wi,words[wi],old,r)
                    if wi not in oldmap: oldmap[wi]=old
                    if tag=='wr':
                        assert len(r)==4
                        words[wi]=int(r[3])
                    else:
                        assert len(r)==3 and tag=='rd'
                return oldmap

            # material read binding callback
            def material_read_binding(eid,slot,k,ep,b,pre_ver,rec):
                # returns (bindings, flags, evlist)
                binds=[];flags=[];evs=[]
                ald=u_ctx['ud']
                handle=[slot,ep]
                def do_bind(rec_i,role,pre,val_chk=None,old_chk=None):
                    consume(rec_i,role)
                    assert rec_i['handle']==handle,('handle mismatch',i,eid,rec_i['id'],rec_i['handle'],handle)
                    assert rec_i['cell']==k
                    bd={'k':rec_i['kind'],'id':rec_i['id'],'r':role,'h':rec_i['handle'],'c':k,
                        's':rec_i.get('source'),'ch':rec_i.get('change'),'v':rec_i.get('value')}
                    for extrak,short in EXTRA_SHORT.items():
                        if extrak in rec_i: bd[short]=rec_i[extrak]
                    binds.append(bd)
                    diverged=False
                    if rec_i['kind']!='ALLOC':
                        if pre is None or rec_i.get('source')!=pre[0] or rec_i.get('change')!=pre[1]:
                            diverged=True
                    if diverged: flags.append('I06_SOURCE_PROJECTION_DIVERGENCE')
                    return bd
                if slot==0:
                    if ald['kind']=='input' and k in ald['commit']:
                        cr=ald['commit'][k]
                        assert cr['old']==b,('input old read mismatch',i,k,b,cr)
                        do_bind(cr,'old_read',pre_ver); aldev=None
                        evs.append(make_ev(events_by_ord,0,'INPUT',f'cells[{k}][0]',k))
                        evs.append(make_ev(events_by_ord,0,'INPUT',f'cells[{k}][1]',b))
                        return binds,flags,evs
                    elif ald['kind']=='gate':
                        if k in ald['read'] and k not in ald['read_done']:
                            rr=ald['read'][k]
                            assert rr['value']==b,('gate read value mismatch',i,k,b,rr)
                            do_bind(rr,'material_read',pre_ver)
                            ald['read_done'].add(k)
                            evs.append(make_ev(events_by_ord,0,'GATE',f'inputs[{k}][1]',k))
                            evs.append(make_ev(events_by_ord,0,'GATE',f'inputs[{k}][2]',b))
                            return binds,flags,evs
                        at=ald['attempt']
                        if at is not None and k==at['cell'] and not ald['attempt_read_done']:
                            assert at['old']==b,('gate attempt read old mismatch',i,k,b,at)
                            do_bind(at,'attempt_observed_read',pre_ver)
                            ald['attempt_read_done']=True
                            evs.append(make_ev(events_by_ord,0,'GATE','attempt.cell',k))
                            evs.append(make_ev(events_by_ord,0,'GATE','attempt.old',b))
                            return binds,flags,evs
                        # record-chunk extra read
                        return None,['NO_I06_MATERIAL_READ_RECORD'],[]
                    elif ald['kind']=='isa':
                        fm=ald['fetch']
                        if k in fm and k not in ald['fetch_done']:
                            fr=fm[k]
                            assert fr['value']==b,('fetch read value mismatch',i,k,b,fr)
                            do_bind(fr,'material_read',pre_ver)
                            ald['fetch_done'].add(k)
                            # locate event FETCH cell pos
                            fe=events_by_ord.get(0)
                            assert fe and fe['op']=='FETCH'
                            assert k in fe['cells']
                            pos=fe['cells'].index(k)
                            evs.append(make_ev(events_by_ord,0,'FETCH',f'cells[{pos}]',k))
                            evs.append(make_ev(events_by_ord,0,'FETCH','pc',fr['pc']))
                            return binds,flags,evs
                        return None,['NO_I06_MATERIAL_READ_RECORD'],[]
                return None,['NO_I06_MATERIAL_READ_RECORD'],[]

            # material write binding callback
            def material_write_binding(eid,slot,k,ep,b,a,pre_ver,old_epoch,new_epoch,rec):
                binds=[];flags=[];evs=[];target_src=None;target_chg=None;bound_kind=None
                ald=u_ctx['ud'];handle=[slot,ep]
                def do_bind(rec_i,role,pre,do_div=True):
                    consume(rec_i,role)
                    assert rec_i['handle']==handle,('write handle mismatch',i,eid,rec_i['id'],rec_i['handle'],handle)
                    assert rec_i['cell']==k
                    bd={'k':rec_i['kind'],'id':rec_i['id'],'r':role,'h':rec_i['handle'],'c':k,
                        's':rec_i.get('source'),'ch':rec_i.get('change'),'v':rec_i.get('value')}
                    for extrak,short in EXTRA_SHORT.items():
                        if extrak in rec_i: bd[short]=rec_i[extrak]
                    binds.append(bd)
                    if do_div and rec_i['kind']!='ALLOC':
                        if pre is None or rec_i.get('source')!=pre[0] or rec_i.get('change')!=pre[1]:
                            flags.append('I06_SOURCE_PROJECTION_DIVERGENCE')
                    return bd
                if slot==0:
                    if ald['kind']=='input' and k in ald['commit']:
                        cr=ald['commit'][k]; at=ald['attempt'][k]
                        assert cr['old']==b and cr['value']==a and cr['changed']==(a!=b),('input commit mismatch',i,k,b,a,cr)
                        assert at['old']==b and at['value']==a and at['committed'] is True,('input attempt mismatch',i,k,at)
                        do_bind(cr,'new_write',pre_ver); do_bind(at,'attempt_commit',pre_ver,do_div=False)
                        target_src=cr['id']; target_chg=cr['id'] if cr['changed'] else cr['change']
                        evs.append(make_ev(events_by_ord,0,'INPUT',f'cells[{k}][1]',b))
                        evs.append(make_ev(events_by_ord,0,'INPUT',f'cells[{k}][2]',a))
                        return binds,flags,evs,target_src,target_chg
                    elif ald['kind']=='gate':
                        at=ald['attempt']; cm=ald['commit']
                        if cm is not None and k==cm['cell'] and not ald['commit_done']:
                            assert cm['old']==b and cm['value']==a and cm['changed']==(a!=b),('gate commit mismatch',i,k,b,a,cm)
                            assert at is not None and at['old']==b and at['value']==a and at['committed'] is True,('gate attempt commit mismatch',i,k,at)
                            do_bind(cm,'material_write',pre_ver)
                            do_bind(at,'attempt_commit_write',pre_ver,do_div=False)
                            ald['commit_done']=True
                            target_src=cm['id']; target_chg=cm['id'] if cm['changed'] else cm['change']
                            evs.append(make_ev(events_by_ord,0,'GATE','attempt.value',a))
                            evs.append(make_ev(events_by_ord,0,'GATE','changes[0][0]',k))
                            evs.append(make_ev(events_by_ord,0,'GATE','changes[0][2]',a))
                            return binds,flags,evs,target_src,target_chg
                        # extra writeback
                        return None,['NO_I06_MATERIAL_WRITE_RECORD']+(['SAME_VALUE_EXTRA_WRITEBACK'] if a==b else []),[],None,None
                if ald['kind']=='isa' and slot==1:
                    al=ald['alloc']
                    if k in al and k not in ald['alloc_done'] and ep==1:
                        ar=al[k]
                        assert ar['value']==a and a==3,('alloc write mismatch',i,k,a,ar)
                        do_bind(ar,'alloc_init_write',pre_ver,do_div=False)
                        ald['alloc_done'].add(k)
                        target_src=ar['id']; target_chg=ar['id']
                        evs.append(make_ev(events_by_ord,1,'ALLOC','to',[1,1]))
                        return binds,flags,evs,target_src,target_chg
                return None,['NO_I06_MATERIAL_WRITE_RECORD']+(['SAME_VALUE_EXTRA_WRITEBACK'] if a==b else []),[],None,None

            # generic atomization for memory range
            def atomize_range(q,n,role,kind,rec_atoms,rec,special=None):
                end=q+n
                for ep in overlaps(q,end):
                    cls=ep['cls']
                    if cls=='MATERIAL':
                        s=ep['slot']; k=ep['k']; tpl_st=ep['start']
                        b=getbits_state(words,oldmap,ep['start'],ep['len'])
                        a=getbits_state(words,None,ep['start'],ep['len'])
                        # determine epochs old/new from control fields in oldmap/new
                        base=B_SLOT+N_SLOT*s
                        old_ep=getbits_state(words,oldmap,base,32)
                        new_ep=getbits_state(words,None,base,32)
                        if kind=='write' and old_ep!=new_ep:
                            ep_use=new_ep
                        else:
                            ep_use=old_ep if kind=='read' else (new_ep if old_ep!=new_ep else old_ep)
                        eid=mat_eid(s,ep_use,k)
                        pre=ver.get(eid)
                        if kind=='read':
                            atom=make_atom(eid,'MATERIAL',b,a,role,'read',pre)
                            binds,flags,evs=material_read_binding(eid,s,k,ep_use,b,pre,rec)
                            if binds:
                                atom['bnd']=binds
                            if flags: atom['ov']=sorted(set(flags))
                            if evs: atom['ev']=evs
                            finish_atom(rec,rec_atoms,atom,'read',eid,'MATERIAL',b,a,role)
                        else:
                            binds,flags,evs,tsrc,tchg=material_write_binding(eid,s,k,ep_use,b,a,pre,old_ep,new_ep,rec)
                            if binds:
                                atom=make_atom(eid,'MATERIAL',b,a,role,'write',pre)
                                atom['bnd']=binds
                                assert tsrc is not None
                                assert tchg is not None
                            else:
                                atom=make_atom(eid,'MATERIAL',b,a,role,'write',pre)
                                tsrc=micro_id(i,u_ctx['step'],rec['a'],0)
                                if a!=b:
                                    tchg=tsrc
                                else:
                                    tchg=pre[1] if pre is not None else tsrc
                            atom['t']=[tsrc,tchg,a]
                            if flags: atom['ov']=sorted(set(flags))
                            if evs: atom['ev']=evs
                            ver[eid]=[tsrc,tchg,a]
                            finish_atom(rec,rec_atoms,atom,'write',eid,'MATERIAL',b,a,role)
                    else:
                        eid=ep['id']
                        b=getbits_state(words,oldmap,ep['start'],ep['len'])
                        a=getbits_state(words,None,ep['start'],ep['len'])
                        pre=ver.get(eid)
                        if kind=='read':
                            atom=make_atom(eid,cls,b,a,role,'read',pre)
                            finish_atom(rec,rec_atoms,atom,'read',eid,cls,b,a,role)
                        else:
                            atom=make_atom(eid,cls,b,a,role,'write',pre)
                            tsrc=micro_id(i,u_ctx['step'],rec['a'],0)
                            tchg=tsrc if a!=b else pre[1]
                            atom['t']=[tsrc,tchg,a]
                            ver[eid]=[tsrc,tchg,a]
                            finish_atom(rec,rec_atoms,atom,'write',eid,cls,b,a,role)

            def add_atom_direct(rec_atoms,rec,atom,kind,eid,cls,b,a,role):
                finish_atom(rec,rec_atoms,atom,kind,eid,cls,b,a,role)

            # record formatter
            def base_rec(si,step_ip,op,acc,tag,wpos):
                return {'s':si,'ip':step_ip,'op':op,'a':acc,'tag':tag,'w':wpos,'atoms':[]}

            # ------------ handlers for special single raw records ------------
            def do_single_raw(raw,rpos,step_ip,op,si,acc,tag_override,role,extra_guard=None,preloop_flag=False,word_mode=None):
                # raw is list len3/4; words apply
                oldmap=apply_raws([raw])
                rec=base_rec(si,step_ip,op,acc,tag_override,[rpos])
                rec['atoms']=[]
                if extra_guard: rec['guard']=extra_guard
                if word_mode=='exec_ip':
                    eid='REG.exec_ip'; cls='REG'; st,ln=EP_META[eid][1],EP_META[eid][2]
                elif word_mode=='threshold':
                    eid='REG.threshold_base'; cls='REG'; st,ln=EP_META[eid][1],EP_META[eid][2]
                elif word_mode=='work_remaining':
                    eid='RESOURCE.work_remaining'; cls='RESOURCE'; st,ln=I_BIT,32
                else: raise AssertionError(word_mode)
                b=getbits_state(words,oldmap,st,ln); a=getbits_state(words,None,st,ln)
                pre=ver.get(eid)
                if raw[0]=='rd':
                    atom=make_atom(eid,cls,b,a,role,'read',pre)
                    if preloop_flag: atom['ov']=['OBSERVER_PRELOOP_READ_UNTRACKED']
                    finish_atom(rec,rec['atoms'],atom,'read',eid,cls,b,a,role)
                else:
                    atom=make_atom(eid,cls,b,a,role,'write',pre)
                    tsrc=micro_id(i,si,acc,0)
                    tchg=tsrc if a!=b else pre[1]
                    atom['t']=[tsrc,tchg,a]
                    if preloop_flag: atom['ov']=['OBSERVER_PRELOOP_READ_UNTRACKED']
                    ver[eid]=[tsrc,tchg,a]
                    finish_atom(rec,rec['atoms'],atom,'write',eid,cls,b,a,role)
                emit_record(rec)
                return rec

            # ------------ step loop ------------
            steps=z_obs['steps']; nsteps=len(steps)
            raw_witness_total_step=0
            for si,st in enumerate(steps):
                u_ctx['step']=si
                step_ip=int(st[0]); op=st[1]; count=st[2]; entries=st[3]
                j=0
                # step0 init writes
                if si==0:
                    init_seen=[]
                    while j<len(entries) and entries[j][0]=='wr':
                        init_seen.append(j); j+=1
                    assert len(init_seen) in (2,3),('init writes count',i,len(init_seen))
                    assert (len(init_seen)==3)==(us_p==0),('p0 reserve init mismatch',i,us_p,len(init_seen))
                    # process init writes in order word30,word31,(word37)
                    expected_words=[30,31]+([37] if len(init_seen)==3 else [])
                    for kpos,(rpos,ew) in enumerate(zip(init_seen,expected_words)):
                        raw=entries[rpos]; assert int(raw[1])==ew,(i,rpos,raw)
                        # apply raw and record
                        oldmap=apply_raws([raw])
                        acc=u_ctx['acc']; u_ctx['acc']+=1
                        rec=base_rec(si,step_ip,op,acc,'wr',[rpos])
                        # endpoint info
                        if ew==30:
                            role='init_exec_ip'; eid='REG.exec_ip'; cls='REG'
                            b=getbits_state(words,oldmap,1920,64); a=getbits_state(words,None,1920,64)
                            pre=ver[eid]; assert pre[2]==b
                            atom=make_atom(eid,cls,b,a,role,'write',pre)
                            tsrc=micro_id(i,si,acc,0); tchg=tsrc if a!=b else pre[1]
                            atom['t']=[tsrc,tchg,a]; atom['ov']=['OBSERVER_PRELOOP_READ_UNTRACKED']
                            ver[eid]=[tsrc,tchg,a]
                            # entry consistency per phase
                            prev_e=phase_entry_map.get(phase_str)
                            if prev_e is None: phase_entry_map[phase_str]=a
                            else: assert prev_e==a,('phase entry mismatch',phase_str,prev_e,a,i)
                            if us_p==0: assert a==0,('entry0 nonzero',a)
                            finish_atom(rec,rec['atoms'],atom,'write',eid,cls,b,a,role)
                        elif ew==31:
                            role='init_threshold_base'; eid='REG.threshold_base'; cls='REG'
                            b=getbits_state(words,oldmap,1984,64); a=getbits_state(words,None,1984,64)
                            assert a==threshold_expected,('init threshold formula',i,hex(a),hex(threshold_expected),us_p,us_initial,us_cap,us_base)
                            pre=ver[eid]; assert pre[2]==b
                            atom=make_atom(eid,cls,b,a,role,'write',pre)
                            tsrc=micro_id(i,si,acc,0); tchg=tsrc if a!=b else pre[1]
                            atom['t']=[tsrc,tchg,a]; atom['ov']=['OBSERVER_PRELOOP_READ_UNTRACKED']
                            ver[eid]=[tsrc,tchg,a]
                            rec['guard']={'kind':'unit_start_reserve_guard','p':us_p,'cap':us_cap,'initial':us_initial,'base':us_base,'accepted':True,'lane_threshold':threshold_expected}
                            guard_stats['init_reserve_guards']+=1
                            finish_atom(rec,rec['atoms'],atom,'write',eid,cls,b,a,role)
                        else: # ew==37 init reserve
                            role='init_reserve_work_remaining'; eid='RESOURCE.work_remaining'; cls='RESOURCE'
                            b=getbits_state(words,oldmap,I_BIT,32); a=getbits_state(words,None,I_BIT,32)
                            exp_new=(us_head & (~LANE & M64)) | (W_RESERVE<<K)
                            assert int(raw[3])==exp_new,('reserve raw new mismatch',i,hex(int(raw[3])),hex(exp_new))
                            assert a==W_RESERVE,('reserve endpoint a',a)
                            pre=ver[eid]; assert pre[2]==b
                            atom=make_atom(eid,cls,b,a,role,'write',pre)
                            tsrc=micro_id(i,si,acc,0); tchg=tsrc if a!=b else pre[1]
                            atom['t']=[tsrc,tchg,a]; atom['ov']=['OBSERVER_PRELOOP_READ_UNTRACKED']
                            ver[eid]=[tsrc,tchg,a]
                            rec['guard']={'kind':'reserve_write','p':us_p,'initial':us_initial,'cap':us_cap,'accepted':True,'written':True}
                            guard_stats['reserve_writes']+=1
                            finish_atom(rec,rec['atoms'],atom,'write',eid,cls,b,a,role)
                        rec['atoms']=rec['atoms']
                        emit_record(rec)
                    u_ctx['init_done']=True
                # prefix raw reads: rd30,rd31,rd37,wr37 debit
                for want_tag,want_word,role,kindw in [('rd',30,'exec_ip_read','rd'),('rd',31,'threshold_read','rd'),('rd',37,'work_remaining_guard_read','rd'),('wr',37,'work_remaining_debit','wr')]:
                    assert j<len(entries),('prefix truncated',i,si,j)
                    raw=entries[j]
                    assert raw[0]==want_tag and int(raw[1])==want_word,('prefix raw mismatch',i,si,j,raw,want_tag,want_word)
                    if kindw=='rd':
                        oldmap=apply_raws([raw])
                        acc=u_ctx['acc']; u_ctx['acc']+=1
                        rec=base_rec(si,step_ip,op,acc,'rd',[j])
                        if want_word==30:
                            oldv=int(raw[2]); assert oldv==step_ip,('rd30 != ip',i,si,oldv,step_ip)
                            eid='REG.exec_ip'; cls='REG'; st,ln=1920,64
                            b=getbits_state(words,oldmap,st,ln); a=b
                            pre=ver[eid]; assert pre[2]==b
                            atom=make_atom(eid,cls,b,a,role,'read',pre)
                            step_ctx_rd30_acc=acc
                            finish_atom(rec,rec['atoms'],atom,'read',eid,cls,b,a,role)
                        elif want_word==31:
                            eid='REG.threshold_base'; cls='REG'; st,ln=1984,64
                            b=getbits_state(words,oldmap,st,ln); a=b
                            pre=ver[eid]; assert pre[2]==b
                            atom=make_atom(eid,cls,b,a,role,'read',pre)
                            u_ctx['rd31_acc']=acc
                            finish_atom(rec,rec['atoms'],atom,'read',eid,cls,b,a,role)
                        else:
                            eid='RESOURCE.work_remaining'; cls='RESOURCE'; st,ln=I_BIT,32
                            b=getbits_state(words,oldmap,st,ln); a=b
                            # compute guard
                            threshold_v=M ^ words[31]
                            head=int(raw[2]); h_lane=head & LANE
                            rem_val=h_lane>>K
                            assert rem_val==b
                            accepted = h_lane > threshold_v
                            assert accepted,('debit guard fail',i,si,hex(h_lane),hex(threshold_v))
                            guard_stats['debit_guards']+=1; guard_stats['debit_guard_accepted']+=1
                            pre=ver[eid]; assert pre[2]==b
                            atom=make_atom(eid,cls,b,a,role,'read',pre)
                            rec['guard']={'kind':'debit_guard_read','threshold':threshold_v,'remaining':rem_val,'accepted':True}
                            finish_atom(rec,rec['atoms'],atom,'read',eid,cls,b,a,role)
                        emit_record(rec)
                    else:
                        # wr37 debit
                        oldv=int(raw[2]); newv=int(raw[3])
                        assert oldv-(1<<K)==newv,('debit raw diff',i,si,oldv,newv)
                        oldmap=apply_raws([raw])
                        acc=u_ctx['acc']; u_ctx['acc']+=1
                        rec=base_rec(si,step_ip,op,acc,'wr',[j])
                        eid='RESOURCE.work_remaining'; cls='RESOURCE'
                        b=getbits_state(words,oldmap,I_BIT,32); a=getbits_state(words,None,I_BIT,32)
                        assert b-a==1 and a==b-1,('debit endpoint diff',i,si,b,a)
                        threshold_v=M ^ words[31]
                        guard_stats['debit_writes']+=1
                        pre=ver[eid]; assert pre[2]==b
                        atom=make_atom(eid,cls,b,a,role,'write',pre)
                        tsrc=micro_id(i,si,acc,0); tchg=tsrc if a!=b else pre[1]
                        atom['t']=[tsrc,tchg,a]
                        ver[eid]=[tsrc,tchg,a]
                        rec['guard']={'kind':'debit_guard_apply','threshold':threshold_v,'remaining_before':b,'remaining_after':a,'accepted':True,'unit':UNIT}
                        finish_atom(rec,rec['atoms'],atom,'write',eid,cls,b,a,role)
                        emit_record(rec)
                    j+=1
                # port loop until next
                step_port_done=False
                while j<len(entries) and entries[j][0]!='next':
                    pent=entries[j]; ptag=pent[0]; ppos=j; j+=1
                    assert ptag in ('r','w','ld','fix','put','bit','base','expire','external'),('unexpected port entry',i,si,ppos,pent)
                    rpos=[]; raws=[]
                    while j<len(entries) and entries[j][0] in ('rd','wr'):
                        rpos.append(j); raws.append(entries[j]); j+=1
                    acc=u_ctx['acc']; u_ctx['acc']+=1
                    rec=base_rec(si,step_ip,op,acc,ptag,rpos)
                    oldmap=apply_raws(raws)
                    # validate raws against expected pattern & semantics per port
                    if ptag=='r':
                        assert len(pent)>=3 and len(raws)==1 and raws[0][0]=='rd',('r raw pattern',i,si,ppos,pent,raws)
                        wi=int(pent[1]); assert wi==int(raws[0][1])
                        assert int(pent[2])==int(raws[0][2])==words[wi],('r value',i,si,pent,words[wi])
                        atomize_range(wi*64,64,'r_read','read',rec['atoms'],rec)
                    elif ptag=='w':
                        assert len(raws)==1 and raws[0][0]=='wr',('w raw pattern',i,si,raws)
                        wi=int(pent[1]); xv=int(str(pent[2]))
                        assert int(raws[0][1])==wi and int(raws[0][3])==xv,('w value',i,si,pent,raws[0])
                        atomize_range(wi*64,64,'w_write','write',rec['atoms'],rec)
                    elif ptag=='ld':
                        q=int(pent[1]); nn=int(pent[2]); assert 1<=nn<=64
                        res=int(str(pent[3]))
                        endq=q+nn
                        wds=list(range(q>>6,(endq-1)//64+1))
                        assert len(raws)==len(wds),('ld raw count',i,si,ppos,q,nn,raws)
                        for rw,ww in zip(raws,wds):
                            assert rw[0]=='rd' and int(rw[1])==ww,('ld raw word',i,si,rw,ww)
                        val=getbits_plain(words,q,nn)
                        assert val==res,('ld result',i,si,q,nn,val,res)
                        atomize_range(q,nn,'ld_read','read',rec['atoms'],rec)
                    elif ptag in ('fix','put'):
                        q=int(str(pent[1])); nn=int(pent[2]); v=int(str(pent[3]))
                        assert 1<=nn<=64 and 0<=v<(1<<nn),('fix/put args',i,si,pent)
                        endq=q+nn
                        wds=list(range(q>>6,(endq-1)//64+1))
                        assert len(raws)==2*len(wds),('fix/put raw count',i,si,ppos,raws,wds)
                        ri=0
                        for ww in wds:
                            r1=raws[ri]; r2=raws[ri+1]; ri+=2
                            assert r1[0]=='rd' and int(r1[1])==ww and r2[0]=='wr' and int(r2[1])==ww,('fix/put raw ord',i,si,raws,wds)
                        val_after=getbits_plain(words,q,nn)
                        assert val_after==v,('fix/put value',i,si,q,nn,val_after,v)
                        atomize_range(q,nn,'fix_write' if ptag=='fix' else 'put_write','write',rec['atoms'],rec)
                    elif ptag=='bit':
                        q=int(pent[1]); v=int(str(pent[2]) if len(pent)>2 else 0)
                        assert v in (0,1) and len(raws)==2 and raws[0][0]=='rd' and raws[1][0]=='wr',('bit raw',i,si,pent,raws)
                        wi=q>>6; assert int(raws[0][1])==wi and int(raws[1][1])==wi
                        oldw=oldmap[wi] if wi in oldmap else words[wi]
                        mask=1<<(q&63)
                        exp=(oldw & ~mask) | (v<<(q&63))
                        assert int(raws[1][3])==exp,('bit value',i,si,hex(oldw),hex(int(raws[1][3])),hex(exp))
                        atomize_range(q,1,'bit_write','write',rec['atoms'],rec)
                    elif ptag=='expire':
                        assert len(raws)==2 and raws[0][0]=='rd' and raws[1][0]=='wr' and int(raws[0][1])==37 and int(raws[1][1])==37,('expire raw',i,si,raws)
                        oldw=int(raws[0][2]); assert int(raws[1][3])==(oldw & (~LANE & M64)),('expire value',i,si)
                        eid='RESOURCE.work_remaining'; cls='RESOURCE'
                        b=getbits_state(words,oldmap,I_BIT,32); a=getbits_state(words,None,I_BIT,32)
                        pre=ver[eid]; assert pre[2]==b
                        atom=make_atom(eid,cls,b,a,'expire_write','write',pre)
                        tsrc=micro_id(i,si,acc,0); tchg=tsrc if a!=b else pre[1]
                        atom['t']=[tsrc,tchg,a]
                        ver[eid]=[tsrc,tchg,a]
                        finish_atom(rec,rec['atoms'],atom,'write',eid,cls,b,a,'expire_write')
                    elif ptag=='base':
                        assert len(raws)==0 and len(pent)>=2
                        val=int(str(pent[1]))
                        thr=M ^ words[31]
                        exp=thr & 131071
                        assert val==exp,('base value',i,si,val,exp)
                        thr_ver=ver['REG.threshold_base']
                        eid='DERIVED.base_pointer'; cls='POINTER'
                        atom={'e':eid,'b':val,'a':val,'c':0,'rw':'base_derive',
                              's':[thr_ver[0],thr_ver[1],val]}
                        dacc=u_ctx.get('rd31_acc')
                        assert dacc is not None
                        atom['dacc']=dacc
                        finish_atom(rec,rec['atoms'],atom,'read',eid,cls,val,val,'base_derive')
                    elif ptag=='external':
                        assert len(raws)==0 and len(pent)>=3
                        field=pent[1]; val=int(str(pent[2]))
                        if field=='length':
                            assert val==68488,('tape length ext',i,val)
                            eid='ENV.tape.length'; cls='ENV'; role='external_length_read'
                            vid=f'env:tape:{TAPE_DEC}:length'
                            atom={'e':eid,'b':val,'a':val,'c':0,'rw':role,'s':[vid,vid,val]}
                            guard_stats['external_length']+=1
                        elif field=='word':
                            assert 0<=tick<len(tape_words)
                            assert val==tape_words[tick],('tape word ext',i,tick,val,tape_words[tick])
                            eid='ENV.tape.word'; cls='ENV'; role='external_word_read'
                            vid=f'env:tape:{TAPE_DEC}:word:tick:{tick}'
                            atom={'e':eid,'b':val,'a':val,'c':0,'rw':role,'s':[vid,vid,val]}
                            guard_stats['external_word']+=1
                        else: raise AssertionError(('external field',field))
                        finish_atom(rec,rec['atoms'],atom,'read',eid,cls,val,val,role)
                    # emit record unless postpone bindings? emit now
                    emit_record(rec)
                # expect next
                assert j<len(entries) and entries[j][0]=='next',('missing next',i,si,j,entries[j:j+2])
                next_ent=entries[j]; next_pos=j; j+=1
                assert len(next_ent)>=3 and isinstance(next_ent[2],bool),('next shape',next_ent)
                next_target=int(str(next_ent[1]))
                acc=u_ctx['acc']; u_ctx['acc']+=1
                # next entry access no raws
                rec=base_rec(si,step_ip,op,acc,'next',[])
                romid=f'fixed:rom:{ROM_JS}:ip:{step_ip}:next'
                atom={'e':'FIXED.rom.control_selection','b':next_target,'a':next_target,'c':0,'rw':'rom_next','s':[romid,romid,next_target]}
                finish_atom(rec,rec['atoms'],atom,'read','FIXED.rom.control_selection','FIXED',next_target,next_target,'rom_next')
                emit_record(rec)
                next_acc=acc
                # post-next raw writes: wr30 (store next_ip), optional wr31 clear on END
                post_raws=[]
                while j<len(entries):
                    assert entries[j][0]=='wr',('post-next nonraw',i,si,j,entries[j])
                    post_raws.append((j,entries[j])); j+=1
                assert 1<=len(post_raws)<=2,('post raw count',i,si,len(post_raws))
                # first must wr30
                rp0,raw0=post_raws[0]
                assert int(raw0[1])==30,('post first not wr30',i,si,raw0)
                acc=u_ctx['acc']; u_ctx['acc']+=1
                rec=base_rec(si,step_ip,op,acc,'wr',[rp0])
                oldmap=apply_raws([raw0])
                eid='REG.exec_ip'; cls='REG'
                b=getbits_state(words,oldmap,1920,64); a=getbits_state(words,None,1920,64)
                assert b==step_ip,('store wr30 old != step_ip',i,si,b,step_ip)
                assert a==next_target,('store wr30 new != next',i,si,a,next_target)
                pre=ver[eid]; assert pre[2]==b
                atom=make_atom(eid,cls,b,a,'store_next_ip','write',pre)
                tsrc=micro_id(i,si,acc,0); tchg=tsrc if a!=b else pre[1]
                atom['t']=[tsrc,tchg,a]; atom['dacc']=next_acc
                ver[eid]=[tsrc,tchg,a]
                finish_atom(rec,rec['atoms'],atom,'write',eid,cls,b,a,'store_next_ip')
                emit_record(rec)
                if len(post_raws)==2:
                    rp1,raw1=post_raws[1]
                    assert int(raw1[1])==31,('post second not wr31',i,si,raw1)
                    acc=u_ctx['acc']; u_ctx['acc']+=1
                    rec=base_rec(si,step_ip,op,acc,'wr',[rp1])
                    oldmap=apply_raws([raw1])
                    eid='REG.threshold_base'; cls='REG'
                    b=getbits_state(words,oldmap,1984,64); a=getbits_state(words,None,1984,64)
                    assert a==0 and next_target==0,('clear wr31',i,si,a,next_target)
                    pre=ver[eid]; assert pre[2]==b
                    atom=make_atom(eid,cls,b,a,'clear_threshold_on_end','write',pre)
                    tsrc=micro_id(i,si,acc,0); tchg=tsrc if a!=b else pre[1]
                    atom['t']=[tsrc,tchg,a]
                    ver[eid]=[tsrc,tchg,a]
                    finish_atom(rec,rec['atoms'],atom,'write',eid,cls,b,a,'clear_threshold_on_end')
                    emit_record(rec)
                # record witness positions count
                # count raw witnesses
            # after all steps verify unit state words == after image and versions
            after_words=state_words(x['state'])
            if words!=after_words:
                for wi,(a,bw) in enumerate(zip(words,after_words)):
                    assert a==bw,('after words mismatch',i,wi,hex(a),hex(bw))
                assert False
            # verify current endpoint versions match decoded after state
            for eid,cls,st,ln in FIXED_EPS:
                if cls=='UNMAPPED': continue
                v=getbits_plain(words,st,ln)
                assert ver[eid][2]==v,('endpoint ver mismatch after',i,eid,ver[eid][2],v)
            for s in range(C_SLOTS):
                b0=B_SLOT+N_SLOT*s
                epv=getbits_plain(words,b0,32)
                for k in range(92):
                    eid=mat_eid(s,epv,k); v=getbits_plain(words,b0+34+2*k,2)
                    assert eid in ver,('missing material ver after',i,eid)
                    assert ver[eid][2]==v,('material ver mismatch after',i,eid,ver[eid][2],v)
            # compute record witness refs and segment
            # Note: count raw witness positions via a traversal? accumulate during record build unavailable; compute from records w lengths:
            # We'll track witness refs in emit_record by summing? add in emit_record later? quick: count raw entries from steps separately
            raw_entries_count=sum(1 for st in steps for e in st[3] if e[0] in ('rd','wr'))
            seg_sha=u_ctx['seg_hash'].hexdigest(); seg_bytes=u_ctx['seg_bytes']
            # coverage row
            cov_rows.append([
              i,RUN,tick,phase_str,slot_cur,ush,sah,
              u_ctx['records'],u_ctx['atoms_total'],raw_entries_count,
              u_ctx['mat_read'],u_ctx['mat_write'],u_ctx['mat_changed'],
              u_ctx['bindings'],u_ctx['div_stat'],
              json.dumps(dict(sorted(u_ctx['atoms_by_class'].items())),separators=(',',':')),
              json.dumps(dict(sorted(u_ctx['atoms_by_role'].items())),separators=(',',':')),
              json.dumps(dict(sorted(u_ctx['bind_roles'].items())),separators=(',',':')),
              json.dumps(dict(sorted(u_ctx['flags'].items())),separators=(',',':')),
              u_ctx['event_refs'],len(events),
              seg_bytes,seg_sha
            ])
            # accumulate totals
            totals['units']+=1
            totals['records']+=u_ctx['records']
            totals['atoms']+=u_ctx['atoms_total']
            totals['raw_entries']+=raw_entries_count
            totals['material_read_atoms']+=u_ctx['mat_read']
            totals['material_write_atoms']+=u_ctx['mat_write']
            totals['material_changed_atoms']+=u_ctx['mat_changed']
            totals['i06_bindings']+=u_ctx['bindings']
            totals['event_refs']+=u_ctx['event_refs']
            totals['witness_refs']+=u_ctx['raw_witness_refs']
            totals['segment_bytes']+=seg_bytes
            totals['divergence_atoms']+=u_ctx['div_stat']
            if u_ctx['div_stat']>0: divergence_units[i]=u_ctx['div_stat']
            if i in KEY_UNITS:
                key_lines[i]=u_ctx['key_records']
            # update prev_state and clear cache
            prev_state=x['state']
            if i>=2177 and i%17==16: seg_cache.clear()
            if i%200==0:
                print(json.dumps({'progress':i,'atoms':totals['atoms'],'sec':round(time.monotonic()-t_start,1)}),file=sys.stderr)
        # end units

    # validate I06 consumption completeness
    expected_roles={
     ('INPUT_ATTEMPT','attempt_commit'):6912,
     ('INPUT_COMMIT','old_read'):6912,
     ('INPUT_COMMIT','new_write'):6912,
     ('GATE_READ','material_read'):6912,
     ('GATE_ATTEMPT','attempt_observed_read'):5,
     ('GATE_ATTEMPT','attempt_commit_write'):2,
     ('GATE_COMMIT','material_write'):2,
     ('FETCH','material_read'):576,
     ('ALLOC','alloc_init_write'):92,
    }
    assert dict(consumed_role_counts)==expected_roles,('role counts',dict(consumed_role_counts),expected_roles)
    # verify every non-root record consumed expected roles
    for rec in i06_all:
        if rec['kind']=='ROOT': continue
        key=(rec['kind'],rec['id'])
        roles=consumed_by_rec.get(key,set())
        if rec['kind']=='INPUT_ATTEMPT': exp={'attempt_commit'}
        elif rec['kind']=='INPUT_COMMIT': exp={'old_read','new_write'}
        elif rec['kind']=='GATE_READ': exp={'material_read'}
        elif rec['kind']=='GATE_ATTEMPT': exp={'attempt_observed_read'}|({'attempt_commit_write'} if rec['committed'] else set())
        elif rec['kind']=='GATE_COMMIT': exp={'material_write'}
        elif rec['kind']=='FETCH': exp={'material_read'}
        elif rec['kind']=='ALLOC': exp={'alloc_init_write'}
        else: raise AssertionError(rec['kind'])
        assert roles==exp,('record roles',rec['kind'],rec['id'],roles,exp)
        # divergence flags consistency? we can't check here

    # expected totals assertions
    assert totals['units']==2448,totals
    assert totals['records']==7089119,('records',totals['records'])
    assert totals['material_read_atoms']==15044,totals
    assert totals['material_write_atoms']==7280,totals
    assert totals['i06_bindings']==28325,('i06_bindings',totals['i06_bindings'])
    assert totals['witness_refs']==totals['raw_entries']==6358551,('witness refs',totals['witness_refs'],totals['raw_entries'])
    # exact expected material flags:
    # unbound reads 639, unbound writes 274, extra same-value writes 274
    assert flag_counts['NO_I06_MATERIAL_READ_RECORD']==639,flag_counts
    assert flag_counts['NO_I06_MATERIAL_WRITE_RECORD']==274,flag_counts
    assert flag_counts['SAME_VALUE_EXTRA_WRITEBACK']==274,flag_counts
    assert guard_stats['debit_guards']==856718,guard_stats
    assert guard_stats['debit_writes']==856718,guard_stats
    assert guard_stats['init_reserve_guards']==2448,guard_stats
    assert guard_stats['reserve_writes']==144,guard_stats
    assert guard_stats['external_length']==144 and guard_stats['external_word']==144,guard_stats
    # save coverage & matrix & artifacts
    cov_path=out/'dependency_coverage.csv'
    with cov_path.open('w',newline='') as f:
        w=csv.writer(f)
        w.writerow(['index','run','tick','phase','slot','unit_sha256','sidecar_sha256','records','atoms','raw_entries',
                    'material_read_atoms','material_write_atoms','material_changed_atoms','i06_bindings','divergence_atoms',
                    'atoms_by_class','atoms_by_role','i06_roles','open_flags','event_refs','events','segment_bytes','segment_sha256'])
        w.writerows(cov_rows)
    mat_path=out/'dependency_coverage_matrix.csv'
    with mat_path.open('w',newline='') as f:
        w=csv.writer(f)
        w.writerow(['class','endpoint','role','atoms','reads','writes','changed','diverged','open_atoms'])
        for (cls,eid,role) in sorted(matrix):
            m=matrix[(cls,eid,role)]
            w.writerow([cls,eid,role,m[0],m[1],m[2],m[3],m[4],m[5]])
    # key units gz
    ku_payload=b''.join(b''.join(lines) for _,lines in sorted(key_lines.items()))
    ku_gz=gzip.compress(ku_payload,mtime=0,compresslevel=9)
    (out/'key_unit_dependencies.jsonl.gz').write_bytes(ku_gz)
    # alloc/fetch outcomes gz
    alloc_lines=b''.join(J(r)+b'\n' for r in alloc_outcomes)
    alloc_gz=gzip.compress(alloc_lines,mtime=0,compresslevel=9)
    (out/'alloc_fetch_outcomes.jsonl.gz').write_bytes(alloc_gz)
    # schema
    schema={
      'schema':'D09-I06-dependency-adapter-schema-v1',
      'record_version':DEP_SCHEMA_VERSION,'namespaces':{'MICRO':'D09-I06-dep-v1','ORIGINAL_EVENT':'unit.events[ordinal] fields (o/op/p/v refs); separate from micro record ordinal a'},
      'record_keys':['v','ns','run','root','i','us','sa','ad','os','tick','ph','sl','s','ip','op','a','tag','w','atoms','guard(optional)'],
      'atom_keys':['e(endpoint id)','b(before endpoint bits)','a(after endpoint bits)','c(changed flag)','rw(role)','s([source_version_id,source_change_id,value] or null for new epoch write)','t([target_version_id,target_change_id,new_value], writes only)','bnd(list of I06 bindings optional)','ev(list of original-event refs optional)','ov(sorted open flags optional)','dacc(derived-from access ordinal optional)'],
      'binding_keys':['k(kind)','id','r(role)','h(handle)','c(cell)','s(claimed source)','ch(claimed change)','v(record value)','o(old value optional)','d(changed bool optional)','m(committed bool optional)','ac(actor optional)','pc(pc optional)'],
      'binding_fields_note':'binding k/id/r/h/c/s/ch/v copied directly from I06 material_versions.jsonl record; extra fields abbreviated o=old,d=changed,m=committed,ac=actor,pc=pc; divergence flag compares claimed s/ch to actual micro pre-version',
      'endpoint_classes':sorted(set([e[1] for e in FIXED_EPS]+['MATERIAL','POINTER','ENV','FIXED'])),
      'endpoint_registry':[{'id':eid,'class':cls,'start_bits':st,'length_bits':ln} for eid,cls,st,ln in sorted(FIXED_EPS,key=lambda x:x[2])],
      'material_template':'MATERIAL.slot_{slot}.epoch_{handle_epoch}.cell_{cell} of 2 bits; handle epoch is dynamic from decoded state (new epoch on same access epoch transition)',
      'special_endpoints':{'DERIVED.base_pointer':'dslice from threshold_base &131071, dacc=rd31 access','ENV.tape.length':'tape length 68488','ENV.tape.word':'tape word at unit tick','FIXED.rom.control_selection':'ROM next target for step ip'},
      'open_flag_meanings':{
        'I06_SOURCE_PROJECTION_DIVERGENCE':'I06 claimed source/change differs from actual micro pre-version after extra micro writebacks',
        'NO_I06_MATERIAL_READ_RECORD':'material read atom with no I06 material record (record-chunk extra read)',
        'NO_I06_MATERIAL_WRITE_RECORD':'material write atom with no I06 write record (extra same-value chunk writeback)',
        'SAME_VALUE_EXTRA_WRITEBACK':'unbound material write with unchanged value (chunk writeback)',
        'OBSERVER_PRELOOP_READ_UNTRACKED':'init setup write depends on observer-untracked pre-loop reads (phase word32, head word37, ext.length)'
      },
      'guard_kinds':['unit_start_reserve_guard','reserve_write','debit_guard_read','debit_guard_apply'],
      'w_field':'indices into original step access array (unit sidecar steps[step][3]) of paired/unpaired raw witnesses; witness refs total must equal sidecar raw entries',
      'record_ns_note':'micro records namespace keyed by (run, unit sha, unit index, step ordinal, access ordinal, atom ord); original I06/event namespace kept in bnd/ev fields only'
    }
    # fix binding keys mention? we'll handle code fix before run
    (out/'dependency_schema.json').write_bytes((json.dumps(schema,ensure_ascii=False,sort_keys=True,indent=2)+'\n').encode())
    # summary
    summary={
      'schema':'D09-I06-dependency-summary-v1','source_commit':__import__('subprocess').check_output(['git','rev-parse','HEAD'],cwd=REPO).decode().strip(),
      'm5_zip_sha256':M5,'root':ROOT,'pack_decompressed_sha256':PACK,'pack_gz_sha256':H(pack_gz),
      'i06_material_versions_sha256':I06,'observer_adapter_sha256':ADAPTER,'observer_schema':SCHEMA,
      'origin_tape_gz_sha256':TAPE_GZ,'origin_tape_decompressed_sha256':TAPE_DEC,'tape_words':len(tape_words),
      'rom_js_sha256':ROM_JS,'version_edges_sha256':EDGE,
      'totals':dict(sorted(totals.items())),
      'records_expected':7089119,'atoms_by_class':dict(sorted(class_counts.items())),
      'atoms_by_role':dict(sorted(role_counts.items())),
      'open_flags':dict(sorted(flag_counts.items())),
      'i06_binding_roles':dict(sorted(binding_role_counts.items())),
      'i06_records_total':21503,'i06_roles_consumed':{f'{k[0]}:{k[1]}':v for k,v in sorted(consumed_role_counts.items())},
      'i06_root_records_anchored':92,
      'guard_stats':dict(sorted(guard_stats.items())),
      'phase_entry_map':dict(sorted(phase_entry_map.items())),
      'divergence_units_count':len(divergence_units),
      'divergence_top_units':dict(sorted(divergence_units.items(),key=lambda kv:(-kv[1],kv[0]))[:20]),
      'alloc_fetch_outcomes':{'rows':len(alloc_outcomes),'FETCH':sum(1 for r in alloc_outcomes if r['op']=='FETCH'),
                              'ALLOC_events':sum(1 for r in alloc_outcomes if r['op']=='ALLOC'),
                              'FETCH_advance':sum(1 for r in alloc_outcomes if r['op']=='FETCH' and r['result']=='advance'),
                              'FETCH_refuse':sum(1 for r in alloc_outcomes if r['op']=='FETCH' and r['result']=='refuse')},
      'key_units':sorted(KEY_UNITS),'key_units_records':{str(k):len(v) for k,v in sorted(key_lines.items())},
      'artifacts':{
        'dependency_coverage.csv':{'bytes':cov_path.stat().st_size,'sha256':H(cov_path.read_bytes())},
        'dependency_coverage_matrix.csv':{'bytes':mat_path.stat().st_size,'sha256':H(mat_path.read_bytes())},
        'key_unit_dependencies.jsonl.gz':{'gz_bytes':len(ku_gz),'gz_sha256':H(ku_gz),'logical_bytes':len(ku_payload),'logical_sha256':H(ku_payload)},
        'alloc_fetch_outcomes.jsonl.gz':{'gz_bytes':len(alloc_gz),'gz_sha256':H(alloc_gz),'logical_bytes':len(alloc_lines),'logical_sha256':H(alloc_lines)},
      },
      'open_obligations':['I2_complete_NOT_CLAIMED','full_control_register_resource_dependency_semantics_schema_bound_but_I06_material_only',
                          'cross_original_deduplication','observer_preloop_reads_untracked_flag',
                          'unbound_material_extra_writebacks_and_record_chunk_reads_flagged',
                          'new_advances_0','new_authority_transactions_0','new_reference_0'],
      'new_advances':0,'new_authority_transactions':0,'new_reference':0
    }
    sb=(json.dumps(summary,sort_keys=True,indent=2)+'\n').encode()
    (out/'dependency_summary.json').write_bytes(sb)
    # manifest
    files_list={}
    for name in ('dependency_coverage.csv','dependency_coverage_matrix.csv','key_unit_dependencies.jsonl.gz',
                 'alloc_fetch_outcomes.jsonl.gz','dependency_schema.json','dependency_summary.json'):
        pp=out/name; bb=pp.read_bytes(); files_list[name]={'bytes':len(bb),'sha256':H(bb)}
    manifest={
      'schema':'D09-I06-dependency-manifest-v1','source_commit':summary['source_commit'],
      'adapter_program':{'path':'artifacts/D09_I06_ORIGIN144/semantic/dependency_adapter.py','sha256':H(pathlib.Path(__file__).read_bytes())},
      'pinned_inputs':{'m5_zip':{'path':str(m5zip),'sha256':M5},'pack_gz':{'path':str(pkg/'delta/integrated/packs/group-08.pack.gz'),'sha256':H(pack_gz)},
                       'pack_decompressed_sha256':PACK,'i06_material_versions':{'path':str(I06FILE),'sha256':I06},
                       'version_edges':{'path':'design/d04_version_edges.py','sha256':EDGE},
                       'rom_js':{'path':'m5/design/d04_word_rom.js','sha256':ROM_JS},
                       'tape_gz':{'path':'m5/design/d04_origin_tape.le21.gz','sha256':TAPE_GZ},
                       'tape_decompressed_sha256':TAPE_DEC,'observer_adapter_sha256':ADAPTER,'root_sha256':ROOT},
      'command_template':'python3 -B artifacts/D09_I06_ORIGIN144/semantic/dependency_adapter.py <M5_ZIP> <PACKAGE_DIR> <OUT_DIR>',
      'deterministic_outputs':files_list,
      'large_derived_streams':{'canonical_micro_records_total':totals['records'],'canonical_stream_bytes':totals['segment_bytes'],
        'note':'full canonical stream is recomputable from pinned originals by running this adapter; only key units are retained as gzip original-name payload; per-unit segment digests in coverage CSV'},
      'open_obligations':summary['open_obligations'],'new_advances':0,'new_authority_transactions':0,'new_reference':0
    }
    mb=(json.dumps(manifest,sort_keys=True,indent=2)+'\n').encode()
    (out/'dependency_manifest.json').write_bytes(mb)
    # run info nondeterministic
    runinfo={'schema':'D09-I06-dependency-run-v1','wall_seconds':round(time.monotonic()-t_start,6),
             'maxrss_kib':resource.getrusage(resource.RUSAGE_SELF).ru_maxrss,
             'deterministic_summary_sha256':H(sb),'deterministic_manifest_sha256':H(mb),
             'adapter_program_sha256':H(pathlib.Path(__file__).read_bytes()),'host':__import__('os').uname().nodename,'python':sys.version.split()[0]}
    (out/'dependency_run.json').write_bytes((json.dumps(runinfo,sort_keys=True,indent=2)+'\n').encode())
    print(json.dumps({'totals':dict(sorted(totals.items())),'flags':dict(sorted(flag_counts.items())),
                      'binding_roles':dict(sorted(binding_role_counts.items())),
                      'wall_seconds':runinfo['wall_seconds'],'maxrss_kib':runinfo['maxrss_kib'],
                      'summary_sha256':H(sb)},sort_keys=True))

if __name__=='__main__':
    if not __debug__: raise RuntimeError('verification requires assertions')
    assert len(sys.argv)==4,sys.argv
    main(sys.argv[3],sys.argv[1],sys.argv[2])
