"""Exact structural equality of expression DAGs. No sampling or hash assumption."""
import json
from pathlib import Path
if not __debug__:raise RuntimeError('assertions required')
ops=json.loads(Path(__file__).with_name('D04_SHA48_MICROPROGRAM.json').read_bytes())['operations']
nodes={}
def term(op,*args):
    key=(op,*args)
    return nodes.setdefault(key,len(nodes))
def constant(x):return term('IMM',x)
def add(*args):
    r=args[0]
    for v in args[1:]:r=term('ADD',r,v)
    return r
def xor(a,b,c):return term('XOR',term('XOR',a,b),c)
def sigma(x,i,j,k,shift=False):
    return xor(term('ROTR',x,i),term('ROTR',x,j),term('SHR' if shift else 'ROTR',x,k))
def frac(p,n):
    # exact floor of 2^32 times the fractional part of p^(1/n)
    low,high=0,p<<32
    while high-low>1:
        m=(high+low)//2
        if m**n<=p<<(32*n):low=m
        else:high=m
    return constant(low%(1<<32))
primes=[p for p in range(2,312) if all(p%i for i in range(2,p))]
assert len(primes)==64
X=[term('byte',i) for i in range(48)]
banks={'X':dict(enumerate(X)),'S':{},'R':{}}
reg={}
for op,d,x,*y in ops:
    if op=='ST':banks[d][x]=reg[y[0]]
    elif op=='LD':reg[d]=banks[x][y[0]]
    elif op=='IMM':reg[d]=constant(x)
    elif op=='NOT':reg[d]=term(op,reg[x])
    elif op in ('ADD','OR','XOR','AND'):reg[d]=term(op,reg[x],reg[y[0]])
    else:
        assert op in ('MODI','MULI','ROTR','SHR','SHL')
        reg[d]=term(op,reg[x],y[0])
word=[]
for i in range(0,48,4):
    w=X[i]
    for v in X[i+1:i+4]:w=term('OR',term('SHL',w,8),v)
    word.append(w)
word.extend(map(constant,[1<<31,0,0,384]))
iv=[frac(p,2) for p in primes[:8]]
state=iv[:]
for i,p in enumerate(primes):
    if i>=16:word.append(add(sigma(word[i-15],7,18,3,True),word[i-16],word[i-7],sigma(word[i-2],17,19,10,True)))
    a,b,c,d,e,f,g,h=state
    ch=term('XOR',term('AND',e,f),term('AND',term('NOT',e),g))
    maj=xor(term('AND',a,b),term('AND',a,c),term('AND',b,c))
    t=add(sigma(e,6,11,25),ch,h,frac(p,3),word[i])
    state=[add(t,add(sigma(a,2,13,22),maj)),a,b,c,add(d,t),e,f,g]
out=[add(v,w) for v,w in zip(state,iv)]
assert out==[banks['S'][i] for i in range(8)]
for i,m in enumerate((27,92,3)):
    hi,lo=out[2*i:2*i+2]
    assert (m-1)*(2**32%m+1)<2**32
    assert reg[i]==term('MODI',add(term('MULI',term('MODI',hi,m),2**32%m),term('MODI',lo,m)),m)
print(json.dumps(dict(operations=len(ops),nodes=len(nodes),rounds=64,digest_words=8,residues=3,machine_units=0),indent=2))
