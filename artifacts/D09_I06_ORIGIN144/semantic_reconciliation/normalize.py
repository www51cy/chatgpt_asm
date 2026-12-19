"""Fixed I06 dual provenance. Run after extract.py. No worker or DB access."""
from pathlib import Path
import collections as C, hashlib, gzip, csv, json, sys
P=Path(__file__).resolve().parent
H=lambda b:hashlib.sha256(b).hexdigest()
J=lambda x:(json.dumps(x,sort_keys=True,separators=(',',':'))+'\n').encode()
ROOT='a13d7ab292472a052714c68fcac44728dc0649da00778eabc036463579219636'
RUN='D04-origin-200-v1'
D='I06_SOURCE_PROJECTION_DIVERGENCE'
R='NO_I06_MATERIAL_READ_RECORD'
W='NO_I06_MATERIAL_WRITE_RECORD'
S='SAME_VALUE_EXTRA_WRITEBACK'
U='OBSERVER_PRELOOP_READ_UNTRACKED'
def check(ok,msg):
    if not ok: raise ValueError(msg)
def key(slot,ep,k):return f'MATERIAL.slot_{slot}.epoch_{ep}.cell_{k}'
def material(e):return key(*e['handle'],e['cell'])
def accept(r,c):
    check(r['root']==ROOT and r['run']==RUN,'root')
    check(r['us']==c['unit_sha256'] and r['sa']==c['sidecar_sha256'] and r['i']==int(c['index']),'unit')
def project(a,pre,ev):
    check(a.get('s')==pre and (pre is None or pre[2]==a['b']),'source')
    for b in a.get('bnd',[]):
        check(a['e']==key(*b['h'],b['c']),'epoch')
        check([b['s'],b['ch']]==ev[:2],'projection')
def ordered(last,k):check(last<k,'order')
def unique(seen,k):
    check(k not in seen,'duplicate')
    seen.add(k)
def classify(a,function=False):
    check(not function,'no function certificate')
    if 't' in a:return 'CHANGE' if a['c'] else 'SAME_WRITE'
    if not a.get('bnd'):return 'BLOCK_READ'
    return a['bnd'][0]['r']
def normalize():
    check(H((P/'selected.jsonl').read_bytes())=='bdca9f2221efb5c3e7f68d2e4b411370f791e1311242d2d04bcb7d250e257113','selected')
    mat=P/'mat/material_versions.jsonl'
    check(H(mat.read_bytes())=='e39dbb29b85b10b119a56397e5fce56168b1409612b55dc32b876923a8fe7e54','mat')
    cov=P/'stream/dependency_coverage.csv'
    check(H(cov.read_bytes())=='edc58a2097ba10d22977e4d454e50e62d2398c2bfdd07e926d2efb24bc7b63de','coverage')
    rows=list(csv.DictReader(cov.open()))
    events={}; physical={}; projected={}; pointer={}; touched=set()
    for e in map(json.loads,mat.open()):
        k=e['id'];check(k not in events,'id');events[k]=e
        if e['kind']=='ROOT':
            ep=material(e);physical[ep]=projected[ep]=[k,k,e['value']];pointer[ep]=k;touched.add(k)
    import base64
    root=(P/"m5/run/integrated/writer/root").read_bytes();check(H(root)==ROOT,"root bytes")
    bits=int.from_bytes(base64.b64decode(json.loads(root)["state"]),"little")
    for slot in [1,2]:
        for k in range(92):
            e=key(slot,0,k);ident=f"root_free_state:{ROOT}:slot_{slot}:epoch_0:cell_{k}"
            physical[e]=[ident,ident,(bits>>(2699+387*slot+2*k))&3];pointer[e]=ident
    roles=set();flags=C.Counter();counts=C.Counter();aliases=C.defaultdict(set)
    per=C.defaultdict(C.Counter);last=();focus=[];table=[];examples={};relations=C.Counter()
    for line in (P/'selected.jsonl').open():
        r=json.loads(line);i=r['i']
        accept(r,rows[i-1])
        for j,a in enumerate(r['atoms']):
            e=a['e'];f=a.get('ov',[]);bs=a.get('bnd',[])
            if not f and not e.startswith('MATERIAL.'):continue
            coord=(i,r['s'],r['a'],j)
            ordered(last,coord);last=coord
            flags.update(f);per[i].update(f)
            item=dict(id=coord,run=r['run'],root=r['root'],unit=r['us'],sidecar=r['sa'],port=r['tag'],raw=r['w'],phase=r['ph'],ip=r['ip'],atom=a)
            if U in f:
                check(r['s']==0 and r['tag']=='wr' and a['rw'].startswith('init_'),'init')
                deps={'init_exec_ip':['phase32','entry_ROM'],'init_threshold_base':['phase32','head37','caps','slot_base'],'init_reserve_work_remaining':['phase32','W']}[a['rw']]
                item.update(kind='SETUP_WRITE',read='OPEN',derived_inputs=deps,guard=r.get('guard'))
                counts[a['rw']]+=1;table.append(item);continue
            pre=physical.get(e);ev=projected.get(e,[None,None,None])
            project(a,pre,ev)
            for b in bs:
                v=events[b['id']];unique(roles,(b['id'],b['r']));touched.add(b['id'])
                check(v['kind']==b['k'] and material(v)==e and v['source']==b['s'] and v['change']==b['ch'] and v['value']==b['v'] and int(v['id'].split(':')[1])==i,'EventRef')
            kind=classify(a);counts[kind]+=1
            item.update(kind=kind,prior_atom=pointer.get(e),event_pre=ev)
            if pre and e in projected:
                check(pre[1:]==ev[1:],'lost change')
                check((D in f)==bool(bs and pre[0]!=ev[0]),'divergence')
                if D in f:relations[kind]+=1
            if not bs:check(set(f)==({W,S} if 't' in a else {R}),'missing flags')
            if 't' in a:
                t=a['t'];check(t[2]==a['a'] and t[1]==(t[0] if pre is None or a['c'] else pre[1]),'change')
                if bs:
                    check(t[0]==bs[0]['id'],'write id');projected[e]=t
                else:
                    check(t[0].startswith('micro:') and not a['c'],'extra write')
                    aliases[t[0]].add(e)
                physical[e]=t;pointer[e]=coord
            if f or bs:table.append(item)
            if e==key(0,1,49) and i>=538 or e==key(0,1,33) and i in (2102,2113):
                focus.append([i,e.split('_')[-1],kind,pre,a.get('t'),item['prior_atom'],coord])
            if D in f:examples.setdefault('bound',(a,pre,ev,r))
            if kind=='BLOCK_READ':examples.setdefault('block',a)
    for i,c in enumerate(rows,1):check(per[i]==C.Counter(json.loads(c['open_flags'])),'unit flags')
    check(flags==C.Counter({D:862,R:639,W:274,S:274,U:5040}) and touched==set(events),'coverage flags')
    return locals()

def finish(d):
    import copy
    a,pre,ev,r=d['examples']['bound'];c=d['rows'][r['i']-1];block=d['examples']['block']
    negative=[]
    def reject(label,fn):
        try:fn()
        except ValueError as ex:check(str(ex)==label,label);negative.append(label)
        else:raise AssertionError(label)
    reject('root',lambda:accept(dict(r,root='wrong'),c))
    reject('unit',lambda:accept(dict(r,us='wrong'),c))
    wrong=copy.deepcopy(a);wrong['bnd'][0]['h'][1]+=1
    reject('epoch',lambda:project(wrong,pre,ev))
    reject('source',lambda:project(dict(a,s=None),pre,ev))
    check(pre[0]!=ev[0] and pre[1:]==ev[1:],'same value test')
    reject('source',lambda:project(dict(a,s=ev),pre,ev))
    reject('order',lambda:ordered((22,54,452,0),(14,121,992,2)))
    b=a['bnd'][0];role=b['id'],b['r']
    reject('duplicate',lambda:unique(d['roles'],role))
    reject('no function certificate',lambda:classify(block,True))
    f=d['focus']
    reads=[x for x in f if not x[4] and x[3][1] in ('u:538:0','u:2102:0')]
    check([x[0] for x in reads]==[1082,1728,2102,2113,2425],'five reads')
    check(reads[3][2]=='old_read' and reads[3][3][0]=='u:2102:0','old read')
    check(reads[-1][5][0]==2102 and reads[-1][3][1]=='u:538:0','dual provenance')
    alias=d['aliases'];n=sum(map(len,alias.values()))
    check(n==274,'write coordinates')
    write_map={(x['atom']['t'][0],x['atom']['e']):x for x in d['table'] if W in x['atom'].get('ov',[])}
    check(len(write_map)==n,'endpoint identity')
    links=C.Counter(); referenced=set()
    for x in d['table']:
        atom=x['atom']
        if D not in atom.get('ov',[]):continue
        k=(atom['s'][0],atom['e']);source=write_map[k]
        check(source['id']==x['prior_atom'] and source['id']<x['id'] and source['atom']['t']==atom['s'],'trace')
        links[source['id'][0]]+=1;referenced.add(k)
    check(sum(links.values())==862,'references')
    check([(x[0],x[1],x[2]) for x in f if x[4] and x[0] in (2102,2113)]==[(2102,'33','CHANGE'),(2102,'49','SAME_WRITE'),(2113,'33','CHANGE')],'followup')
    check('old_read'==reads[3][2] and d['events']['u:2113:0:33']['kind']=='INPUT_COMMIT','old_read without READ')
    # One canonical atom per physical access, including all EventRef roles as aliases.
    focus_ids=[list(x[-1]) for x in d['focus']]
    evidence=[x for x in d['table'] if x['atom'].get('ov') or list(x['id']) in focus_ids]
    check(len({x['id'] for x in evidence})==len(evidence),'canonical')
    raw=b''.join(map(J,evidence))
    out=P/'receipt_rows.jsonl.gz';out.write_bytes(gzip.compress(raw,mtime=0))
    (P/'SHA256SUMS').write_text(H(raw)+'  receipt_rows.jsonl\n')
    result=dict(linked_by_writer=links,referenced_extra_writes=len(referenced),input_commit='f08729b4ff4054effdcc0aaa245cd42d224f8260',coverage=H(d['cov'].read_bytes()),
        selected=H((P/'selected.jsonl').read_bytes()),material=H(d['mat'].read_bytes()),flags=d['flags'],
        flagged_atoms=sum(d['flags'].values())-274,divergence_by_role=d['relations'],counts=d['counts'],
        material_atoms=len(d['table'])-5040,bindings=len(d['roles']),event_ids=len(d['touched']),
        endpoints_per_extra_write_id={k:len(v) for k,v in sorted(alias.items())},bare_ids=len(alias),
        dropped_by_bare_id=n-len(alias),endpoint_qualified=n,focus=f,negative=negative,
        setup_read_receipts='OPEN',new_advances=0,authority_transactions=0,new_reference=0,
        evidence_rows=len(evidence),raw_sha256=H(raw))
    print(json.dumps(result,indent=2,sort_keys=True))
if __name__=='__main__':
    d=normalize()
    finish(d)
