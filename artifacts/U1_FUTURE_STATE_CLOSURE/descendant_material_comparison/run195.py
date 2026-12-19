"""One fixed-law original opening on the existing section 191 input."""
import csv
import gzip
import json
import sys
from pathlib import Path
from itertools import islice

T = Path(__file__).resolve().parent
sys.path.insert(0,str(T.parent/"recursive_product_feedback"))
from run181 import load, exact, gz, H, row, write, enc, _canonical_bytes, capture_checkpoint, _decode, verify_checkpoint
from engineering.candidates.u1_descendant_material_comparison import DescendantComparisonPool as C
from engineering.candidates.u1_product_feedback_consumer import ProductFeedbackConsumerPool as Base
A = T.parent/"product_feedback_consumer"/"run180"
B = T.parent/"environment_certificate_causal"/"run191"
O = T/"run195"


def start():
    with (T.parent/"first_transaction_factorial"/"evidence194.csv").open() as stream:
        arms = {r["arm"]:int(bool(r["next_birth"])) for r in csv.DictReader(stream)}
    assert arms["11"]-arms["01"]-arms["10"]+arms["00"]==1
    old = load(A/"start.json.gz")
    state = _decode(verify_checkpoint(old)["pool_state"])
    p = exact(old,state,Base)
    tape = _decode(verify_checkpoint(load(B/"start.json.gz"))["pool_state"])["_input_tape"]
    assert p._next_tick==0 and tape[:57344]==p.input_tape[:57344] and len(tape)==68488
    p._input_tape=tape
    p.__dict__.pop("input_tape_sha256",None)
    assert p.input_tape_sha256==H(tape.encode())
    p.__class__=C
    p.comparison_right={}
    p.comparison_product={}
    p.comparison_witness={}
    p.comparison_events=[]
    cp=capture_checkpoint(p,run_id="195-opening")
    return exact(cp,_decode(cp["payload"]["pool_state"]),C),cp


def reference():
    with gzip.open(A/"states.jsonl.gz","rt") as f:
        yield from islice(f,57344)
    for i in range(2):
        with gzip.open(B/f"seg{i:02d}/states.jsonl.gz","rt") as f:
            yield from f


def run():
    pool,cp=start()
    O.mkdir()
    gz(O/"start.json.gz",_canonical_bytes(cp))
    diff=None
    peak=0
    with gzip.open(O/"states.jsonl.gz","wt") as states,gzip.open(O/"attempts.jsonl.gz","wt") as log:
        for tick,line in enumerate(reference()):
            t, old=json.loads(line)
            assert t==tick==pool._next_tick and tick<68488
            count=len(pool.trace)+len(pool.flow_events)
            log.write(enc(["attempt",tick])+"\n")
            pool.step(tick)
            log.write(enc(["done",tick])+"\n")
            current=row(pool)
            states.write(enc([tick,current])+"\n")
            peak=max(peak,len(pool.trace)+len(pool.flow_events)-count)
            assert max(peak,len(current))<=pool.capacity
            if current!=old and diff is None:
                diff=tick
    assert pool._next_tick==68488
    end=capture_checkpoint(pool,run_id="195-terminal")
    gz(O/"end.json.gz",_canonical_bytes(end))
    exact(end,_decode(end["payload"]["pool_state"]),C)
    gz(O/"events.json.gz",_canonical_bytes({k:v for k,v in vars(pool).items() if isinstance(v,list)}))
    write(O/"status.json",dict(steps=pool._next_tick,peak=peak,first_difference=diff,
        start=cp["sha256"],end=end["sha256"],mro=end["payload"]["pool_mro"],
        source=H(Path(sys.modules[C.__module__].__file__).read_bytes()),runner=H(Path(__file__).read_bytes())))
    (O/"SHA256SUMS").write_text("".join(f"{H(p.read_bytes())}  {p.name}\n" for p in sorted(O.iterdir())))


if __name__=="__main__":
    assert __debug__
    run()
