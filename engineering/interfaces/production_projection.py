"""Read-only production projections for the archived U1 §200 row layout.

Canonical state/ledger/checkpoint formats are unchanged. Each source reference
is a zero-based list ordinal in the hashed events.json. Tick boundary evidence
is not an ISA-slot preimage or a causal proof. No pool is instantiated.
"""
from __future__ import annotations
import argparse, collections as co, csv, gzip, hashlib, json
from pathlib import Path
from asm_core._bootstrap.isa import decode_code
from streaming import CsvStreamWriter
from checkpoint import verify_checkpoint, _decode

SCHEMA = 'u1-archive-production-projection/1'

def sha(b): return hashlib.sha256(b).hexdigest()
def raw(p, n):
    q = p/n
    return q.read_bytes() if q.exists() else gzip.decompress((p/(n+'.gz')).read_bytes())
def open_raw(p,n,mode='rb'):
    q=p/n
    return q.open(mode) if q.exists() else gzip.open(p/(n+'.gz'),mode)

def file_digest(p,n):
    h=hashlib.sha256()
    with open_raw(p,n) as f:
        for chunk in iter(lambda:f.read(1024*1024),b''): h.update(chunk)
    return h.hexdigest()

def verify(p):
    rows = {}
    for line in (p/'SHA256SUMS').read_text().splitlines():
        h,n = line.split(None,1)
        if n in rows or Path(n).name != n or file_digest(p,n) != h:
            raise ValueError(f'bad input manifest entry: {n}')
        rows[n]=h
    if not {'start.json','end.json','states.jsonl','attempts.jsonl','events.json'} <= rows.keys():
        raise ValueError('incomplete input manifest')
    return rows

def records(e, keys):
    for k in keys:
        for i,z in enumerate(e[k]): yield f'{k}:{i}',z

def normalized(word, enabled):
    op,arg=decode_code(word)
    if enabled and op==2: arg%=2
    if enabled and op==3: arg=(0,2,3)[arg%3]
    return op,arg

def roles(mem):
    if len(mem)!=92 or any(v not in (0,1,2) for v in mem):
        raise ValueError('live memory not a 92-trit row')
    code=[decode_code(mem[48+4*p:52+4*p]) for p in range(11)]
    a=tuple(p for p,(op,arg) in enumerate(code) if op==0)
    r=any(op in (1,6) for op,arg in code)
    w=any(op==2 and arg%2==0 for op,arg in code)
    s=any(op==4 for op,arg in code)
    g=any(op==2 and arg%2==1 for op,arg in code)
    return a, r, w, s, g

def states(p):
    with open_raw(p,'states.jsonl','rt') as s, open_raw(p,'attempts.jsonl','rt') as a:
        for expected,line in enumerate(s):
            t, rr=json.loads(line)
            if t!=expected or json.loads(next(a))!=['attempt',t] or json.loads(next(a))!=['done',t]:
                raise ValueError('unconfirmed state tick')
            d={r[0]:r for r in rr}
            if len(d)!=len(rr) or any(len(r)!=12 or len(r[3])!=92 for r in rr):
                raise ValueError('archive row layout mismatch')
            yield t,d
        if a.read(): raise ValueError('extra attempts')

def write(path, fields, rows):
    with CsvStreamWriter(path,fields,flush_every=1024) as w:
        for r in rows: w.write(dict(zip(fields,r,strict=True)))

def project(p,o):
    p=Path(p); o=Path(o)
    if o.exists(): raise FileExistsError(o)
    if p.resolve()==o.resolve() or p.resolve() in o.resolve().parents: raise ValueError('output must be outside source archive')
    inputs=verify(p)
    cp=json.loads(raw(p,'start.json')); payload=verify_checkpoint(cp)
    if payload['next_tick']!=0: raise ValueError('requires full original-opening archive')
    config=_decode(payload['pool_state']); capacity=config['capacity']
    if payload['pool_class']!='engineering.candidates.u1_coexisting_branch_condition:CoexistingBranchPool' or not config['normalize_operands']:
        raise ValueError('only the verified §200 archive profile is supported')
    norm=config['normalize_operands']
    end_tick=json.loads(raw(p,'end.json'))['payload']['next_tick']-1
    run=payload['run_id']; e=json.loads(raw(p,'events.json'))
    required=['events','trace','flow_events','selfwrites_all','provenance','generic_writes']
    if not all(k in e for k in required): raise ValueError('required ledger missing')
    life=list(records(e,['events']))
    births={z[3]:(ref,z) for ref,z in life if z[0]=='BIRTH'}
    allocs={z[3]:(ref,z) for ref,z in life if z[0]=='ALLOC'}
    if len(allocs)!=sum(z[0]=='ALLOC' for _,z in life) or len(births)!=sum(z[0]=='BIRTH' for _,z in life):
        raise ValueError('reused child UID')
    if not all(c in allocs and allocs[c][1][2:4]==b[2:4] and allocs[c][1][1]<b[1] for c,(_,b) in births.items()):
        raise ValueError('birth allocation identity mismatch')
    fetch=co.defaultdict(list); by_uid=co.defaultdict(list)
    for ref,z in records(e,['trace','flow_events']):
        fetch[z['tick'],z['uid']].append((ref,z)); by_uid[z['uid']].append((ref,z))
    for v in by_uid.values(): v.sort(key=lambda q:(q[1]['tick'],q[0]))
    prov=list(records(e,['provenance'])); changes=co.defaultdict(list)
    for ref,z in prov:
        if z['changed'] and z['ptr']>=48: changes[z['recipient'],(z['ptr']-48)//4].append((z['tick'],ref))
    for ref,z in records(e,['generic_writes']):
        if z['changed'] and z['address']>=48: changes[z['uid'],(z['address']-48)//4].append((z['tick'],ref))
    versions=[(ref,z) for ref,z in records(e,['selfwrites_all']) if z['changed'] and z['band']=='program']
    # Keep only states required for the version/transaction projections.
    wanted=co.defaultdict(set); candidates=[]
    for ref,z in versions:
        u,t=z['writer'],z['tick']; pc=(z['ptr']-48)//4
        ch=changes[u,pc]; stop=min((tt for tt,_ in ch if tt>t),default=end_tick+1)
        same=[rr for tt,rr in ch if tt==t]
        hits=[(rr,x) for rr,x in by_uid[u] if t<x['tick']<stop and x['pc']==pc]
        wanted[t-1].add(u); wanted[t].add(u)
        for _,x in hits: wanted[x['tick']-1].add(u)
        candidates.append((ref,z,pc,stop,same,hits))
    for c,(_,a) in allocs.items():
        t=births[c][1][1] if c in births else end_tick
        wanted[t].add(c)
    saved={}; active_windows={}; windows=[]; ticks=0; last=-1
    # Each row represents a contiguous interval of observed free capacity for a live UID.
    # Native fetch *records*, not unique executed ISA slots, are counted.
    for t,d in states(p):
        ticks+=1; last=t
        if len(d)>capacity: raise ValueError('capacity exceeded')
        for u in wanted.get(t,()):
            if u in d: saved[t,u]=d[u]
        live={u:r for u,r in d.items() if r[5] and len(d)<capacity}
        for u in list(active_windows):
            if u not in live:
                windows.append(active_windows.pop(u))
        for u,r in live.items():
            w=active_windows.setdefault(u,dict(uid=u,first=t,last=t,rows=0,has_A=0,active_A=0,pc_A=0,has_ARWS=0,active_ARWS=0,has_GARWS=0,next_fetch_records=0,next_alloc_records=0,next_native_alloc=0))
            w['last']=t;w['rows']+=1
            a,rr,ww,s,g=roles(r[3]); act=not r[10] and not r[11]
            for k,v in [('has_A',bool(a)),('active_A',act and bool(a)),('pc_A',act and r[6] in a),('has_ARWS',bool(a) and rr and ww and s),('active_ARWS',act and bool(a) and rr and ww and s),('has_GARWS',bool(a) and rr and ww and s and g)]:w[k]+=int(v)
            ff=fetch[t+1,u];w['next_fetch_records']+=len(ff);w['next_alloc_records']+=sum(z['op']==0 for _,z in ff)
            w['next_native_alloc']+=sum(a[1]==t+1 and a[2]==u for _,a in allocs.values())
    windows.extend(active_windows.values()); windows.sort(key=lambda w:(w['uid'],w['first']))
    if last!=end_tick: raise ValueError('incomplete archive')
    o.mkdir(parents=True,exist_ok=False)
    wf=['uid','first','last','rows','has_A','active_A','pc_A','has_ARWS','active_ARWS','has_GARWS','next_fetch_records','next_alloc_records','next_native_alloc']
    write(o/'opportunity_matrix.csv',['run_id','phase',*wf],([run,'post_tick',*[w[k] for k in wf]] for w in windows))
    tx=[]; cells=[]; edges=[]; vrows=[]; products=[]
    prov_by_fetch=co.defaultdict(list)
    for pr,pz in prov:
        if pz['changed'] and not pz['selfwrite']:
            prov_by_fetch[pz['tick'],pz['writer'],pz['instruction_pc']].append((pr,pz))
    for c,(ar,a) in sorted(allocs.items(),key=lambda x:x[1][1][1]):
        _,at,u,_=a; br,b=births.get(c,(None,None)); bt=b[1] if b else end_tick
        mem=saved[bt,c][3]; relevant=[(ref,z) for ref,z in by_uid[u] if at<=z['tick']<=bt]
        pp=[(ref,z) for ref,z in prov if z['writer']==u and z['recipient']==c and at<=z['tick']<=bt and not z['selfwrite']]
        covered=sum(v is not None for v in mem)
        changed={z['ptr'] for _,z in pp if z['changed']}
        if b and covered!=92: raise ValueError('incomplete birth matrix')
        tx.append([run,u,c,at,bt if b else None,bt,ar,br,covered,sum(v is not None for v in mem[:48]),sum(v is not None for v in mem[48:]),len(changed),len({x for x in changed if x>=48}),sum(z['op']==0 for _,z in relevant),sum(z['op'] in (1,6) for _,z in relevant),sum(z['op']==2 and z['arg']%2==0 for _,z in relevant),sum(z['op']==4 for _,z in relevant),sum(z['op']==2 and z['arg']%2==1 for _,z in relevant)])
        for i,val in enumerate(mem):
            qq=[(ref,z) for ref,z in pp if z['ptr']==i and z['changed']]
            # This is last *observed parent provenance*, not necessarily last physical writer.
            qref,q=max(qq,key=lambda x:(x[1]['tick'],int(x[0].split(':')[1]))) if qq else (None,None)
            cells.append([run,u,c,bt,i,'content' if i<48 else 'program',val,qref,q['tick'] if q else None,q['new'] if q else None,int(q['new']==val) if q else None])
    for ref,z,pc,stop,same,hits in candidates:
        u,t=z['writer'],z['tick']; a=48+4*pc
        pre=saved[t-1,u][3][a:a+4]; post=saved[t,u][3][a:a+4]
        idx=z['ptr']-a; matched=pre[idx]==z['old'] and post[idx]==z['new']
        clean=matched and len(same)==1 and pre[:idx]+pre[idx+1:]==post[:idx]+post[idx+1:]
        valid=0
        for rr,x in hits:
            ft=x['tick']; fpre=saved.get((ft-1,u)); consistent=bool(fpre and fpre[3][a:a+4]==post and list(normalized(post,norm))==[x['op'],x['arg']]); ok=clean and consistent and not any(tt==ft for tt,_ in changes[u,pc]);valid+=int(ok)
            # Link to all simultaneous parent transactions without implying functional cause.
            cs=[c for c,(_,al) in allocs.items() if al[2]==u and al[1]<=ft<=(births[c][1][1] if c in births else end_tick)]
            edges.append([run,ref,u,pc,t,rr,ft,int(consistent),int(ok),json.dumps(cs,separators=(',',':'))])
            if x['op']==2 and x['arg']==0:
                for pr,pz in prov_by_fetch[ft,u,pc]:
                    c=pz['recipient']; b=births.get(c); bt=b[1][1] if b else None
                    if c not in cs: continue
                    matches=int(saved[bt,c][3][pz['ptr']]==pz['new']) if bt is not None else None
                    earlier=[(sr,sz) for sr,sz in by_uid[u] if sz['tick']<ft and sz['op'] in (1,6)]
                    sr,sz=earlier[-1] if earlier else (None,None)
                    products.append([run,ref,u,pc,t,rr,ft,pr,c,pz['ptr'],pz['new'],pz['source_value'],pz['source'],int(ok),bt,matches,sr,sz['tick'] if sz else None,sz['op'] if sz else None,x.get('reg')])
        vrows.append([run,ref,u,pc,t,z['ptr'],''.join(map(str,pre)),''.join(map(str,post)),*decode_code(pre),*decode_code(post),*normalized(pre,norm),*normalized(post,norm),stop,int(matched),int(clean),len(hits),valid])
    write(o/'production_matrix.csv',['run_id','parent_uid','child_uid','allocate_tick','birth_tick','end_tick','allocate_ref','birth_ref','filled_92','filled_content','filled_program','parent_changed_addresses','parent_changed_program_addresses','alloc_fetch_records','read_load_fetch_records','child_write_fetch_records','seal_fetch_records','self_write_fetch_records'],tx)
    write(o/'production_material.csv',['run_id','parent_uid','child_uid','end_tick','address','band','value','last_parent_changed_ref','last_parent_changed_tick','last_parent_changed_value','matches_parent_value'],cells)
    write(o/'generator_matrix.csv',['run_id','origin_ref','uid','pc','origin_tick','address','pre_word','post_word','pre_op','pre_arg','post_op','post_arg','pre_effective_op','pre_effective_arg','post_effective_op','post_effective_arg','next_recorded_change_tick','cell_pre_post_match','single_change_boundary','candidate_fetch_records','qualified_boundary_fetch_records'],vrows)
    write(o/'generator_consumption.csv',['run_id','origin_ref','uid','pc','origin_tick','fetch_ref','fetch_tick','prior_word_and_decode_match','qualified_boundary_match','concurrent_parent_child_uids_json'],edges)
    write(o/'generator_products.csv',['run_id','origin_ref','writer_uid','pc','origin_tick','fetch_ref','write_tick','provenance_ref','recipient_uid','address','new_value','source_value','native_source_label','qualified_boundary_match','birth_tick','matches_birth_value','last_prior_read_load_ref','last_prior_read_load_tick','last_prior_read_load_op','fetch_reg_before'],products)
    if inputs!=verify(p): raise ValueError('source changed during projection')
    summary=dict(schema=SCHEMA,run_id=run,pool_class=payload['pool_class'],pool_mro=payload['pool_mro'],normalize_operands=norm,input_tape_sha256=payload['input_tape_sha256'],source_logical_sha256=inputs,capacity=capacity,observed_ticks=ticks,opportunity_windows=len(windows),allocations=len(tx),births=len(births),material_rows=len(cells),generator_versions=len(vrows),consumption_edges=len(edges),product_links=len(products),qualified_product_links=sum(r[13] for r in products),qualified_boundary_edges=sum(r[8] for r in edges),machine_steps=0,output_sha256={f.name:sha(f.read_bytes()) for f in sorted(o.glob('*.csv'))})
    (o/'manifest.json').write_text(json.dumps(summary,ensure_ascii=False,indent=2,sort_keys=True)+'\n')
    return summary

if __name__=='__main__':
    p=argparse.ArgumentParser();p.add_argument('archive',type=Path);p.add_argument('out',type=Path);a=p.parse_args();print(json.dumps(project(a.archive,a.out),sort_keys=True))
