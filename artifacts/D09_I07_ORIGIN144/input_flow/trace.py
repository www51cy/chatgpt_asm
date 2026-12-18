"""Trace only recorded ports, fixed D04 input and four GATE staging slices. No worker."""
import json,csv,hashlib,gzip,struct,sys,zipfile,collections
from pathlib import Path
H=lambda b:hashlib.sha256(b).hexdigest()
def ck(v,msg):
    if not v:raise ValueError(str(msg))
def pin(b,h):
    ck(H(b)==h,h);return b
def ports(s):return [a for a in s[3] if a[0] not in ('rd','wr','next')]
def alu(op,x,y,z=0):
    return {'ADD':lambda:x+y,'SUB':lambda:x-y,'MUL':lambda:x*y,'DIV':lambda:x//y,'MOD':lambda:x%y,
            'EQ':lambda:int(x==y),'LT':lambda:int(x<y),'SELECT':lambda:y if x else z,
            'AND':lambda:x&y,'BAND':lambda:x&y,'OR':lambda:x|y,'SHL':lambda:x<<y,'SHR':lambda:x>>y}[op]()
def trace(steps,p,event,u):
    reg={};mem={};edges={};detail={};base={'content':2699,'snap':96,'new':180,'old':0}
    active=set();cuts=[]; operands={}
    for si,ins in enumerate(p,7):
        op=ins['op'];args=ins['args'];r=ports(steps[si]);expect=[];parents=[];addr=[]
        def read(x):
            if isinstance(x,int):return x
            k=x['word'];v,t=reg[k];expect.append(['r',5+k,str(v)]);parents.append(t);return v
        sources=[reg[a['word']][1] if isinstance(a,dict) else None for a in args]
        if op=='STORE':
            space,k,arg=args;v=read(arg);pos=base[space]+2*k
            expect.append(['fix',pos,2,str(v)]);mem[pos]=(v,si)
        else:
            if op=='LOAD':
                space,k=args
                if space=='input_scalar':v=event['scalar'];expect.append(['ld',2115,21,str(v)])
                else:
                    k=read(k);addr=parents;parents=[];pos=base[space]+2*k
                    if space=='content':
                        expect.append(['base','2665']);v=event['cells'][k][1]
                    else:v,t=mem[pos];parents.append(t)
                    expect.append(['ld',pos,2,str(v)])
            else:
                vals=[read(a) for a in args];v=alu(op,*vals)
                if op=='SELECT':
                    parents=[reg[x['word']][1] for x in [args[0],args[1 if vals[0] else 2]] if isinstance(x,dict)]
            dst=ins['dst'];reg[dst]=(v,si);expect.append(['w',5+dst,str(v)])
        ck(r==expect and steps[si][0]==si+39,(u,si,r,expect))
        ck(u!=2113 or not any(t in active for t in addr),("address",u,si))
        live=any(t in active for t in parents+addr)
        if op=='LOAD' and space=='content' and k==33:live=True
        if op not in ('LOAD','STORE'):
            operands[si]=[vals,sources]
            if live and op in ('AND','BAND','MUL') and any(vv==0 and t not in active for vv,t in zip(vals,sources)):
                cuts.append([si,op,vals,sources]);live=False
        if live:active.add(si)
        edges[si]=sorted(set(parents+addr));detail[si]=[op,v,edges[si],addr]
    reach={};out=[]
    for si in edges:
        reach[si]=set().union(*(reach[t] for t in edges[si]))
        if p[si-7]['op']=='LOAD' and p[si-7]['args'][0]=='content':reach[si].add(p[si-7]['args'][1])
    for k in range(48):
        v,t=mem[180+2*k];a=1290+2*k
        ck(ports(steps[a])==[['ld',180+2*k,2,str(v)],['w',27,str(v)]] and ports(steps[a+1])==[['base','2665'],['r',27,str(v)],['put',str(2699+2*k),2,str(v)]] and event['cells'][k][2]==v,(u,k))
        out.append([k,v,t,sorted(reach[t])])
    if u==2113:
        ck(not active.intersection({896,1032,1033,1036,1050,1053,1054}),'independent coefficients')
        ck([t for t in edges if 121 in edges[t]]==[900,1030],'scratch')
    paths={}
    for k,v,t,deps in out:
        if 33 not in deps:continue
        chain=[t]
        while edges[t]:
            t=next(j for j in edges[t] if 33 in reach[j]);chain.append(t)
        ck(t==120,'source');paths[k]=list(reversed(chain))
    return out,paths,detail,[k for k,v,t,deps in out if t in active],cuts,operands
def main(m5,pkg,mat,cov,prev):
    pin(m5.read_bytes(),'e8a13146289e9aabc1bd39d7e67314b17c4bea18a42c25827a540b5ddc42a766')
    b=pin(gzip.decompress((pkg/'delta/integrated/packs/group-08.pack.gz').read_bytes()),'6499246edbf92071fc93aa65c6b5a11544efbb12f47080e4cb87766afb813771')
    n=struct.unpack('>Q',b[8:16])[0];tail={k:b[16+n+i:16+n+i+l] for k,i,l,h in json.loads(b[16:16+n])['rows'] if k.startswith('obs/')}
    z=zipfile.ZipFile(m5)
    p=json.loads(pin(z.read('design/D04_MICROPROGRAM_CONTRACT.json'),'10c07c4bf98bc32165f97db5b9d0e94d84ef0ee5fcda4a402f4812da34a12d4d'))['input_program']['allocated']
    coverage=list(csv.DictReader(pin(cov.read_bytes(),'edc58a2097ba10d22977e4d454e50e62d2398c2bfdd07e926d2efb24bc7b63de').decode().splitlines()))
    def steps(u):
        k=f'obs/{u:012d}.unit';raw=tail[k] if u>2176 else z.read('run/integrated/writer/'+k)
        o=json.loads(pin(raw,coverage[u-1]['sidecar_sha256']));ck(o['index']==u and o['unit']==coverage[u-1]['unit_sha256'],'identity');return o['steps']
    ev={}
    for r in map(json.loads,pin((mat/'events.jsonl').read_bytes(),'afe76930f463910ab6977c6bd8f854c17e1262e9da1d06865d3ba552773e2f11').splitlines()):
        if r['event']['op'] in ('INPUT','GATE'):
            u=r['index'];ck(r['unit']==coverage[u-1]['unit_sha256'],'event');ev[u]=r['event']
    matrix={int(r['index']):r for r in csv.DictReader(pin((mat/'matrix92.csv').read_bytes(),'4eca92d804d90a17f8442b37febc8e53dfa46b0e4011670ce8cf7475a445a569').decode().splitlines()) if r['slot']=='0'}
    versions={r['id']:r for r in map(json.loads,pin((mat/'material_versions.jsonl').read_bytes(),'e39dbb29b85b10b119a56397e5fce56168b1409612b55dc32b876923a8fe7e54').splitlines())}
    prior=json.loads(pin((prev/'result.json').read_bytes(),'d8872dbf3655b65bab17a172c2eacb3916b10b44d10de5d9fbcd6cb7e1c2a1aa'))
    reads=[x for x in prior['focus'] if x[2]=='BLOCK_READ'];ck(len(reads)==4,'prior')
    report={};summary=[];patterns=collections.Counter()
    for u,e in ev.items():
        if e['op']!='INPUT':continue
        out,paths,detail,live,cuts,operands=trace(steps(u),p,e,u)
        gate=steps(u+6)
        observed=[(a[1],int(a[3])) for s in gate for a in ports(s) if a[0]=='ld' and a[2]==2 and 2699<=a[1]<2795]
        ck(observed==[(2699+2*k,v) for k,_,v in e['cells']],'gate ports')
        for k,before,after in e['cells']:
            ck([int(matrix[i]['cell'+str(k)]) for i in (u-1,u)]==[before,after],'matrix')
            ck(ev[u+6]['inputs'][k]==[0,k,after] and versions[f'u:{u+6}:0:read:{k}']['source']==f'u:{u}:0:{k}','handover')
        patterns[tuple(paths)]+=1
        summary.append([u,H(json.dumps(out).encode()),list(paths),live])
        if u==2113:
            ck(live==[33] and cuts==[[901,'MUL',[0,1],[896,900]]],'zero cut')
            ck([i for i in detail if 121 in detail[i][2]]==[900,1030],'old33 uses')
            ck(versions['u:2113:0:33']['source']=='u:2102:0' and e['cells'][33]==[33,1,0],'input old')
            ck(ports(steps(2119)[99])[1]==['ld',2765,2,'0'],'gate read')
            ck([detail[j][1] for j in [1030,1032,1033,1036,1039,1040,1043,1046,1050,1052,1054,1057]]==[1,1,0,2,0,0,0,1,2,3,0,0],'terms')
            x=detail[1030][1];coeff=detail[1050][1];delta=detail[1036][1]
            ck((1+coeff)%3==0 and detail[1046][1]==x%3 and detail[1057][1]==delta*int(x%3==0),'algebra')
            report.update(cuts=cuts,after_zero_cut=live,terms={j:[detail[j],operands.get(j)] for j in [896,900,901,*range(1029,1059)]})
            report.update(paths=paths,outputs=out,details={j:detail[j] for j in sorted({s for path in paths.values() for s in path})})
    ck(len(summary)==144,'inputs')
    stage=[]
    for u,cell,role,src,_,writer,coord in reads:
        st=steps(u);at=ev[u]['attempt'];target=at['cell']
        ck(target!=49 and coord[1]==3903 and int(matrix[u]['cell49'])==int(matrix[u-1]['cell49'])==1,'block')
        ck(['ld',1536+34+2*target,2,str(at['old'])] in ports(st[3915]),'comparison target')
        # Bit 132 of the slot maps to scratch bit 1668. Only semantic field ports count.
        ws=[]
        for j,s in enumerate(st[3903:],3903):
            for a in ports(s):
                if a[0] in ('fix','put','ld','bit'):
                    q=int(a[1]);w=1 if a[0]=='bit' else int(a[2])
                    for bit in (1668,2797):
                        if q<=bit<q+w:
                            ck(q+w>=bit+2 and w==64,'partial')
                            ws.append([j,a[0],q,w,int(a[3])])
        word=ws[0][4];ck((word>>4)&3==1,'cell49')
        core=[[3903,'ld',2793,64,word],[3904,'fix',1664,64,word]]
        if u==2102:core.extend([[3925,'ld',1664,64,17],[3926,'put',2793,64,17]])
        ck(ws[:-1]==core and ws[-1][1:]==['fix',1664,64,0],(u,ws))
        stage.append(dict(unit=u,source=src,writer=writer,compared=target,access=ws))
    ck([x['unit'] for x in stage]==[1082,1728,2102,2425],'stages')
    # Corrupt copies of recorded receipts only, never a machine state.
    rejects=[]
    for j in [120,901,1057,1357]:
        st=steps(2113);a=next(x for x in st[j][3] if x[0] in ('w','put'));a[-1]=str(int(a[-1])^1)
        try:trace(st,p,ev[2113],2113)
        except ValueError as err:
            ck(str(err).startswith('(2113, '+str(j)+',') or (j==1357 and str(err)=='(2113, 33)'),'wrong rejection')
            rejects.append(j)
        else:raise ValueError('damaged receipt accepted')
    print(json.dumps(dict(commit='86ceef5b56687a7f58d90d3a29c188fdf85cc07c',stage49=stage,
        focus2113=report,read2119=[99,2765,2,0],counts=dict(inputs=len(summary),steps=len(p)*len(summary),
        latched=48*len(summary),handover=48*len(summary),paths_before=sum(len(x[2]) for x in summary),paths_after=sum(len(x[3]) for x in summary),zero_cut_reductions=sum(len(x[2])>len(x[3]) for x in summary)),
        negative=rejects,units=summary,new_units=0,new_transactions=0,new_reference=0),sort_keys=True,separators=(',',':')))
if __name__=='__main__':main(*map(Path,sys.argv[1:]))
