from hashlib import sha256

from engineering.interfaces.checkpoint import capture_checkpoint, restore_checkpoint
from types import SimpleNamespace

from run_candidate import observed_pool_class

from engineering.candidates.u1_address_composition import AddressCompositionPool
from engineering.candidates.u1_transfer_token_protection import TransferTokenProtectionPool

seed = (0,) * 44 + (2, 0, 0, 0)
digest = sha256(bytes(seed)).digest()
address = int.from_bytes(digest[8:16], "big") % 92
value = int.from_bytes(digest[16:24], "big") % 3

def check(cls, token, lease):
    pool = cls(seed, budget=0)
    parent = pool.nodes[0]
    parent.child = 1
    pair = (0, 1)
    pool.nodes[1] = SimpleNamespace(live=False, mem=[None] * 92)
    pool.validated.add(pair)
    if token:
        pool.address_token[pair] = (0, address)
    if lease:
        pool.leases[pair] = {address}
    before = dict(pool.address_token)
    pool._gate_node(parent, 0)
    assert pool.address_token == before
    return parent.mem[address], len(pool.blocks)

assert check(AddressCompositionPool, True, False) == (value, 0)
assert check(TransferTokenProtectionPool, True, False) == (0, 0)
assert check(TransferTokenProtectionPool, False, False) == (value, 0)
assert check(TransferTokenProtectionPool, True, True) == (0, 1)
print("four synthetic gate cases passed", seed, address, value)
print("zero whole-machine steps or instruction fetches")


def verify_transfer_then_gate(cls, remove_token=False, capture_state=False):
    state = "200000000000000000000000000000000000000001012000"
    pool = cls(state, budget=6, input_law="widened", input_tape="甲" * 6)
    parent = pool.nodes[0]
    parent.ptr = 89
    parent.mem[89] = parent.mem[91] = 1
    for pc, (op, arg) in enumerate(((0, 0), (1, 0), (2, 0), (3, 1), (1, 0), (2, 0))):
        offset = 48 + 4 * pc
        parent.mem[offset:offset + 4] = [op // 3, op % 3, arg // 3, arg % 3]
    for tick in range(3):
        pool._instr_loop(tick, [0])
    pair = (0, 1)
    assert pool.active_key(parent) == pair
    assert pool.address_token[pair] == (2, 89)
    assert pool.copy_checks[-1]["actual_read"]
    assert 89 not in pool.leases.get(pair, ())
    if remove_token:
        del pool.address_token[pair]

    pool.profile_record()  # Materialize the existing lazy tape digest before capture.
    checkpoint = capture_checkpoint(pool, run_id="transfer-token-protection-fixture")
    restored = cls(state, budget=6, input_law="widened", input_tape="甲" * 6)
    restore_checkpoint(restored, checkpoint)
    assert capture_checkpoint(restored, run_id="transfer-token-protection-fixture") == checkpoint
    pool = restored
    parent = pool.nodes[0]
    pool._gate_node(parent, 3)
    carried = parent.mem[89]
    assert (pair in pool.address_token) == (not remove_token)
    assert pool.generic_writes[-1]["address"] == 89
    assert pool.generic_writes[-1]["new"] == 2
    for tick in range(3, 6):
        pool._instr_loop(tick, [0])
    assert pair not in pool.address_token or pool.address_token[pair][0] > 3
    consumes = [event for event in pool.address_events if event["kind"] == "consume"]
    assert [event["token"] for event in consumes] == ([] if remove_token else [(2, 89)])
    outcome = carried, parent.ptr, len(pool.copy_checks)
    if capture_state:
        payload = capture_checkpoint(pool, run_id="observer-comparison")["payload"]
        observations = getattr(pool, "token_vetoes", [])
        payload["pool_state"]["items"] = [
            item for item in payload["pool_state"]["items"] if item[0] != "token_vetoes"
        ]
        for field in ("pool_class", "pool_mro"):
            del payload[field]
        return outcome, payload, observations
    return outcome


assert verify_transfer_then_gate(AddressCompositionPool) == (2, 91, 2)
assert verify_transfer_then_gate(TransferTokenProtectionPool) == (1, 91, 2)
assert verify_transfer_then_gate(TransferTokenProtectionPool, True) == (2, 2, 1)
print("three integrated synthetic arms passed, 18 ISA slots, zero machine steps")

plain = verify_transfer_then_gate(TransferTokenProtectionPool, capture_state=True)
observed = verify_transfer_then_gate(observed_pool_class(), capture_state=True)
assert observed[:2] == plain[:2]
assert len(observed[2]) == 1
assert observed[2][0]["token"] == (2, 89) and observed[2][0]["tick"] == 3
print("observer matched complete fixture state apart from identity and its output, 12 additional ISA slots")
