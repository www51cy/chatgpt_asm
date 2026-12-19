"""Experimental role-neutral source-phase transport on the §173 candidate.

Only refine a vacant, unreserved program destination chosen by the inherited
scope, using an authenticated native program-source address. No new state,
extra ISA slots, role targets, synthetic supplies, or changes to frozen U1.
"""


def phase_destination(memory, chosen, stride, source_address, cells):
    n = len(memory)
    base = n - 44
    reserved = {address for address, _ in cells}
    if (chosen is None or source_address is None or not base <= source_address < n
            or not base <= chosen < n or memory[chosen] is not None
            or chosen in reserved):
        return chosen
    for offset in range(n):
        address = (chosen + offset * stride) % n
        if (base <= address < n and address not in reserved
                and memory[address] is None
                and (address - base) % 4 == (source_address - base) % 4):
            return address
    return chosen


def refine_scope(pool, pair, node, source, resolve_source):
    """Existing cursor is the only dynamic state this hook changes."""
    contract = pool.production_contracts.get(pair)
    if pair is None or contract is None or node is None or source is None:
        return pair
    child = pool.nodes[pair[1]]
    chosen = pool.delivery_cursor.get(pair, node.ptr)
    source_address = resolve_source(dict(writer=node.uid, source=source), pool.trace)
    target = phase_destination(child.mem, chosen, pool.delivery_stride[node.uid],
                               source_address, contract["cells"])
    if target != chosen:
        pool.delivery_cursor[pair] = target
    return pair
