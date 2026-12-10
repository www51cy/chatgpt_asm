"""Exploratory two-coordinate port, NOT an installed machine law.
Fixed mode T=1,r=2: read two completed native donor outputs, preserving
separate GF(3) channels in ordinary c5,c6. All reads use one snapshot.
"""
from asm_core.state import candidate_step, flat, unpack


def pair_update(carrier, left, right):
    a,b=carrier
    return ((a+left)%3,(b+right)%3)


def paired_step(z,ch):
    native=flat(candidate_step(z,ch))
    out=list(native)
    for i,(t,r) in enumerate(zip(z.base.T,z.rule)):
        if (t,r)==(1,2):
            j,k=(i-1)%3,(i+1)%3
            out[14*i+5],out[14*i+6]=pair_update(native[14*i+5:14*i+7],native[14*j+6],native[14*k+6])
    return unpack(out)
