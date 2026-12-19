"""A zero-step §174 role projection; run from repo root.
Uses original §173 gzip streams and exact candidate function AST.
No restoration, machine execution, source installation, or dynamic counterfactual.
"""
import ast
import csv
import gzip
import hashlib
import json
from pathlib import Path

ROOT = Path(__file__).resolve().parents[3]
RUN = ROOT / "artifacts/U1_FUTURE_STATE_CLOSURE/waiting_source_writer/run173"
SOURCE = ROOT / "engineering/candidates/u1_witnessed_production_roles.py"
N = 92
PAIR = [13, 14]

def main():
    manifest = dict((n,h) for h,n in (ln.split() for ln in (RUN/"SHA256SUMS").read_text().splitlines() if ln))
    for name in ("events.json.gz", "states.jsonl.gz"):
        assert hashlib.sha256((RUN/name).read_bytes()).hexdigest() == manifest[name]
    source = ast.parse(SOURCE.read_text())
    fn, = [n for n in source.body if isinstance(n,ast.FunctionDef) and n.name=="production_destination"]
    ns = {"N":N}
    exec(compile(ast.Module(body=[fn],type_ignores=[]),str(SOURCE),"exec"),ns)
    route = ns["production_destination"]
    with gzip.open(RUN/"events.json.gz","rt") as f:
        ev = json.load(f)
    advances = [r for r in ev["delivery_events"] if r["kind"]=="advance" and r["pair"]==PAIR]
    scopes = [r for r in ev["cursor_scope_events"] if r["pair"]==PAIR]
    contract, = [r for r in ev["production_role_events"] if r["kind"]=="contract" and r["pair"]==PAIR]
    writes = [r for r in ev["trace"] if (r["uid"],r["child"],r["op"],r["arg"])==(13,14,2,0)]
    reads = {(r["tick"],r["pc"],r["ptr"],r["op"]) for r in ev["trace"] if r["uid"]==13 and r["op"]==1}
    frames={}
    with gzip.open(RUN/"states.jsonl.gz","rt") as f:
        for i,line in enumerate(f):
            t,nodes=json.loads(line)
            assert i==t and len(nodes)<=3
            if t in (67713,68025,68026,68029,68318,68319,68487):
                frames[t]=nodes
    assert i==68487
    def node(t,u): return next(n for n in frames[t] if n[0]==u)
    fact=node(67713,14)[3].copy()
    assert fact==[None]*N and not node(68487,14)[5]
    alt=fact.copy()
    cursor=other=scopes[0]["native_ptr"]
    cells=contract["cells"]
    rows=[]
    assert len(advances)==len(scopes)==len(writes)==90
    for i,(r,s,w) in enumerate(zip(advances,scopes,writes)):
        src=r["source"]; v=src["value"]
        assert (src["tick"],src["pc"],src["ptr"],src["op"]) in reads
        a=route(fact,cursor,31,v,cells)
        b=route(alt,other,31,v,[])
        assert a==s["address"]==r["address"]==w["ptr"]
        assert (r["tick"],v)==(w["tick"],w["reg"])
        assert src["tick"]<=w["tick"] and r["stride"]==31 and r["target"]==(a+31)%N
        assert fact[a] is None and alt[b] is None
        rows.append([i,w["tick"],src["tick"],src["pc"],src["ptr"],src["op"],v,cursor,a,b])
        fact[a],alt[b]=v,v
        cursor,other=(a+31)%N,(b+31)%N
    assert fact==node(68487,14)[3]
    assert [i for i,x in enumerate(fact) if x is None]==[19,50]
    assert [i for i,x in enumerate(alt) if x is None]==[26,57]
    matches=lambda m:sum(m[a]==v for a,v in cells)
    assert (matches(fact),matches(alt))==(10,4)
    assert sum(a!=b for a,b in zip(fact,alt))==64
    gate=[r for r in ev["generic_writes"] if (r["tick"],r["uid"])==(68026,13)]
    assert len(gate)==1 and (gate[0]["address"],gate[0]["old"],gate[0]["new"])==(81,0,2)
    revived=[r for r in ev["revivals"] if r["uid"]==13 and r["tick"]>68029]
    assert any(r["tick"]==68319 and r["was_halt"] for r in revived)
    result={"input_hashes":{n:manifest[n] for n in ("events.json.gz","states.jsonl.gz")},
        "source_sha256":hashlib.sha256(SOURCE.read_bytes()).hexdigest(),
        "writes":len(rows),"source_ops":[1],"actual_filled":90,"unreserved_filled":90,
        "actual_role_matches":matches(fact),"unreserved_role_matches":matches(alt),
        "actual_missing":[19,50],"unreserved_missing":[26,57],
        "changed_addresses":sum(a!=b for a,b in zip(fact,alt)),
        "changed_write_destinations":sum(r[8]!=r[9] for r in rows),
        "matrix_actual":fact,"matrix_unreserved":alt,"cell_comparison":[[a,v,fact[a],alt[a]] for a,v in cells],
        "contract":contract,"gate_change":gate,"revivals":revived,
        "grants_and_releases":[r for r in ev["delivery_events"] if r["kind"] in ("grant","release")],
        "new_machine_ticks":0}
    import argparse
    parser=argparse.ArgumentParser()
    parser.add_argument("--out",type=Path,required=True)
    arg=parser.parse_args()
    arg.out.mkdir(parents=True,exist_ok=False)
    (arg.out/"projection174.json").write_text(json.dumps(result,indent=2)+"\n")
    with (arg.out/"projection174.csv").open("w",newline="") as f:
        writer=csv.writer(f)
        writer.writerow(["index","write_tick","source_tick","source_pc","source_ptr","source_op","value","cursor","actual_address","unreserved_address"])
        writer.writerows(rows)
    print(json.dumps({k:v for k,v in result.items() if not k.startswith("matrix_")},indent=2))
if __name__=="__main__":
    main()
