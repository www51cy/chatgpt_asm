"""G1 finite material-history differential activation. Inherit G0A physical primitives."""
from dataclasses import dataclass
from hashlib import sha256
import json
from g0a import state as st, physics as ph, relations as re, resources as rs

from g0a.transition import FIXED_HISTORY_COST, physical as physical_base, evolve_history
from g0a.observe import observe_history

@dataclass(frozen=True)
class World:
    base:st.World
    history:tuple

    def __post_init__(self):
        if (not isinstance(self.base,st.World) or type(self.base.rows) is not tuple or any(type(r) is not tuple for r in self.base.rows)
            or type(self.base.tape) is not tuple or type(self.history) is not tuple
            or any(type(r) is not tuple for r in self.history) or not st.legal(self.history,self.base.tick)):
            raise ValueError('illegal G1 history domain')

    @classmethod
    def from_base(cls,base):
        return cls(base,base.rows)

    def image(self):
        return {'schema':'U1-R-G1/v1','base':self.base.image(),'history':self.history}

    def digest(self):return sha256(st.enc(self.image())).hexdigest()
    def checkpoint(self):return st.enc({'image':self.image(),'sha256':self.digest()})

    @classmethod
    def restore(cls,data):
        x=json.loads(data);img=x['image']
        if x['sha256']!=sha256(st.enc(img)).hexdigest() or img['schema']!='U1-R-G1/v1' or set(img)!=set(('schema','base','history')):
            raise ValueError('G1 checkpoint identity')
        s=img['base']
        base=st.World.restore(st.enc({'image':s,'sha256':sha256(st.enc(s)).hexdigest()}))
        return cls(base,tuple(map(tuple,img['history'])))

def physical(w):
    rows,token,active,occ,after_input,releases,gates=physical_base(w.base)
    return rows,token,active,occ,after_input,list(releases),[list(e) for e in gates]

def transition(w,reverse=False):
    after,*trace=evolve_history(w,reverse)
    return after,observe_history(w,after,trace)

def advance_state(w,reverse=False):
    return evolve_history(w,reverse)[0]
