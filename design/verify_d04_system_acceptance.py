"""Read-only integrated design checks; no engine import, no machine execution."""
import csv, hashlib, json, re, sys
from pathlib import Path
from collections import Counter
H=lambda b:hashlib.sha256(b).hexdigest()
J=lambda x:json.dumps(x,ensure_ascii=False,separators=(',',':')).encode()
def need(x,msg):
    if not x: raise ValueError(msg)
def main():
    D=Path(sys.argv[1])/'design'; E=Path(sys.argv[2]); read=lambda p:json.loads(p.read_bytes())
    r= (D/'D01_REQUIREMENTS.md').read_text(); p=read(D/'D02_PHYSICS_CONTRACT.json'); m=read(D/'D03_MATHEMATICS_CONTRACT.json'); a=read(D/'D04_ARCHITECTURE_CONTRACT.json'); w=read(D/'verified_d04_word.json'); o=read(D/'verified_d04_origin.json'); j=read(D/'verified_d04_word_journal.json'); v=read(E/'edges.json')
    ids={'R':{k:t for k,t in re.findall(r'^### (R\d+) (.*?)[（(]',r,re.M)},'P':{x['id']:x['name'] for x in p['rules']},'M':{x['id']:x['name'] for x in m['rules']},'A':{x['id']:x['name'] for x in a['decisions']},'Q':{k:s for k,s in a['legal_domain'].items()}}
    need([len(x) for x in ids.values()]==[17,12,10,18,6],'contract counts')
    links=[]
    for layer,rows,fields in [('P',p['rules'],[('requirements','R')]),('M',m['rules'],[('requirements','R'),('physical','P')]),('A',a['decisions'],[('requirements','R'),('physical','P'),('math','M')])]:
        for row in rows:
            for f,target in fields:
                for x in row[f]:
                    need(x in ids[target],'unknown cross-layer reference');links.append((row['id'],x))
    need(len(links)==len(set(links)),'duplicate link')
    need(all(set(ids[k])<=set(b for a,b in links) for k in ['R','P','M']),'uncovered layer')
    for f,h in w['sources'].items():need(H((D/f).read_bytes())==h,'source '+f)
    engine=H(J(w['sources']));need(engine==w['candidate']==o['engine']==j['engine'],'engine identity');need(H((D/'d04_word_journal.js').read_bytes())==j['format']==o['journal'],'journal identity')
    params=a['parameters'];slot=sum(f['bits'] for f in a['fields']);globalbits=sum(f['bits'] for f in a['global_fields']);need((slot,globalbits)==(387,2665),'bit layout');need(o['bits']==globalbits+3*slot,'root bits')
    need(params['input_scope']=='CLAMPED_FIXED_WORD_TAPE_WITH_ABSENT' and params['feedback']==params['rng']=='NONE','environment')
    op=a['op_table'];need(len(op)==9 and all(len(x)==9 for x in op),'decode');need(op[3]==['NEXT0','NEXT1','SET0','ZERO0','SET1','ZERO1','COPY10','COPY01','SWAP'],'pointer opcode family');need([x for x in op[2] if x.startswith('W child ')]==['W child p0 r0','W child p1 r1','W child p0 r1'],'child write routes')
    caps=[];bounds=[]
    for C in range(1,244):
        W=4096+16384*C;cap=2048+C*(9760+16*C);cost=60+C*(5999+12*C)
        need(cost<=cap<=W,'work');need(453+12*(C-1)<=1024+16*C,'ISA cap');caps.append(W-cap);bounds.append(W-cost)
    need(w['static']['longest']==[13,13,1424,142,3979,453,47] and w['static']['loop']==12 and min(bounds)==w['static']['slack'],'static bound identity')
    # Contract-level abstraction: every pointer update introduces at most one previously absent address.
    cases=Counter();novel=Counter()
    for x in range(92):
        for y in range(92):
            old={x,y}
            def check(kind,u,v):
                n=len({u,v}-old);need(0<=u<92 and 0<=v<92 and n<=1,'pointer expansion');cases[kind]+=1;novel[kind]=max(n,novel[kind])
            for kind,u,z in [('NEXT0',(x+1)%92,y),('NEXT1',x,(y+1)%92),('ZERO0',0,y),('ZERO1',x,0),('COPY10',y,y),('COPY01',x,x),('SWAP',y,x)]:check(kind,u,z)
            for z in range(92):check('SET0',z,y);check('SET1',x,z)
    minimum=92+(92-2)+1;need(minimum==183,'birth lower bound');ttl=a['lifetime']['ttl'];need(ttl==40000,'TTL')
    hist=list(csv.DictReader((D/'d04_origin_lineage.csv').open()));born={0:0};born.update({int(x['uid']):int(x['birth']) for x in hist if x['birth']})
    delays=[]
    for x in hist:
        u=int(x['uid']);pa=int(x['parent']);t=int(x['allocation']);b=born.get(u);latest=born[pa]+ttl-1-minimum
        delays.append(dict(uid=u,owner=pa,allocation=t,birth=b,delay=None if b is None else b-t,ownerSlackAtAllocation=latest-t))
    birthdelays=[x['delay'] for x in delays if x['delay'] is not None];need(len(birthdelays)==14,'historical births')
    # Consume the actual paired matrix; addresses and values are categorical, not scalar benefit scores.
    pair=list(csv.DictReader((D/'d04_consumption.csv').open()));end=[x for x in pair if x['tick']=='10'];need(len(end)==3,'pair endpoints')
    pairs=[]
    for x in end:
        q=lambda arm:[int(x[f'new0{arm}']),int(x[f'new1{arm}'])];pairs.append(dict(arms=[int(x['armA']),int(x['armB'])],A=q('A'),B=q('B'),same=q('A')==q('B')))
    need([x['same'] for x in pairs]==[False,True,True],'joint negative')
    need(v['units']==2203 and v['edges']==64284 and v['totals']['sealed']==4 and v['totals'].get('complete_allocation_seal',0)==0,'version evidence')
    matrix=[]
    for k,names in ids.items():
        for ident,name in names.items():matrix.append(dict(id=ident,name=name,downstream=sorted(x for x,y in links if y==ident),upstream=sorted(y for x,y in links if x==ident)))
    result=dict(identities=dict(engine=engine,journal=j['format'],sourceFiles=len(w['sources'])),contractRows=len(matrix),links=len(links),layers={k:len(x) for k,x in ids.items()},bits=dict(slot=slot,globalBits=globalbits,C3=o['bits']),capacityCases=243,minEnvelopeMargin=min(caps),minWordMargin=min(bounds),pointerCases=dict(cases),maxNewAddresses=dict(novel),pointerTotal=sum(cases.values()),birthBound=dict(writes=92,newPointerAddresses=90,seal=1,afterAllocation=minimum,latestFounderAllocation=ttl-1-minimum,latestSeal=ttl-1),history=dict(births=len(birthdelays),minDelay=min(birthdelays),maxDelay=max(birthdelays),rows=delays),pairs=pairs,versionRecords=v['edges'],completeAutonomousSeals=0,newMachineUnits=0)
    print(json.dumps(result,ensure_ascii=False,indent=2));(E/'contract_index.json').write_bytes(J(matrix)+b'\n')
if __name__=='__main__':main()
