"""Candidate control primitive: one existing register trit extends the relative address.
No new material, no target PC, no new scheduling slot. Not the frozen U1 law.
"""
def jump_target(pc, arg, reg):
    if type(pc) is not int or not 0 <= pc < 11:
        raise ValueError("invalid PC")
    if type(arg) is not int or not 0 <= arg < 9:
        raise ValueError("invalid two-trit argument")
    if reg is not None and (type(reg) is not int or reg not in (0, 1, 2)):
        raise ValueError("invalid register")
    return (pc + 1 + arg + 9 * (0 if reg is None else reg)) % 11
