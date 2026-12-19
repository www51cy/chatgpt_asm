"""One counterfactual on a machine-written writer-word condition."""
import csv
import gzip
import json
from pathlib import Path
import sys

TASK = Path(__file__).resolve().parent
PARENT = TASK.parent
sys.path.insert(0,str(PARENT/"recursive_product_feedback"))
from run181 import exact, row, load, H, enc, write, gz, _decode, _canonical_bytes, capture_checkpoint, verify_checkpoint
from engineering.candidates.u1_product_feedback_consumer import ProductFeedbackConsumerPool as Base
from engineering.candidates.u1_witnessed_production_roles import production_destination
from asm_core._bootstrap.isa import decode_instruction

RAW=PARENT/"environment_certificate_causal"/"run191"
OUT=TASK/"run196"


def target():
    ledger=load(RAW/"events.json.gz")
    with (PARENT/"descendant_material_comparison"/"evidence195.csv").open() as f:
        event,=[r for r in csv.DictReader(f) if r["kind"]=="changed_write"]
    tick=int(event["tick"])
    pair=[int(event["producer"]),int(event["child"])]
    delivery,=[d for d in ledger["delivery_events"] if d["kind"]=="advance" and d["tick"]==tick and d["pair"]==pair]
    witness,=[d for d in ledger["writer_handoff_events"] if d["kind"]=="witness" and d["pair"]==pair and d["tick"]<tick]
    address=delivery["address"]
    value=witness["word"][address-witness["base"]]
    parent_birth,=[b for b in ledger["events"] if b[0]=="BIRTH" and b[3]==pair[0]]
    ancestor=[r for r in ledger["trace"] if (r["uid"],r["child"],r["op"],r["arg"],r["ptr"])==
              (parent_birth[2],pair[0],2,0,address) and r["tick"]<=parent_birth[1]][-1]
    assert ancestor["reg"]==parent_birth[5][address-48]==value==delivery["source"]["value"]
    return dict(tick=tick,pair=pair,address=address,value=value,source=delivery["source"],
                writer_pc=witness["writer_pc"],condition_created=witness["tick"],ancestor=ancestor)


class Withdrawal(Base):
    def _scope(self,node,source):
        spec=self.probe
        if not (node and self._next_tick==spec["tick"] and [node.uid,node.child]==spec["pair"]
                and node.pc==spec["writer_pc"] and source==spec["source"]
                and decode_instruction(node.mem,node.pc)[0]==2):
            return super()._scope(node,source)
        pair=tuple(spec["pair"])
        contract=self.production_contracts[pair]
        cells=contract["cells"]
        address=spec["address"]
        assert node.mem[address]==node.reg==spec["value"]==dict(cells)[address]
        child=self.nodes[node.child]
        args=(child.mem,self.delivery_cursor.get(pair,node.ptr),self.delivery_stride[node.uid],node.reg)
        original=production_destination(*args,cells)
        # Keep the cell reserved. An unmatched marker disables only its equality test.
        masked=[(a,None if a==address else v) for a,v in cells]
        other=production_destination(*args,masked)
        assert not self.probe_hits and child.mem[address] is None and original==address and other!=address
        contract["cells"]=masked
        try:
            actual=super()._scope(node,source)
        finally:
            contract["cells"]=cells
        assert actual==pair and self.delivery_cursor[pair]==other
        self.probe_hits.append(dict(tick=self._next_tick,normal=original,withdrawn=other,value=node.reg))
        return actual


def save_cp(pool,name):
    cp=capture_checkpoint(pool,run_id="196-"+name)
    gz(OUT/(name+".json.gz"),_canonical_bytes(cp))
    exact(cp,_decode(cp["payload"]["pool_state"]),type(pool))
    return cp


def run():
    spec=target()
    for line in (RAW/"SHA256SUMS").read_text().splitlines():
        digest,name=line.split()
        path=RAW/name
        assert H(path.read_bytes() if path.exists() else gzip.decompress((RAW/(name+".gz")).read_bytes()))==digest
    cp=load(RAW/"start.json.gz")
    pool=exact(cp,_decode(verify_checkpoint(cp)["pool_state"]),Base)
    OUT.mkdir()
    first=None
    peak=0
    with gzip.open(OUT/"attempts.jsonl.gz","wt") as log,gzip.open(OUT/"states.jsonl.gz","wt") as states:
        for i in range(2):
            with gzip.open(RAW/f"seg{i:02d}/states.jsonl.gz","rt") as ref:
                for line in ref:
                    t,old=json.loads(line)
                    assert t==pool._next_tick
                    if t==spec["tick"]:
                        common=save_cp(pool,"common")
                        pool.__class__=Withdrawal
                        pool.probe=spec
                        pool.probe_hits=[]
                        treated=save_cp(pool,"withdrawal")
                        actual=_decode(treated["payload"]["pool_state"])
                        del actual["probe"],actual["probe_hits"]
                        assert actual==_decode(common["payload"]["pool_state"])
                        assert all(common["payload"][k]==treated["payload"][k] for k in ("nodes","rng_state","next_tick"))
                    count=len(pool.trace)+len(pool.flow_events)
                    log.write(enc(["attempt",t])+"\n")
                    pool.step(t)
                    log.write(enc(["done",t])+"\n")
                    current=row(pool)
                    states.write(enc([t,current])+"\n")
                    peak=max(peak,len(pool.trace)+len(pool.flow_events)-count)
                    assert max(peak,len(current))<=pool.capacity
                    if old!=current and first is None:
                        first=t
                        assert first>=spec["tick"]
    assert pool._next_tick==68488 and len(pool.probe_hits)==1
    end=save_cp(pool,"end")
    gz(OUT/"events.json.gz",_canonical_bytes({k:v for k,v in vars(pool).items() if isinstance(v,list)}))
    write(OUT/"status.json",dict(spec=spec,steps=68488-57344,peak=peak,first=first,hit=pool.probe_hits,
                end=end["sha256"],runner=H(Path(__file__).read_bytes()),mro=end["payload"]["pool_mro"]))
    (OUT/"SHA256SUMS").write_text("".join(f"{H(p.read_bytes())}  {p.name}\n" for p in sorted(OUT.iterdir())))


if __name__=="__main__":
    assert __debug__
    run()
