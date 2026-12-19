"""Read-only D06 production table and gate material-use census on pinned histories."""
import collections,gzip,hashlib,json,struct,sys,zipfile
from pathlib import Path
H=lambda b:hashlib.sha256(b).hexdigest()
J=lambda x:json.dumps(x,ensure_ascii=False,separators=(',',':')).encode()
M5='e8a13146289e9aabc1bd39d7e67314b17c4bea18a42c25827a540b5ddc42a766'
PACK='6499246edbf92071fc93aa65c6b5a11544efbb12f47080e4cb87766afb813771'
EDGE='0efc900c0948e9e8aa934d17b73fc20bf7307a75cb3a809af7b1272638454a8d'
I06='813a191ec01d85e455c76e33bf742c09ace86b920aae26ca99b6d515fe7fa673'
def need(b,msg):
    if not b:raise ValueError(msg)
def assess(v,root,rows,head,kind):
    edges=[];stats=v.observe(root,rows,head,edges.append)
    rid=H(J(root));run=root['identity']['run'];objects={};events={};counts=collections.Counter();refs={};versions={}
    def ref(row,e):return [run,rid,row['index'],H(J(row)+b'\n'),e['ordinal']]
    for slot,(epoch,status,cells) in enumerate(v.unpack(root)):
        if status:objects[slot,epoch]=dict(handle=[slot,epoch],origin='ROOT_RESIDENT',initial_holes=cells.count(3),owner=None,alloc=None,first_fill={},seal=None,fetch=None,release=None)
    for row in rows:
        for e in row['events']:
            r=ref(row,e);op=e['op'];tag=f"u:{row['index']}:{e['ordinal']}";events[tag]=(e,r);counts[op]+=1
            if op=='ALLOC':
                h=tuple(e['to']);need(h not in objects,'duplicate allocation');objects[h]=dict(handle=list(h),origin='EMPTY_ALLOC',initial_holes=92,owner=e['actor'],alloc=r,first_fill={},seal=None,fetch=None,release=None)
            elif op=='WRITE':
                q=objects[tuple(e['to'])];k=str(e['cell'])
                if e['old']==3 and k not in q['first_fill']:q['first_fill'][k]=dict(ref=r,version=tag,owner_write=e['from']==q['owner'])
            elif op=='SEAL':
                q=objects[tuple(e['to'])];need(q['seal'] is None,'duplicate seal');q['seal']=dict(ref=r,after=row['after'],owner_seal=e['actor']==q['owner'])
            elif op=='FETCH':
                q=objects[tuple(e['actor'])];counts['FETCH_'+e['name']+'_'+e['result']]+=1
                if q['seal'] and q['fetch'] is None:q['fetch']=r
            elif op in ('AGE','RELEASE'):objects[tuple(e['to'])]['release']=r
    for x in edges:
        need(x['id'] not in refs,'duplicate material identity');refs[x['id']]=x
        if x['kind'] in ('ROOT','ALLOC') or x['kind'].endswith('_COMMIT'):
            versions[tuple(x['handle']),str(x['cell'])]=dict(write=x['id'],change=x['id'] if x.get('changed',True) else x['change'],value=x['value'])
    complete=[]
    for h,q in objects.items():
        q['owner_first_fill_count']=sum(x['owner_write'] for x in q['first_fill'].values());q['last_versions']={k:r for (a,k),r in versions.items() if a==h}
        q['complete_empty_production']=bool(q['origin']=='EMPTY_ALLOC' and q['owner_first_fill_count']==92 and q['seal'] and q['seal']['owner_seal'] and q['fetch'])
        if q['complete_empty_production']:complete.append(h)
    consumers=[]
    for x in edges:
        if x['kind']!='GATE_COMMIT':continue
        uses=[y['id'] for y in edges if y['kind'] in ('FETCH','READ','LOAD','GATE_READ') and y['source']==x['id']]
        replaces=[y['id'] for y in edges if y['kind'].endswith('_COMMIT') and y['source']==x['id']]
        consumers.append(dict(version=x['id'],ref=events[x['id']][1],handle=x['handle'],cell=x['cell'],old=x['old'],value=x['value'],observed_material_reads=uses,replaced_by=replaces,scope='MATERIAL_ONLY'))
    end=v.unpack(rows[-1]['state'])
    for q in objects.values():
        slot,ep=q['handle'];e,s,m=end[slot];q['terminal_status']=s if e==ep else None;q['terminal_holes']=m.count(3) if e==ep else None
    return dict(run=run,root=rid,kind=kind,units=len(rows),material_sha256=H(b''.join(J(e)+b'\n' for e in edges)),counts=dict(counts),objects=list(objects.values()),gate_versions=consumers,complete_empty_production=len(complete),natural_production=len(complete) if kind=='NATURAL_PREFIX' else 0,function='OPEN',recursive='OPEN',strict_expansions_certified=0,control_resource_coverage='OPEN')
def main(m5,pkg,design,i06,out):
    need(H(m5.read_bytes())==M5 and H((design/'d04_version_edges.py').read_bytes())==EDGE and H(i06.read_bytes())==I06,'source identity');prior=json.loads(i06.read_bytes())
    sys.path.insert(0,str(design));import d04_version_edges as v
    pack=gzip.decompress((pkg/'delta/integrated/packs/group-08.pack.gz').read_bytes());need(H(pack)==PACK and pack[:8]==b'ASMPACK1','pack identity');n=struct.unpack('>Q',pack[8:16])[0];data={};off=0
    for name,pos,size,h in json.loads(pack[16:16+n])['rows']:
        b=pack[16+n+pos:16+n+pos+size];need(pos==off and len(b)==size and H(b)==h and name not in data,'pack member');data[name]=b;off+=size
    need(16+n+off==len(pack),'pack size')
    with zipfile.ZipFile(m5) as z:
        root=json.loads(z.read('run/integrated/writer/root'));rows=[json.loads(z.read(f'run/plain/{i:012d}.unit')) for i in range(1,2177)];rows.extend(json.loads(b) for lo in range(2177,2449,17) for b in gzip.decompress(data[f'segments/{lo:012d}-{lo+16:012d}.jsonl.gz']).splitlines());actual=assess(v,root,rows,prior['head'],'NATURAL_PREFIX');need(actual['material_sha256']==prior['artifacts']['material_versions.jsonl']['sha256'],'I06 material identity')
        cases=[];meta=json.loads(z.read('design/verified_d04_word_journal.json'));a=[json.loads(x) for x in gzip.decompress(z.read('design/d04_word_arms.jsonl.gz')).splitlines()]
        for i,x in enumerate(a):cases.append(assess(v,x['root'],x['packets'],meta['arms'][i]['head'],'PREFILLED_FIXTURE'))
        need(all(x['natural_production']==0 and x['complete_empty_production']==0 for x in cases),'prefilled not natural')
        import copy
        bad=copy.deepcopy(a[0]['packets']);e=next(r for r in bad if any(e['op']=='SEAL' for e in r['events']));e['events']=[x for x in e['events'] if x['op']!='SEAL']
        try:assess(v,a[0]['root'],bad,meta['arms'][0]['head'],'PREFILLED_FIXTURE')
        except ValueError:pass
        else:raise ValueError('missing seal accepted')
    need(not out.exists(),'output exists');out.write_bytes((json.dumps(dict(actual=actual,fixtures=cases,missing_seal_rejected=True,new_advances=0,new_authority_transactions=0,new_reference=0),sort_keys=True,indent=2)+'\n').encode())
if __name__=='__main__':main(*(Path(x).resolve() for x in sys.argv[1:]))
