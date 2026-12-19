"""Independent candidate algebra only, not a runnable U1 engine."""

def write_value(raw_arg, old, reg):
    """Return value for an otherwise legal WRITE in default repair mode.

    Raw arg 7 is an explicit self-write alias: combine old and register in GF(3).
    All other aliases retain assignment. None is allowed only for a child hole.
    Actual execution guards, resource and event accounting belong to the engine.
    """
    if type(raw_arg) is not int or not 0 <= raw_arg <= 8:
        raise ValueError("invalid raw argument")
    if type(reg) is not int or reg not in (0, 1, 2):
        raise ValueError("invalid register")
    if old is None:
        if raw_arg % 2:
            raise ValueError("live self-write cannot target a hole")
    elif type(old) is not int or old not in (0, 1, 2):
        raise ValueError("invalid target material")
    return (old + reg) % 3 if raw_arg == 7 else reg
