"""Independent candidate: an actual carry-backed pending-child product can
be consumed once in a later native READ, as a second ternary operand.
Extra memory access is explicit; no extra ISA slot or synthetic WRITE.
"""
from asm_core._bootstrap.isa import decode_code
from .u1_productive_contribution_carry import ProductiveContributionCarryPool


def combine(a, b):
    if type(a) is not int or type(b) is not int or a not in (0, 1, 2) or b not in (0, 1, 2):
        raise ValueError('two real trits required')
    return (a + b) % 3


class ProductFeedbackConsumerPool(ProductiveContributionCarryPool):
    def __init__(self, *a, **kw):
        super().__init__(*a, **kw)
        self.feedback_pending = {}
        self.feedback_products = {}
        self.feedback_events = []

    def _active_feedback(self, pair):
        p, c = map(self.nodes.get, pair)
        return bool(p and c and p.live and not p.halt and not p.fault and not c.live
                    and p.child == c.uid and c.parent == p.uid and self.active_key(p) == pair)

    def _prune_address(self, tick):
        before = len(self.carry_events)
        super()._prune_address(tick)
        for event in self.carry_events[before:]:
            pair = tuple(event['pair'])
            if self._active_feedback(pair):
                self.feedback_pending[pair] = dict(event)
        for table in (self.feedback_pending, self.feedback_products):
            for pair in list(table):
                if not self._active_feedback(pair):
                    del table[pair]

    def _after_slot(self, tick, uid, trace_offset, check_offset, source):
        offset = len(self.delivery_events)
        super()._after_slot(tick, uid, trace_offset, check_offset, source)
        for event in self.delivery_events[offset:]:
            pair = tuple(event['pair'])
            carry = self.feedback_pending.get(pair)
            if (event['kind'] != 'advance' or not carry or pair[0] != uid
                    or not self._active_feedback(pair) or tick < carry['tick']):
                continue
            address = event['address']; child = self.nodes[pair[1]]
            value = event['source']['value']
            if child.mem[address] != value or not any(
                r['uid']==uid and r['tick']==tick and r['op']==2 and r['arg']==0
                and r['child']==child.uid and r['ptr']==address and r['reg']==value
                for r in self.trace[trace_offset:]):
                continue
            del self.feedback_pending[pair]
            # At most one resident product per active pair. Latest real product replaces.
            product = dict(tick=tick, pair=pair, address=address, value=value,
                           carry_tick=carry['tick'], carry_token=carry['token'],
                           trace_offset=len(self.trace), source=dict(event['source']))
            self.feedback_products[pair] = product
            self.feedback_events.append(dict(kind='capture', **product))

    def _read_value(self, node):
        native = node.mem[node.ptr]
        pair = (node.uid, node.child)
        product = self.feedback_products.get(pair)
        if product is None or not self._active_feedback(pair):
            return native
        del self.feedback_products[pair]
        child = self.nodes[pair[1]]; address = product['address']
        # Reject intervening writes (even identical value) and absent versions.
        changed = any(r['op']==2 and r['arg']==0 and r['child']==child.uid
                      and r['ptr']==address for r in self.trace[product['trace_offset']:])
        if changed or child.mem[address] != product['value'] or native not in (0,1,2):
            self.feedback_events.append(dict(kind='expire',tick=self._next_tick,pair=pair,product=product))
            return native
        result = combine(native, child.mem[address])
        self.feedback_events.append(dict(kind='consume',tick=self._next_tick,pair=pair,
            pc=node.pc,ptr=node.ptr,native=native,product=product,result=result,extra_reads=1))
        return result

    def observe(self, t, order):
        # Preserve TraceCombined's native observation and timing. Explicitly
        # distinguish a composite READ from a certified native same-address copy.
        for uid in order:
            n=self.nodes.get(uid)
            if not n or not n.live or n.fault or n.halt or not 0<=n.pc<11:
                yield uid;continue
            pc=n.pc;ptr=n.ptr;reg=n.reg;child=n.child
            op,arg=decode_code(self._fetch_code(n,pc))
            source=self.reg_source.get(uid);before=len(self.provenance);offset=len(self.feedback_events)
            yield uid
            if op in [1,6]:
                self.reg_source[uid]=dict(tick=t,op=op,pc=pc,ptr=ptr,value=n.reg)
                if op==1:
                    hits=[r for r in self.feedback_events[offset:] if r['kind']=='consume' and r['pair'][0]==uid]
                    if hits:
                        hit,=hits
                        assert hit['result']==n.reg and hit['pc']==pc and hit['ptr']==ptr
                        self.reg_source[uid]['feedback_product']=hit
            for e in self.provenance[before:]:
                self.copy_checks.append(dict(tick=t,writer=uid,pc=pc,ptr=ptr,recipient=e['recipient'],
                    actual_read=bool(source and source['op']==1 and source['ptr']==ptr and source['value']==reg
                                     and 'feedback_product' not in source),source=source))
            self.trace.append(dict(tick=t,uid=uid,pc=pc,op=op,arg=arg,ptr=ptr,reg=reg,child=child))

    def _update_relation_builder(self, check):
        # Do not compile a composite source as a single-address native transfer.
        if (check.get('source') or {}).get('feedback_product'):
            check=dict(check,source=None,actual_read=False)
        return super()._update_relation_builder(check)

    def profile_record(self):
        p=super().profile_record()
        p['product_feedback_consumer']='carry-backed actual child WRITE product + native READ mod 3; once per product, active pair only; extra trit access; explicit composite provenance'
        return p
