#!/usr/bin/env python3
"""A: reconstruct the fixed original opening; pure opening/first-revival diagnostics.
No native step, advance, successor, or future trajectory beyond conditional first wake.
The intervening recurrence is restricted to dormant founder INPUT/GATE and closed-form H."""
from pathlib import Path
import hashlib,base64
HERE=Path(__file__).resolve().parent;ROOT=HERE.parents[1]
O=ROOT/'artifacts/U1_FUTURE_STATE_CLOSURE/coexisting_branch_condition/run200'
P=ROOT/'artifacts/D09_I08_ORIGIN144/unified/candidate'
S=HERE/'jcc1b_synced_widechar_startup_analysis.py'
def sha(b):return hashlib.sha256(b).hexdigest()
locks={
 S:'d9383b396ec4e61606b49e3e39136912cebe0434eae1e67453246b775eadab8b',
 HERE/'uh2_allocated_child_productivity_boundary_result.json':'ddea62c132111b3cc3974de34ed6bbbeec1a20d4049e3d555bacf214bb2b6967',
 O/'start.json.gz':'1ab949c1e63b20b1813fa57c9e694cecad111ec3f5a77c390e269a102218104d',
 O/'SHA256SUMS':'95c2e19c063eebeb310658ba464c96dd1caa5012b8275de929d2b276ce7fb62c',
 P/'d04_origin_root.json':'a13d7ab292472a052714c68fcac44728dc0649da00778eabc036463579219636',
 P/'d04_origin_tape.le21.gz':'cdee7601150cea51c5c996023358e69bcc61d29b44c791420303b0a86c24a5cd',
 ROOT/'design/D04_ARCHITECTURE_CONTRACT.json':'997c5cc4ae125a09e46ac5a146560a0e76cef2342da8f3f674979736b03bdbcb',
 ROOT/'design/verified_d04_origin.json':'42a468bae16e3302ec9f7928042fa3eed70da37fc9615659819c3dc0d0b8000a',
 ROOT/'artifacts/D09_I08_ORIGIN144/long/origin.json':'1b2d796ad71c8c41c853bf10517dc5960c9cf271fea2dfa8612af8b56dd043a0',
 ROOT/'artifacts/D09_I08_ORIGIN144_NATURAL_PREREG/startup_verified.json':'193d81cdb620124f4e44b5fab04a721baa32d34aecc505cb9c1add00b1297b34',
}
for f,h in locks.items():assert sha(f.read_bytes())==h,f
exec(compile(S.read_text().split('sys.setprofile(guard)')[0],str(S),'exec'))
def layout(fs):
    n=0;d={}
    for f in fs:d[f['name']]=(n,f['bits']);n+=f['bits']
    return n,d
def get(v,field):
    p,b=field;return v>>p&((1<<b)-1)
def fmt_r(r):return [r.actor,r.address,r.kind,list(r.word),len(r.writes)]
def summarize(q,z):
    return dict(t=q['t'],token=q['token'],pre=q['pre'],H=q['H'],delta=[[list(k),*v] for k,v in sorted(q['delta'].items())],
      physical_changes=coords(q['before'],q['pre']),gates=q['gates'],offers=[fmt_r(r) for r in q['offers']],
      eligible=[fmt_r(r) for r in q['eligible']],committed=[fmt_r(r) for r in z['commit']],
      committed_maps=[mapkey(r) for r in z['commit']],actual_GET=[[fmt_r(r),[[k,v] for k,v in sorted(q['gets'][mapkey(r)].items())]] for r in z['commit']],
      blocked=z['blocked'],cost=z['cost'],status=z['status'],relation_changes=z['mat']+z['ctrl'],Y=z['Y'],Hn=z['Hn'],
      child_fills=sum(v!=st.HOLE for v in z['Y'][1][st.M:st.BORN]) if z['Y'][1][st.S] else 0)
def cut(q,rs):
    z=project(q,frozenset(mapkey(r) for r in rs))
    return dict(removed=[fmt_r(r) for r in rs],child=z['Y'][0][st.CHILD],parent_status=z['Y'][0][st.S],P0=z['Y'][0][st.P0],R0=z['Y'][0][st.R0],
       child_fills=sum(x!=st.HOLE for x in z['Y'][1][st.M:st.BORN]) if z['Y'][1][st.S] else 0,child_address0=z['Y'][1][st.M],cost=z['cost'],status=z['status'],XH=sha(canon([z['Y'],z['Hn']])))
sys.setprofile(guard)
try:
    raw=gzip.decompress((O/'start.json.gz').read_bytes())
    assert sha(raw)==dict((n,h) for h,n in (l.split() for l in (O/'SHA256SUMS').read_text().splitlines()))['start.json']
    doc=json.loads(raw);p=doc['payload'];assert sha(json.dumps(p,sort_keys=True,separators=(',',':'),ensure_ascii=False).encode())==doc['sha256']
    pool=dict(p['pool_state']['items']);node=dict(p['nodes'][0]['items'])
    assert [p['last_completed_tick'],p['next_tick'],len(p['nodes']),pool['founders'],pool['capacity'],pool['ttl'],pool['budget'],pool['_next_tick'],pool['input_law']]==[-1,0,1,1,3,40000,68488,0,'widened']
    assert [node[k] for k in ('uid','parent','gen','born','live','pc','ptr','reg','child','halt','fault')]==[0,-1,0,0,True,0,0,0,-1,False,False]
    m=tuple(node['mem']['items']);assert m==tuple(pool['initial_state']['items'])+(0,)*44 and len(m)==92 and set(m)<={0,1,2}
    tape=tuple(map(ord,pool['_input_tape']));assert len(tape)==68488 and all(st.valid_token(x) and x!=st.ABSENT for x in tape)
    le21=b''.join(x.to_bytes(3,'little') for x in tape)
    assert le21==gzip.decompress((P/'d04_origin_tape.le21.gz').read_bytes())
    assert sha(pool['_input_tape'].encode())==p['input_tape_sha256']=='0e38f9619b72950fb391ac99b4e22483b7f1c25b478dc43cc1fcd1827dec5063'
    assert sha(le21)=='85d4f67ddd1a48f326b8fd38b3c4855cac41b8ca210f4bd9966347f3cf13cc11'
    # Independent packed-root decoding: exact D04 global, slot and payload fields.
    contract=read(ROOT/'design/D04_ARCHITECTURE_CONTRACT.json');B,glob=layout(contract['global_fields']);N,slot=layout(contract['fields'])
    assert (B,N)==(2665,387)
    v=read(P/'d04_origin_root.json');packed=base64.b64decode(v['state'],validate=True);whole=int.from_bytes(packed,'little')
    assert len(packed)==479 and whole>>(B+3*N)==0 and all(get(whole,g)==0 for g in glob.values())
    assert v['identity']['tape21LE']==sha(le21)
    old=read(ROOT/'artifacts/D09_I08_ORIGIN144/long/origin.json');image=base64.b64decode(old['image'],validate=True)
    assert len(image)==2079 and sha(image)==old['digest'] and image[32:64]==bytes.fromhex(sha(le21)) and image[64:64+479]==packed
    assert image[64+479:]==bytes([1])+bytes(1535)
    values=[];original_rows=[]
    for j in range(3):
        s=whole>>(B+j*N);f={k:get(s,g) for k,g in slot.items()};assert f['pc']==0
        tr=tuple(f['payload']>>(2*i)&3 for i in range(92))
        R=(f['slot_epoch'],f['status'],f['p0'],f['p1'],f['r0'],f['r1'],f['parent'],f['child'],f['fault'])+tr+(f['born_tick'],)
        values.append(f);original_rows.append(R)
    X=tuple(original_rows);expected=((1,2,0,0,0,0,0,0,0)+m+(0,),st.free(0),st.free(0))
    assert X==expected and st.legal(X,0)
    # Do not copy old PC/RNG/history/selection semantics. Construct new candidate
    # root from only common opening fields, immutable tape and H=X.
    w0,cp=checkpoint(X,X,0,tape,0,0);assert uh.restore_uh2(cp).checkpoint()==cp
    assert w0.base.rows==X and w0.history==X and w0.base.tape==tape
    # Same complete root must reject altered bytes (without recomputing identity).
    b=bytearray(cp);i=cp.index(b'"cursor":0')+len(b'"cursor":');b[i]=49
    try:uh.restore_uh2(bytes(b));raise AssertionError('mutated root accepted')
    except ValueError:pass
    outroot=ROOT/'artifacts/U1_R_UNIFIED/unified_history_v2/uh2_origin200_root.json.gz'
    outroot.write_bytes(gzip.compress(cp,mtime=0));assert gzip.decompress(outroot.read_bytes())==cp
    # One complete local opening projection; not a native transition.
    q0=prep(X,X,0,tape[0]);z0=project(q0);a0=summarize(q0,z0)
    assert z0['Y'][0][st.S]==3 and z0['Y'][0][st.CHILD]==515 and z0['Y'][1][st.S]==1 and a0['child_fills']==0
    alloc=[r for r in z0['commit'] if r.kind=='ALLOC'];halts=[r for r in z0['commit'] if r.kind=='HALT']
    assert len(alloc)==2 and len(halts)==1
    a0['cuts']=[cut(q0,[r]) for r in alloc+halts+[r for r in q0['eligible'] if r.kind in ('SET0','ZERO0')]]+[cut(q0,alloc)]
    # Dormant material-only recurrence, no general state transitions; no live
    # actor before revival and pending child not active. Check closed-form H:
    # at first halted preimage epoch/status mismatch resets H to G;
    # subsequently no commit/epoch/status change retains old material H.
    Z=z0['Y'];H=z0['Hn'];dormant=[];wake=None
    for t in range(1,st.TTL):
        assert [r[st.S] for r in Z]==[3,1,0] and Z[0][st.BORN]==Z[1][st.BORN]==0
        M0=Z[0][st.M:st.BORN];inp=physics.widened(M0[:48],tape[t]);digest,(tr,k,val)=physics.sha48(inp)
        expected_digest=hashlib.sha256(bytes(inp)).digest();assert digest==expected_digest
        assert (tr,k,val)==tuple(int.from_bytes(digest[i:i+8],'big')%mod for i,mod in ((0,27),(8,92),(16,3)))
        G=st.patch(Z,{(0,st.M+i):v for i,v in enumerate(inp)})
        assert G==physics.input_one(Z,0,tape[t],(0,))
        gate=None
        if tr==0:
            oldv=G[0][st.M+k];G=st.patch(G,{(0,st.M+k):val})
            if k>=48 and oldv!=val:G=st.patch(G,{(0,st.S):2,(0,st.FAULT):0})
            gate=[0,k,oldv,val]
        g,evt=physics.gate_one(physics.input_one(Z,0,tape[t],(0,)),0,(0,));assert (G,gate)==(g,evt)
        row=dict(t=t,token=tape[t],content_sha256=sha(canon(inp)),gate_sha256=digest.hex(),gate=gate,revived=G[0][st.S]==2)
        if G[0][st.S]==2:
            # Stop recurrence at first revival; exactly one conditional local
            # composition probe. Do not propagate this projected post-state.
            wake=(t,Z,H,G,row);break
        assert G[1:]==Z[1:] and G[0][:9]==Z[0][:9] and G[0][st.BORN]==0
        # Actual derive guard for all windows (not a native preparation).
        assert all(rel.derive(G,0,j,t,(0,1),(0,)) is None for j in range(0,92,4))
        delta={(j,k):(H[j][k],G[j][k]) for j in range(3) for k in range(102) if H[j][k]!=G[j][k]}
        HH=G if t==1 else H
        hh,_=_latent_history(H,G,delta,frozenset());assert HH==hh
        assert st.legal(G,t) and st.legal(HH,t);row['H_sha256']=sha(canon(HH));row['X_sha256']=sha(canon(G))
        dormant.append(row);Z,H=G,HH
    assert wake is not None
    t,Z,H,G,rec=wake;q=prep(Z,H,t,tape[t]);assert q['pre']==G and q['gates']==[rec['gate']]
    z=project(q);a=summarize(q,z)
    writers=[r for r in z['commit'] if any(k==(1,st.M) for k,v in r.writes)]
    halts=[r for r in z['commit'] if r.kind=='HALT']
    assert len(writers)==len(halts)==3 and a['child_fills']==1 and z['Y'][0][st.S]==3 and z['Y'][0][st.P0]==0
    new_read=[r for r in z['commit'] if r.actor==0 and r.address==48 and r.kind=='READ'];assert len(new_read)==1
    assert q['gets'][mapkey(new_read[0])][(0,st.M+49)]==1
    nr=project(q,frozenset(mapkey(r) for r in new_read))
    a['new_program_reader_cut']=dict(reader=fmt_r(new_read[0]),R0=nr['Y'][0][st.R0],original_R0=z['Y'][0][st.R0],fills=sum(v!=st.HOLE for v in nr['Y'][1][st.M:st.BORN]),same_X=nr['Y']==z['Y'],same_H=nr['Hn']==z['Hn'],same_cost=nr['cost']==z['cost'])
    a['cuts']=[cut(q,[r]) for r in writers+halts]+[cut(q,writers),cut(q,halts),cut(q,writers+halts)]
    # Gate necessity at actual conditional preimage, only remove physical GATE
    # in external diagnostic; no material/control injection or subsequent run.
    no_gate=physics.input_one(Z,0,tape[t],(0,))
    assert no_gate[0][st.S]==3 and all(rel.derive(no_gate,0,j,t,(0,1),(0,)) is None for j in range(0,92,4))
    # First fill cannot happen before first revival; subsequent 91 distinct
    # addresses need >=91 transitions, then SEAL requires later preimage.
    assert t==31 and len(dormant)==30 and not any(r['gate'] for r in dormant)
finally:sys.setprofile(None)
assert not forbidden
result=dict(scope='original opening exact cross-version field/tape reconstruction; root only new checkpoint; pure opening diagnostic, dormant material recurrence while no live actors, conditional first-revival composition; no native or continuation beyond first revival',
 source_locks={str(k.relative_to(ROOT)):v for k,v in locks.items()},source_start_raw_sha=sha(raw),source_payload_sha=doc['sha256'],source_packed_sha=sha(packed),source_long_root_sha=old['digest'],
 root=dict(path=str(outroot.relative_to(ROOT)),checkpoint_sha256=sha(cp),gzip_sha256=sha(outroot.read_bytes()),world_digest=w0.digest(),rows=X,history=X,tick=0,cursor=0,credit=0,mapping='no old PC/RNG/scheduler/history imported; explicit synchronized H=X; candidate profile unified',tamper_rejected=True),
 tape=dict(length=len(tape),unique=len(set(tape)),utf8_sha=p['input_tape_sha256'],le21_sha=sha(le21),first_scalar=tape[0],first_run=next(i for i,v in enumerate(tape) if v!=tape[0]),no_absent=True),
 opening=a0,dormant_material_recurrence=dormant,conditional_first_revival=dict(record=rec,probe=a,gate_removed_no_nonempty_offers=True),
 bounds=dict(first_possible_fill_stage=t,earliest_SEAL_stage=t+92,earliest_inclusive_transitions=t+93,conditions='exact opening diagnostic + dormant arithmetic + conditional single recovery; lower bound assuming later success every stage; no proof later reachability'),
 independent_gate_SHA256_checks=t,crosschecks=crosschecks,Q_rejects=q_rejects,native_calls=len(forbidden),helper_counts=dict(helper_counts))
(HERE/'uh2_original_root_first_revival_boundary_result.json').write_bytes(canon(result)+b'\n')
print('root',result['root']['checkpoint_sha256'],'tape',len(tape),'gate',t,rec['gate'],'fill',a['child_fills'],'crosschecks',crosschecks)
