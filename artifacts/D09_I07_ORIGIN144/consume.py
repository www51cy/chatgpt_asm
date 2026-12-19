"""I07 targeted GATE version access census: original units, sidecars and I06 certified identities. Read only."""
import base64,collections,csv,gzip,hashlib,json,struct,sys,zipfile
from pathlib import Path
H=lambda b:hashlib.sha256(b).hexdigest()
J=lambda x:json.dumps(x,ensure_ascii=False,separators=(',',':')).encode()
ROOT='a13d7ab292472a052714c68fcac44728dc0649da00778eabc036463579219636'
M5='e8a13146289e9aabc1bd39d7e67314b17c4bea18a42c25827a540b5ddc42a766'
PACK='6499246edbf92071fc93aa65c6b5a11544efbb12f47080e4cb87766afb813771'
PINS={'micro_certification.jsonl.gz':'44ec8a0c5785a554346124313aa59162fc12d6da5e4e5dacb0ff073d73df63e4','dependency_coverage.csv':'edc58a2097ba10d22977e4d454e50e62d2398c2bfdd07e926d2efb24bc7b63de','key_unit_dependencies.jsonl.gz':'dbdfc35a23b4a3a014db88c16bac366115263c3014c9a425ec27710db7aa1ff9','alloc_fetch_outcomes.jsonl.gz':'6db49ca75ae81b5c5e612ba25c04e388a636c49d336055c4f74d2cc0d78ed48f'}
def need(ok,msg):
    if not ok:raise ValueError(msg)
def val(state,k):
    x=int.from_bytes(base64.b64decode(state['state'],validate=True),'little');need((x>>2665)&0xffffffff==1,'slot epoch');return (x>>(2699+2*k))&3
def main(m5,pkg,sem):
    need(H(m5.read_bytes())==M5,'M5 identity')
    for n,h in PINS.items():need(H((sem/n).read_bytes())==h,n)
    cert=[json.loads(l) for l in gzip.open(sem/'micro_certification.jsonl.gz','rb')];cov=list(csv.DictReader((sem/'dependency_coverage.csv').open()))
    need(len(cert)==len(cov)==2448,'coverage count');need(all(int(c['index'])==x['index']==i and c['unit_sha256']==x['unit_sha256'] and c['sidecar_sha256']==x['sidecar_sha256'] and x['status']=='CERTIFIED' for i,(c,x) in enumerate(zip(cov,cert),1)),'coverage identity')
    flags=collections.Counter();[flags.update(json.loads(c['open_flags'])) for c in cov]
    # The two actual GATE_COMMIT records must be unique; bind their step and exact original sidecar access.
    births={};oldreads=[];keycount=collections.Counter();keysha={};keybytes=collections.Counter()
    with gzip.open(sem/'key_unit_dependencies.jsonl.gz','rb') as f:
        for line in f:
            r=json.loads(line);i=r['i'];x=cert[i-1];need(r['us']==x['unit_sha256'] and r['sa']==x['sidecar_sha256'] and r['root']==ROOT,'key binding');keycount[i]+=1;keybytes[i]+=len(line);keysha.setdefault(i,hashlib.sha256()).update(line)
            for a in r['atoms']:
                for b in a.get('bnd',[]):
                    if b['k']=='GATE_COMMIT' and b['r']=='material_write':
                        need(b['id'] not in births,'duplicate gate commit');births[b['id']]={'index':i,'step':r['s'],'witness':r['w'],'endpoint':a['e'],'cell':b['c'],'target':a['t'],'source':a['s'],'flags':a.get('ov',[]),'unit':r['us'],'sidecar':r['sa']}
                    if b['k']=='INPUT_COMMIT' and b['r']=='old_read' and a.get('s') and a['s'][1] in ('u:538:0','u:2102:0'):
                        oldreads.append({'index':i,'step':r['s'],'witness':r['w'],'source':a['s'],'endpoint':a['e'],'binding':b['id'],'flags':a.get('ov',[])})
    for i,n in keycount.items():need(n==int(cov[i-1]['records']) and keybytes[i]==int(cov[i-1]['segment_bytes']) and keysha[i].hexdigest()==cov[i-1]['segment_sha256'],'key segment')
    need(set(births)=={'u:538:0','u:2102:0'},'actual commits')
    pack=gzip.decompress((pkg/'delta/integrated/packs/group-08.pack.gz').read_bytes());need(H(pack)==PACK and pack[:8]==b'ASMPACK1','pack');n=struct.unpack('>Q',pack[8:16])[0];data={};off=0
    for name,pos,size,h in json.loads(pack[16:16+n])['rows']:
        b=pack[16+n+pos:16+n+pos+size];need(pos==off and len(b)==size and H(b)==h and name not in data,'member');data[name]=b;off+=size
    need(off+16+n==len(pack),'pack length')
    outcomes=[json.loads(l) for l in gzip.open(sem/'alloc_fetch_outcomes.jsonl.gz','rb')];events=[];stats={k:{'birth':b,'value':None,'active':False,'end':None,'reads':[],'same_value_writes':[],'changed_writes':[]} for k,b in births.items()};counts=collections.Counter();prev=ROOT
    with zipfile.ZipFile(m5) as z:
        root=json.loads(z.read('run/integrated/writer/root'));need(H(J(root))==ROOT,'root');before=root
        tail={json.loads(l)['index']:l+b'\n' for lo in range(2177,2449,17) for l in gzip.decompress(data[f'segments/{lo:012d}-{lo+16:012d}.jsonl.gz']).splitlines()}
        for i in range(1,2449):
            raw=z.read(f'run/plain/{i:012d}.unit') if i<=2176 else tail[i];ob=z.read(f'run/integrated/writer/obs/{i:012d}.unit') if i<=2176 else data[f'obs/{i:012d}.unit'];x=json.loads(raw);o=json.loads(ob);c=cert[i-1];need(H(raw)==c['unit_sha256'] and H(ob)==c['sidecar_sha256'] and x['index']==o['index']==i and x['before']==prev and H(J(x['state']))==x['after'],'original chain');need(o['unit']==H(raw) and o['root']==ROOT and o['before']==x['before'] and o['after']==x['after'],'sidecar identity');prev=x['after'];counts.update(e['op'] for e in x['events']);
            for e in x['events']:
                if e['op'] in ('FETCH','ALLOC'):events.append((i,e['ordinal'],e['op'],e.get('result')))
            vals={k:val(before,b['cell']) for k,b in births.items()}
            for si,s in enumerate(o['steps']):
                for ai,a in enumerate(s[3]):
                    tag=a[0]
                    if tag in ('r','w'):q=64*int(a[1]);length=64;v=int(a[2])
                    elif tag in ('ld','fix','put'):q=int(a[1]);length=int(a[2]);v=int(a[3])
                    elif tag=='bit':q=int(a[1]);length=1;v=int(a[2]) if len(a)>2 else 0
                    else:continue
                    for k,b in births.items():
                        pos=2699+2*b['cell'];lo=max(q,pos);hi=min(q+length,pos+2)
                        if lo>=hi:continue
                        mask=((1<<(hi-lo))-1)<<(lo-pos);bits=((v>>(lo-q))<<(lo-pos))&mask;old=vals[k];new=(old&~mask)|bits;st=stats[k];witness={'index':i,'step':si,'access':ai,'tag':tag,'start':q,'length':length,'before':old,'after':new}
                        if tag in ('r','ld'):
                            need(old==new,'port value');
                            if st['active']:st['reads'].append(witness)
                        else:
                            vals[k]=new
                            if st['active']:
                                st['same_value_writes' if old==new else 'changed_writes'].append(witness)
                                if old!=new:st['end']=witness;st['active']=False
                            if i==b['index'] and si==b['step'] and tag=='put' and new==1 and old==0:
                                need(not st.get('start'),'duplicate birth');need(x['events'][0]['op']=='GATE' and [b['cell'],0,1] in x['events'][0]['changes'],'gate event');need(ai+1 in b['witness'],'raw witness');st['start']=witness;st['active']=True
            for k,b in births.items():need(vals[k]==val(x['state'],b['cell']),'endpoint projection');stats[k]['value']=vals[k]
            before=x['state']
    need(all(s.get('start') for s in stats.values()),'missing start');need(events==[(e['index'],e['ordinal'],e['op'],e.get('result')) for e in outcomes],'outcome completeness');need(len(oldreads)==1 and oldreads[0]['index']==2113,'old read binding');need(any(r['index']==2113 and r['step']==oldreads[0]['step'] for r in stats['u:2102:0']['reads']),'old read port')
    need(counts=={'INPUT':144,'GATE':144,'FETCH':144,'ALLOC':1},'production census must be re-evaluated on different events')
    need(sum(e[2]=='FETCH' and e[3]=='advance' for e in events)==1 and sum(e[2]=='FETCH' and e[3]=='refuse' for e in events)==143,'fetch outcomes')
    return {'source_commit':'3dd72c90a934365ea5d42431b1ebfcac9468ac94','units':len(cert),'key_records':sum(keycount.values()),'key_segments':len(keycount),'coverage_flags':dict(flags),'raw_events':dict(counts),'alloc_fetch_outcomes':len(events),'gate_change_lifetimes':stats,'input_old_read_bindings':oldreads,'complete_natural_production':0,'role_certificates':'OPEN_NO_CERTIFIED_PRODUCTION_OR_MATCHED_ARMS','strict_expansions_certified':0,'recursive':'OPEN','scope':'explicit material-overlapping read/write ports; change lifetime not latest write identity; not proof of causal contribution','new_advances':0,'new_authority_transactions':0,'new_reference':0}
if __name__=='__main__':print(json.dumps(main(*(Path(a).resolve() for a in sys.argv[1:])),sort_keys=True,indent=2))
