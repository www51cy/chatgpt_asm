"""§224: compose two distinct real supplier mechanisms at native generation.
A changed native LOAD-fed self-WRITE consumes one existing READ-produced
pending-child program material at the same target. Reuses §180/215 arithmetic
and scoped native WRITE, without rerouting child production or adding slots.
This is a fixed engineering law; not an evolved meta-law.
"""
from asm_core._bootstrap.isa import decode_instruction
from .u1_ancestral_relation_composition import AncestralRelationCompositionPool
from .u1_effective_source_inheritance import effective_source_address
from .u1_product_feedback_consumer import combine


def cross_source_operand(pool, n, t):
    if not (n and n.live and not n.halt and not n.fault and pool.pair_only
            and pool.normalize_operands and pool.mode == 'repair'
            and 0 <= n.pc < 11 and 48 <= n.ptr < 92 and n.reg in (0, 1, 2)):
        return None
    op, arg = decode_instruction(n.mem, n.pc)
    if (op, arg % 2) != (2, 1) or n.mem[n.ptr] == n.reg:
        return None
    c = pool.nodes.get(n.child)
    if not c or c.live or c.parent != n.uid or c.mem[n.ptr] not in (1, 2):
        return None
    s = pool.reg_source.get(n.uid)
    if not s or s['op'] != 6 or s['tick'] >= t or s['value'] != n.reg or 'feedback_product' in s:
        return None
    native_address = effective_source_address(dict(writer=n.uid, source=s), pool.trace)
    if native_address is None or set(s) != {"op", "pc", "ptr", "tick", "value"}:
        return None
    p = next((p for p in reversed(pool.provenance)
              if p['recipient'] == c.uid and p['ptr'] == n.ptr), None)
    if not p or p['writer'] != n.uid or p['selfwrite'] or not p['changed'] or p['tick'] >= t or p['new'] != c.mem[n.ptr]:
        return None
    if any(g['uid'] == c.uid and g['address'] == n.ptr and g['changed'] and g['tick'] >= p['tick'] for g in pool.generic_writes):
        return None
    q = [q for q in pool.copy_checks if (q['writer'], q['recipient'], q['ptr'], q['tick'], q['pc']) ==
         (n.uid, c.uid, n.ptr, p['tick'], p['instruction_pc'])]
    if len(q) != 1:
        return None
    source = q[0]['source']
    if not source or set(source) != {'op','pc','ptr','tick','value'} or source['op'] != 1 or source['value'] != p['new'] or not source['tick'] < p['tick'] < s['tick']:
        return None
    product_address = effective_source_address(dict(writer=n.uid, source=source), pool.trace)
    if product_address is None or product_address == native_address:
        return None
    w = [w for w in pool.trace if (w['uid'], w['tick'], w['pc'], w['op'], w['arg'], w['ptr'], w['child'], w['reg']) ==
         (n.uid, p['tick'], p['instruction_pc'], 2, 0, n.ptr, c.uid, p['new'])]
    if len(w) != 1:
        return None
    return c, dict(s), dict(p), dict(source)


class CrossSourceGeneratorPool(AncestralRelationCompositionPool):
    def __init__(self, *a, **kw):
        super().__init__(*a, **kw)
        self.cross_source_events = []

    def observe(self, t, order):
        def slots():
            for uid in order:
                n = self.nodes.get(uid)
                hit = cross_source_operand(self, n, t)
                if hit is None:
                    yield uid
                    continue
                c, source, product, product_source = hit
                a, pc, reg = n.ptr, n.pc, n.reg
                old = n.mem[a]
                word_base = 48 + 4*((a-48)//4)
                before = list(n.mem[word_base:word_base+4])
                child_before = list(c.mem)
                value = combine(reg, c.mem[a])
                k, j, h = len(self.selfwrites_all), len(self.trace), len(self.copy_checks)
                receipt = dict(tick=t, uid=uid, child=c.uid, pc=pc, ptr=a,
                               native=reg, product=product, product_source=product_source,
                               source=source, result=value, old=old, word_before=before, extra_reads=1)
                n.reg = value
                self.reg_source[uid] = dict(source, value=value, feedback_product=receipt)
                try:
                    yield uid
                finally:
                    n.reg = reg
                    self.reg_source[uid] = source
                w = self.selfwrites_all[k:]
                assert len(w) == 1 and (w[0]['writer'], w[0]['tick'], w[0]['ptr'], w[0]['new'], w[0]['old']) == (uid, t, a, value, old)
                tr = self.trace[j:]
                assert len(tr) == 1 and (tr[0]['uid'], tr[0]['op'], tr[0]['arg'], tr[0]['ptr'], tr[0]['reg']) == (uid, 2, 1, a, value)
                q = self.copy_checks[h:]
                assert len(q) == 1 and q[0]['recipient'] == uid and not q[0]['actual_read'] and q[0]['source']['feedback_product'] == receipt
                assert n.mem[a] == value and n.ptr == a and c.mem == child_before
                self.cross_source_events.append(dict(receipt, word_after=list(n.mem[word_base:word_base+4])))
        yield from super().observe(t, slots())

    def profile_record(self):
        p = super().profile_record()
        p['cross_source_generator'] = 'native changed LOAD-fed program self-WRITE adds a continuous real earlier READ-fed pending-child same-target product mod3; distinct effective supplier addresses; one extra trit read, native register restored; no reroute or new slot'
        return p
