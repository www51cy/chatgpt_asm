"""§65 native state-law calculation on three fixed sealed entries, no Pool creation."""
from pathlib import Path
import gzip
import itertools
import json
import sys

ROOT = Path(__file__).resolve().parents[3]
sys.path.insert(0, str(ROOT / "bases/U1/G14J/source"))
from asm_core._bootstrap import state as historical, law as historical_law
from asm_core import state as widened, law as widened_law

ART = ROOT / "artifacts/U1_FUTURE_STATE_CLOSURE"
DEFAULT = ART / "reachability_default/checkpoints/checkpoint_s08133.json"
WIDE = ART / "register_relative_jump"
EXPECTED = Path(__file__).resolve().parent / "evidence/manager_fixed_rule_fibres.json"

def unpack_dict(obj):
    assert obj["__asm_type__"] == "dict"
    return dict(obj["items"])

def fixed_entry_results(x, ch, is_wide):
    mod = widened if is_wide else historical
    law = widened_law if is_wide else historical_law
    q = [list(law.local(x[14*i:14*i+7], x[14*i+7:14*i+14], ch, i) if is_wide
              else law.local(x[14*i:14*i+7], x[14*i+7:14*i+14], ch)) for i in range(3)]
    T, r = x[42:45], x[45:48]
    donor = [None if not T[i] or r[i] == 2 else
             (i-1)%3 if (T[i] == 1) == (r[i] == 0) else (i+1)%3 for i in range(3)]
    injection = [0 if d is None else q[d][q[d][0]%7] for d in donor]
    copy = [d is not None and q[i][0] == 0 for i, d in enumerate(donor)]
    fibres, outputs = {}, {}
    for rr in itertools.product(range(3), repeat=3):
        state = mod.unpack(tuple(x[:45])+rr)
        a = mod.flat(mod.candidate_step(state, ch))
        b = mod.flat(mod.reference_step(state, ch))
        assert a == b, "candidate/reference mismatch"
        rr_str, a_str = "".join(map(str,rr)), "".join(map(str,a))
        fibres.setdefault(a_str,[]).append(rr_str)
        outputs[rr_str] = a
    key = "".join(map(str,r))
    result = outputs[key]
    output = "".join(map(str,result))
    return dict(q=q,T=T,r=r,donor=donor,injection=injection,copy=copy,output48=output,
        Tnext=list(result[42:45]),rnext=list(result[45:48]),rule_inputs=27,
        unique_outputs=len(fibres),baseline_fibre=fibres[output],
        collision_fibres=sorted(v for v in fibres.values() if len(v)>1),
        one_coordinate_differences={k:[i for i,(a,b) in enumerate(zip(result,v)) if a!=b]
            for k,v in outputs.items() if sum(a!=b for a,b in zip(k,key))==1})

def main():
    cp = json.loads(DEFAULT.read_text(encoding="utf-8"))["payload"]
    node = next(unpack_dict(n) for n in cp["nodes"] if unpack_dict(n)["uid"] == 1)
    tape = unpack_dict(cp["pool_state"])["_input_tape"]
    assert cp["next_tick"] == 8133 and node["live"]
    entries = [(node["mem"]["items"][:48],tape[8133],False,None)]
    selected = {}
    # read full stream to validate gzip trailer; select only three fixed records
    with gzip.open(WIDE / "runs/base_u1/base_u1_states.jsonl.gz","rt",encoding="utf-8") as f:
        for line in f:
            if line.startswith(("[2245,","[2246,","[2247,")):
                t, ns = json.loads(line)
                selected[t] = next(n for n in ns if n[0] == 1)
    tape = (WIDE / "input/u1_switch_shuffle51042_prefix68488.txt").read_text(encoding="utf-8")
    assert len(tape) == 68488
    for t in (2246,2247):
        assert selected[t-1][5]
        entries.append((selected[t-1][3][:48],tape[t],True,selected[t][3][:48]))
    expected = json.loads(EXPECTED.read_text(encoding="utf-8"))["fixed_boundary_calculations"]
    results=[]
    for (x,ch,wide,end), exp in zip(entries,expected):
        r = fixed_entry_results(x,ch,wide)
        assert "".join(map(str,x)) == exp["state48"] and ch == exp["input"]
        for k,v in r.items():
            assert v == exp[k], (exp["tick"],k,v,exp[k])
        if end is not None:
            assert r["output48"] == "".join(map(str,end))
        results.append(dict(tick=exp["tick"],input=ch,**r))
    print(json.dumps(results,ensure_ascii=False,indent=2))
if __name__ == "__main__":
    main()
