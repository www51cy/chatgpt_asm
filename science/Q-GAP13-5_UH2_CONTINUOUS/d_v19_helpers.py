#!/usr/bin/env python3
"""Independent D helpers for v19 candidate tests. No native steps, local fixtures only."""
import hashlib, json, os, subprocess, sys, types
from pathlib import Path

TESTROOT = Path('/root/d_v19_audit/v19fix/code')
SCI = TESTROOT / 'science/Q-GAP13-5_UH2_CONTINUOUS'
if str(TESTROOT / 'bases/U1-R/src') not in sys.path:
    sys.path.insert(0, str(TESTROOT / 'bases/U1-R/src'))
if str(SCI) not in sys.path:
    sys.path.insert(0, str(SCI))
import uh2_segment_archive as archive
import uh2_i08_segment_publication as pub
import uh2_origin200_long_runner as r
from verify_uh2_segment_archive import read_source as _read_source

_RZ, _UNITS = _read_source()

def sha(b): return hashlib.sha256(b).hexdigest()
def canon(x): return json.dumps(x, sort_keys=True, separators=(',', ':'), allow_nan=False).encode()

def git(args, cwd, env=None, check=True, input=None):
    e = dict(os.environ)
    if env:
        e.update(env)
    p = subprocess.run(['git', '-C', str(cwd), *args], capture_output=True, env=e, input=input)
    if check and p.returncode != 0:
        raise RuntimeError('git failed ' + ' '.join(args) + ': ' + p.stderr.decode(errors='replace'))
    return p

def git_out(cwd, *args, env=None):
    return git(list(args), cwd, env=env).stdout.decode().strip()

def fixed_env(**extra):
    e = dict(os.environ)
    e.update({'GIT_AUTHOR_NAME':'fixture','GIT_AUTHOR_EMAIL':'fixture@example.invalid',
              'GIT_COMMITTER_NAME':'fixture','GIT_COMMITTER_EMAIL':'fixture@example.invalid',
              'GIT_AUTHOR_DATE':'2000-01-01T00:00:00+0000','GIT_COMMITTER_DATE':'2000-01-01T00:00:00+0000'})
    e.update(extra)
    return e

def snapshot_tree(root):
    root = Path(root)
    out = {}
    if not root.exists():
        return out
    for p in sorted(root.rglob('*')):
        if p.is_file():
            out[str(p.relative_to(root))] = sha(p.read_bytes())
    return out

def own_objects(repo):
    """List own loose and packed objects in repo's object directory (excluding alternates)."""
    repo = Path(repo)
    od = repo / '.git' / 'objects'
    if not od.is_dir():
        od = repo / 'objects'
    if not od.is_dir():
        return {}
    oids = set()
    for d in od.iterdir():
        if d.is_dir() and len(d.name) == 2 and all(c in '0123456789abcdef' for c in d.name):
            for f in d.iterdir():
                if f.is_file() and len(f.name) == 38 and all(c in '0123456789abcdef' for c in f.name):
                    oids.add(d.name + f.name)
    packdir = od / 'pack'
    if packdir.is_dir():
        for idx in sorted(packdir.glob('*.idx')):
            out = git_out(repo, 'verify-pack', '-v', str(idx))
            for line in out.splitlines():
                parts = line.split()
                if len(parts) >= 2 and len(parts[0]) == 40 and all(c in '0123456789abcdef' for c in parts[0]) and parts[1] in ('commit','tree','blob','tag'):
                    oids.add(parts[0])
    result = {}
    if not oids:
        return result
    raw = git(['cat-file', '--batch-check=%(objectname) %(objecttype)'], repo,
              input=('\n'.join(sorted(oids)) + '\n').encode()).stdout
    for line in raw.decode().splitlines():
        parts = line.split()
        if len(parts) == 2:
            result[parts[0]] = parts[1]
    return result

def describe_repo(repo):
    objs = own_objects(repo)
    counts = {}
    for t in objs.values():
        counts[t] = counts.get(t, 0) + 1
    return dict(counts=counts, total=len(objs), oids=objs)

def git_blob_oid(raw):
    return hashlib.sha1(b'blob ' + str(len(raw)).encode() + b'\0' + raw).hexdigest()

def cache_fixture(base, tag, n_units=8, size=4, loose=False):
    base = Path(base)
    b = base / tag
    b.mkdir(parents=True, exist_ok=True)
    bare = b / 'bare.git'
    subprocess.run(['git', 'init', '--bare', '-q', str(bare)], check=True)
    cfg = [('uploadpack.allowFilter', 'true'), ('uploadpack.allowAnySHA1InWant', 'true')]
    if loose:
        cfg += [('receive.unpackLimit', '999999'), ('transfer.unpackLimit', '1')]
    for k, v in cfg:
        git(['config', k, v], bare)
    scratch = b / 'scratch'; scratch.mkdir()
    local = b / 'local'; cold = b / 'cold'
    receipts = b / 'receipts'
    storage = r.RunStorage(bounded_scratch_root=scratch, bounded_scratch_cap=64 << 20)
    with storage.archive_writes(archive):
        archive.ingest(local, _RZ, sha(archive.raw(_RZ)), _UNITS[:n_units], size)
        _, init_head = archive.begin(cold, _RZ, sha(archive.raw(_RZ)), size)
    root = sha(archive.raw(_RZ))
    runid = 'fixture-v19-' + tag
    branch = 'run/uh2-origin200-' + runid
    (b / 'root.gz').write_bytes(_RZ)

    def make_pub(scratch_path=None, storage_obj=None, receipt_dir=None, initial_head=init_head, bare_obj=None):
        sp = Path(scratch_path) if scratch_path is not None else scratch
        st = storage_obj if storage_obj is not None else storage
        rc = receipt_dir
        barec = Path(bare_obj) if bare_obj is not None else bare
        pp = pub.Publisher(r.PUBLICATION_URL, branch, None, sp / 'work', st, root, size, runid,
                           allow_production=True, initial_state_head=initial_head, receipt_dir=rc)
        og = pp.git
        def lg(*args, cwd=None, env=None):
            a = [barec.as_uri() if x == r.PUBLICATION_URL else x for x in args]
            if 'commit' in a:
                e = dict(os.environ if env is None else env, GIT_AUTHOR_DATE='2000-01-01T00:00:00+0000',
                         GIT_COMMITTER_DATE='2000-01-01T00:00:00+0000')
                return og(*a, cwd=cwd, env=e)
            return og(*a, cwd=cwd, env=env)
        pp.git = lg
        return pp

    return dict(base=b, bare=bare, scratch=scratch, local=local, cold=cold, receipts=receipts,
                storage=storage, root=root, size=size, runid=runid, branch=branch, init_head=init_head,
                make_pub=make_pub, n_units=n_units)

def inject_final_failure(p):
    orig = p.fresh
    def fail_final(d, expected, seg, base=None):
        if d.name == 'final':
            raise RuntimeError('Git operation failed: fetch exit=128')
        return orig(d, expected, seg, base=base)
    p.fresh = fail_final
    return orig

def derive_remote_expectation(fx, receipt_path):
    r1 = json.loads(Path(receipt_path).read_bytes())
    chain1 = sha(Path(receipt_path).read_bytes())
    tip = git_out(fx['bare'], 'rev-parse', 'refs/heads/' + fx['branch'])
    staged = git_out(fx['bare'], 'rev-parse', tip + '^')
    prev = git_out(fx['bare'], 'rev-parse', staged + '^')
    st = json.loads(git(['show', tip + ':data/STATE.json'], fx['bare']).stdout)
    exp = dict(remote_state=st, remote_published_commit=tip,
               remote_staged_commit=staged, remote_previous_published_commit=prev)
    return dict(r1=r1, chain1=chain1, tip=tip, staged=staged, prev=prev, st=st, exp=exp,
                initial_head=r1['previous_published_commit'])

def strip_mount(path):
    path = Path(path)
    if path.exists() and os.path.ismount(path):
        subprocess.run(['umount', str(path)], check=True)

def cleanup_mount_dir(path):
    path = Path(path)
    if path.exists() and os.path.ismount(path):
        subprocess.run(['umount', str(path)], check=True)
    if path.exists():
        try:
            path.rmdir()
        except OSError:
            pass

def read_source_units():
    return _RZ, _UNITS
