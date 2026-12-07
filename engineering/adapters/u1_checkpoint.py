"""Exact-source checkpoint wrapper for U1 G14-J; not portable across profiles."""
from __future__ import annotations
import hashlib,json,sys
from pathlib import Path
ROOT=Path(__file__).resolve().parents[2]
BASE=ROOT/"bases/U1/G14J"
sys.path.insert(0,str(BASE/"source"))
sys.path.insert(0,str(ROOT/"engineering/interfaces"))
from asm_core.bootstrap import BootstrapPool
from checkpoint import capture_checkpoint,restore_checkpoint,verify_checkpoint
PROFILE="U1/G14-J/historical-bootstrap-path-b"
EXPECTED_MIRROR_SHA256="4c1cdab79e213d7331be7784c9a98a5106ba4f49d90767918524dcb4aa4e5de3"
def _source_sha():
 p=ROOT/"bases/U1/G14J_mirror.sha256"
 h=hashlib.sha256(p.read_bytes()).hexdigest()
 if h!=EXPECTED_MIRROR_SHA256:raise ValueError("frozen U1 source manifest hash mismatch")
 return h
def capture(pool,*,run_id):
 if pool.profile_record().get("source_pin")!="510d1520f":raise ValueError("wrong U1 source pin")
 if pool.profile_record().get("profile")!="historical-bootstrap-path-b":raise ValueError("wrong U1 profile")
 inner=capture_checkpoint(pool,run_id=run_id)
 payload={"profile":PROFILE,"source_manifest_sha256":_source_sha(),"inner":inner}
 raw=json.dumps(payload,sort_keys=True,separators=(",",":"),ensure_ascii=False).encode()
 return {"payload":payload,"sha256":hashlib.sha256(raw).hexdigest()}
def restore(*,state,tape,checkpoint,capacity=3,ttl=20000,input_law="historical",reference=False):
 p=checkpoint.get("payload")
 if not isinstance(p,dict) or set(p)!={"profile","source_manifest_sha256","inner"}:raise ValueError("invalid U1 checkpoint envelope")
 raw=json.dumps(p,sort_keys=True,separators=(",",":"),ensure_ascii=False).encode()
 if hashlib.sha256(raw).hexdigest()!=checkpoint.get("sha256"):raise ValueError("U1 checkpoint SHA256 mismatch")
 if p["profile"]!=PROFILE or p["source_manifest_sha256"]!=_source_sha():raise ValueError("U1 profile/source mismatch")
 pool=BootstrapPool(state,capacity=capacity,budget=len(tape),ttl=ttl,input_tape=tape,input_law=input_law,reference=reference)
 restore_checkpoint(pool,p["inner"])
 if pool.input_tape!=tape:raise ValueError("U1 input tape mismatch")
 return pool
