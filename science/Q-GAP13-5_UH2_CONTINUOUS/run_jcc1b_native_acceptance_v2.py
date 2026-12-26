#!/usr/bin/env python3
"""JCC1b fixed 10-transition protocol v2. No native call during --check.
Only --arm-once can call the frozen native entry, after real main receipts,
a durable local claim, and a matching unique remote claim. No resume/retry.
"""
import gzip
import hashlib
import json
import os
import pathlib
import platform
import re
import secrets
import sys
import tempfile
import time
import urllib.error
import urllib.request

HERE = pathlib.Path(__file__).resolve().parent
ROOT = HERE.parents[1]
REL = "science/Q-GAP13-5_UH2_CONTINUOUS/"
RUNNER = REL + "run_jcc1b_native_acceptance_v2.py"
PREREG = REL + "jcc1b_native_acceptance_prereg_v2.json"
V1 = REL + "jcc1b_native_acceptance_prereg_v1.json"
D60 = REL + "jcc1_v60_independent_result.json"
INIT = REL + "jcc1b_absent10_prestart_d_verified.json"
REVIEW = REL + "JCC1B_NATIVE_V2_REVIEW_RECEIPT.json"
USER = REL + "JCC1B_NATIVE_V2_USER_AUTHORIZATION.json"
REVIEW_REPORT = REL + "JCC1B_NATIVE_V2_ADMISSION_REVIEW.md"
REMOTE_CLAIM = REL + "JCC1B_NATIVE_ONE_SHOT_CLAIM.json"  # same id/path across versions
LOCAL_LOCK = ROOT.parent / ".asm_jcc1b_native10_once"
RUN = ROOT / "artifacts/U1_R_UNIFIED/unified_history_v2/jcc1b_native10_run"
REPO = "www51cy/chatgpt_asm"
PROTOCOL = "JCC1B_NATIVE_10"
CANDIDATE = "JCC1b_W4_synced_H"
ABSENT = 1114112
GRANT = 53248
N = 10

class Refused(RuntimeError):
    pass

def need(ok, label):
    if not ok:
        raise Refused(label)

def canon(x):
    return json.dumps(x, sort_keys=True, separators=(",", ":"), allow_nan=False).encode()

def sha(b):
    return hashlib.sha256(b).hexdigest()

def unique(pairs):
    d = {}
    for k, v in pairs:
        need(k not in d, "duplicate JSON key: " + k)
        d[k] = v
    return d

def load(b):
    return json.loads(b, object_pairs_hook=unique)

def eq(a, b, label):
    need(canon(a) == canon(b), label)

def local(rel):
    p = ROOT / rel
    need(p.resolve() == p and p.is_file(), "file missing/symlink: " + rel)
    return p.read_bytes()

def fsync_dir(p):
    fd = os.open(p, os.O_RDONLY | os.O_DIRECTORY)
    try:
        os.fsync(fd)
    finally:
        os.close(fd)

def persist(path, data):
    # No overwrite; atomically publish only complete data; fsync both inode and parent.
    temp = path.with_name("." + path.name + ".partial")
    fd = os.open(temp, os.O_WRONLY | os.O_CREAT | os.O_EXCL | os.O_NOFOLLOW, 0o600)
    try:
        with os.fdopen(fd, "wb") as f:
            f.write(data)
            f.flush()
            os.fsync(f.fileno())
        os.link(temp, path, follow_symlinks=False)
        fsync_dir(path.parent)
        temp.unlink()
        fsync_dir(path.parent)
    except BaseException:
        # Partial evidence survives; callers must not retry.
        raise

def record(path, obj):
    persist(path, canon(obj) + b"\n")

def durable_mkdir(path):
    path.mkdir(mode=0o700)
    fsync_dir(path.parent)

def host_identity():
    return {
        "hostname": platform.node(), "platform": platform.platform(),
        "python_executable": sys.executable, "python_version": sys.version,
        "boot_identity_sha256": sha(pathlib.Path("/proc/sys/kernel/random/boot_id").read_bytes()),
        "root_path_sha256": sha(os.fsencode(ROOT)),
        "local_claim_path_sha256": sha(os.fsencode(LOCAL_LOCK)),
        "run_path_sha256": sha(os.fsencode(RUN)),
    }

def envelope(img):
    b = canon(img)
    return b'{"image":' + b + b',"sha256":"' + sha(b).encode() + b'"}'

def check_boundary(uh, w, img, digest, checkpoint_sha):
    eq(w.image(), img, "canonical complete image")
    eq(w.digest(), digest, "world digest")
    cp = w.checkpoint()
    eq(cp.hex(), envelope(img).hex(), "canonical full checkpoint bytes")
    eq(sha(cp), checkpoint_sha, "boundary checkpoint SHA256")
    eq(uh.checkpoint_uh2(uh.restore_uh2(cp)).hex(), cp.hex(), "checkpoint restore roundtrip")
    return cp

def relsort(rs):
    return sorted(rs, key=lambda r: (r["actor"], r["address"]))

def expected_event(chain, stage, i):
    before = chain["boundary_images"][i]["world"]
    after = chain["boundary_images"][i+1]["world"]
    rows, h, y = before["base"]["rows"], before["history"], after["base"]["rows"]
    changes = [[[j,k],x,z] for j,row in enumerate(rows) for k,(x,z) in enumerate(zip(row,y[j])) if x != z]
    delta = [[[j,k],x,z] for j,row in enumerate(h) for k,(x,z) in enumerate(zip(row,rows[j])) if x != z]
    keys = sorted({tuple(key) for r in stage["committed"] for key,_ in r["writes"]})
    writes = [{"field":[j,k],"value":y[j][k]} for j,k in keys]
    eq(stage["changed_material"], [{"field":k,"pre":x,"value":z} for k,x,z in changes if 9<=k[1]<101], "D material changes")
    eq(relsort(stage["eligible"]), relsort(stage["committed"]), "D all eligible committed")
    cost = chain["requested_costs"][i]
    return {
        "candidate_id":"U1-R-UH-2", "profile":"unified", "tick":i, "token":ABSENT,
        "before":chain["boundary_world_digests"][i], "after":chain["boundary_world_digests"][i+1],
        "status":"COMMIT", "requested_cost":cost, "charged_cost":cost, "cost":cost,
        "input_changes":[], "age_releases":[], "gate":[], "conflict":[],
        "pre_rel":rows, "history_before":h, "history_after":after["history"], "delta":delta,
        "offered":relsort(stage["offered"]), "activated":relsort(stage["eligible"]),
        "attempted_participating":relsort(stage["committed"]),
        "committed_participating":relsort(stage["committed"]), "accepted":relsort(stage["committed"]),
        "committed_writes":writes, "relation_changes":changes, "latent_cleared":stage["latent_cleared"],
        "image":chain["boundary_images"][i+1],
    }

def check_event(event, expected):
    for k,v in expected.items():
        need(k in event, "native event missing: "+k)
        actual = event[k]
        if k in ("offered","activated","attempted_participating","committed_participating","accepted"):
            actual = relsort(actual)
        eq(actual, v, "native event mismatch: "+k)

def check_preflight():
    need(sys.flags.isolated and sys.dont_write_bytecode, "require python -I -B")
    p = load(local(PREREG))
    eq(p["schema"], "u1r-uh2-jcc1b-native-acceptance-prereg-v2", "schema")
    eq(p["status"], "PREREGISTERED_NOT_AUTHORIZED_NO_RUN", "status")
    eq(p["scope"], {"protocol":PROTOCOL,"candidate":CANDIDATE,"budget_transitions":N,"one_shot":True,"no_retry":True}, "scope")
    eq(p["host_lock"]["identity"],host_identity(),"host identity")
    eq(p["host_lock"]["locked_runner_path"],RUNNER,"runner relative path")
    eq(p["host_lock"]["locked_runner_sha256"],sha(local(RUNNER)),"runner identity")
    eq(pathlib.Path(__file__).resolve().as_posix(),(ROOT/RUNNER).as_posix(),"runner actual path")
    for path,h in p["locked_files"].items():
        eq(sha(local(path)),h,"file hash: "+path)
    old = load(local(V1))
    eq(old["window"],{"external_EOF_after_step10":True,"native_transitions":N,"no_retry":True,"one_shot":True},"v1 window")
    for path,h in {**old["frozen_files"],**old["analysis_locked_files"],old["analysis_evidence"]["path"]:old["analysis_evidence"]["sha256"]}.items():
        eq(sha(local(path)),h,"inherited hash: "+path)
    eq(p["authority_paths"],{"review":REVIEW,"user":USER,"review_report":REVIEW_REPORT,"claim":REMOTE_CLAIM},"authority paths")
    need(not any((ROOT/"bases/U1-R/src/u1r").rglob("*.pyc")), "untrusted cached bytecode; remove only cache files before preflight")
    sys.path.insert(0,str(ROOT/"bases/U1-R/src"))
    from u1r import unified_history_v2 as uh
    eq(pathlib.Path(uh.__file__).resolve().as_posix(), (ROOT/"bases/U1-R/src/u1r/unified_history_v2.py").as_posix(),"actual native module")
    chain = old["predicted_boundary_chain"]
    d = [x for x in load(local(D60))["native_boundary_mapping_predictions"] if x["label"]==CANDIDATE]
    need(len(d)==1,"D candidate")
    d=d[0]
    eq(len(chain["boundary_images"]),N+1,"boundary count")
    eq(len(chain["requested_costs"]),N,"cost count")
    eq(len(d["stages"]),N,"stage count")
    events=[]
    for i,img in enumerate(chain["boundary_images"]):
        b=d["boundary_images"][i]
        eq(img,b["image"],"D boundary image")
        eq(chain["boundary_world_digests"][i],b["world_digest"],"D digest")
        eq(chain["boundary_checkpoint_sha256"][i],b["checkpoint_sha256"],"D checkpoint hash")
        w=uh.restore_uh2(envelope(img))
        check_boundary(uh,w,img,b["world_digest"],b["checkpoint_sha256"])
        eq([w.base.tick,w.base.cursor],[i,i],"tick/cursor")
        eq(list(w.base.tape),[ABSENT]*N,"tape")
        eq(w.base.credit,GRANT if i==0 else GRANT-chain["requested_costs"][i-1],"credit")
        if i<N:
            s=d["stages"][i]
            eq(s["physical_identity"],{"age_identity":True,"gate_identity":True,"input_identity_ABSENT":True,"legal":True,"stage":i},"predicted physical identity")
            eq(chain["requested_costs"][i],s["requested_and_charged_cost"],"D cost")
            eq(s["before_digest"],chain["boundary_world_digests"][i],"D before")
            eq(s["predicted_after_digest"],chain["boundary_world_digests"][i+1],"D after")
            events.append(expected_event(chain,s,i))
    initial=local(INIT)
    eq(initial.hex(),envelope(chain["boundary_images"][0]).hex(),"initial exact bytes")
    eq(sha(initial),old["initial_checkpoint"]["file_sha256"],"initial lock")
    eq(chain["boundary_world_digests"][-1],old["predicted_endpoint"]["world_digest"],"final digest")
    eq(chain["boundary_checkpoint_sha256"][-1],old["predicted_endpoint"]["checkpoint_sha256"],"final checkpoint")
    eq([chain["boundary_images"][-1]["world"]["base"][k] for k in ("tick","cursor","credit")],[10,10,12527],"endpoint")
    return p,uh,chain,events,uh.restore_uh2(initial)

def get_url(url, absent=False):
    # TLS verification is default; no fallback to caller-provided JSON or insecure TLS.
    try:
        req=urllib.request.Request(url,headers={"User-Agent":"ASM-JCC1b-v2","Accept":"application/json" if "api.github.com" in url else "*/*","Cache-Control":"no-cache"})
        with urllib.request.urlopen(req,timeout=15) as r:
            need(r.geturl().startswith(("https://api.github.com/","https://raw.githubusercontent.com/")),"unexpected redirect")
            result=r.read(4_000_001)
            need(len(result)<=4_000_000,"remote receipt too large")
            return result
    except urllib.error.HTTPError as e:
        if absent and e.code==404:
            return None
        raise

def git_sha(v):
    need(type(v) is str and re.fullmatch("[0-9a-f]{40}",v) is not None,"invalid commit SHA")
    return v

def main_head():
    return git_sha(load(get_url("https://api.github.com/repos/"+REPO+"/git/ref/heads/main"))["object"]["sha"])

def remote(ref,path,absent=False):
    return get_url("https://raw.githubusercontent.com/"+REPO+"/"+git_sha(ref)+"/"+path,absent)

def bound_scope(p):
    return {"protocol":PROTOCOL,"candidate":CANDIDATE,"budget_transitions":N,"one_shot":True,"no_retry":True,
            "prereg_sha256":sha(local(PREREG)),"runner_sha256":sha(local(RUNNER)),
            "host":p["host_lock"]["identity"]}

def validate_receipt_fields(p,review,user,review_bytes):
    scope=bound_scope(p)
    eq(review["schema"],"u1r-uh2-jcc1b-v2-review","review schema")
    eq(review["decision"],"ADMIT_JCC1B_NATIVE_10","review decision")
    eq(review["binding"],scope,"review exact binding")
    mode=review["review_mode"]
    need(mode in ("INDEPENDENT_D","MANAGER_REVIEW_USER_ACCEPTED"),"review mode")
    git_sha(review["reviewed_commit"])
    eq(review["report_path"],REVIEW_REPORT,"review report path")
    need(re.fullmatch("[0-9a-f]{64}",review["report_sha256"]) is not None,"review report SHA")
    eq(user["schema"],"u1r-uh2-jcc1b-v2-user-authorization","user schema")
    eq(user["authorized"],True,"explicit authorization")
    eq(user["binding"],scope,"user exact binding")
    eq(user["review_receipt_sha256"],sha(review_bytes),"user binds actual review")
    eq(user["review_mode"],mode,"user review mode")
    need(type(user["verbatim_authorization"]) is str and len(user["verbatim_authorization"].strip())>0,"archived actual user authorization absent")
    if mode=="MANAGER_REVIEW_USER_ACCEPTED":
        eq(user["explicit_acceptance_of_no_third_party_review"],True,"user must explicitly accept review limitation")
    return scope

def authoritative(p, require_absent=True):
    head=main_head()
    for path in (RUNNER,PREREG):
        eq(sha(remote(head,path)),sha(local(path)),"main protocol bytes: "+path)
    rb=remote(head,REVIEW); ub=remote(head,USER)
    review,user=load(rb),load(ub)
    scope=validate_receipt_fields(p,review,user,rb)
    rev=review["reviewed_commit"]
    for path in (RUNNER,PREREG):
        eq(sha(remote(rev,path)),sha(local(path)),"reviewed commit bytes: "+path)
    eq(sha(remote(head,REVIEW_REPORT)),review["report_sha256"],"main review report")
    if require_absent:
        need(remote(head,REMOTE_CLAIM,absent=True) is None,"remote one-shot already consumed")
    return {"head":head,"binding":scope,"review_sha256":sha(rb),"user_sha256":sha(ub),"review_mode":review["review_mode"]}

def check_paths():
    for path in (LOCAL_LOCK,RUN,ROOT/REMOTE_CLAIM):
        need(not path.exists() and not path.is_symlink(),"existing claim/run: "+path.name)
    # Verify writable, fsync-capable parents BEFORE consumption; no real claim.
    for parent in (LOCAL_LOCK.parent,RUN.parent):
        need(parent.resolve()==parent and parent.is_dir(),"invalid run parent")
        with tempfile.TemporaryDirectory(prefix=".jcc1b-write-probe-",dir=parent) as t:
            f=pathlib.Path(t)/"probe"
            persist(f,b"preflight")
            eq(f.read_bytes().hex(),b"preflight".hex(),"durable output probe")

def claim_payload(auth,challenge):
    return {"schema":"u1r-uh2-jcc1b-one-shot-claim-v2","state":"CONSUMED_NO_RETRY",
            "binding":auth["binding"],"review_receipt_sha256":auth["review_sha256"],
            "user_authorization_sha256":auth["user_sha256"],"authority_head":auth["head"],
            "challenge":challenge}

def wait_claim(p,auth,claim):
    # This runs only in the same LIVE process after a durable local claim.
    # The manager creates the one fixed remote path via GitHub create_file, never update/delete.
    deadline=time.monotonic()+180
    while time.monotonic()<deadline:
        head=main_head()
        data=remote(head,REMOTE_CLAIM,absent=True)
        if data is not None:
            eq(load(data),claim,"remote claim identity")
            confirmed=authoritative(p,require_absent=False)
            eq({k:confirmed[k] for k in ("binding","review_sha256","user_sha256","review_mode")},
               {k:auth[k] for k in ("binding","review_sha256","user_sha256","review_mode")},"authority unchanged")
            eq(confirmed["head"],head,"main moved during claim validation")
            return head,sha(data)
        time.sleep(2)
    raise Refused("remote claim timeout; consumed locally; no retry")

def run_steps(uh,chain,expected,w,directory,step,progress):
    # Production passes exactly uh.step_uh2. Tests pass only synthetic D predictions.
    cp=w.checkpoint()
    persist(directory/"boundary_00.json.gz",gzip.compress(cp,mtime=0))
    for i in range(N):
        n=i+1
        cp=check_boundary(uh,w,chain["boundary_images"][i],chain["boundary_world_digests"][i],chain["boundary_checkpoint_sha256"][i])
        record(directory/f"attempt_{n:02d}.json",{"step":n,"before":w.digest(),"before_checkpoint_sha256":sha(cp),"state":"ABOUT_TO_CALL_NO_RETRY"})
        progress["attempted"]=n
        a,event=step(w)  # the only production transition callsite
        progress["returned"]=n
        # FIRST preserve unfiltered event; then exact boundary bytes; only then verify.
        persist(directory/f"event_{n:02d}.json.gz",gzip.compress(canon(event),mtime=0))
        progress["event_persisted"]=n
        actual_cp=a.checkpoint()
        persist(directory/f"boundary_{n:02d}.json.gz",gzip.compress(actual_cp,mtime=0))
        progress["boundary_persisted"]=n
        check_boundary(uh,a,chain["boundary_images"][n],chain["boundary_world_digests"][n],chain["boundary_checkpoint_sha256"][n])
        check_event(event,expected[i])
        record(directory/f"verified_{n:02d}.json",{"step":n,"world_digest":a.digest(),"checkpoint_sha256":sha(actual_cp),"event_sha256":sha(canon(event))})
        progress["verified"]=n
        w=a
    return w

def manifest(directory):
    rows=[]
    for f in sorted(directory.iterdir()):
        if f.name.startswith(".") or f.name=="SHA256SUMS" or not f.is_file():
            continue
        b=f.read_bytes()
        raw=gzip.decompress(b) if f.suffix==".gz" else b
        rows.append(sha(raw)+"  "+(f.stem if f.suffix==".gz" else f.name))
    persist(directory/"SHA256SUMS",("\n".join(rows)+"\n").encode())

def main():
    need(sys.argv[1:] in (["--check"],["--check-remote"],["--arm-once"]),"usage: python -I -B runner --check | --check-remote | --arm-once")
    p,uh,chain,events,w=check_preflight()
    check_paths()
    if sys.argv[1]=="--check":
        print("PASS_ZERO_TRANSITION_CHECK; boundaries=11; native_calls=0")
        return
    if sys.argv[1]=="--check-remote":
        head=main_head()
        for path in (RUNNER,PREREG):
            eq(sha(remote(head,path)),sha(local(path)),"remote protocol bytes: "+path)
        missing={x:remote(head,x,absent=True) is None for x in (REVIEW,USER,REMOTE_CLAIM)}
        print(json.dumps({"head":head,"remote_protocol_matches":True,"absent":missing,"native_calls":0},sort_keys=True))
        return
    # From here real receipts are mandatory and checked before ANY local claim.
    auth=authoritative(p)
    # Preserve a process-specific random challenge; no invocation can resume it.
    challenge=secrets.token_hex(32)
    claim=claim_payload(auth,challenge)
    durable_mkdir(LOCAL_LOCK)  # exclusive fixed host-level namespace
    record(LOCAL_LOCK/"claim.json",claim)
    durable_mkdir(RUN)
    record(RUN/"local_claim.json",claim)
    progress={"attempted":0,"returned":0,"event_persisted":0,"boundary_persisted":0,"verified":0}
    status="FAILED_STOPPED_NO_RETRY"
    error=None
    try:
        print("REMOTE_CLAIM_REQUIRED "+json.dumps(claim,sort_keys=True),flush=True)
        ch,hash_=wait_claim(p,auth,claim)
        record(RUN/"remote_claim_receipt.json",{"commit":ch,"file_sha256":hash_,"path":REMOTE_CLAIM})
        # Identity and source verification completed before claim; verify again before native.
        eq(sha(local(PREREG)),auth["binding"]["prereg_sha256"],"post-claim prereg identity")
        eq(sha(local(RUNNER)),auth["binding"]["runner_sha256"],"post-claim runner identity")
        for path,h in p["locked_files"].items():
            eq(sha(local(path)),h,"post-claim file hash: "+path)
        final=run_steps(uh,chain,events,w,RUN,uh.step_uh2,progress)
        eq(final.digest(),chain["boundary_world_digests"][-1],"final native digest")
        status="PASS_JCC1B_NATIVE_10"
    except BaseException as ex:
        error={"type":type(ex).__name__,"detail":str(ex)}
    finally:
        record(RUN/"result.json",{"state":status,"counts":progress,"attempt_with_unknown_return":progress["attempted"]>progress["returned"],
                                  "budget":N,"no_retry":True,"error":error})
        manifest(RUN)
    need(status=="PASS_JCC1B_NATIVE_10","stopped; preserve evidence; no retry")

if __name__=="__main__":
    try:
        main()
    except (Refused, OSError, ValueError, KeyError, urllib.error.URLError) as e:
        print("REFUSED/STOPPED: "+str(e),file=sys.stderr)
        raise SystemExit(2)
