"""Candidate for M7-T incomplete-observation fallback only; not a live runner.
Keep each original byte/hash check; coalesce global lease checks in bounded 17-object batches.
Install only on a separately frozen candidate after D review. No advance/confirm/DB write in this module.
"""
import hashlib, os, inspect, textwrap

def H(b):
    return hashlib.sha256(b).hexdigest()

def need(ok, msg):
    if not ok:
        raise ValueError(msg)

def packed_verify(reader, pending):
    """Exact Mixed.read byte/hash validation, one global guard before/after each batch.
    Do not expose unchecked bytes. Any failure propagates and invalidates the caller's run.
    No replacement of the original resident guard, current DB or authority.
    """
    need(0 < len(pending) <= 17, 'packed batch bound')
    reader.guard()
    for path, expected in pending:
        need(reader.packed(path), 'not packed')
        g = (int(path.name[:12])-1)//272
        fd, start, rows = reader.cache[g]
        off, size, digest = rows[str(path.relative_to(reader.w))]
        b = os.pread(fd, size, start+off)
        need(len(b)==size and H(b)==digest==expected, 'packed observation identity')
    reader.guard()

def candidate_method(original, original_globals=None):
    """Adapt the exact effective Tail._obs_complete source, preserving all other statements.
    Caller supplies the original *source-backed* method or exact captured source text;
    no generic monkey patching of guards. Only this method should be replaced.
    """
    s = textwrap.dedent(original if isinstance(original,str) else inspect.getsource(original))
    replacements = [
        ("complete = True\n    for i in range(1, u + 1):",
         "complete = True\n    pending = []\n    for i in range(1, u + 1):"),
        ("require(H(self.reader.read(p))==h,'packed observation identity');continue",
         "pending.append((p,h))\n            if len(pending)==17:\n                packed_verify(self.reader,pending);pending.clear()\n            continue"),
        ("if i in self.obs_sealed and self.seals.check_path(p, h):",
         "if pending:\n            packed_verify(self.reader,pending);pending.clear()\n        if i in self.obs_sealed and self.seals.check_path(p, h):"),
        ("return complete and len(self.obs_sealed) == u and len(self.snap_obs) == u",
         "if pending:\n        packed_verify(self.reader,pending);pending.clear()\n    return complete and len(self.obs_sealed) == u and len(self.snap_obs) == u"),
    ]
    for a,b in replacements:
        need(s.count(a)==1, 'exact source adapter: '+a)
        s=s.replace(a,b)
    ns={'packed_verify':packed_verify}
    if original_globals is not None or not isinstance(original,str):
        ns.update(original_globals if original_globals is not None else original.__globals__)
        ns['packed_verify']=packed_verify
    else:
        # Source-only test harness binds real store.Invalid explicitly.
        ns.update(H=H, require=need, Invalid=ValueError, name=lambda i:f'{i:012d}.unit')
    exec(compile(s,'<I08 bounded packed-observation fallback>','exec'),ns)
    return ns['_obs_complete'], s


def tail_source(base_source):
    """Reconstruct the exact M7 Tail source adapter, correcting no other behavior."""
    src=textwrap.dedent(base_source)
    a="if i in self.obs_sealed and self.seals.check_path(p, h):"
    b="if i in self.obs_sealed and self.reader.packed(p):\n            require(H(self.reader.read(p))==h,'packed observation identity');continue\n        "+a
    need(src.count(a)==1,'M7 Tail source adapter')
    return src.replace(a,b)

def build_for_resident(m, cls):
    """Construct, but DO NOT install, against the current actual class.
    Reject if the old effective method does not match the exact M7 source adapter.
    Caller must pin original module/source identities and independently review the new class.
    """
    original=cls._obs_complete
    src=tail_source(inspect.getsource(m.StreamingResident._obs_complete))
    g=dict(original.__globals__);exec(compile(src,'<I08 exact old Tail>', 'exec'),g)
    old=g['_obs_complete'].__code__;actual=original.__code__
    for field in ('co_code','co_consts','co_names','co_varnames'):
        need(getattr(old,field)==getattr(actual,field),'unexpected effective observation method '+field)
    candidate,_=candidate_method(src,original.__globals__)
    return candidate
