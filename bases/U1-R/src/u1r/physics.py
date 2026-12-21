"""Fixed inherited external-input, age and material-generation laws; no relation scheduler."""
from hashlib import sha1
from pathlib import Path
import json
from .state import ABSENT, TTL, S, M, BORN, CHILD, PARENT, E, FAULT, valid_token, patch, resolve, handle, free

ROOT=Path(__file__).resolve().parents[4]
MICRO=ROOT/'artifacts/D09_I08_ORIGIN144/unified/candidate/D04_MICROPROGRAM_CONTRACT.json'
_raw=MICRO.read_bytes()
if sha1(b'blob '+str(len(_raw)).encode()+b'\0'+_raw).hexdigest()!='5776cf95941466cc0756a1f049eb2acc02afcfea':raise ValueError('fixed input microprogram identity')
_program=json.loads(_raw)['input_program']['allocated']
if len(_program)!=1283:raise ValueError('fixed input microprogram length')
# Decode immutable operands once instead of inspecting dictionaries on every operation.
PROGRAM=tuple((op['op'],op.get('dst'),tuple((isinstance(x,dict),x['word'] if isinstance(x,dict) else x) for x in op['args'])) for op in _program)
del _program,_raw

# Direct execution of the existing D04 SHA48 arithmetic ROM. The fixed
# repository original is authoritative, not a second cryptographic program.
SHA_MICRO=ROOT/'design/D04_SHA48_MICROPROGRAM.json'
_sha_raw=SHA_MICRO.read_bytes()
if sha1(b'blob '+str(len(_sha_raw)).encode()+b'\0'+_sha_raw).hexdigest()!='a3bce08ebba43032018ed4b8e6aaf4c294d349bc':
    raise ValueError('fixed SHA48 microprogram identity')
_sha_doc=json.loads(_sha_raw)
SHA_PROGRAM=tuple(map(tuple,_sha_doc['operations']))
SHA_OPS=len(SHA_PROGRAM)
if SHA_OPS!=3889 or _sha_doc['charged_arithmetic_operations']!=SHA_OPS or _sha_doc['gate_cap']!=6144:
    raise ValueError('fixed SHA48 microprogram envelope')
del _sha_doc,_sha_raw

def sha48(cells):
    """Literal D04 arithmetic: 48 trits, 16+8 banks, 12 work words."""
    if len(cells)!=48 or any(type(v) is not int or v not in (0,1,2) for v in cells):
        raise ValueError('SHA48 material domain')
    banks={'X':cells,'R':[None]*16,'S':[None]*8};T=[None]*12;mask=0xffffffff
    for op,d,a,*tail in SHA_PROGRAM:
        b=tail[0] if tail else None
        if op=='LD':v=banks[a][b]
        elif op=='ST':banks[d][a]=T[b];continue
        elif op=='IMM':v=a
        else:
            u=T[a]
            if op=='ROTR':v=((u>>b)|(u<<(32-b)))&mask
            elif op=='SHR':v=u>>b
            elif op=='SHL':v=(u<<b)&mask
            elif op=='NOT':v=(~u)&mask
            elif op=='MODI':v=u%b
            elif op=='MULI':v=u*b
            elif op=='ADD':v=(u+T[b])&mask
            elif op=='XOR':v=u^T[b]
            elif op=='OR':v=u|T[b]
            elif op=='AND':v=u&T[b]
            else:raise ValueError('unknown SHA48 instruction')
        if type(v) is not int or not 0<=v<=mask:raise ValueError('SHA48 uninitialized or out-of-range word')
        T[d]=v
    return b''.join(v.to_bytes(4,'big') for v in banks['S']),tuple(T[:3])

def widened(cells,token):
    if not valid_token(token):raise ValueError('Unicode scalar/ABSENT')
    if type(cells) not in (tuple,list) or len(cells)!=48 or any(type(x) is not int or x not in (0,1,2) for x in cells):raise ValueError('input material')
    if token==ABSENT:return tuple(cells)
    a={'old':[0]*48,'snap':[0]*42,'new':[0]*48,'content':list(cells)};reg=[0]*16
    for k,d,args in PROGRAM:
        v=[reg[x] if isreg else x for isreg,x in args]
        if k=='STORE':a[v[0]][v[1]]=v[2];continue
        if k=='LOAD':z=token if v[0]=='input_scalar' else a[v[0]][v[1]]
        elif k=='EQ':z=int(v[0]==v[1])
        elif k=='LT':z=int(v[0]<v[1])
        elif k=='SELECT':z=v[1] if v[0] else v[2]
        elif k=='ADD':z=v[0]+v[1]
        elif k=='SUB':z=v[0]-v[1]
        elif k=='MUL':z=v[0]*v[1]
        elif k=='DIV':z=v[0]//v[1]
        elif k=='MOD':z=v[0]%v[1]
        elif k in ('AND','BAND'):z=v[0]&v[1]
        elif k=='OR':z=v[0]|v[1]
        elif k=='SHL':z=v[0]<<v[1]
        elif k=='SHR':z=v[0]>>v[1]
        else:raise ValueError(k)
        reg[d]=z&((1<<64)-1)
    if not all(x in (0,1,2) for x in a['new']):raise ValueError('invalid input output')
    return tuple(a['new'])

def input_one(rows,j,token,active):
    if j not in active or token==ABSENT:return rows
    r=rows[j];n=widened(r[M:M+48],token)
    return patch(rows,{(j,M+i):x for i,x in enumerate(n)})

def age_one(rows,j,t,occupied):
    r=rows[j]
    if j not in occupied or not r[S] or t-r[BORN]<TTL:return rows,()
    k=resolve(rows,r[CHILD]);kill=[j]
    if k is not None and rows[k][S]==1 and rows[k][PARENT]==handle(j,r[E]):kill.append(k)
    a=list(rows)
    for k in kill:a[k]=free(a[k][E])
    return tuple(a),tuple(kill)

def gate_one(rows,j,active):
    if j not in active or rows[j][S] not in (2,3):return rows,None
    _digest,(trigger,k,v)=sha48(rows[j][M:M+48])
    if trigger:return rows,None
    r=rows[j];w={(j,M+k):v}
    if r[S]==3 and k>=48 and r[M+k]!=v:w[(j,S)]=2;w[(j,FAULT)]=0
    return patch(rows,w),[j,k,r[M+k],v]
