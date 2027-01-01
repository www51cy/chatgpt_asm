"""Finite trit material, fixed ordinary-material arithmetic relation semantics.

All addresses/operation words and inputs are trits. No caller-supplied writes.
A tick is a pure synchronous transition of the finite memory. For engineering
composition, not the natural U1/UH-2 machine.
"""
from dataclasses import dataclass
from typing import Optional

HOLE = 3

def encode(v: int, w: int) -> tuple[int, ...]:
    if type(v) is not int or not 0 <= v < 3**w:
        raise ValueError('unrepresentable value')
    return tuple(v // 3**k % 3 for k in range(w))

def decode(z):
    if any(x == HOLE for x in z):
        return None
    return sum(x*3**k for k,x in enumerate(z))

@dataclass(frozen=True)
class Config:
    # w determines radix field width; capacity is finite per configured machine.
    width: int
    fields: int
    credit: int
    def __post_init__(self):
        if type(self.width) is not int or not 1 <= self.width <= 8:
            raise ValueError('width')
        if type(self.fields) is not int or not 5 <= self.fields <= 3**self.width or self.fields % 5:
            raise ValueError('finite field capacity')
        if type(self.credit) is not int or self.credit < 0:
            raise ValueError('credit')

def values(c: Config, state):
    if len(state) != c.fields*c.width or any(type(x) is not int or x not in (0,1,2,3) for x in state):
        raise ValueError('illegal trit state')
    return tuple(decode(state[i:i+c.width]) for i in range(0,len(state),c.width))

def image(c: Config, initial: dict[int, int]):
    z = [HOLE]*(c.fields*c.width)
    for i,v in initial.items():
        if type(i) is not int or not 0 <= i < c.fields:
            raise ValueError('field')
        z[i*c.width:(i+1)*c.width] = encode(v,c.width)
    return tuple(z)

def step(c: Config, state: tuple[int,...]):
    # Cost: scanning w trits per field, 3 operand field reads for a valid word,
    # a bounded arithmetic reservation, and w writes per distinct target.
    # Arithmetic is charged in abstract units, not a D04 bit-cost proof.
    X=values(c,state)
    cost=c.fields*c.width
    proposed=[]; rejections=[]; by_target={}
    for i in range(0,c.fields,5):
        word=X[i:i+5]
        if any(v is None for v in word):
            rejections.append([i,'hole']);continue
        op,a,b,m,d=word
        if op not in (0,1,2) or any(not 0<=p<c.fields for p in (a,b,m,d)):
            rejections.append([i,'decode']);continue
        # COPY uses a,m; b is still a legal encoded field address but not consumed.
        args=(a,m) if op==0 else (a,b,m)
        cost+=len(args)*c.width
        if any(X[p] is None for p in args) or X[m]==0:
            rejections.append([i,'operand_or_modulus']);continue
        x,mod=X[a],X[m]
        y=X[b] if op!=0 else None
        cost+=4*c.width+2
        out=(x if op==0 else x+y if op==1 else x-y)%mod
        e=dict(window=i,word=list(word),reads=[[p,X[p]] for p in args],
               write=[d,out],old=X[d])
        proposed.append(e);by_target.setdefault(d,set()).add(out)
    conflicts={k:sorted(v) for k,v in by_target.items() if len(v)>1}
    cost+=len(by_target)*c.width
    ok=not conflicts and cost<=c.credit
    z=list(state)
    if ok:
        for d,v in by_target.items():
            z[d*c.width:(d+1)*c.width]=encode(next(iter(v)),c.width)
    post=tuple(z)
    return post,dict(status='COMMIT' if ok else 'CONFLICT' if conflicts else 'CREDIT',
                     cost=cost,proposed=proposed,accepted=proposed if ok else [],
                     conflicts=conflicts,rejections=rejections)
