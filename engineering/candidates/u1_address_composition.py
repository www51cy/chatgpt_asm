"""§90: compose a verified transfer address with a later native NEXT result."""
from asm_core._bootstrap.isa import decode_instruction
from .u1_material_composition import MaterialCompositionPool

PROFILE = 'U1/G14-J/address-composition-v1'

class AddressCompositionPool(MaterialCompositionPool):
    def __init__(self, *a, **kw):
        super().__init__(*a, **kw)
        self.address_token = {}
        self.address_events = []

    def _prune_address(self, t):
        for key in list(self.address_token):
            n = self.nodes.get(key[0])
            if not n or not n.live or self.active_key(n) != key:
                self.address_events.append(dict(tick=t, kind='release', pair=key, token=self.address_token.pop(key)))

    def _instr_loop(self, t, order):
        self._prune_address(t)
        def slots():
            for uid in order:
                n = self.nodes.get(uid)
                capture = consume = None
                if n and n.live and not n.halt and not n.fault and 0 <= n.pc < 11 and self.protection:
                    op, arg = decode_instruction(n.mem,n.pc)
                    c = self.nodes.get(n.child)
                    key = self.active_key(n)
                    s = self.reg_source.get(uid)
                    if (op == 2 and arg % 2 == 0 and 48 <= n.ptr < 92 and n.reg in (0,1,2)
                            and c and not c.live and c.parent == uid and s and s['op'] == 1
                            and s['ptr'] == n.ptr and s['value'] == n.reg):
                        capture = ((uid,c.uid), n.ptr, n.reg, n.pc)
                    if op == 3 and arg % 3 == 1 and key in self.address_token:
                        consume = (key, self.address_token[key])
                yield uid
                if capture is not None:
                    key, ptr, value, pc = capture
                    if self.nodes.get(uid) is n and self.nodes.get(c.uid) is c and self.active_key(n) == key and n.pc == pc+1 and c.mem[ptr] == value:
                        old = self.address_token.get(key)
                        self.address_token[key] = (t,ptr)
                        self.address_events.append(dict(tick=t,kind='capture',pair=key,token=(t,ptr),replaced=old))
                if consume is not None:
                    key, token = consume
                    if self.nodes.get(uid) is n and self.active_key(n) == key and not n.fault:
                        native = n.ptr
                        n.ptr = (native+token[1])%92
                        del self.address_token[key]
                        self.address_events.append(dict(tick=t,kind='consume',pair=key,token=token,native=native,result=n.ptr))
                self._prune_address(t)
        super()._instr_loop(t,slots())
        self._prune_address(t)

    def _step(self,t):
        super()._step(t)
        self._prune_address(t)

    def profile_record(self):
        d=super().profile_record()
        d.update(parent_profile=d['profile'],profile=PROFILE,address_composition='last actual validated program transfer address per active pair; next content NEXT adds address mod92 and consumes; release inactive')
        return d
