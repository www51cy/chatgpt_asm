"""I07 zero-advance preparation of matched ADMIT roots, NOT an experiment authorization."""
import gzip,hashlib,json,sqlite3,struct,subprocess,sys,tempfile,zipfile
from pathlib import Path
H=lambda b:hashlib.sha256(b).hexdigest()
J=lambda x:json.dumps(x,ensure_ascii=False,separators=(',',':')).encode()
M5='e8a13146289e9aabc1bd39d7e67314b17c4bea18a42c25827a540b5ddc42a766'
DB='b0570b4d68f911ec46cf58b32500d915a753278cf1cef3576a76dd7a17be5b69'
PACK='6499246edbf92071fc93aa65c6b5a11544efbb12f47080e4cb87766afb813771'
CONS='5bd533e32c727a99c821497aa74d6b7a11877da5ff0320075ceda71fc1831906'
ROOT='a13d7ab292472a052714c68fcac44728dc0649da00778eabc036463579219636'
def need(ok,msg):
    if not ok:raise ValueError(msg)
def main(m5,pkg,cons,js):
    need(H(m5.read_bytes())==M5 and H(cons.read_bytes())==CONS,'source identity')
    d=json.loads(cons.read_bytes());raw=lambda n:gzip.decompress((pkg/'delta'/(n+'.gz')).read_bytes());db=raw('integrated/authority/ledger.db');p=raw('integrated/packs/group-08.pack');need(H(db)==DB and H(p)==PACK and p[:8]==b'ASMPACK1','authority or pack')
    n=struct.unpack('>Q',p[8:16])[0];data={};off=0
    for name,pos,size,h in json.loads(p[16:16+n])['rows']:
        b=p[16+n+pos:16+n+pos+size];need(pos==off and len(b)==size and H(b)==h and name not in data,'pack member');data[name]=b;off+=size
    need(16+n+off==len(p),'pack size')
    with tempfile.TemporaryDirectory() as td,zipfile.ZipFile(m5) as z:
        t=Path(td);f=t/'ledger.db';f.write_bytes(db);c=sqlite3.connect(f.as_uri()+'?mode=ro&immutable=1',uri=True)
        need(c.execute('pragma integrity_check').fetchone()==('ok',) and c.execute('select u,a,rev from runs').fetchone()==(2448,2448,5040),'terminal authority')
        need(c.execute('select h from units where i=0').fetchone()==(ROOT,),'root authority')
        tail={json.loads(b)['index']:b+b'\n' for lo in range(2177,2449,17) for b in gzip.decompress(data[f'segments/{lo:012d}-{lo+16:012d}.jsonl.gz']).splitlines()}
        def unit(i):
            b=z.read(f'run/plain/{i:012d}.unit') if i<=2176 else tail[i];x=json.loads(b);h=H(b)
            need(x['index']==i and H(J(x['state']))==x['after'] and c.execute('select h,b,z from units where i=?',(i,)).fetchone()==(h,x['before'],x['after']),'unit identity');return x,h
        cases=[]
        for k,v in sorted(d['gate_change_lifetimes'].items()):
            cell=v['birth']['cell'];start=v['birth']['index'];birth,bh=unit(start);need(bh==v['birth']['unit'] and [cell,0,1] in birth['events'][0]['changes'],'birth')
            for w in v['reads']:
                i=w['index'];cut=((i-1)//17)*17;x,h=unit(cut);y,yh=unit(i);o=z.read(f'run/integrated/writer/obs/{i:012d}.unit') if i<=2176 else data[f'obs/{i:012d}.unit'];oh=H(o);ob=json.loads(o)
                need(c.execute('select h,unit from obs where i=?',(i,)).fetchone()==(oh,yh) and c.execute('select unit,side from issued where i=?',(i,)).fetchone()==(yh,oh),'read authority');a=ob['steps'][w['step']][3][w['access']];need(a[0]=='ld' and a[1]==w['start'] and a[2]==w['length'] and w['before']==w['after']==1,'raw read')
                bit=2699+2*cell;need(a[1]<=bit and bit+2<=a[1]+a[2] and (int(a[3])>>(bit-a[1]))&3==1,'actual read value')
                need(x['phase']=='FINISH' and i-cut<=17 and cut>=start,'ADMIT predecessor')
                cases.append(dict(version=k,cell=cell,formation_unit=start,source_root=ROOT,source_index=cut,source_unit=h,source_after=x['after'],source_state=x['state'],read_index=i,read_unit=yh,read_sidecar=oh,read_step=w['step'],read_access=w['access'],read_span=[w['start'],w['length']],absolute_tick=int(x['tick'])+1,observation_units=i-cut))
        need(len(cases)==5 and len({(x['version'],x['read_index']) for x in cases})==5,'complete candidate census');c.close()
        for name in z.namelist():
            if name.startswith('design/') and (name.endswith('.js') or name.endswith('.json') or name=='design/d04_origin_tape.le21.gz'):
                z.extract(name,t)
        result=subprocess.check_output(['node',str(js),str(t/'design')],input=J(cases));print(result.decode(),end='')
if __name__=='__main__':main(*(Path(x).resolve() for x in sys.argv[1:]))
