"""Fixed inherited external-input, age and material-generation laws; no relation scheduler."""
from hashlib import sha256,sha1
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
    d=sha256(bytes(rows[j][M:M+48])).digest()
    if int.from_bytes(d[0:8],'big')%27:return rows,None
    k=int.from_bytes(d[8:16],'big')%92;v=int.from_bytes(d[16:24],'big')%3
    r=rows[j];w={(j,M+k):v}
    if r[S]==3 and k>=48 and r[M+k]!=v:w[(j,S)]=2;w[(j,FAULT)]=0
    return patch(rows,w),[j,k,r[M+k],v]
