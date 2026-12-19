"""Read-only source/consumer admission contract. No machine fetch or step."""
from asm_core._bootstrap.isa import decode_code


def decode_program(program):
    if len(program) != 44 or any(type(v) is not int or v not in (0,1,2) for v in program):
        raise ValueError('44 program trits required')
    return tuple(decode_code(program[i:i+4]) for i in range(0,44,4))


def normalized(op,arg):
    return op, arg%2 if op==2 else (0,2,3)[arg%3] if op==3 else arg


def ports(program):
    words=decode_program(program)
    return (tuple(i for i,(op,a) in enumerate(words) if op==1),
            tuple(i for i,(op,a) in enumerate(words) if normalized(op,a)==(2,0)))


def matching_read(source,ptr,reg):
    """The native TraceCombined predicate, NOT source version equality."""
    return bool(source and source['op']==1 and source['ptr']==ptr and source['value']==reg)


def gate_program(before, receipt):
    """Reconstruct one recorded gate result; not a SHA gate-preimage certificate."""
    p=list(before);decode_program(p)
    if receipt is None:return tuple(p)
    assert ''.join(map(str,p))==receipt['program_before']
    a=receipt['address']; assert 0<=a<92
    if a>=48:
        assert p[a-48]==receipt['old']
        p[a-48]=receipt['new']
    assert receipt['changed']==int(receipt['old']!=receipt['new'])
    assert ''.join(map(str,p))==receipt['program_after']
    return tuple(p)


def after_selfwrite(slot_program, receipt):
    p=list(slot_program)
    if receipt is not None and receipt['ptr']>=48:
        a=receipt['ptr']-48
        assert p[a]==receipt['old'] and receipt['changed']==int(receipt['old']!=receipt['new'])
        p[a]=receipt['new']
    return tuple(p)
