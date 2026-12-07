"""Real runner adapter for the exact frozen U1 G14-J historical-bootstrap-path-b source pin."""
from __future__ import annotations
import argparse,csv,hashlib,json,sys
from pathlib import Path

ROOT=Path(__file__).resolve().parents[2]
BASE=ROOT/"bases/U1/G14J"
sys.path.insert(0,str(BASE/"source"))
from asm_core.bootstrap import BootstrapPool

PROFILE="U1/G14-J/historical-bootstrap-path-b"
def sha(b:bytes)->str:return hashlib.sha256(b).hexdigest()
def canonical(x)->bytes:return json.dumps(x,sort_keys=True,separators=(",",":"),ensure_ascii=False).encode()
def run(*,state:str,tape:str,out:Path,capacity:int=3,ttl:int=20000,input_law:str="historical",reference:bool=False):
    if len(state)!=48 or any(c not in "012" for c in state):raise ValueError("state must be exactly 48 trits")
    if not isinstance(tape,str):raise TypeError("tape must be Unicode text")
    out.mkdir(parents=True,exist_ok=False)
    pool=BootstrapPool(state,capacity=capacity,budget=len(tape),ttl=ttl,input_tape=tape,input_law=input_law,reference=reference)
    with (out/"memory.csv").open("w",encoding="utf-8-sig",newline="") as mf,(out/"execution.csv").open("w",encoding="utf-8-sig",newline="") as ef:
        mw,ew=csv.writer(mf),csv.writer(ef)
        mw.writerow(["run_id","tick","phase","uid",*[f"m{i:02d}" for i in range(92)]])
        ew.writerow(["run_id","tick","phase","uid","parent_uid","generation","born_tick","live","pc","ptr","reg","child_uid","halt","fault"])
        for t,ch in enumerate(tape):
            pool.step(t)
            for uid,n in sorted(pool.nodes.items()):
                mw.writerow([out.name,t,"post_tick",uid,*[r"\N" if v is None else v for v in n.mem]])
                ew.writerow([out.name,t,"post_tick",uid,n.parent,n.gen,n.born,int(n.live),n.pc,n.ptr,r"\N" if n.reg is None else n.reg,n.child,int(n.halt),int(n.fault)])
            if not pool.nodes:break
    with (out/"input.csv").open("w",encoding="utf-8-sig",newline="") as f:
        w=csv.writer(f);w.writerow(["run_id","tick","character","codepoint","utf8_hex"]);w.writerows((out.name,i,ch,ord(ch),ch.encode().hex()) for i,ch in enumerate(tape[:pool._next_tick]))
    with (out/"events.csv").open("w",encoding="utf-8-sig",newline="") as f:
        w=csv.writer(f);w.writerow(["run_id","ordinal","event_json"]);w.writerows((out.name,i,json.dumps(e,ensure_ascii=False,separators=(",",":"))) for i,e in enumerate(pool.events))
    result={"profile":PROFILE,"profile_record":pool.profile_record(),"next_tick":pool._next_tick,"events":pool.events,"removed":pool.removed,"provenance":pool.provenance,"selfwrites_all":pool.selfwrites_all,"terminal_nodes":[{"uid":u,"mem":n.mem,"pc":n.pc,"ptr":n.ptr,"reg":n.reg,"live":n.live,"halt":n.halt,"fault":n.fault} for u,n in sorted(pool.nodes.items())]}
    (out/"result.json").write_bytes(canonical(result))
    files={p.name:sha(p.read_bytes()) for p in sorted(out.iterdir())}
    manifest={"profile":PROFILE,"source_pin":"510d1520f","source_manifest_sha256":sha((ROOT/"bases/U1/G14J_mirror.sha256").read_bytes()),"input_sha256":sha(tape.encode()),"initial_state":state,"initial_program":"0"*44,"capacity":capacity,"ttl":ttl,"input_law":input_law,"reference":reference,"next_tick":pool._next_tick,"files":files}
    (out/"manifest.json").write_bytes(canonical(manifest))
    return result
def main():
    p=argparse.ArgumentParser();p.add_argument("--profile",required=True,choices=[PROFILE]);p.add_argument("--state",required=True);p.add_argument("--input",type=Path,required=True);p.add_argument("--out",type=Path,required=True);p.add_argument("--capacity",type=int,default=3);p.add_argument("--ttl",type=int,default=20000);p.add_argument("--input-law",choices=["historical","widened"],default="historical");p.add_argument("--reference",action="store_true");a=p.parse_args()
    run(state=a.state,tape=a.input.read_text(encoding="utf-8"),out=a.out,capacity=a.capacity,ttl=a.ttl,input_law=a.input_law,reference=a.reference)
if __name__=="__main__":main()
