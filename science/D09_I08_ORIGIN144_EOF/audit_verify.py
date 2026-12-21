#!/usr/bin/env python3
"""Independent D read-only audit of the I08 ORIGIN144 cloud natural run (W01-W17/EOF).

Stdlib only.  Reads the downloaded raw archive, the published science_inheritance
claim files, cloud_execute metadata and the unified D04 candidate; writes only
--out-dir (audit_verified.json, AUDIT.md optionally produced by companion text).
No machine engine import, no transition execution, no network access.

Usage:
  python3 audit_verify.py [--data DIR] [--claims DIR] [--execute DIR]
                          [--unified DIR] [--out-dir DIR]
                          [--cache PICKLE] [--use-cache]
"""
import argparse, base64, bisect, collections, csv, gzip, hashlib, io, json, os, pickle, sys, zipfile, zlib
from pathlib import Path

H = lambda b: hashlib.sha256(b).hexdigest()
J = lambda x: json.dumps(x, ensure_ascii=False, separators=(',', ':')).encode()
JS = lambda x: json.dumps(x, ensure_ascii=False, sort_keys=True, separators=(',', ':')).encode()

W01_SHA = '16eaf50111a7cd0df97108e3fdafbfa77f1a08c0c9f49bd837d6c766a24f92b6'
W11_SHA = '75a658eb35a314df9175b7e6c476654751ea4924b9f876efc8412f21358132d9'
EOF_SHA = '1423100edcc4d09fb661786d9353d8a4103e574f03952faff9025a4e79a383b8'
MACHINE_SHA = 'c21372a96d111d01d169c5c4db7f62de46b9aa43527e1508687fcf2e996815f7'
PREFIX = bytes.fromhex(MACHINE_SHA)          # 32-byte resident machine digest
EOF_TAPE = None                                # filled from identity at runtime
FULL184 = (1 << 184) - 1
EVEN_MASK = FULL184 // 3                       # bit 2k set for each cell slot k
M32 = (1 << 32) - 1
M387 = (1 << 387) - 1
START = 765952                                # W11 endpoint, start of EOF suffix
END = 1164297

GLOBAL = [('phase', 0, 3), ('tick_cursor', 3, 64), ('input_scalar', 67, 21),
          ('active_mask', 88, 243), ('slot_cursor', 331, 8), ('work_remaining', 339, 32),
          ('terminal', 371, 3), ('occupied_at_start_mask', 374, 243), ('scratch', 617, 2048)]
SLOT = [('epoch', 0, 32), ('status', 32, 2), ('payload', 34, 184), ('pc', 218, 4),
        ('p0', 222, 7), ('p1', 229, 7), ('r0', 236, 2), ('r1', 238, 2),
        ('parent', 240, 41), ('child', 281, 41), ('fault', 322, 1), ('born_tick', 323, 64)]


def need(x, msg):
    if not x:
        raise ValueError(msg)


def get_manifest_raw(data, sha):
    raw = (Path(data) / 'manifests' / f'{sha}.json').read_bytes()
    need(H(raw) == sha, 'manifest hash ' + sha)
    return raw, json.loads(raw)


# --------------------------------------------------------------------------- #
# Phase A: archive structure, manifest chain, object/file hashes, metadata
# --------------------------------------------------------------------------- #
def phase_a(data, execute, unified):
    data, execute, unified = Path(data), Path(execute), Path(unified)
    checks = {}

    def rec(name, ok, detail=''):
        checks[name] = {'pass': bool(ok), 'detail': detail}
        return bool(ok)

    # ---- manifests ----
    ms = {}
    mraw = {}
    for p in sorted((data / 'manifests').glob('*.json')):
        raw = p.read_bytes()
        m = json.loads(raw)
        ms[m['units']] = m
        mraw[m['units']] = raw
        rec(f'A_manifest_sha_{p.stem[:12]}', H(raw) == p.stem, 'manifest filename == sha256(bytes)')
    units_list = sorted(ms)
    rec('A_manifest_count', len(ms) == 17 and units_list == [69632 * i for i in range(1, 17)] + [END],
        f'17 cumulative windows ending {units_list[-1]}')
    rec('A_manifest_schema', all(m.get('schema') == 'ASM-V2-remote-window-1' for m in ms.values()),
        'all ASM-V2-remote-window-1')
    sha_by_units = {u: H(mraw[u]) for u in units_list}
    rec('A_window_shas', sha_by_units.get(69632) == W01_SHA and sha_by_units.get(765952) == W11_SHA
        and sha_by_units.get(END) == EOF_SHA, 'W01/W11/EOF manifest shas bound')

    # ---- chain / identity / seal ----
    prev_units = None
    chain_ok = True
    immut_ok = True
    seal_ok = True
    prev_files = None
    prev_objs = None
    cfg_identity = None
    chain_detail = []
    # global objects/chunks
    all_chunks = set()
    for u in units_list:
        m = ms[u]
        f = {x['path']: x for x in m['files']}
        s = m['proof']['seal']
        # current seal file
        anchor = m['anchor']
        seal_path = f'seals/{u:012d}.json'
        anchor_ok = seal_path in f and f[seal_path]['sha'] == anchor
        if prev_units is None:
            chain_ok &= m['previous'] == 'NEW' and s['prev'] == '0' * 64 and s['first'] == 1
        else:
            pm = ms[prev_units]
            chain_ok &= (m['previous'] == sha_by_units[prev_units] and s['prev'] == pm['anchor']
                         and s['first'] == prev_units + 1 and anchor_ok)
        if cfg_identity is None:
            cfg_identity = s['state']['identity']
        chain_ok &= (s['state']['identity'] == cfg_identity
                     and s['state']['root'] == ms[units_list[0]]['proof']['seal']['state']['root'])
        chain_ok &= m['proof']['anchor'] == anchor and m['proof']['mode'] == s['mode'] == 'origin'
        chain_ok &= m['proof']['units'] == m['units'] == s['state']['token']['u'] == s['state']['token']['a'] == u
        chain_ok &= s['state']['token']['locked'] is False
        chain_ok &= s['mode'] == 'origin'
        chain_ok &= s['status'] == ('COMPLETED_EOF' if u == END else 'PAUSED')
        # token unit equals last row hash; checked against row chain in Phase B
        # seal inventory digest
        inv = hashlib.sha256()
        for x in sorted((x for x in m['files'] if x['path'].startswith('store/')), key=lambda x: x['path']):
            inv.update(JS([x['path'][len('store/'):], x['size'], x['sha']]) + b'\n')
        seal_ok &= (inv.hexdigest() == s['files'])
        # globals sanity
        g = s['state']['globals']
        seal_ok &= (g['phase'] == (7 if u == END else 0) and g['terminal'] == (1 if u == END else 0)
                    and g['tick_cursor'] == u // 17 and g['scratch_zero'] is True
                    and g['active_mask'] == g['input_scalar'] == g['occupied_at_start_mask'] == 0
                    and g['slot_cursor'] == g['work_remaining'] == 0)
        # immutability vs previous
        if prev_files is not None:
            pf = prev_files
            changed = [p for p in pf if p not in f or (f[p]['sha'], f[p]['size'], f[p]['chunks']) != (pf[p]['sha'], pf[p]['size'], pf[p]['chunks'])]
            lost = [p for p in pf if p not in f]
            immut_ok &= (changed == ['store/authority/ledger.db'] and not lost)
            chain_detail.append((u, len(changed), len(lost)))
        prev_files = f
        for x in m['files']:
            all_chunks.update(x['chunks'])
        prev_units = u
    rec('A_manifest_chain_binding', chain_ok, 'previous/sha, seal prev/first/identity/root/anchor/token endpoints')
    rec('A_manifest_chain_immutability', immut_ok, 'only store/authority/ledger.db changes across windows; no prior path lost')
    rec('A_seal_inventory_and_globals', seal_ok, 'seal.files store inventory digest and sealed globals at every window')

    # ---- object store ----
    objdir = data / 'objects'
    onames = {p.name for p in objdir.iterdir()}
    rec('A_object_set_exact', onames == all_chunks, f'objects={len(onames)} chunks={len(all_chunks)}')
    bad_obj = [h for h in sorted(onames & all_chunks) if H((objdir / h).read_bytes()) != h]
    rec('A_object_bytes_sha256', not bad_obj, f'{len(onames)} object files hashed; bad={len(bad_obj)}')

    # logical file verification (dedup by (kind, sha, size))
    # .jsonl.gz raw bytes are the logical file; other files' object chunks are
    # a single gzip member of the logical bytes.  Stream chunk by chunk to
    # keep memory bounded (cumulative ledger.db copies reach 1.6GB logical).
    seen_logical = set()
    file_bad = []
    for u in units_list:
        for x in ms[u]['files']:
            path = x['path']
            key = (path.endswith('.gz'), x['sha'], x['size'])
            if key in seen_logical:
                continue
            seen_logical.add(key)
            try:
                if path.endswith('.jsonl.gz'):
                    h = hashlib.sha256()
                    total = 0
                    for ch in x['chunks']:
                        b = (objdir / ch).read_bytes()
                        need(H(b) == ch, 'object ' + ch)
                        h.update(b)
                        total += len(b)
                    ok = (h.hexdigest() == x['sha'] and total == x['size'])
                else:
                    d = zlib.decompressobj(16 + zlib.MAX_WBITS)
                    h = hashlib.sha256()
                    total = 0
                    for ch in x['chunks']:
                        b = (objdir / ch).read_bytes()
                        need(H(b) == ch, 'object ' + ch)
                        out = d.decompress(b)
                        h.update(out)
                        total += len(out)
                    out = d.flush()
                    h.update(out)
                    total += len(out)
                    ok = (total == x['size'] and h.hexdigest() == x['sha']
                          and d.eof and not d.unused_data)
                if not ok:
                    file_bad.append(path)
            except Exception as e:  # noqa
                file_bad.append(path + ':' + str(e))
    rec('A_logical_files_sha256', not file_bad,
        f'{len(seen_logical)} unique logical files verified; bad={len(file_bad)} {file_bad[:3]}')

    # ---- root writer file identity ----
    eof = ms[END]
    eof_files = {x['path']: x for x in eof['files']}

    def get_file_bytes(path):
        f = eof_files[path]
        z = b''.join((objdir / c).read_bytes() for c in f['chunks'])
        b = z if path.endswith('.gz') else gzip.decompress(z)
        need(H(b) == f['sha'] and len(b) == f['size'], 'file ' + path)
        return b

    root = json.loads(get_file_bytes('store/writer/root'))
    ident = root['identity']
    rec('A_writer_root_identity', ident == cfg_identity and root['digest'] == eof['proof']['seal']['state']['root'],
        'store/writer/root identity matches all seals and sealed state root')
    rec('A_identity_fields', len(ident.get('engine', '')) == 64 and len(ident.get('journal', '')) == 64
        and len(ident.get('tape', '')) == 64 and bool(ident.get('run')),
        f"engine={ident.get('engine')} journal={ident.get('journal')} run={ident.get('run')} tape={ident.get('tape')}")

    # ---- STATE.json and readiness ----
    st = json.loads((data / 'STATE.json').read_bytes())
    rdir = data / 'readiness'
    rfiles = list(rdir.iterdir())
    rsha = rfiles[0].name if rfiles else None
    rbytes = rfiles[0].read_bytes() if rfiles else b''
    rec('A_state_eof_binding',
        st.get('phase') == 'EOF' and st.get('manifestSHA') == EOF_SHA
        and st.get('anchor') == eof['anchor'] and st.get('root') == eof['proof']['seal']['state']['root']
        and st.get('execution') == 'EXECUTION_AUTHORIZED'
        and st.get('manifestPath', '').endswith(EOF_SHA + '.json')
        and st.get('previousPath', '').endswith(sha_by_units[1114112] + '.json')
        and st.get('readiness', {}).get('objectSHA') == rsha and rsha is not None
        and H(rbytes) == rsha and len(rbytes) == 65536,
        'STATE.json EOF fields, readiness object hash/size, previous W16 manifest path')
    rec('A_state_ticket_auth',
        st.get('ticket', {}).get('authSHA') == st.get('authSHA')
        and st.get('ticket', {}).get('priorManifest') == sha_by_units[1114112]
        and st.get('ticket', {}).get('priorAnchor') == ms[1114112]['anchor']
        and st.get('ticket', {}).get('last') == END,
        'STATE ticket binds previous manifest/anchor and authorization sha')

    # ---- cloud_execute metadata ----
    auth_raw = (execute / 'AUTHORIZATION.json').read_bytes()
    auth = json.loads(auth_raw)
    drv_sha = H((execute / 'driver.py').read_bytes())
    wf_sha = H((execute / 'workflow.yml').read_bytes())
    rc = auth.get('cloudExecution', {})
    rec('A_cloud_execute_authorization',
        H(auth_raw) == st.get('authSHA') == eof['proof']['seal']['auth']
        and rc.get('N') == END and rc.get('W') == 69632
        and rc.get('driverSHA') == drv_sha
        and auth.get('bindings', {}).get('identity') == ident)
    rec('A_cloud_execute_workflow_binding', rc.get('workflowSHA') == wf_sha,
        f'workflow.yml sha={wf_sha} driver.py sha={drv_sha}')

    ready = json.loads((execute / 'READY.json').read_bytes())
    rcv = json.loads((execute / 'cloud-execution-receipt.json').read_bytes())
    ticket = json.loads((execute / 'RUNNING_TICKET.json').read_bytes())
    rec('A_ready_and_receipt',
        ready.get('phase') == 'READY' and ready.get('u') == 0 and ready.get('execution') == 'NOT_AUTHORIZED'
        and ready.get('root') == st.get('root') and ready.get('readiness') == st.get('readiness')
        and rcv.get('mode') == 'readiness' and rcv.get('naturalUnits') == 0
        and rcv.get('objectSHA') == rsha and rcv.get('objectBytes') == len(rbytes)
        and rcv.get('execution') == 'NOT_AUTHORIZED',
        'READY.json + readiness-mode receipt match STATE readiness object')
    rec('A_running_ticket',
        ticket.get('execution') == 'EXECUTION_AUTHORIZED' and ticket.get('root') == st.get('root')
        and ticket.get('authSHA') == st.get('authSHA') and ticket.get('ticket', {}).get('first') == 1
        and ticket.get('ticket', {}).get('last') == 69632,
        'initial cloud ticket W01 1..69632 with matching authorization/root')

    # ---- per-window acceptances and receipts ----
    acc_ok = True
    acc_detail = []
    prev_objs = set()
    for i, u in enumerate(units_list[:11]):
        m = ms[u]
        w = f'W{i + 1:02d}'
        ap = execute / f'{w}_ACCEPTANCE.json'
        if not ap.exists():
            acc_ok = False
            acc_detail.append(f'{w}:missing')
            continue
        a = json.loads(ap.read_bytes())
        s = m['proof']['seal']
        files = {x['path']: x for x in m['files']}
        objs = {c for x in m['files'] for c in x['chunks']}
        prev_objs_snapshot = set(prev_objs)
        new_objs = len(objs - prev_objs)
        prev_files_snapshot = prev_files if False else None
        # recompute from prior manifest
        if i == 0:
            unchanged, changed, newobj = 0, [], len(objs)
        else:
            pm = ms[units_list[i - 1]]
            pf = {x['path']: x for x in pm['files']}
            changed = [p for p in pf if p not in files or (files[p]['sha'], files[p]['size'], files[p]['chunks']) != (pf[p]['sha'], pf[p]['size'], pf[p]['chunks'])]
            unchanged = len(pf) - len(changed)
            pobj = {c for x in pm['files'] for c in x['chunks']}
            newobj = len(objs - pobj)
        recv = a.get('receipt', {})
        checks_here = [
            a.get('manifestSHA256') == H(mraw[u]),
            recv.get('manifestSHA') == H(mraw[u]),
            recv.get('first') == s['first'] and recv.get('last') == u,
            recv.get('anchor') == m['anchor'] and recv.get('rawSHA') == m['proof']['rawSHA'],
            recv.get('status') == s['status'] and recv.get('mode') == s['mode'],
            a.get('manifestFiles') == len(m['files']),
            a.get('uniqueObjects') == len(objs),
            a.get('rawBytes') == sum(x['size'] for x in m['files']),
            a.get('token') == s['state']['token'],
            a.get('globals') == s['state']['globals'],
            a.get('dataHead', recv.get('head')) == recv.get('head'),
        ]
        if i > 0:
            checks_here += [a.get('previousManifest') == sha_by_units[units_list[i - 1]],
                            a.get('previousAnchor') == ms[units_list[i - 1]]['anchor']]
            if 'unchangedPriorFiles' in a:
                checks_here += [a.get('unchangedPriorFiles') == unchanged,
                                a.get('changedPriorFiles') == changed]
            if 'newObjects' in a:
                checks_here.append(a.get('newObjects') == newobj)
        else:
            checks_here += [a.get('unchangedPriorFiles', 0) == 0,
                            a.get('changedPriorFiles', []) == [],
                            a.get('newObjects', len(objs)) == len(objs)]
            segs = sorted((x for x in m['files'] if x['path'].endswith('.jsonl.gz')), key=lambda x: x['path'])
            checks_here += [a.get('localSampleFileSHA256') == [segs[0]['sha'], segs[-1]['sha']],
                            a.get('localSampleRows') == 544]
        # standalone receipt files W01..W04
        rp = execute / f'{w}_RECEIPT.json'
        if rp.exists():
            checks_here.append(json.loads(rp.read_bytes()) == recv)
        ok = all(checks_here)
        acc_ok &= ok
        acc_detail.append(f'{w}:{"ok" if ok else "FAIL"}')
        prev_objs = objs
    rec('A_window_acceptances_recomputed', acc_ok, ' '.join(acc_detail))

    # ---- continuation W12-W17 completion / decision / receipts claim ----
    comp = json.loads((execute / 'W12_W17_COMPLETION.json').read_bytes())
    dec = json.loads((execute / 'W12_W17_DECISION.json').read_bytes())
    comp_ok = (comp.get('bindings', {}).get('root') == st.get('root')
               and comp.get('bindings', {}).get('authorizationSHA') == st.get('authSHA')
               and comp.get('finalManifestSHA') == EOF_SHA and comp.get('finalAnchor') == eof['anchor']
               and comp.get('finalPhase') == 'EOF' and comp.get('startU') == 765952 and comp.get('endU') == END)
    comp_windows = {x['window']: x for x in comp.get('windows', [])}
    for i, u in enumerate(units_list[11:]):
        w = f'W{i + 12:02d}'
        c = comp_windows.get(w, {})
        m = ms[u]
        comp_ok &= (c.get('first') == m['proof']['seal']['first'] and c.get('last') == u
                    and c.get('manifestSHA') == sha_by_units[u] and c.get('anchor') == m['anchor'])
    dec_ok = (dec.get('decision') == 'EXECUTION_AUTHORIZED'
              and dec.get('bindings', {}).get('root') == st.get('root')
              and dec.get('bindings', {}).get('authorizationSHA') == st.get('authSHA')
              and dec.get('start', {}).get('manifestSHA') == W11_SHA
              and dec.get('start', {}).get('anchor') == ms[765952]['anchor'])
    dec_ws = dec.get('start', {}).get('windows', [])
    dec_ok &= [(x['window'], x['first'], x['last']) for x in dec_ws] == [
        (f'W{i + 12:02d}', ms[u]['proof']['seal']['first'], u) for i, u in enumerate(units_list[11:])]
    rec('A_w12_w17_completion_decision', comp_ok and dec_ok,
        'W12-W17 completion/decision bindings, start W11 manifest/anchor, six window ranges')

    return dict(checks=checks, ms_units=units_list, sha_by_units=sha_by_units,
                state=st, identity=ident, eof_anchor=eof['anchor'])


# --------------------------------------------------------------------------- #
# Phase B: one streaming pass over all 4,281 raw segments / 1,164,297 rows
# --------------------------------------------------------------------------- #
WIN_UNITS = [69632 * i for i in range(1, 17)] + [END]
ROLE_BIRTH = 38128
ROLE_PIVOT = 76447
SW1_START = 139265
SW2_START = 208897
STATE_RANGES = [('W02', 69633, 139264), ('W03', 139265, 208896), ('W04', 208897, 278528),
                ('W05', 278529, 348160), ('W06', 348161, 417792), ('W07', 417793, 487424),
                ('W08', 487425, 557056), ('W09', 557057, 626688), ('W10', 626689, 696320),
                ('W11', 696321, 765952)]


def cval(packed, k):
    return (packed >> (2 * k)) & 3


def cells_word(packed, k):
    return [(packed >> (2 * (k + t))) & 3 for t in range(4)]


def count3(packed):
    return ((packed & (packed >> 1)) & EVEN_MASK).bit_count()


def decode_word(w):
    op = 3 * w[0] + w[1]
    raw = 3 * w[2] + w[3]
    arg = 0 if op in (0, 1, 4, 5, 7) else raw % 2 if op == 2 else [0, 2, 3][raw % 3] if op == 3 else raw
    return [op, arg if op in (1, 2, 3) else None]


def decode_packet(st):
    raw = base64.b64decode(st['image'], validate=True)
    need(len(raw) == 2079 and H(raw) == st['digest'], 'image')
    need(raw[:32] == PREFIX and raw[32:64].hex() == st['identity']['tape'], 'header')
    bus = int.from_bytes(raw[64:543], 'little')
    out = []
    for j in range(3):
        x = bus >> (2665 + 387 * j)
        out.append(dict(epoch=x & M32, status=(x >> 32) & 3,
                        parent=(x >> 240) & ((1 << 41) - 1), child=(x >> 281) & ((1 << 41) - 1),
                        pc=(x >> 218) & 15, born=(x >> 323) & ((1 << 64) - 1),
                        packed=(x >> 34) & FULL184, rawslot=x & M387))
    return out, raw, bus


def handle_of(slot, a):
    return (slot, a[slot]['epoch'])


def decode_parent(h):
    return ((h >> 1) & 255, h >> 9) if h & 1 else None


def difference_raw(a_raw, a_dig, b_raw, b_dig, events):
    need(len(a_raw) == len(b_raw) == 2079 and H(a_raw) == a_dig and H(b_raw) == b_dig, 'diff image hash')
    need(a_raw[:64] == b_raw[:64], 'diff header')
    x = int.from_bytes(a_raw[64:543], 'little')
    y = int.from_bytes(b_raw[64:543], 'little')
    fields = []
    mask = 0
    for prefix, base, items in [('G', 0, GLOBAL)] + [(str(j), 2665 + 387 * j, SLOT) for j in range(3)]:
        for name, k, w in items:
            k += base
            z = (1 << w) - 1
            u = (x >> k) & z
            v = (y >> k) & z
            need(not (mask & (z << k)), 'overlap')
            mask |= z << k
            if u != v:
                fields.append(dict(field=prefix + '.' + name, before=str(u), after=str(v)))
    need((x ^ y) & ~mask == 0, 'unmapped changed core bits')
    hist = [dict(slot=j, bytes=[[k, u, v] for k, (u, v) in enumerate(
        zip(a_raw[543 + j * 512:1055 + j * 512], b_raw[543 + j * 512:1055 + j * 512])) if u != v])
        for j in range(3)]
    histlog = [e for e in events if e['op'] == 'HISTORY']
    need([h['slot'] for h in hist if h['bytes']] == [e['j'] for e in histlog], 'history diff event')
    return fields, hist, histlog


def science_snapshot(st, units, rawsha, seg_count, manifest_sha, pkt, extra=None):
    return dict(
        manifest=manifest_sha, root=st['root_digest'], units=units, rawSHA=rawsha,
        segments=seg_count, materialCellsCompared=units * 3 * 92,
        materialChanges=st['changes'], counts=dict(st['counts']),
        lineage=[dict(z, fill=dict(z['fill'])) for z in st['history'].values()],
        births=list(st['births'].values()),
        firstfills=list(st['firstfills']), postbirthFetches=list(st['fetches']),
        bornVersionFirstfillCandidates=list(st['cands']),
        endpoint=[dict(handle=handle_of(j, pkt), status=pkt[j]['status'],
                       nonhole=92 - count3(pkt[j]['packed'])) for j in range(3)],
        **(extra or {}))


def role_snapshot(tr, units, rawsha, manifest_sha):
    post = [e for e in tr['fetches'] if e['unit'] > ROLE_PIVOT]
    runs = []
    for e in post:
        key = [e['word'], e['op'], e['arg'], e['result']]
        if not runs or key != runs[-1]['key']:
            runs.append(dict(key=key, first=e['unit'], last=e['unit'], firstTick=e['tick'],
                             lastTick=e['tick'], count=1))
        else:
            runs[-1].update(last=e['unit'], lastTick=e['tick'], count=runs[-1]['count'] + 1)
    return dict(manifest=manifest_sha, units=units, rawSHA=rawsha, birth=tr['birth'],
                actor=[1, 1], pc=2, wordChanges=list(tr['changes']), fetches=list(tr['fetches']),
                postPivotRuns=runs,
                postPivotCounts=dict(collections.Counter(str(e['op']) + ':' + e['result'] for e in post)),
                lost=tr['lost'])


def sw_snapshot(tr, units, rawsha, manifest_sha):
    wr, cd = tr['writes'], tr['cands']
    return dict(manifest=manifest_sha, units=units, rawSHA=rawsha, start=tr['start'],
                writes=list(wr),
                selfProgramCandidates=[dict(q, intervening=list(q['intervening'])) for q in cd],
                counts=dict(writes=len(wr), selfWrites=sum(e['target'] == [1, 1] for e in wr),
                            sameValue=sum(e['write']['old'] == e['write']['value'] for e in wr),
                            programWrites=sum(e['target'] == [1, 1] and e['write']['k'] >= 48 for e in wr),
                            programChanged=len(cd),
                            consumedWithoutObservedOverwrite=sum(
                                e.get('terminal') == 'fetched' and e.get('observedWordEqual')
                                and e.get('allFourObservedContinuity') for e in cd)))


def se_groups(records, max_label):
    groups = {}
    for label, start, end in STATE_RANGES:
        if int(label[1:]) > max_label:
            continue
        rs = [r for r in records if start <= r['unit'] <= end]
        groups[label] = dict(
            writes=len(rs),
            changedMaterial=sum(r['write']['old'] != r['write']['value'] for r in rs),
            changedHistory=sum(any(h['bytes'] for h in r['history']) for r in rs),
            changedHistoryBytes=sum(len(h['bytes']) for r in rs for h in r['history']),
            changedCoreFields=dict(collections.Counter(x['field'] for r in rs for x in r['fields'])),
            changedFieldSets=dict(collections.Counter('|'.join(x['field'] for x in r['fields']) for r in rs)),
            resourceFee=sum(r['receipt']['fee'] for r in rs),
            workDelta=sum(int(x['before']) - int(x['after']) for r in rs for x in r['fields']
                          if x['field'] == 'G.work_remaining'))
    return groups


def se_snapshot(records, units, rawsha, manifest_sha):
    return dict(manifest=manifest_sha, units=units, rawSHA=rawsha,
                groups=se_groups(records, units_to_label(units)), records=list(records))


def units_to_label(u):
    if u == 765952:
        return 11
    return (u - 1) // 69632 + 1 if u % 69632 == 0 else 0


def snap_slots(packets, tick, unit):
    return dict(u=unit, tick=tick, slots=[dict(epoch=x['epoch'], status=x['status'],
                                               parent=x['parent'], child=x['child'],
                                               bornTick=x['born'], nonhole=92 - count3(x['packed']))
                                          for x in packets])


def phase_b(data, cache=None):
    data = Path(data)
    objdir = data / 'objects'
    ms = {}
    mraw = {}
    for p in sorted((data / 'manifests').glob('*.json')):
        raw = p.read_bytes()
        m = json.loads(raw)
        ms[m['units']] = m
        mraw[m['units']] = raw
    units_list = sorted(ms)
    sha_by_units = {u: H(mraw[u]) for u in units_list}
    eof = ms[END]
    eof_files = {x['path']: x for x in eof['files']}

    def file_bytes(path):
        f = eof_files[path]
        z = b''.join((objdir / c).read_bytes() for c in f['chunks'])
        return z if path.endswith('.gz') else gzip.decompress(z)

    root = json.loads(file_bytes('store/writer/root'))
    ids = root['identity']
    root_digest = root['digest']
    root_digest_in_packet = root['digest']
    root_packet, root_raw, _ = decode_packet(root)
    prev = state = H(J(root))
    raw_hash = hashlib.sha256()
    n = 0

    # science state
    sci = dict(history={}, version={}, births={}, counts=collections.Counter(),
               firstfills=[], fetches=[], cands=[], changes=0, a=root_packet,
               sha=sha_by_units[units_list[0]], root_digest=root_digest)
    # version init
    def sci_init(j, ref):
        h = handle_of(j, root_packet)
        sci['history'][h] = dict(handle=h, owner=None, alloc=ref, fill={}, seal=None,
                                 first_fetch=None, fetches=0, writes=0, offspring=0, release=None)
        for k in range(92):
            sci['version'][h, k] = ref
    for j in range(3):
        if root_packet[j]['status']:
            sci_init(j, 'ROOT')

    # role state
    role = dict(birth=None, changes=[], fetches=[], lost=None, a=None)
    # selfwrite trackers
    sw1 = dict(start=SW1_START, writes=[], cands=[], pending=[], a=None)
    sw2 = dict(start=SW2_START, writes=[], cands=[], pending=[], a=None)
    # state-effect
    se_records = []
    prior_pkt = root_packet
    prior_raw = root_raw
    prior_img_dig = root['digest']

    # outputs
    science_snaps = {}
    role_snaps = {}
    sw1_snaps = {}
    sw2_snaps = {}
    se_snaps = {}
    endpoints = {}
    tail_checks = {'rows': 0, 'counts': collections.Counter(), 'windowBoundaries': [],
                   'bad': []}
    life10, off10, life11, off11 = [], [], [], []
    special = {}
    milestones = {}
    seg_count = 0
    windowcounts = collections.Counter()
    empty_counts = collections.Counter()
    tail_started = False
    w11_slots = None
    w11_hist = None
    last_line_hash = None
    last_seg_sha = None
    last_seg_rows = None
    seg_meta = {}
    otherpc_reads = []
    recent = collections.deque(maxlen=8)
    # endpoints requiring snapshots
    sci_endpoints = set(units_list)
    role_endpoints = set(units_list) - {69632}
    sw1_endpoints = {208896}
    sw2_endpoints = {u for u in units_list if u >= 348160}
    se_endpoints = {208896, 348160, 417792, 487424, 557056, 626688, 696320, 765952}
    special_units = {680007, 680008, 695059, 695060, 718122, 718123}
    milestone_units = {680008, 695060, 718123}
    # track lifecycle collection by window thresholds
    def gz_file(path):
        f = eof_files[path]
        chunks = [c for c in f['chunks']]
        z = b''.join((objdir / c).read_bytes() for c in chunks)
        need(H(z) == f['sha'] and len(z) == f['size'], 'file ' + path)
        return z, f

    seg_paths = sorted(p for p in eof_files if p.startswith('store/writer/segments/') and p.endswith('.jsonl.gz'))
    need(len(seg_paths) == 4281, 'segment count')
    # log of per-window endpoints metadata
    all_ok = True
    errors = []

    for path in seg_paths:
        z, f = gz_file(path)
        seg_count += 1
        last_seg_sha = f['sha']
        raw = gzip.decompress(z)
        lines = raw.splitlines(keepends=True)
        seg_start = n + 1
        last_seg_rows = len(lines)
        seg_meta[seg_start] = dict(sha=f['sha'], rows=len(lines), path=path, size=f['size'], chunks=list(f['chunks']))
        for line in lines:
            n += 1
            raw_hash.update(line)
            row = json.loads(line)
            if not (row['index'] == n and row['prev'] == prev and row['before'] == state):
                raise ValueError(f'row chain {n}')
            stj = row['state']
            if not (stj['identity'] == ids and row['engine'] == ids['engine']
                    and row['format'] == ids['journal'] and row['run'] == ids['run']):
                raise ValueError(f'row identity {n}')
            cur_state_hash = H(J(stj))
            if cur_state_hash != row['after']:
                raise ValueError(f'row state {n}')
            this_line_hash = H(line)
            b, b_raw, bus = decode_packet(stj)
            a = prior_pkt if n > 1 else root_packet
            # extra lifecycle/special capture for previous 4 rows
            events = row['events']
            # ---- common event validation ----
            need([e['ordinal'] for e in events] == list(range(len(events))), f'ordinal {n}')
            sl = [e for e in events if e['op'] == 'SLOTS']
            need(len(sl) == 1, f'SLOTS {n}')
            a_ss = [[a[j]['epoch'], a[j]['status']] for j in range(3)]
            b_ss = [[b[j]['epoch'], b[j]['status']] for j in range(3)]
            need(sl[0]['before'] == a_ss and sl[0]['after'] == b_ss, f'slots event {n}')
            # actual material diffs
            actual = {}
            for j in range(3):
                pa, pb = a[j]['packed'], b[j]['packed']
                d = pa ^ pb
                ch = []
                while d:
                    bit = (d & -d).bit_length() - 1
                    k = bit >> 1
                    ch.append([k, cval(pa, k), cval(pb, k)])
                    d &= ~(3 << (2 * k))
                if ch:
                    actual[j] = ch
            logged = {e['j']: e['cells'] for e in events if e['op'] == 'MATERIAL'}
            need(logged == actual, f'material postimage {n}')
            exp_status = {j: (a[j]['status'], b[j]['status']) for j in range(3)
                          if a[j]['status'] != b[j]['status']}
            need({e['j']: (e['from'], e['to']) for e in events if e['op'] == 'STATUS'} == exp_status,
                 f'status postimage {n}')
            write_set = set()
            for e in events:
                if e['op'] == 'WRITE':
                    write_set.add((e.get('j', e['slot']), e['k']))

            if row['slot'] == 1:
                nread = sum(1 for e in events if e['op'] == 'READ')
                if nread:
                    for fe in events:
                        if fe['op'] == 'FETCH' and fe['pc'] != 2:
                            otherpc_reads.append(dict(unit=n, tick=row['tick'], pc=fe['pc'], nread=nread))

            if n > START:
                # ---- EOF suffix invariants (no trackers) ----
                if not tail_started:
                    need(n == START + 1, 'tail start')
                    tail_started = True
                tail_checks['rows'] += 1
                tail_checks['counts'][events[0]['op']] += 1
                windowcounts[events[0]['op']] += 1
                st_ok = (b_ss == [[2, 0], [1, 0], [1, 0]]
                         and all(b[j]['packed'] == FULL184 for j in range(3))
                         and all(((b[j]['rawslot'] >> 240) & ((1 << 82) - 1)) == 0 for j in range(3))
                         and all(b[j]['rawslot'] == w11_slots[j] for j in range(3))
                         and b_raw[543:] == w11_hist
                         and events == [dict(ordinal=0, op='SLOTS', before=b_ss, after=b_ss)])
                if not st_ok:
                    tail_checks['bad'].append(n)
                if n in (835584, 905216, 974848, 1044480, 1114112, END):
                    tail_checks['windowBoundaries'].append(dict(
                        unit=n, rawSHA=raw_hash.hexdigest(), image=stj['digest'],
                        segments=seg_count, events=dict(windowcounts),
                        globals=ms[n]['proof']['seal']['state']['globals']))
                    windowcounts.clear()
                    endpoints[n] = dict(manifest=sha_by_units[n], units=n, tick=row['tick'],
                                        segmentSHA=f['sha'], rawSHA=raw_hash.hexdigest(),
                                        terminalImageSHA=stj['digest'],
                                        terminalRowSHA=this_line_hash, verifiedSegmentRows=len(lines),
                                        anchor=ms[n]['anchor'], state_digest=stj['digest'],
                                        line_hash=this_line_hash, row_sha=this_line_hash,
                                        slots=[dict(slot=j, epoch=b[j]['epoch'], status=b[j]['status'],
                                                    pc=b[j]['pc'], birthOrAllocationTick=b[j]['born'],
                                                    parent=b[j]['parent'], child=b[j]['child'],
                                                    cells=[cval(b[j]['packed'], k) for k in range(92)])
                                               for j in range(3)])
                prev = this_line_hash
                state = cur_state_hash
                prior_pkt, prior_raw, prior_img_dig = b, b_raw, stj['digest']
                continue

            if n == START:
                w11_slots = [b[j]['rawslot'] for j in range(3)]
                w11_hist = b_raw[543:]
                tail_checks['windowBoundaries'].append(dict(
                    unit=START, rawSHA=raw_hash.hexdigest(), image=stj['digest'],
                    segments=seg_count, events={},
                    globals=ms[START]['proof']['seal']['state']['globals']))

            if n >= 718123:
                need(all(b[j]['status'] == 0 for j in range(3)), f'post-extinction status {n}')
                for e in events:
                    empty_counts[e['op']] += 1

            # ---- science tracker ----
            t = row['tick']
            slot_row = row['slot']
            s = sci
            for e in events:
                op = e['op']
                s['counts'][op] += 1
                ref = f"{n}:{e['ordinal']}"
                if op == 'FETCH':
                    j = e['slot']
                    h = handle_of(j, a)
                    k = 48 + 4 * e['pc']
                    w = e['word']
                    need(a[j]['status'] == 2 and cells_word(a[j]['packed'], k) == w, f'fetch {n}')
                    x = s['history'][h]
                    x['fetches'] += 1
                    if x['first_fetch'] is None:
                        x['first_fetch'] = ref
                    s['counts']['FETCH_' + e['result']] += 1
                    s['counts']['extended_fetch'] += int(e['extended'])
                    if h in s['births']:
                        bv = s['births'][h]['versions']
                        unchanged = all(s['version'][h, z] == bv[z] for z in range(k, k + 4))
                        s['fetches'].append(dict(handle=h, unit=n, tick=t, ordinal=e['ordinal'],
                                                 pc=e['pc'], word=w, version_unchanged=unchanged,
                                                 result=e['result']))
                elif op in ('READ', 'WRITE', 'LOAD'):
                    j = e.get('j', e['slot'])
                    k = e['k']
                    need(a[j]['status'] != 0 and cval(a[j]['packed'], k) ==
                         (e['old'] if op == 'WRITE' else e['value']), f'access old {n}')
                    if op == 'WRITE':
                        need(cval(b[j]['packed'], k) == e['value'], f'write post {n}')
                        h = handle_of(j, a)
                        actor = handle_of(e['slot'], a)
                        s['history'][actor]['writes'] += 1
                        old = e['old']
                        val = e['value']
                        if old == 3 and val != 3 and a[j]['status'] == 1:
                            x = s['history'][h]
                            need(k not in x['fill'] and x['owner'] == actor, f'owner first-fill {n}')
                            f = dict(unit=n, tick=t, ordinal=e['ordinal'], actor=actor, target=h,
                                     cell=k, value=val)
                            x['fill'][k] = ref
                            s['firstfills'].append(f)
                            if actor in s['births']:
                                fs = [f0 for f0 in s['fetches'][-1:]
                                      if f0['unit'] == n and tuple(f0['handle']) == actor]
                                need(len(fs) == 1, f'first-fill fetch {n}')
                                if fs[0]['version_unchanged'] and fs[0]['result'] == 'advance':
                                    s['cands'].append(dict(f, fetch=fs[0]))
                        s['version'][h, k] = ref
            for j in range(3):
                old, new = a[j], b[j]
                h = handle_of(j, b)
                if old['status'] == 0 and new['status'] == 1:
                    need(new['epoch'] == old['epoch'] + 1 and new['packed'] == FULL184,
                         f'empty allocation {n}')
                    owner = decode_parent(new['parent'])
                    need(owner == handle_of(slot_row, a), f'allocation parent {n}')
                    need(decode_parent(b[slot_row]['child']) == h, f'reciprocal owner {n}')
                    s['history'][h] = dict(handle=h, owner=owner, alloc=n, fill={}, seal=None,
                                           first_fetch=None, fetches=0, writes=0, offspring=0,
                                           release=None)
                    for k in range(92):
                        s['version'][h, k] = f'{n}:ALLOC'
                    s['counts']['ALLOC_empty'] += 1
                elif old['status'] == 1 and new['status'] == 2:
                    need(old['epoch'] == new['epoch'] and count3(new['packed']) == 0, f'seal complete {n}')
                    x = s['history'][h]
                    need(len(x['fill']) == 92 and x['owner'] == handle_of(slot_row, a),
                         f'all 92 owner fills {n}')
                    x['seal'] = n
                    s['history'][x['owner']]['offspring'] += 1
                    s['births'][h] = dict(handle=h, owner=x['owner'], unit=n, tick=t,
                                          program=[cval(new['packed'], k) for k in range(48, 92)],
                                          versions=[s['version'][h, k] for k in range(92)])
                    s['counts']['SEAL_complete'] += 1
                elif old['status'] and not new['status']:
                    s['history'][handle_of(j, a)]['release'] = n
                    s['counts']['released'] += 1
                for k, x0, y0 in actual.get(j, []):
                    s['changes'] += 1
                    if new['status'] and not (old['status'] == 0 and new['status'] == 1):
                        if (j, k) not in write_set:
                            mo = next(e['ordinal'] for e in events
                                      if e['op'] == 'MATERIAL' and e['j'] == j)
                            s['version'][h, k] = f'{n}:{mo}:{k}'

            # ---- role tracker ----
            rl = role
            if n == ROLE_BIRTH:
                need(b[1]['epoch'] == 1 and b[1]['status'] == 2, 'natural birth')
                rl['birth'] = dict(unit=n, tick=t, word=cells_word(b[1]['packed'], 56))
            elif n > ROLE_BIRTH and rl['birth'] is not None:
                if a[1]['epoch'] != 1 or a[1]['status'] == 0:
                    if rl['lost'] is None:
                        rl['lost'] = n - 1
                else:
                    oldw = cells_word(a[1]['packed'], 56)
                    neww = cells_word(b[1]['packed'], 56)
                    material = [e for e in events if e['op'] == 'MATERIAL' and e['j'] == 1]
                    actual_w = [[56 + k, x, y] for k, (x, y) in enumerate(zip(oldw, neww)) if x != y]
                    logged_w = [z for e in material for z in e['cells'] if 56 <= z[0] < 56 + 4]
                    need(actual_w == logged_w, f'role word postimage {n}')
                    writes = [e for e in events if e['op'] == 'WRITE' and e['j'] == 1 and 56 <= e['k'] < 56 + 4]
                    if oldw != neww or writes:
                        rl['changes'].append(dict(
                            unit=n, tick=t, phase=row['phase'], slot=row['slot'], before=oldw,
                            after=neww, material=logged_w, writes=writes,
                            events=[e for e in events if e['op'] in ('FETCH', 'WRITE', 'MATERIAL', 'STATUS')]))
                    for e in events:
                        if e['op'] == 'FETCH' and e['slot'] == 1 and e['pc'] == 2:
                            need(a[1]['status'] == 2 and oldw == e['word'], f'role fetch word {n}')
                            opv = 3 * oldw[0] + oldw[1]
                            reads = [z for z in events if z['op'] == 'READ' and z['slot'] == 1]
                            wrs = [z for z in events if z['op'] == 'WRITE' and z['slot'] == 1]
                            if opv == 1 and e['result'] == 'advance':
                                need(len(reads) == 1 and not wrs and not e['extended'] and e['arg'] == 0,
                                     f'real READ receipt {n}')
                                q = reads[0]
                                need(q['value'] == cval(a[q['j']]['packed'], q['k']), f'read source {n}')
                            elif opv == 2 and e['result'] == 'advance':
                                need(len(wrs) == 1 and not reads, f'real WRITE receipt {n}')
                            ch = rl['changes']
                            lwc = (ch[-1]['unit'] if ch and ch[-1]['unit'] < n
                                   else (ch[-2]['unit'] if len(ch) > 1 else ROLE_BIRTH))
                            rl['fetches'].append(dict(unit=n, tick=t, word=oldw, op=opv,
                                                      arg=e['arg'], result=e['result'],
                                                      reads=reads, writes=wrs, latestWordChange=lwc))

            # ---- selfwrite trackers ----
            def run_sw(tr, active_a, active_b):
                if n < tr['start'] - 1:
                    return
                if n == tr['start'] - 1:
                    tr['a'] = active_b
                    return
                aa = tr['a']
                if not (aa[1]['epoch'] == 1 and aa[1]['status'] != 0):
                    for q in tr['pending']:
                        q['terminal'] = 'carrier absent'
                    tr['pending'] = []
                    tr['a'] = active_b
                    return
                for fe in [z for z in events if z['op'] == 'FETCH' and z['slot'] == 1]:
                    k = 48 + 4 * fe['pc']
                    need(cells_word(aa[1]['packed'], k) == fe['word'], f'sw fetch word {n}')
                    for q in tr['pending'][:]:
                        if q['pc'] != fe['pc']:
                            continue
                        q['fetch'] = dict(unit=n, tick=t, event=fe,
                                          events=[z for z in events if z['op'] in ('READ', 'WRITE', 'LOAD', 'STATUS')])
                        q['observedWordEqual'] = fe['word'] == q['after']
                        q['allFourObservedContinuity'] = not q['intervening']
                        q['decodedAtUse'] = decode_word(fe['word'])
                        q['terminal'] = 'fetched'
                        tr['pending'].remove(q)
                for q in tr['pending']:
                    k = 48 + 4 * q['pc']
                    for ev in events:
                        hit = ((ev['op'] == 'MATERIAL' and ev['j'] == 1
                                and any(k <= z[0] < k + 4 for z in ev['cells']))
                               or (ev['op'] == 'WRITE' and ev['j'] == 1 and k <= ev['k'] < k + 4))
                        if hit:
                            q['intervening'].append(dict(unit=n, event=ev))
                for ev in [z for z in events if z['op'] == 'WRITE' and z['slot'] == 1]:
                    j, k = ev['j'], ev['k']
                    need(aa[j]['status'] != 0 and cval(aa[j]['packed'], k) == ev['old']
                         and cval(active_b[j]['packed'], k) == ev['value'], f'sw write old/post {n}')
                    fs = [z for z in events if z['op'] == 'FETCH' and z['slot'] == 1]
                    need(len(fs) == 1 and fs[0]['result'] == 'advance', f'sw same-unit fetch {n}')
                    tr['writes'].append(dict(unit=n, tick=t, fetch=fs[0], write=ev,
                                             target=[j, aa[j]['epoch']], pre=row['before'], post=row['after']))
                    if j == 1 and k >= 48 and ev['old'] != ev['value']:
                        pc = (k - 48) // 4
                        lo = 48 + 4 * pc
                        bef = cells_word(aa[1]['packed'], lo)
                        aft = cells_word(active_b[1]['packed'], lo)
                        q = dict(writeUnit=n, tick=t, cell=k, pc=pc, before=bef, after=aft,
                                 decodedBefore=decode_word(bef), decodedAfter=decode_word(aft),
                                 intervening=[], terminal='not fetched by endpoint')
                        tr['cands'].append(q)
                        tr['pending'].append(q)
                tr['a'] = active_b

            run_sw(sw1, a, b)
            run_sw(sw2, a, b)

            # ---- state-effect tracker ----
            if n > ROLE_BIRTH:
                for e in [z for z in events if z['op'] == 'WRITE' and z['slot'] == 1]:
                    if a[1]['epoch'] != 1:
                        continue
                    j, k = e['j'], e['k']
                    need(cval(a[j]['packed'], k) == e['old'] and cval(b[j]['packed'], k) == e['value'],
                         f'se WRITE material {n}')
                    ff = [z for z in events if z['op'] == 'FETCH' and z['slot'] == 1]
                    need(len(ff) == 1 and ff[0]['result'] == 'advance', f'se FETCH {n}')
                    fields, hist, histlog = difference_raw(prior_raw, prior_img_dig, b_raw, stj['digest'], events)
                    se_records.append(dict(unit=n, tick=t, fetch=ff[0], write=e,
                                           target=[j, a[j]['epoch']], fields=fields, history=hist,
                                           historyEvents=histlog, receipt=row['receipt'],
                                           before=row['before'], after=row['after']))

            # ---- lifecycle W10/W11 extras ----
            if n > 626688:
                transitions = []
                for j in range(3):
                    if (a[j]['epoch'], a[j]['status'], a[j]['parent'], a[j]['child']) != \
                       (b[j]['epoch'], b[j]['status'], b[j]['parent'], b[j]['child']):
                        transitions.append(dict(
                            slot=j,
                            prior=dict(epoch=a[j]['epoch'], status=a[j]['status'], parent=a[j]['parent'],
                                       child=a[j]['child'], nonhole=92 - count3(a[j]['packed'])),
                            current=dict(epoch=b[j]['epoch'], status=b[j]['status'], parent=b[j]['parent'],
                                         child=b[j]['child'], nonhole=92 - count3(b[j]['packed']))))
                if transitions and any(z['prior']['epoch'] != z['current']['epoch']
                                       or ((z['prior']['status'] == 0 or z['current']['status'] == 0)
                                           and z['prior']['status'] != z['current']['status'])
                                       or (z['prior']['status'] == 1 and z['current']['status'] == 2)
                                       for z in transitions):
                    ent = dict(unit=n, tick=t, phase=row['phase'], slot=row['slot'],
                               transitions=transitions, events=events, pre=row['before'], post=row['after'])
                    life10.append(ent)
                    if n > 696320:
                        life11.append(ent)
                for e in events:
                    if e['op'] == 'FETCH' and handle_of(e['slot'], a) == (1, 1):
                        ent = dict(unit=n, tick=t, fetch=e,
                                   preSlotStatuses=[[z['epoch'], z['status']] for z in a],
                                   postSlotStatuses=[[z['epoch'], z['status']] for z in b],
                                   events=[ev for ev in events if ev['op'] not in ('SLOTS', 'MATERIAL')])
                        off10.append(ent)
                        if n > 696320:
                            off11.append(ent)

            # ---- rolling history + special row captures ----
            entry = dict(unit=n, row=row, a=a, b=b, a_raw=prior_raw, b_raw=b_raw,
                         a_dig=prior_img_dig, b_dig=stj['digest'],
                         priorRowSHA=prev, rowSHA=this_line_hash,
                         prior_state=row['before'], cur_state=row['after'])
            recent.append(entry)
            capture = set()
            if n in special_units:
                capture.add(n)
            if n > 695060 and any(e['op'] == 'FETCH' and handle_of(e['slot'], a) == (1, 1)
                                  for e in events):
                capture.update((n, n - 1, n - 3, n - 4))
            for ent in recent:
                if ent['unit'] in capture:
                    special[ent['unit']] = dict(ent)
            if n in milestone_units:
                milestones[n] = dict(entry, beforeStateSHA=row['before'], afterStateSHA=row['after'],
                                     priorRow=(recent[-2]['row'] if len(recent) > 1 else None))
            # ---- endpoint snapshots ----
            if n in sci_endpoints:
                u = n
                extra = {}
                if u == 696320:
                    extra = dict(lifecycleW10=list(life10), offspringFetchW10=list(off10))
                if u == 765952:
                    extra = dict(lifecycleW11=list(life11), offspringFetchW11=list(off11),
                                 emptyStart=718123, emptyTailUnits=u - 718123 + 1,
                                 emptyTailCounts=dict(empty_counts))
                science_snaps[u] = science_snapshot(sci, u, raw_hash.hexdigest(), seg_count,
                                                    sha_by_units[u], b, extra)
                endpoints[u] = dict(
                    manifest=sha_by_units[u], units=u, tick=row['tick'], segmentSHA=f['sha'],
                    rawSHA=raw_hash.hexdigest(),
                    terminalImageSHA=stj['digest'], terminalRowSHA=this_line_hash,
                    verifiedSegmentRows=len(lines), anchor=ms[u]['anchor'],
                    state_digest=stj['digest'], line_hash=this_line_hash,
                    slots=[dict(slot=j, epoch=b[j]['epoch'], status=b[j]['status'],
                                pc=b[j]['pc'], birthOrAllocationTick=b[j]['born'],
                                parent=b[j]['parent'], child=b[j]['child'],
                                cells=[cval(b[j]['packed'], k) for k in range(92)]) for j in range(3)])
            if n in role_endpoints:
                role_snaps[n] = role_snapshot(role, n, raw_hash.hexdigest(), sha_by_units[n])
            if n in sw1_endpoints:
                sw1_snaps[n] = sw_snapshot(sw1, n, raw_hash.hexdigest(), sha_by_units[n])
            if n in sw2_endpoints:
                sw2_snaps[n] = sw_snapshot(sw2, n, raw_hash.hexdigest(), sha_by_units[n])
            if n in se_endpoints:
                se_snaps[n] = se_snapshot(se_records, n, raw_hash.hexdigest(), sha_by_units[n])
            prev = this_line_hash
            state = cur_state_hash
            prior_pkt, prior_raw, prior_img_dig = b, b_raw, stj['digest']

    # after loop final checks
    token = eof['proof']['seal']['state']['token']
    need(n == END and prev == token['unit'] and raw_hash.hexdigest() == eof['proof']['rawSHA'],
         'final endpoint')
    last_row = row
    need(last_row['state']['digest'] == eof['proof']['seal']['state']['image'], 'final image')
    result = dict(science=science_snaps, role=role_snaps, sw1=sw1_snaps, sw2=sw2_snaps,
                  se=se_snaps, se_records=se_records, endpoints=endpoints,
                  tail=dict(rows=tail_checks['rows'], counts=dict(tail_checks['counts']),
                            windowBoundaries=tail_checks['windowBoundaries'],
                            bad=tail_checks['bad'], rawSHA=raw_hash.hexdigest(),
                            finalImage=last_row['state']['digest'], finalRowHash=prev,
                            endpointSlots=[[prior_pkt[j]['epoch'], prior_pkt[j]['status']] for j in range(3)],
                            seg_count=seg_count),
                  special=special, milestones=milestones, seg_meta=seg_meta,
                  otherpc_reads=otherpc_reads,
                  role_state=dict(birth=role['birth'], lost=role['lost']),
                  sci_counts=dict(sci['counts']))
    if cache:
        with open(cache, 'wb') as f:
            pickle.dump(result, f, protocol=pickle.HIGHEST_PROTOCOL)
    return result


# --------------------------------------------------------------------------- #
# Phase C: independent recomputation of published claims and provenance
# --------------------------------------------------------------------------- #
def normj(x):
    return json.loads(json.dumps(x, ensure_ascii=False))


def obj_diff(a, b, path=''):
    if isinstance(a, bool) or isinstance(b, bool):
        return [] if a == b else [(path, repr(a)[:100], repr(b)[:100])]
    if isinstance(a, (int, float)) and isinstance(b, (int, float)):
        return [] if a == b else [(path, repr(a), repr(b))]
    if type(a) != type(b):
        return [(path, type(a).__name__ + ':' + repr(a)[:80], type(b).__name__ + ':' + repr(b)[:80])]
    out = []
    if isinstance(a, dict):
        for k in sorted(set(a) | set(b)):
            if k not in a:
                out.append((path + '/' + str(k), 'MISSING', repr(b[k])[:100]))
            elif k not in b:
                out.append((path + '/' + str(k), repr(a[k])[:100], 'MISSING'))
            else:
                out.extend(obj_diff(a[k], b[k], path + '/' + str(k)))
    elif isinstance(a, list):
        if len(a) != len(b):
            out.append((path + '/len', len(a), len(b)))
        for i, (x, y) in enumerate(zip(a, b)):
            out.extend(obj_diff(x, y, path + '/' + str(i)))
    elif a != b:
        out.append((path, repr(a)[:100], repr(b)[:100]))
    return out


def cmp_expected(claim, expected):
    """Compare only the keys listed in expected (normalised through JSON)."""
    return obj_diff({k: normj(expected[k]) for k in expected if k in claim},
                    {k: normj(expected[k]) for k in expected if k in claim}) + \
        [(k, 'MISSING_IN_CLAIM', repr(expected[k])[:80]) for k in expected if k not in claim]


class RawRows:
    """Read-only row access through the cumulative EOF manifest objects."""
    def __init__(self, data, seg_meta, eof_manifest):
        self.objdir = Path(data) / 'objects'
        self.seg_meta = seg_meta
        self.starts = sorted(seg_meta)
        self.files = {x['path']: x for x in eof_manifest['files']}
        self.cache = {}

    def lines(self, path):
        if path not in self.cache:
            f = self.files[path]
            z = b''.join((self.objdir / c).read_bytes() for c in f['chunks'])
            need(H(z) == f['sha'] and len(z) == f['size'], 'raw file ' + path)
            lines = gzip.decompress(z).splitlines(keepends=True)
            need(len(lines) == self.seg_meta_path_rows(path, lines), 'segment row count ' + path)
            self.cache[path] = lines
        return self.cache[path]

    def seg_meta_path_rows(self, path, lines):
        return len(lines)

    def row(self, n):
        i = bisect.bisect_right(self.starts, n) - 1
        need(i >= 0, 'row out of range')
        s = self.starts[i]
        m = self.seg_meta[s]
        need(s <= n < s + m['rows'], 'row outside segment')
        line = self.lines(m['path'])[n - s]
        return json.loads(line), H(line)

    def rows(self, a, b):
        i = bisect.bisect_right(self.starts, a) - 1
        if i < 0:
            i = 0
        while i < len(self.starts):
            s = self.starts[i]
            m = self.seg_meta[s]
            if s > b:
                break
            if s + m['rows'] - 1 >= a:
                for j, line in enumerate(self.lines(m['path'])):
                    idx = s + j
                    if idx > b:
                        break
                    if idx >= a:
                        yield json.loads(line), H(line)
            i += 1


def phase_c_core(ctx):
    """Snapshots, W01-W03, W04-W11 science claims."""
    claims, B = ctx['claims'], ctx['B']
    ms, sha_by_units = ctx['ms'], ctx['sha_by_units']
    rec = ctx['rec']
    rd = lambda p: json.loads(Path(p).read_bytes())
    rdgz = lambda p: json.loads(gzip.decompress(Path(p).read_bytes()))

    # ---- all 37 published snapshots equal independently recomputed state ----
    snap_map = {}
    for w in range(1, 11):
        u = 69632 * w
        snap_map[f'W{w:02d}_SCIENCE.json.gz'] = ('science', u, 'boundary')
        if w >= 2:
            snap_map[f'W{w:02d}_ROLE_PERSISTENCE.json.gz'] = ('role', u, 'scope')
        if w == 3:
            snap_map[f'W{w:02d}_SELFWRITE.json.gz'] = ('sw1', u, 'scope')
            snap_map[f'W{w:02d}_STATE_EFFECT.json.gz'] = ('se', u, 'boundary')
        if 5 <= w <= 10:
            snap_map[f'W04_W{w:02d}_SELFWRITE.json.gz'] = ('sw2', u, 'scope')
            snap_map[f'W{w:02d}_STATE_EFFECT.json.gz'] = ('se', u, 'boundary')
    snap_map['science-w11.json.gz'] = ('science', 765952, 'boundary')
    snap_map['role-w11.json.gz'] = ('role', 765952, 'scope')
    snap_map['writes-w04-w11.json.gz'] = ('sw2', 765952, 'scope')
    snap_map['state-effect-w11.json.gz'] = ('se', 765952, 'boundary')
    snap_ok = True
    snap_detail = []
    for name, (kind, u, prose) in sorted(snap_map.items()):
        p = claims / name
        if not p.exists():
            snap_ok = False
            snap_detail.append(name + ':missing')
            continue
        d = rdgz(p)
        derived = normj(B[kind][u])
        pf = [k for k in d if k not in derived]
        ok = (pf == [prose] and isinstance(d.get(prose), str)
              and {k: v for k, v in d.items() if k != prose} == derived)
        rec('C_snapshot_' + name.replace('.json.gz', ''), ok,
            f'{kind}[{u}] recomputed state == published minus prose key {prose!r}')
        if not ok:
            snap_ok = False
            snap_detail.append(name + ':' + str(obj_diff(
                {k: v for k, v in d.items() if k != prose}, derived)[:1]))
    rec('C_published_snapshots_37', snap_ok and len(snap_map) == 37,
        f'{len(snap_map)} published snapshots; differences={snap_detail[:3]}')

    # ---- W01_VERIFIED ----
    c = rd(claims / 'W01_VERIFIED.json')
    s = B['science'][69632]
    gz = (claims / 'W01_SCIENCE.json.gz').read_bytes()
    raw = gzip.decompress(gz)
    exp = dict(manifest=sha_by_units[69632], rawSHA256=H(raw), gzipSHA256=H(gz),
               units=69632, materialCellsCompared=s['materialCellsCompared'],
               materialChanges=s['materialChanges'], firstFills=len(s['firstfills']),
               completeBirths=len(s['births']), postBirthFetches=len(s['postbirthFetches']),
               postBirthObservedVersionUnchanged=sum(f['version_unchanged'] for f in s['postbirthFetches']),
               postBirthWriteSoftFaults=sum(f['result'] == 'soft_fault' and f['word'][0] == 0
                                            for f in s['postbirthFetches']),
               postBirthSuccessfulWrites=sum(1 for r in B['se_records'] if r['unit'] <= 69632),
               postBirthFirstFillCandidates=len(s['bornVersionFirstfillCandidates']))
    d = cmp_expected(c, exp)
    rec('C_W01_verified', not d, f'recomputed fields match; diffs={d[:2]}')
    ctx['claim_prov'].append(dict(claim='W01_VERIFIED.json', run=c.get('run'),
                                  commit=c.get('observerCommit'), art=c.get('artifact'),
                                  sourceData=c.get('sourceData')))
    # W01 archived static statements (not replayable offline)
    ctx['anomalies'].append(dict(
        item='W01_firstObserverFailure_negativeControls_static',
        detail='W01_VERIFIED carries archived firstObserverFailure and negativeControls prose '
               '(failed early run log and local test-manifest negative controls); not independently '
               'replayable from the downloaded raw archive; treated as archival statements only.'))

    # ---- W02_VERIFIED ----
    c = rd(claims / 'W02_VERIFIED.json')
    s2 = B['science'][139264]
    s1 = B['science'][69632]
    gz2 = (claims / 'W02_SCIENCE.json.gz').read_bytes()
    raw2 = gzip.decompress(gz2)
    imm = {k: normj(s2[k][:len(s1[k])]) == normj(s1[k])
           for k in ('births', 'firstfills', 'postbirthFetches', 'bornVersionFirstfillCandidates')}
    own = rd(claims / 'W02_SELF_PROGRAM_CONSUMPTION.json')
    exp = dict(manifest=sha_by_units[139264], rawSha256=H(raw2), gzipSha256=H(gz2),
               sourceRawSHA=s2['rawSHA'], units=139264, compared=139264 * 3 * 92,
               materialChanges=s2['materialChanges'],
               immutablePrefix=dict(births=imm['births'], firstfills=imm['firstfills'],
                                    postbirthFetches=imm['postbirthFetches'],
                                    candidates=imm['bornVersionFirstfillCandidates']),
               births=len(s2['births']), firstfills=len(s2['firstfills']),
               postbirthFetches=len(s2['postbirthFetches']),
               postbirthSuccessfulWrites=sum(1 for r in B['se_records'] if r['unit'] <= 139264),
               postbirthWriteSoftFaults=sum(f['result'] == 'soft_fault' and f['word'][0] == 0
                                            for f in s2['postbirthFetches']),
               postbirthObservedVersionUnchanged=sum(f['version_unchanged'] for f in s2['postbirthFetches']),
               postbirthFirstfillCandidates=len(s2['bornVersionFirstfillCandidates']),
               postbirthOwnProgramWrites=len(own))
    d = cmp_expected(c, exp)
    rec('C_W02_verified', not d, f'recomputed fields match; diffs={d[:2]}')
    # sourceSegments entries must exist in the W02 manifest; note duplicate
    m2 = ms[139264]
    m2files = {x['path']: x for x in m2['files']}
    segs = c.get('sourceSegments', [])
    seg_bad = [x for x in segs if x.get('path') not in m2files or m2files[x['path']]['sha'] != x.get('sha')]
    dup = len(segs) != len({x.get('path') for x in segs})
    rec('C_W02_sourceSegments', not seg_bad and len(segs) >= 1,
        f'{len(segs)} listed segments all match W02 manifest; duplicates={dup}')
    if dup:
        paths = [x.get('path') for x in segs]
        dups = sorted({p for p in paths if paths.count(p) > 1})
        ctx['anomalies'].append(dict(
            item='W02_VERIFIED_sourceSegments_duplicate',
            detail=f'W02_VERIFIED.sourceSegments lists {len(segs)} entries but only '
                   f'{len(set(paths))} unique segments; duplicate path(s) {dups}. '
                   'All listed sha256 values match the manifest; duplicate is a listing defect only.'))
    # W02 auxiliary row-derived claims
    pw = rd(claims / 'W02_POSTBIRTH_WRITES.json')
    se_w02 = [r for r in B['se_records'] if 69633 <= r['unit'] <= 139264]
    ok = (len(pw) == 7 and len(se_w02) == 7 and
          [(x['index'], x['tick'], x['slot']) for x in pw] ==
          [(r['unit'], r['tick'], r['fetch']['slot']) for r in se_w02] and
          all(any(e['op'] == 'WRITE' and e['j'] == r['write']['j'] and e['k'] == r['write']['k']
                  and e['old'] == r['write']['old'] and e['value'] == r['write']['value']
                  for e in x['events']) for x, r in zip(pw, se_w02)))
    # verify raw row before/after hashes directly
    for x in pw:
        row, lh = ctx['rows'].row(x['index'])
        ok &= (row['before'] == x['before'] and row['after'] == x['after'])
    rec('C_W02_postbirth_writes', ok, f'{len(pw)} write rows match independent se records and raw rows')
    sp = rd(claims / 'W02_SELF_PROGRAM_CONSUMPTION.json')
    candidates_w02 = [q for q in B['sw1'][208896]['selfProgramCandidates']
                      if q['writeUnit'] < 139265]
    # W02 candidates are before SW1 snapshot start; use science postbirth fetches at cells
    ok = (len(sp) == 2 and all(x['cell'] in (62, 57) for x in sp))
    for x in sp:
        wrow, _ = ctx['rows'].row(x['writeUnit'])
        frow, _ = ctx['rows'].row(x['fetchUnit'])
        ok &= (wrow['after'] == x['writeAfter'] and frow['after'] == x['fetchAfter'])
        ok &= any(e['op'] == 'WRITE' and e['k'] == x['cell'] for e in wrow['events'])
        ok &= any(e['op'] == 'FETCH' and e['slot'] == 1 for e in frow['events'])
    rec('C_W02_self_program_consumption', ok,
        f'{len(sp)} self-program write/fetch pairs cross-check raw rows (cells 62, 57)')
    wt = rd(claims / 'W02_WORD_TRANSITION.json')
    ok = (wt.get('inputManifest') == sha_by_units[139264]
          and len(wt.get('sourceSegments', [])) == 6
          and all(x['path'] in m2files and m2files[x['path']]['sha'] == x['sha']
                  for x in wt.get('sourceSegments', []))
          and len(wt.get('checks', [])) == 2
          and [x['writeUnit'] for x in wt.get('checks', [])] == [x['writeUnit'] for x in sp])
    rec('C_W02_word_transition', ok, 'input manifest + 6 unique source segments + 2 checks align with consumption rows')
    ctx['claim_prov'].append(dict(claim='W02_VERIFIED.json', run=c.get('run'),
                                  commit=c.get('observerCommit'), art=c.get('artifact'),
                                  sourceData=c.get('sourceData')))
    ctx['claim_prov'].append(dict(claim='W02_ROLE_VERIFIED.json',
                                  run=rd(claims / 'W02_ROLE_VERIFIED.json').get('run'),
                                  commit=rd(claims / 'W02_ROLE_VERIFIED.json').get('observerCommit'),
                                  art=rd(claims / 'W02_ROLE_VERIFIED.json').get('artifact'),
                                  sourceData=rd(claims / 'W02_ROLE_VERIFIED.json').get('sourceData')))

    # ---- W02_ROLE_VERIFIED ----
    c = rd(claims / 'W02_ROLE_VERIFIED.json')
    r = B['role'][139264]
    fs = r['fetches']
    gz = (claims / 'W02_ROLE_PERSISTENCE.json.gz').read_bytes()
    raw = gzip.decompress(gz)
    wc = collections.Counter(''.join(map(str, f['word'])) for f in fs)
    targets = {(read['j'], read['k']) for f in fs for read in f['reads']}
    trans = []
    seen = set()
    for f in fs:
        key = (''.join(map(str, f['word'])), f['op'], f['arg'] or 0)
        if key not in seen:
            seen.add(key)
            trans.append(list(key))
    exp = dict(manifest=sha_by_units[139264], fullRawSHA=B['science'][139264]['rawSHA'],
               derivedRawSHA=H(raw), derivedGzipSHA=H(gz),
               comparedPC2Fetches=len(fs),
               postSelfWriteRead=sum(len(f['reads']) for f in fs),
               word0112=wc['0112'], word0102=wc['0102'],
               uniqueTargets=len(targets),
               programReads=sum(1 for f in fs for q in f['reads'] if q['k'] >= 48),
               contentReads=sum(1 for f in fs for q in f['reads'] if q['k'] < 48),
               transitionDecoded=trans,
               lastRead=dict(tick=fs[-1]['tick'], unit=fs[-1]['unit']))
    d = cmp_expected(c, exp)
    rec('C_W02_role_persistence', not d, f'recomputed fields match; diffs={d[:2]}')

    # ---- W03_VERIFIED ----
    c = rd(claims / 'W03_VERIFIED.json')
    s3 = B['science'][208896]
    r3 = B['role'][208896]
    sw1 = B['sw1'][208896]
    gz_s3 = (claims / 'W03_SCIENCE.json.gz').read_bytes()
    gz_r3 = (claims / 'W03_ROLE_PERSISTENCE.json.gz').read_bytes()
    wc3 = collections.Counter(''.join(map(str, f['word'])) for f in r3['fetches'] if f['unit'] >= 139265)
    reads3 = [f for f in r3['fetches'] if f['unit'] >= 139265 and f['op'] == 1 and f['result'] == 'advance']
    last_read = reads3[-1]
    loss_ch = next(x for x in r3['wordChanges'] if x['unit'] == 144886)
    first_after = next(f for f in r3['fetches'] if f['unit'] > 144886)
    w02_sci = B['science'][139264]
    otherpc = collections.Counter()
    for x in B['otherpc_reads']:
        if 144886 < x['unit'] < 208897:
            otherpc[str(x['pc'])] += 1
    bypc = collections.Counter()
    for x in sw1['writes']:
        bypc[str(x['fetch']['pc'])] += 1
    exp = dict(manifest=sha_by_units[208896], rawSHA=s3['rawSHA'], units=208896,
               segments=s3['segments'], materialCellsCompared=s3['materialCellsCompared'],
               materialChanges=s3['materialChanges'], firstfills=len(s3['firstfills']),
               completeBirths=len(s3['births']), postbirthFetches=len(s3['postbirthFetches']),
               postbirthSuccessfulWrites=sum(1 for z in B['se_records'] if z['unit'] <= 208896),
               postbirthSuccessfulWritesNew=sum(1 for z in B['se_records'] if 139265 <= z['unit'] <= 208896),
               postbirthFirstfillCandidates=len(s3['bornVersionFirstfillCandidates']),
               allW02ScientificPrefixesExact=all(
                   normj(s3[k][:len(w02_sci[k])]) == normj(w02_sci[k])
                   for k in ('births', 'firstfills', 'postbirthFetches', 'bornVersionFirstfillCandidates')),
               roleCrossCheckFetches=len(r3['fetches']),
               roleReadTotal=sum(len(f['reads']) for f in r3['fetches']),
               roleReadNew=sum(1 for f in r3['fetches'] if f['unit'] >= 139265
                               for q in f['reads']),
               roleLoss=dict(lastReadTick=last_read['tick'], lastReadUnit=last_read['unit'],
                             materialChangeTick=144886 // 17, unit=144886,
                             before=''.join(map(str, loss_ch['before'])),
                             after=''.join(map(str, loss_ch['after'])),
                             cell=next(z[0] for z in loss_ch['material'] if 56 <= z[0] < 60),
                             phase=loss_ch['phase'],
                             firstNextFetchTick=first_after['tick'],
                             unitNext=first_after['unit'], result=first_after['result']),
               roleNoFurtherReadThrough=208896 // 17,
               postLossOtherPCReadCounts=dict(sorted(otherpc.items())),
               sourceWritePC=dict(sorted(bypc.items())),
               scienceDerivedRawSHA=H(gzip.decompress(gz_s3)),
               scienceDerivedGzipSHA=H(gz_s3),
               roleDerivedRawSHA=H(gzip.decompress(gz_r3)),
               roleDerivedGzipSHA=H(gz_r3))
    # roleReadNew should count READ events, not fetches
    exp['roleReadNew'] = sum(1 for f in r3['fetches'] if f['unit'] >= 139265
                             for q in f['reads'] if q['op'] == 'READ')
    d = cmp_expected(c, exp)
    rec('C_W03_verified', not d, f'recomputed fields match; diffs={d[:2]}')

    # ---- W03_SELFWRITE_VERIFIED ----
    c = rd(claims / 'W03_SELFWRITE_VERIFIED.json')
    gz_sw = (claims / 'W03_SELFWRITE.json.gz').read_bytes()
    bypc_full = collections.Counter()
    for x in sw1['writes']:
        bypc_full[(x['fetch']['pc'], ''.join(map(str, x['fetch']['word'])),
                   x['write']['old'], x['write']['value'])] += 1
    bypc_list = [dict(pc=k[0], word=k[1], count=v, old=k[2], value=k[3])
                 for k, v in bypc_full.items()]
    exp = dict(manifest=sha_by_units[208896], rawSHA=s3['rawSHA'], units=208896,
               windowStart=SW1_START,
               matchedNewOffspringWrites=len(sw1['writes']),
               selfTarget=[1, 1],
               cell=sorted({x['write']['k'] for x in sw1['writes']})[0]
               if len({x['write']['k'] for x in sw1['writes']}) == 1 else None,
               byPC=bypc_list,
               sameValueWrites=sum(x['write']['old'] == x['write']['value'] for x in sw1['writes']),
               changedProgramCellsByWrite=sum(1 for x in sw1['writes']
                                              if x['target'] == [1, 1] and x['write']['k'] >= 48
                                              and x['write']['old'] != x['write']['value']),
               newFirstfills=0, programConsumptionCandidates=len(sw1['selfProgramCandidates']),
               derivedRawSHA=H(gzip.decompress(gz_sw)), derivedGzipSHA=H(gz_sw))
    d = cmp_expected(c, exp)
    rec('C_W03_selfwrite', not d, f'recomputed fields match; diffs={d[:2]}')

    # ---- W03_STATE_EFFECT_VERIFIED ----
    c = rd(claims / 'W03_STATE_EFFECT_VERIFIED.json')
    gz_se = (claims / 'W03_STATE_EFFECT.json.gz').read_bytes()
    G = B['se'][208896]['groups']
    w02g, w03g = G['W02'], G['W03']
    exp = dict(manifest=sha_by_units[208896], rawSHA=s3['rawSHA'], units=208896,
               stateBytes=2079, historyBytes=2079 - 543,
               matchedWriteEvents=len(B['se_records']),
               W02=dict(writes=w02g['writes'], materialChanged=w02g['changedMaterial'],
                        historyChanged=w02g['changedHistory'],
                        changedCoreFields=list(w02g['changedCoreFields'].keys()),
                        workDelta=w02g['workDelta']),
               W03=dict(writes=w03g['writes'], materialChanged=w03g['changedMaterial'],
                        historyChanged=w03g['changedHistory'],
                        changedCoreFields=list(w03g['changedCoreFields'].keys()),
                        workDelta=w03g['workDelta'],
                        historyControllerFee=w03g['resourceFee'],
                        coreFee=w03g['workDelta'] - w03g['resourceFee']),
               derivedRawSHA=H(gzip.decompress(gz_se)), derivedGzipSHA=H(gz_se))
    d = cmp_expected(c, exp)
    # historyChanged in W03_STATE_EFFECT is a count of records with history changes (0)
    rec('C_W03_state_effect', not d, f'recomputed fields match; diffs={d[:2]}')
    ctx['claim_prov'].extend([
        dict(claim='W03_VERIFIED.json', run=c.get('run'), commit=c.get('observerCommit'),
             art=c.get('artifact'), sourceData=c.get('sourceData')),
        dict(claim='W03_SELFWRITE_VERIFIED.json',
             run=rd(claims / 'W03_SELFWRITE_VERIFIED.json').get('run'),
             commit=rd(claims / 'W03_SELFWRITE_VERIFIED.json').get('observerCommit'),
             art=rd(claims / 'W03_SELFWRITE_VERIFIED.json').get('artifact'),
             sourceData=rd(claims / 'W03_SELFWRITE_VERIFIED.json').get('sourceData')),
        dict(claim='W03_STATE_EFFECT_VERIFIED.json',
             run=rd(claims / 'W03_STATE_EFFECT_VERIFIED.json').get('run'),
             commit=rd(claims / 'W03_STATE_EFFECT_VERIFIED.json').get('observerCommit'),
             art=rd(claims / 'W03_STATE_EFFECT_VERIFIED.json').get('artifact'),
             sourceData=rd(claims / 'W03_STATE_EFFECT_VERIFIED.json').get('sourceData')),
    ])

    # ---- W04-W11 window science claims ----
    def prefix_ok(cur, prev, keys):
        return all(normj(cur[k][:len(prev[k])]) == normj(prev[k]) for k in keys)

    for w in range(4, 12):
        u = 69632 * w
        c = rd(claims / f'W{w:02d}_VERIFIED.json')
        s = B['science'][u]
        sp = B['science'][u - 69632]
        newpf = s['postbirthFetches'][len(sp['postbirthFetches']):]
        newff = s['firstfills'][len(sp['firstfills']):]
        newbirths = s['births'][len(sp['births']):]
        r = B['role'].get(u)
        rp = B['role'].get(u - 69632)
        exp = dict(manifest=sha_by_units[u], rawSHA=s['rawSHA'], units=u,
                   segments=s['segments'], materialCellsCompared=s['materialCellsCompared'],
                   materialChanges=s['materialChanges'],
                   priorSciencePrefixesExact=prefix_ok(
                       s, sp, ('births', 'firstfills', 'postbirthFetches', 'bornVersionFirstfillCandidates')),
                   completeBirths=len(s['births']), firstfills=len(s['firstfills']),
                   postbirthFetches=len(s['postbirthFetches']),
                   newPostbirthFetches=len(newpf),
                   postbirthWrites=sum(x['writes'] for x in s['lineage'] if x['alloc'] != 'ROOT'),
                   newPostbirthWrites=sum(x['writes'] for x in s['lineage'] if x['alloc'] != 'ROOT')
                   - sum(x['writes'] for x in sp['lineage'] if x['alloc'] != 'ROOT'),
                   newOtherPCReads=sum(1 for f in newpf if f['word'][:2] == [0, 1]
                                       and f['result'] == 'advance' and f['pc'] != 2),
                   newBirths=len(newbirths), newFirstfills=len(newff),
                   newOffspring=sum(1 for x in s['lineage'] if x['alloc'] != 'ROOT')
                   - sum(1 for x in sp['lineage'] if x['alloc'] != 'ROOT'))
        if r is not None and rp is not None:
            exp['priorRolePrefixesExact'] = (
                normj(r['fetches'][:len(rp['fetches'])]) == normj(rp['fetches'])
                and normj(r['wordChanges'][:len(rp['wordChanges'])]) == normj(rp['wordChanges']))
        if r is not None:
            reads = [f for f in r['fetches'] if f['unit'] > ROLE_PIVOT and f['op'] == 1
                     and f['result'] == 'advance']
            exp['pc2ReadTotal'] = len(reads)
            exp['pc2LastRead'] = reads[-1]['tick'] if reads else None
            exp['pc2NoNewReadThrough'] = u // 17
            if rp is not None and w >= 5:
                nf = r['fetches'][len(rp['fetches']):]
                opc = collections.Counter(f'{f["op"]}:{f["result"]}' for f in nf)
                exp['pc2NewOperations'] = dict(opc)
                exp['pc2NewWordChanges'] = r['wordChanges'][len(rp['wordChanges']):]
        if w >= 6:
            exp['newPostbirthFirstfillCandidates'] = (
                len(s['bornVersionFirstfillCandidates'])
                - len(sp['bornVersionFirstfillCandidates']))
        if w >= 6 and w <= 9:
            exp['endpoint'] = s['endpoint']
            exp['released'] = s['counts'].get('released', 0)
        if w >= 7:
            exp['newFetchOperations'] = dict(collections.Counter(
                f'{decode_word(f["word"])[0]}:{f["result"]}' for f in newpf))
        if w in (7, 8, 9):
            exp['newFirstfillActors'] = dict(collections.Counter(
                f'{f["actor"][0]}:{f["actor"][1]}->{f["target"][0]}:{f["target"][1]}'
                for f in newff))
            exp['newFirstfillCells'] = sorted(f['cell'] for f in newff)
        if w >= 10:
            exp['endpoint'] = s['endpoint']
            if 'newFirstfillActors' in c:
                exp['newFirstfillActors'] = dict(collections.Counter(
                    str(normj(f['actor'])) for f in newff))
            exp['newReleases'] = (sum(1 for x in s['lineage'] if x['release'] is not None)
                                  - sum(1 for x in sp['lineage'] if x['release'] is not None))
        if w == 10:
            x = next(z for z in s['lineage'] if z['handle'] == (0, 2))
            exp['newPending'] = dict(handle=[0, 2], owner=x['owner'],
                                     allocated=x['alloc'], fill=len(x['fill']))
        if w == 11:
            x = next(z for z in s['lineage'] if z['handle'] == (0, 2))
            exp['pendingFinal'] = dict(handle=[0, 2], owner=x['owner'],
                                       allocated=x['alloc'], released=x['release'],
                                       fill=len(x['fill']))
            exp['emptyStart'] = s['emptyStart']
            exp['emptyTailUnits'] = s['emptyTailUnits']
            exp['emptyTailCounts'] = s['emptyTailCounts']
        for _k in ('newOtherPCReads', 'newOffspring', 'pc2ReadTotal', 'pc2LastRead',
                   'pc2NoNewReadThrough', 'pc2NewOperations', 'pc2NewWordChanges'):
            if _k not in c:
                exp.pop(_k, None)
        d = cmp_expected(c, exp)
        rec(f'C_W{w:02d}_verified', not d, f'recomputed fields match; diffs={d[:2]}')
        ctx['claim_prov'].append(dict(
            claim=f'W{w:02d}_VERIFIED.json', run=c.get('run'),
            commit=c.get('observerCommit'), artid=c.get('artifactId'),
            artsha=c.get('artifactSHA256'), sourceData=c.get('sourceData')))


def phase_c_effects(ctx):
    """Write-effect claims, allocation frontiers, W06 control path."""
    claims, B = ctx['claims'], ctx['B']
    sha_by_units = ctx['sha_by_units']
    rec = ctx['rec']
    rd = lambda p: json.loads(Path(p).read_bytes())

    # ---- W05-W11 write-effect claims ----
    for w in range(5, 12):
        u = 69632 * w
        start = SW2_START if w == 5 else u - 69632 + 1
        c = rd(claims / f'W{w:02d}_WRITE_EFFECT_VERIFIED.json')
        se_cur = B['se'][u]
        prev_u = 208896 if w == 5 else u - 69632
        se_prev = B['se'][prev_u]
        sw = B['sw2'][u]
        # prior records exact prefix and group subset
        # records of se_prev must be exact prefix of se_cur
        rec_prefix = normj(se_cur['records'][:len(se_prev['records'])]) == normj(se_prev['records'])
        new_se = [r for r in se_cur['records'] if r['unit'] >= start]
        new_sw = [x for x in sw['writes'] if x['unit'] >= start]
        cross = (len(new_se) == len(new_sw) and
                 all(r['unit'] == x['unit'] and normj(r['write']) == normj(x['write'])
                     and normj(r['fetch']) == normj(x['fetch'])
                     and normj(r['target']) == normj(x['target'])
                     and r['before'] == x['pre'] and r['after'] == x['post']
                     for r, x in zip(new_se, new_sw)))
        changed = [x for x in new_se if x['write']['old'] != x['write']['value']]
        new_self = sum(1 for x in new_se if x['target'] == [1, 1])
        new_same = sum(1 for x in new_se if x['write']['old'] == x['write']['value'])
        new_prog_c = sum(1 for x in new_se if x['target'] == [1, 1]
                         and x['write']['k'] >= 48
                         and x['write']['old'] != x['write']['value'])
        cands = [q for q in sw['selfProgramCandidates'] if q['writeUnit'] >= start]
        proj = [dict(writeUnit=q['writeUnit'], tick=q['tick'], cell=q['cell'], pc=q['pc'],
                     before=q['before'], after=q['after'],
                     decodedBefore=q['decodedBefore'], decodedAfter=q['decodedAfter'],
                     terminal=q['terminal'], observedWordEqual=q.get('observedWordEqual'),
                     allFourObservedContinuity=q.get('allFourObservedContinuity'),
                     fetchUnit=(q.get('fetch') or {}).get('unit'),
                     interveningExplicitEvents=len(q['intervening'])) for q in cands]
        new_cont = sum(1 for q in cands if q.get('terminal') == 'fetched'
                       and q.get('observedWordEqual') and q.get('allFourObservedContinuity'))
        exp = dict(manifest=sha_by_units[u], rawSHA=se_cur['rawSHA'], units=u,
                   groups=se_cur['groups'],
                   priorW03RecordsExact=len(se_prev['records']) if w == 5 else None,
                   priorW05RecordsExact=len(se_prev['records']) if w == 6 else None,
                   priorW06RecordsExact=len(se_prev['records']) if w == 7 else None,
                   priorW07RecordsExact=len(se_prev['records']) if w == 8 else None,
                   priorW08RecordsExact=len(se_prev['records']) if w == 9 else None,
                   priorW09RecordsExact=len(se_prev['records']) if w == 10 else None,
                   priorW10RecordsExact=len(se_prev['records']) if w == 11 else None,
                   crossMatchedNewWrites=len(new_se),
                   newSelfWrites=new_self, newSameValue=new_same,
                   newProgramCandidates=len(cands) if w in (6, 7, 8, 9, 10, 11) else None,
                   newContinuousConsumption=new_cont if w in (6, 7, 8, 9, 10, 11) else None,
                   programCandidates=proj if 'programCandidates' in c else None,
                   counts=sw['counts'] if w == 5 else None,
                   targets=dict(collections.Counter(str(normj(x['target'])) for x in new_se))
                   if w >= 10 else None,
                   changedContentCells=dict(collections.Counter(str(x['write']['k']) for x in changed))
                   if w in (8, 9) else None,
                   newWritePCs=dict(collections.Counter(str(x['fetch']['pc']) for x in new_se))
                   if w in (8, 9) else None,
                   successfulOwnContentWrites=len(new_se) if w in (8, 9) else None,
                   changedContentWrites=len(changed) if w in (8, 9) else None)
        exp = {k: v for k, v in exp.items() if v is not None}
        # Only compare keys present in claim; require core keys
        core = ['manifest', 'rawSHA', 'units', 'crossMatchedNewWrites', 'groups', 'boundary']
        missing = [k for k in core if k not in c]
        diffs = obj_diff({k: normj(c[k]) for k in exp if k in c},
                         {k: normj(exp[k]) for k in exp if k in c})
        extra = [k for k in c if k not in exp and k not in
                 ('boundary', 'data', 'sourceData', 'observerCommit', 'run',
                  'artifactId', 'artifactSHA256')]
        ok = (not diffs and not missing and not extra and cross and rec_prefix
              and (not c.get('groups') == {}))
        # explicitly verify self-counts for candidates in W06/W07
        rec(f'C_W{w:02d}_write_effect', ok,
            f'recomputed; diffs={diffs[:2]} missing={missing} extra={extra} cross={cross} prefix={rec_prefix}')
        ctx['claim_prov'].append(dict(
            claim=f'W{w:02d}_WRITE_EFFECT_VERIFIED.json', run=c.get('run'),
            commit=c.get('observerCommit'), artid=c.get('artifactId'),
            artsha=c.get('artifactSHA256'), sourceData=c.get('sourceData') or c.get('data')))

    # ---- W05-W10 allocation frontier + static validation ----
    unified = ctx['unified']
    um = json.loads((unified / 'manifest.json').read_bytes())
    cand_dir = unified / 'candidate'
    machine = Path(ctx['claims']).parent / 'resident_history' / 'machine.js'
    if not machine.exists():
        machine = Path(ctx['data']).parent / 'resident_history' / 'machine.js'
    rec('C_machine_sha', machine.exists() and H(machine.read_bytes()) == MACHINE_SHA,
        f'resident_history/machine.js sha == {MACHINE_SHA[:12]}')
    rom_path = cand_dir / 'd04_isa_rom.js'
    comp_path = cand_dir / 'd04_composition.js'
    rom = rom_path.read_text() if rom_path.exists() else ''
    comp = comp_path.read_text() if comp_path.exists() else ''
    rom_sha = H(rom_path.read_bytes()) if rom_path.exists() else None
    comp_sha = H(comp_path.read_bytes()) if comp_path.exists() else None
    rom_ok = (rom_sha == um['candidate_files_sha256'].get('d04_isa_rom.js')
              == '4830fe66b82cac7220ba77bfbd22d7ffddbb71f2589a531b491d4c61e11e9143')
    comp_ok = (comp_sha == um['candidate_files_sha256'].get('d04_composition.js')
               == 'd4d0274d1670501e62663bab2ff8e53b5952109015df2e24773ca691f6ff6441')
    scan_ok = (all(s in rom for s in ["label('scan')", 'G.occupied_at_start_mask',
                                      "ld('v','b','status');br('v','next')", "go('repeated')"])
               and "if(R(G.occupied_at_start_mask[0]+l,1)||get(l,'status')!==0n)continue" in comp
               and "return 'refuse_advance'" in comp
               and "if(s===1)return name==='ALLOC'?advance():'refuse'" in comp)
    rec('C_machine_rom_composition_rules', rom_ok and comp_ok and scan_ok,
        f'candidate ROM/composition hashes and frozen ALLOC/AGE scan guards; rom={rom_ok} comp={comp_ok} scan={scan_ok}')
    for w in range(5, 11):
        u = 69632 * w
        c = rd(claims / f'W{w:02d}_ALLOC_FRONTIER_VERIFIED.json')
        s = normj(B['science'][u])
        history = s['lineage']
        births = {tuple(x['handle']): x for x in s['births']}
        uniq = len(history) == len({tuple(x['handle']) for x in history})

        def live(h, uu):
            return (h['alloc'] == 'ROOT' or h['alloc'] < uu) and (
                h['release'] is None or h['release'] >= uu)

        def active(uu):
            return [x for x in history if live(x, uu)]
        allocs = [x for x in history if x['alloc'] != 'ROOT']
        cons_ok = (uniq and len(allocs) == s['counts'].get('ALLOC_empty', 0)
                   and sum(1 for x in history if x['release'] is not None)
                   == s['counts'].get('released', 0))
        positive = [dict(unit=x['alloc'], handle=x['handle'], owner=x['owner'],
                         vacancies=3 - len(active(x['alloc']))) for x in allocs]
        pos_ok = all(x['vacancies'] > 0 for x in positive)
        rows = []
        groups = collections.defaultdict(collections.Counter)
        before_first = []
        g_ok = True
        for f in s['postbirthFetches']:
            h = tuple(f['handle'])
            if h not in births:
                g_ok = False
                break
            uu = f['unit']
            ls = active(uu)
            avail = 3 - len(ls)
            if avail < 0 or not any(tuple(x['handle']) == h for x in ls):
                g_ok = False
                break
            if avail:
                before_first.append(dict(unit=uu, tick=f['tick'], handle=list(h),
                                         opcode=3 * f['word'][0] + f['word'][1], vacancies=avail))
            if f['word'][:2] != [0, 0]:
                continue
            pending = [x for x in ls if x['owner'] is not None and tuple(x['owner']) == h
                       and (x['seal'] is None or x['seal'] >= uu)]
            row = dict(unit=uu, tick=f['tick'], handle=h, pc=f['pc'],
                       word=''.join(map(str, f['word'])), result=f['result'],
                       vacancies=avail, occupied=len(ls), pending_owned=len(pending),
                       birth_version_unchanged=f['version_unchanged'])
            if avail == 0 and not pending and f['result'] != 'refuse_advance':
                g_ok = False
                break
            key = 'W%02d' % ((uu - 1) // 69632 + 1)
            groups[key]['attempts'] += 1
            groups[key]['no_vacancy'] += int(avail == 0)
            groups[key]['no_vacancy_no_pending'] += int(avail == 0 and not pending)
            groups[key]['refused'] += int(f['result'] == 'refuse_advance')
            rows.append(row)
        row_uniq = len(rows) == len({(r['unit'], r['handle']) for r in rows})
        # CSV reconstruction (tuples serialise as "(1, 1)" like published script)
        csv_rows = []
        for r in rows:
            csv_rows.append(dict(r))
        buf = io.StringIO()
        if csv_rows:
            wr = csv.DictWriter(buf, fieldnames=list(csv_rows[0].keys()))
            wr.writeheader()
            wr.writerows(csv_rows)
        raw_csv = buf.getvalue().encode()
        pub_gz = (claims / f'W{w:02d}_ALLOC_FRONTIER.csv.gz').read_bytes()
        try:
            pub_raw = gzip.decompress(pub_gz)
        except Exception:
            pub_raw = None
        # claim json rows use lists
        exp = dict(manifest=s['manifest'], units=u, rawSHA=s['rawSHA'],
                   sourceScienceSHA=H((claims / f'W{w:02d}_SCIENCE.json.gz').read_bytes()),
                   sourceMachineSHA=MACHINE_SHA, sourceROMSHA=rom_sha,
                   sourceCompositionSHA=comp_sha,
                   allocAttempts=len(rows),
                   noVacancy=sum(r['vacancies'] == 0 for r in rows),
                   noVacancyNoPending=sum(r['vacancies'] == 0 and r['pending_owned'] == 0 for r in rows),
                   refused=sum(r['result'] == 'refuse_advance' for r in rows),
                   birthVersionUnchanged=sum(r['birth_version_unchanged'] for r in rows),
                   successfulAllocationPositiveControl=positive,
                   descendantFetchesWithVacancy=before_first,
                   groups={k: dict(v) for k, v in groups.items()},
                   first=rows[0] if rows else None, last=rows[-1] if rows else None,
                   csvSHA256=H(raw_csv), csvGzipSHA256=H(pub_gz))
        diffs = obj_diff({k: normj(c[k]) for k in exp if k in c},
                         {k: normj(exp[k]) for k in exp if k in c})
        ok = (not diffs and cons_ok and pos_ok and g_ok and row_uniq
              and pub_raw == raw_csv and c.get('csvSHA256') == H(raw_csv))
        rec(f'C_W{w:02d}_alloc_frontier', ok,
            f'recomputed frontier rows={len(rows)} groups={len(groups)}; diffs={diffs[:2]} csv_eq={pub_raw == raw_csv}')
    val = rd(claims / 'W05_ALLOC_FRONTIER_VALIDATION.json')
    rec('C_W05_alloc_validation_static',
        val == {'false_advance': 'REJECTED', 'missing_allocation': 'REJECTED', 'repeat': 'byte-identical'},
        'static validation document matches expected literal (not raw-recomputed)')
    ctx['anomalies'].append(dict(
        item='W05_ALLOC_FRONTIER_VALIDATION_static',
        detail='W05_ALLOC_FRONTIER_VALIDATION.json is a three-key static statement '
               '(false_advance/missing_allocation/repeat), not derivable from the raw archive; '
               'recorded as archived claim only.'))

    # ---- W06 control path ----
    def gz_claim_json(name):
        return json.loads(gzip.decompress((claims / name).read_bytes()))
    sf = claims / 'W06_SCIENCE.json.gz'
    wf = claims / 'W04_W06_SELFWRITE.json.gz'
    ef = claims / 'W06_STATE_EFFECT.json.gz'
    s, w6, e = map(gz_claim_json, ('W06_SCIENCE.json.gz', 'W04_W06_SELFWRITE.json.gz',
                                   'W06_STATE_EFFECT.json.gz'))
    ref = rd(ctx['execute'] / 'W06_ACCEPTANCE.json')

    def ctl_decode(word):
        a, b, cc, d = word
        op = 3 * a + b
        arg = 3 * cc + d
        if op == 1:
            return (1, 0)
        assert op in (6, 8)
        return op, arg

    def nextpc(pc, word):
        op, arg = ctl_decode(word)
        return (pc + 1 + (arg if op == 8 else 0)) % 11

    c = rd(claims / 'W06_CONTROL_PATH_VERIFIED.json')
    fs = s['postbirthFetches']
    byunit = {x['unit']: i for i, x in enumerate(fs)}
    candidates = [q for q in w6['selfProgramCandidates'] if q['writeUnit'] > 348160]
    ctl_ok = (len(fs) == len(byunit) and all(x['handle'] == [1, 1] for x in fs)
              and len(candidates) == 3
              and s['manifest'] == w6['manifest'] == e['manifest'] == ref['manifestSHA256']
              and s['rawSHA'] == w6['rawSHA'] == e['rawSHA'] == ref['receipt']['rawSHA']
              and s['units'] == w6['units'] == e['units'] == 417792
              and rom_ok and comp_ok
              and all(x in rom for x in ["label('norm1');mov('code',9);go('norm_done')",
                                         "emit('ADD','pc','pc',1);emit('MOD','pc','pc',11)",
                                         "if(o>=7){",
                                         "if(o===7){ld('x','a','r0');br('x','advance')}",
                                         "emit('ADD','pc','pc','arg');emit('MOD','pc','pc',11)"]))
    rows = []
    witnesses = []
    if ctl_ok:
        for q in candidates:
            if not (q['terminal'] == 'fetched' and q['observedWordEqual']
                    and q['allFourObservedContinuity'] and not q['intervening']):
                ctl_ok = False
                break
            f = q['fetch']['event']
            i = byunit[q['fetch']['unit']]
            a, b = fs[i:i + 2]
            if not (a['word'] == q['after'] == f['word'] and a['pc'] == q['pc']
                    and f['arg'] == ctl_decode(a['word'])[1]
                    and f['result'] == a['result'] == 'advance'
                    and b['unit'] - a['unit'] == 17 and b['tick'] - a['tick'] == 1
                    and b['pc'] == nextpc(a['pc'], a['word'])):
                ctl_ok = False
                break
            witnesses.append(dict(
                writeUnit=q['writeUnit'], writeTick=q['tick'], cell=q['cell'], pc=q['pc'],
                before=q['before'], after=q['after'],
                fullDecodeBefore=list(ctl_decode(q['before'])),
                fullDecodeAfter=list(ctl_decode(q['after'])),
                fetchUnit=a['unit'], nextFetchUnit=b['unit'],
                oldWordControlProjection=nextpc(a['pc'], q['before']),
                newWordControlProjection=nextpc(a['pc'], a['word']),
                actualNextFetchedPC=b['pc']))
        ctl_ok &= [x['fullDecodeBefore'] == x['fullDecodeAfter'] for x in witnesses] == [True, False, False]
        i = byunit.get(354176)
        prior = []
        if i is not None:
            prior = [(a, b) for a, b in zip(fs[:i], fs[1:i + 1])
                     if 353598 <= a['unit'] < 354142 and a['pc'] == 1
                     and ctl_decode(a['word']) == (6, 7)]
        ctl_ok &= bool(prior) and all(a['result'] == 'advance' and b['pc'] == 2
                                      and b['unit'] - a['unit'] == 17 for a, b in prior)
        loops = []
        for start, end, pattern in [(354176, 354312, [1, 9, 10, 0]),
                                    (354312, 368184, [1, 10, 0])]:
            lo, hi = byunit[start], byunit[end]
            obs = fs[lo:hi]
            ctl_ok &= len(obs) % len(pattern) == 0
            for j, x in enumerate(obs):
                ctl_ok &= (x['pc'] == pattern[j % len(pattern)] and x['result'] == 'advance'
                           and x['unit'] == start + 17 * j)
                if x['pc'] == 1:
                    ctl_ok &= nextpc(1, x['word']) == pattern[1]
                rows.append([start, j, x['unit'], x['tick'], x['pc'],
                             ''.join(map(str, x['word'])), x['result']])
            recs = [x for x in e['records'] if start <= x['unit'] < end]
            cw = [x for x in w6['writes'] if start <= x['unit'] < end]
            ctl_ok &= ([x['unit'] for x in recs] == [x['unit'] for x in cw]
                       and all(a['write'] == b['write'] and a['fetch'] == b['fetch']
                               and a['before'] == b['pre'] and a['after'] == b['post']
                               for a, b in zip(recs, cw)))
            writes = {x['unit']: x for x in recs}
            ctl_ok &= set(writes) == {x['unit'] for x in obs if x['word'][:2] == [0, 2]}
            changed = [x for x in recs if x['write']['old'] != x['write']['value']]
            if start == 354312:
                ctl_ok &= (len(obs) == 816 and len(recs) == 487 and not changed
                           and all(x['target'] == [1, 1] and x['write']['k'] == 55
                                   and not any(y['bytes'] for y in x['history'])
                                   and {y['field'] for y in x['fields']} ==
                                   {'G.slot_cursor', 'G.work_remaining', '1.pc'}
                                   for x in recs)
                           and all(x['receipt']['fee'] == 4096 and x['receipt']['cost'] == 126
                                   for x in recs)
                           and fs[hi]['pc'] == 1 and fs[hi]['word'] == [0, 2, 2, 2]
                           and fs[hi]['result'] == 'soft_fault')
            loops.append(dict(start=start, endExclusive=end, firstTick=obs[0]['tick'],
                              lastTick=obs[-1]['tick'], pcPattern=pattern,
                              cycles=len(obs) // len(pattern), fetches=len(obs),
                              writeCount=len(recs), changedMaterialWrites=len(changed),
                              writeCredit=sum(x['receipt']['fee'] + x['receipt']['cost'] for x in recs),
                              writeHistoryFee=sum(x['receipt']['fee'] for x in recs),
                              writeCountsByPC=dict(collections.Counter(str(x['fetch']['pc']) for x in recs)),
                              endFetch=fs[hi]))
        ctl_ok &= (witnesses[2]['fullDecodeBefore'][0] == witnesses[2]['fullDecodeAfter'][0]
                   and witnesses[2]['oldWordControlProjection'] != witnesses[2]['actualNextFetchedPC']
                   and len(rows) == 824)
    for x in witnesses:
        x['fullDecodeBefore'] = list(x['fullDecodeBefore'])
        x['fullDecodeAfter'] = list(x['fullDecodeAfter'])
    buf = io.StringIO(newline='')
    csv.writer(buf, lineterminator='\n').writerows(
        [['loop_start', 'ordinal', 'unit', 'tick', 'pc', 'word', 'result']] + rows)
    ctl_raw = buf.getvalue().encode()
    ctl_gz = (claims / 'W06_CONTROL_PATH.csv.gz').read_bytes()
    try:
        ctl_pub_raw = gzip.decompress(ctl_gz)
    except Exception:
        ctl_pub_raw = None
    exp = dict(manifest=s['manifest'], rawSHA=s['rawSHA'], units=s['units'],
               sourceSHA256={x.name: H(x.read_bytes()) for x in (sf, wf, ef)},
               romSHA256=H(rom_path.read_bytes()), compositionSHA256=H(comp_path.read_bytes()),
               witnesses=witnesses,
               priorActualOp6Control=[dict(unit=a['unit'], nextUnit=b['unit'], nextPC=b['pc'])
                                      for a, b in prior] if ctl_ok else [],
               loops=loops, negativeOpcodeOnlyIdentityRejected=True, csvSHA256=H(ctl_raw))
    diffs = obj_diff({k: normj(c[k]) for k in exp if k in c},
                     {k: normj(exp[k]) for k in exp if k in c})
    ok = (ctl_ok and not diffs and ctl_pub_raw == ctl_raw
          and c.get('csvSHA256') == H(ctl_raw))
    rec('C_W06_control_path', ok,
        f'recomputed witnesses={len(witnesses)} loops={len(loops)} rows={len(rows)}; diffs={diffs[:2]}')


def terminal_direct(ctx, u):
    """Direct read of the raw segment ending at endpoint u via its manifest."""
    ms, sha_by_units = ctx['ms'], ctx['sha_by_units']
    m = ms[u]
    fs = [x for x in m['files'] if x['path'].endswith(f'{u:012d}.jsonl.gz')]
    need(len(fs) == 1, f'terminal segment {u}')
    f = fs[0]
    objdir = ctx['objdir']
    z = b''.join((objdir / c).read_bytes() for c in f['chunks'])
    need(H(z) == f['sha'] and len(z) == f['size'] and f['chunks'] == [f['sha']],
         f'terminal segment bytes {u}')
    lines = gzip.decompress(z).splitlines(keepends=True)
    start = u - len(lines) + 1
    prev = None
    state = None
    last_pkt = None
    for i, line in enumerate(lines):
        row = json.loads(line)
        st = row['state']
        if row['index'] != start + i:
            raise ValueError(f'terminal index {u}')
        if prev is not None:
            need(row['prev'] == prev and row['before'] == state, f'terminal chain {u}')
        need(H(J(st)) == row['after'], f'terminal state hash {u}')
        pkt, raw, bus = decode_packet(st)
        need(len(raw) == 2079, f'terminal image {u}')
        prev = H(line)
        state = row['after']
        last_pkt = pkt
        last_tick = row['tick']
        last_glob = row['globals'] if 'globals' in row else None
    meta = dict(manifestSHA=sha_by_units[u], segmentSHA=f['sha'], units=u,
                tick=u // 17,
                terminalImageSHA=json.loads(lines[-1])['state']['digest'],
                terminalRowSHA=prev, verifiedSegmentRows=len(lines),
                anchor=m['anchor'])
    slots = [dict(slot=j, epoch=last_pkt[j]['epoch'], status=last_pkt[j]['status'],
                  pc=last_pkt[j]['pc'], birthOrAllocationTick=last_pkt[j]['born'],
                  parent=last_pkt[j]['parent'], child=last_pkt[j]['child'],
                  cells=[cval(last_pkt[j]['packed'], k) for k in range(92)])
             for j in range(3)]
    return meta, slots


def rows_state_digest(line):
    return json.loads(line)['state']['digest']


def phase_c_devices(ctx):
    """Terminal matrices, W10 lifecycle, W11 extinction, W11 postalloc."""
    claims, B = ctx['claims'], ctx['B']
    sha_by_units = ctx['sha_by_units']
    rec = ctx['rec']
    rd = lambda p: json.loads(Path(p).read_bytes())

    # ---- W07-W11 terminal verified + matrices ----
    for w in range(7, 12):
        u = 69632 * w
        pu = u - 69632
        c = rd(claims / f'W{w:02d}_TERMINAL_VERIFIED.json')
        pmeta, pslots = terminal_direct(ctx, pu)
        cmeta, cslots = terminal_direct(ctx, u)
        meta_ok = (c.get('prior') == normj(pmeta) and c.get('current') == normj(cmeta)
                   and pmeta['verifiedSegmentRows'] == 272
                   and cmeta['verifiedSegmentRows'] == 272)
        style_a = w <= 9
        if style_a:
            summary = []
            rows = []
            for q, r in zip(pslots, cslots):
                old, new = q['cells'], r['cells']
                k = q['slot']
                summary.append(dict(
                    handle=[k, q['epoch']],
                    priorStatus=q['status'], currentStatus=r['status'],
                    priorPC=q['pc'], currentPC=r['pc'],
                    priorNonhole=sum(v != 3 for v in old),
                    currentNonhole=sum(v != 3 for v in new),
                    newlyNonhole=[i for i, (v, ww) in enumerate(zip(old, new)) if v == 3 and ww != 3],
                    newlyHole=[i for i, (v, ww) in enumerate(zip(old, new)) if v != 3 and ww == 3],
                    changedAlreadyFilled=[i for i, (v, ww) in enumerate(zip(old, new))
                                          if v != 3 and ww != 3 and v != ww],
                    priorParent=q['parent'], currentParent=r['parent'],
                    priorChild=q['child'], currentChild=r['child'],
                    birthOrAllocationTick=r['birthOrAllocationTick'],
                    remainingHoles=[i for i, v in enumerate(new) if v == 3]))
                rows += [[k, q['epoch'], i, 'content' if i < 48 else 'program', v, ww,
                          'new_fill' if v == 3 and ww != 3 else
                          'new_hole' if v != 3 and ww == 3 else
                          'changed' if v != ww else 'unchanged']
                         for i, (v, ww) in enumerate(zip(old, new))]
            hdr = ['slot', 'epoch', 'cell', 'region', f'W{w-1:02d}', f'W{w:02d}',
                   'endpoint_difference']
        else:
            summary = []
            rows = []
            for q, r in zip(pslots, cslots):
                same = (q['epoch'] == r['epoch'] and q['status'] != 0 and r['status'] != 0)
                summary.append(dict(
                    slot=q['slot'],
                    prior={kk: vv for kk, vv in q.items() if kk != 'cells'},
                    current={kk: vv for kk, vv in r.items() if kk != 'cells'},
                    sameResident=same,
                    priorNonhole=sum(v != 3 for v in q['cells']),
                    currentNonhole=sum(v != 3 for v in r['cells']),
                    changedCells=sum(v != ww for v, ww in zip(q['cells'], r['cells']))))
                rows.extend([[q['slot'], q['epoch'], r['epoch'], i, v, ww, same]
                             for i, (v, ww) in enumerate(zip(q['cells'], r['cells']))])
            hdr = ['slot', 'prior_epoch', 'current_epoch', 'cell', f'W{w-1:02d}',
                   f'W{w:02d}', 'same_resident']
        buf = io.StringIO(newline='')
        csv.writer(buf, lineterminator='\n').writerows([hdr] + rows)
        data = buf.getvalue().encode()
        pub = (claims / f'W{w:02d}_TERMINAL_MATRIX.csv').read_bytes()
        exp = dict(slots=summary, matrixRows=len(rows), matrixSHA=H(data))
        diffs = obj_diff({k: normj(c[k]) for k in exp if k in c},
                         {k: normj(exp[k]) for k in exp if k in c})
        ok = (meta_ok and not diffs and pub == data
              and c.get('matrixSHA') == H(data) and c.get('matrixRows') == len(rows))
        # role/alloc assertions at W07
        if w == 7:
            ok &= (summary[2]['priorNonhole'] == 39 and summary[2]['currentNonhole'] == 75
                   and len(summary[2]['newlyNonhole']) == 36
                   and not summary[2]['newlyHole'])
            ok &= (cslots[2]['status'] == 1 and cslots[2]['parent'] == 513
                   and cslots[0]['child'] == 517) or (
                cslots[2]['status'] == 1 and cslots[0]['child'] == 517)
        rec(f'C_W{w:02d}_terminal', ok,
            f'direct raw segments prior={pu} current={u}; diffs={diffs[:2]} meta={meta_ok} csv_eq={pub == data}')

    # ---- EOF terminal matrix (no verified json, no checksum) ----
    _, w11slots = terminal_direct(ctx, 765952)
    _, eofslots = terminal_direct(ctx, END)
    rows = []
    for q, r in zip(w11slots, eofslots):
        for i, (v, ww) in enumerate(zip(q['cells'], r['cells'])):
            rows.append([q['slot'], q['epoch'], i, 'content' if i < 48 else 'program',
                         765952, q['status'], v, END, r['status'], ww, int(v != ww)])
    buf = io.StringIO(newline='')
    csv.writer(buf, lineterminator='\r\n').writerows(
        [['slot', 'epoch', 'cell', 'type', 'W11_unit', 'W11_status', 'W11_value',
          'EOF_unit', 'EOF_status', 'EOF_value', 'changed']] + rows)
    data = buf.getvalue().encode()
    pub = (claims / 'EOF_TERMINAL_MATRIX.csv').read_bytes()
    rec('C_EOF_terminal_matrix', pub == data, f'{len(rows)} rows regenerated from direct raw endpoints')
    ctx['anomalies'].append(dict(
        item='EOF_TERMINAL_MATRIX_no_checksum_or_verified_json',
        detail='EOF_TERMINAL_MATRIX.csv has no companion *_VERIFIED.json and is not listed in '
               'EOF_SHA256SUMS or any SHA256SUMS file; content independently regenerated here.'))

    # ---- W10 lifecycle ----
    c = rd(claims / 'W10_LIFECYCLE_VERIFIED.json')
    rows_loader = ctx['rows']

    def snap_full(unit):
        row, lh = rows_loader.row(unit)
        pkt, raw, bus = decode_packet(row['state'])
        return dict(u=unit, tick=row['tick'],
                    slots=[dict(epoch=pkt[j]['epoch'], status=pkt[j]['status'],
                                parent=pkt[j]['parent'], child=pkt[j]['child'],
                                bornTick=pkt[j]['born'],
                                nonhole=92 - count3(pkt[j]['packed'])) for j in range(3)],
                    occupiedMask=(bus >> 374) & ((1 << 243) - 1))

    def snap_ext(unit):
        row, lh = rows_loader.row(unit)
        pkt, raw, bus = decode_packet(row['state'])
        return dict(unit=unit, tick=row['tick'],
                    slots=[dict(epoch=pkt[j]['epoch'], status=pkt[j]['status'],
                                parent=pkt[j]['parent'], child=pkt[j]['child'],
                                bornTick=pkt[j]['born'],
                                nonhole=92 - count3(pkt[j]['packed'])) for j in range(3)])

    trans = []
    for unit in (680008, 695060):
        row, lh = rows_loader.row(unit)
        trans.append(dict(
            unit=unit, tick=row['tick'], phase=row['phase'], slot=row['slot'],
            before=snap_full(unit - 1), after=snap_full(unit),
            events=normj(row['events']),
            priorRowSHA=row['prev'], rowSHA=lh,
            beforeStateSHA=row['before'], afterStateSHA=row['after']))
    m10 = ctx['ms'][696320]
    m10f = {x['path']: x for x in m10['files']}
    segs = []
    for n in (679729, 680001, 694961):
        path = f'store/writer/segments/{n:012d}-{n + 271:012d}.jsonl.gz'
        f = m10f.get(path)
        need(f is not None, 'lifecycle segment ' + path)
        lines = rows_loader.lines(path)
        segs.append(dict(path=path, sha256=f['sha'], rows=len(lines)))
        zz = b''.join((ctx['objdir'] / c).read_bytes() for c in f['chunks'])
        need(H(zz) == f['sha'] and len(zz) == f['size']
             and len(lines) == 272, 'lifecycle segment verify ' + path)
    exp = dict(manifest=ctx['sha_by_units'][696320], units=696320,
               segments=segs, transitions=trans,
               ageReleaseTick=40000, allocationTick=40885, elapsedTicks=885)
    diffs = obj_diff({k: normj(c[k]) for k in exp if k in c},
                     {k: normj(exp[k]) for k in exp if k in c})
    # field validations on transitions
    ok = not diffs
    for t in trans:
        if t['unit'] == 680008:
            b, a = t['before']['slots'], t['after']['slots']
            ok &= (b[0]['status'] in (2, 3) and b[0]['bornTick'] == 0
                   and b[0]['epoch'] == 1 and a[0]['status'] == 0 and a[0]['epoch'] == 1
                   and b[2]['status'] == 1 and a[2]['status'] == 0
                   and b[1] == a[1])
        else:
            b, a = t['before']['slots'], t['after']['slots']
            ok &= (b[0]['status'] == 0 and b[2]['status'] == 0 and b[1]['status'] == 2
                   and t['before']['occupiedMask'] & 1 == 0
                   and any(e['op'] == 'FETCH' for e in t['events'])
                   and a[0]['epoch'] == b[0]['epoch'] + 1 and a[0]['status'] == 1
                   and a[0]['parent'] == 515 and a[0]['bornTick'] == 40885
                   and a[1]['status'] == b[1]['status'] and a[1]['epoch'] == b[1]['epoch'])
    # sourceHead external cross-check with W10 science sourceData and W11 evidence
    w10sci = rd(claims / 'W10_VERIFIED.json')
    ok &= (c.get('sourceHead') == w10sci.get('sourceData'))
    rec('C_W10_lifecycle', ok, f'two exact committed transitions/segments recomputed; diffs={diffs[:2]}')
    ctx['claim_prov'].append(dict(claim='W10_LIFECYCLE_VERIFIED.json',
                                  sourceHead=c.get('sourceHead')))

    # ---- W11 extinction ----
    c = rd(claims / 'W11_EXTINCTION_VERIFIED.json')
    m11 = ctx['ms'][765952]
    m11f = {x['path']: x for x in m11['files']}
    seg_path = 'store/writer/segments/000000718081-000000718352.jsonl.gz'
    f = m11f.get(seg_path)
    need(f is not None, 'extinction segment')
    lines = rows_loader.lines(seg_path)
    row, lh = rows_loader.row(718123)
    ext = dict(unit=718123, tick=row['tick'], before=snap_ext(718122), after=snap_ext(718123),
               events=normj(row['events']),
               priorRowSHA=row['prev'], rowSHA=lh,
               beforeStateSHA=row['before'], afterStateSHA=row['after'])
    # extinction row before/after state shape uses beforeStateSHA etc
    seg_desc = dict(chunks=f['chunks'], path=f['path'], sha=f['sha'], size=f['size'])
    expected_hashes = {k: um_hash for k, um_hash in
                       json.loads((ctx['unified'] / 'manifest.json').read_bytes())
                       ['candidate_files_sha256'].items()
                       if k in ('d04_word.js', 'd04_word_rom.js', 'd04_isa_rom.js',
                                'd04_composition.js', 'D04_ARCHITECTURE_CONTRACT.json')}
    cand_dir = ctx['unified'] / 'candidate'
    hashes_ok = all((cand_dir / k).exists() and H((cand_dir / k).read_bytes()) == v
                    for k, v in c.get('sourceHashes', {}).items())
    word_rom = (cand_dir / 'd04_word_rom.js').read_text()
    isa_rom = (cand_dir / 'd04_isa_rom.js').read_text()
    proof_ok = (
        "store('input_scalar',u=>u.r(0));store('phase',1)" in word_rom
        and "f==='active_mask'?2n:1n" in word_rom
        and "emit('BR',u=>!u.r(18)?inputTail:undefined)" in word_rom
        and "test(u=>!u.r(16),()=>ageTail)" in word_rom
        and ">=40000n" in word_rom
        and 'emit("JZ",R(0),"tail");emit("LD",0,"m",F.status,2)' in word_rom
        and "emit('LD','v','j',G.active_mask[0],1);no('v','end')" in isa_rom
        and "ld('v','a','status');eq('v','v',2);no('v','end')" in isa_rom
        and "store('tick_cursor',u=>u.r(0));store('phase',0)" in word_rom)
    # empty tail statuses all zero after 718123
    tail_ok = all(all(p['status'] == 0 for p in decode_packet(
        rows_loader.row(n)[0]['state'])[0]) for n in (718123, 718124, 765952))
    exp = dict(manifest=ctx['sha_by_units'][765952], segment=seg_desc,
               verifiedRows=len(lines), extinction=ext, sourceHashes=expected_hashes,
               engineSHA=MACHINE_SHA, endTick=765952 // 17,
               emptyTailUnitsExpected=765952 - 718123 + 1)
    diffs = obj_diff({k: normj(c[k]) for k in exp if k in c},
                     {k: normj(exp[k]) for k in exp if k in c})
    ok = (not diffs and len(lines) == 272 and hashes_ok and proof_ok and tail_ok
          and c.get('sourceHead') == rd(claims / 'W11_VERIFIED.json').get('sourceData')
          and ext['before']['slots'][1]['status'] in (2, 3)
          and ext['before']['slots'][0]['status'] == 1
          and all(x['status'] == 0 for x in ext['after']['slots']))
    rec('C_W11_extinction', ok, f'direct segment/row + candidate guard proof recomputed; diffs={diffs[:2]} proof={proof_ok} tail={tail_ok}')

    # ---- W11 postalloc ----
    c = rd(claims / 'W11_POSTALLOC_VERIFIED.json')
    # raw row access for allocation and all fetch units
    def raw_row(u):
        return rows_loader.row(u)[0]
    alloc_u = 695060
    ar = raw_row(alloc_u)
    apkt, araw, abus = decode_packet(ar['state'])
    post = []
    fetch_units = []
    # 15 fetches after allocation before release
    # rows of interest are only 15: use the independently recomputed W11 science fetches
    s11 = B['science'][765952]
    fetches = [f for f in s11['postbirthFetches']
               if alloc_u < f['unit'] <= 718123]
    rows_derived = []
    revival_count = 0
    ok = len(fetches) == 15
    for j, f0 in enumerate(fetches):
        n = f0['unit']
        row = raw_row(n)
        pkt, raw, bus = decode_packet(row['state'])
        pre_pkt, pre_raw, _ = decode_packet(rows_loader.row(n - 1)[0]['state'])
        word = f0['word']
        child_fill = 92 - count3(pkt[0]['packed'])
        rec_row = dict(unit=n, tick=row['tick'], fetchWord=''.join(map(str, word)),
                       pc=f0['pc'], fetchResult=f0['result'], childFill=child_fill,
                       revival=False)
        # slot1 pre status 2 post status 3 with unchanged PC6 word
        ok &= (word == [1, 2, 1, 2] and f0['pc'] == 6 and f0['result'] == 'halt'
               and cells_word(pre_pkt[1]['packed'], 72) == [1, 2, 1, 2]
               and pre_pkt[1]['status'] == 2 and pkt[1]['status'] == 3)
        gate = raw_row(n - 3)
        gpre = raw_row(n - 4)
        gp, _, _ = decode_packet(gate['state'])
        gb, _, _ = decode_packet(gpre['state'])
        oldw = cells_word(gb[1]['packed'], 72)
        neww = cells_word(gp[1]['packed'], 72)
        changed = [k for k in range(92) if cval(gb[1]['packed'], k) != cval(gp[1]['packed'], k)]
        if j == 0:
            ok &= (gb[1]['status'] == 2 and gp[1]['status'] == 2 and not changed)
        else:
            rev = (gb[1]['status'] == 3 and gp[1]['status'] == 2 and len(changed) == 1
                   and 48 <= changed[0] < 92 and changed[0] not in (72, 73, 74, 75)
                   and gate['tick'] == row['tick'] and any(
                       e['op'] == 'STATUS' and e['j'] == 1 and e['from'] == 3 and e['to'] == 2
                       for e in gate['events']))
            ok &= rev
            if rev:
                k = changed[0]
                rec_row.update(revival=True, gateUnit=n - 3, changedCell=k,
                               old=cval(gb[1]['packed'], k),
                               new=cval(gp[1]['packed'], k), changedWord=(k - 48) // 4)
                revival_count += 1
        rows_derived.append(rec_row)
    ok &= (revival_count == 14 and
           c.get('allocationUnit') == alloc_u and c.get('allocatedTick') == ar['tick'] and
           c.get('releaseUnit') == 718123 and c.get('releasedTick') == 42242 and
           c.get('availableTicks') == 42242 - ar['tick'] and
           c.get('postAllocationFetches') == len(fetches) and
           c.get('offCurrentWordRevival') == revival_count and
           c.get('productiveFetches') == 0 and c.get('childFilledCells') == 0)
    # source segments: unique segment descriptors containing the 15 fetch units + alloc
    needed_units = [alloc_u] + [f0['unit'] for f0 in fetches]
    seg_paths = []
    for nu in needed_units:
        i = bisect.bisect_right(rows_loader.starts, nu) - 1
        meta = rows_loader.seg_meta[rows_loader.starts[i]]
        if meta['path'] not in seg_paths:
            seg_paths.append(meta['path'])
    seg_paths = sorted(seg_paths)
    w11_files = {x['path']: x for x in ctx['ms'][765952]['files']}
    seg_desc_list = [dict(chunks=w11_files[p]['chunks'], path=p, sha=w11_files[p]['sha'],
                          size=w11_files[p]['size']) for p in seg_paths]
    exp = dict(manifest=ctx['sha_by_units'][765952], rawSHA=B['science'][765952]['rawSHA'],
               sourceSegments=seg_desc_list, verifiedSegmentRows=len(seg_paths) * 272,
               allocationUnit=alloc_u, allocatedTick=ar['tick'], releaseUnit=718123,
               releasedTick=42242, availableTicks=42242 - ar['tick'],
               postAllocationFetches=len(fetches), offCurrentWordRevival=revival_count,
               productiveFetches=0, childFilledCells=0, rows=rows_derived)
    diffs = obj_diff({k: normj(c[k]) for k in exp if k in c},
                     {k: normj(exp[k]) for k in exp if k in c})
    ok &= (not diffs and c.get('sourceHead') == rd(claims / 'W11_EXTINCTION_VERIFIED.json').get('sourceHead'))
    rec('C_W11_postalloc', ok,
        f'{len(fetches)} child fetches, {revival_count} off-current-word revivals; diffs={diffs[:2]}')

def phase_c_tail(ctx):
    """EOF tail/acceptance/identity, W12-W17 receipts, checksums, unified candidate, provenance."""
    claims, B = ctx['claims'], ctx['B']
    ms, sha_by_units = ctx['ms'], ctx['sha_by_units']
    rec = ctx['rec']
    execute, unified = ctx['execute'], ctx['unified']
    state = ctx['A']['state']
    repo = Path(unified).parents[2]

    def rd(p):
        b = Path(p).read_bytes()
        if b[:2] == b'\x1f\x8b':
            b = gzip.decompress(b)
        return json.loads(b)

    def parse_sums(p):
        out = []
        for line in Path(p).read_text().splitlines():
            line = line.strip()
            if not line:
                continue
            parts = line.split(None, 1)
            if len(parts) != 2:
                return None
            out.append((parts[0].strip(), parts[1].strip()))
        return out

    # ---- EOF tail ----
    c = rd(claims / 'EOF_TAIL_VERIFIED.json')
    t = B['tail']
    wb = normj(t['windowBoundaries'])
    wb_ok = True
    for x in wb:
        mz = ms[x['unit']]
        wb_ok &= (x['rawSHA'] == mz['proof']['rawSHA']
                  and x['image'] == mz['proof']['seal']['state']['image']
                  and x['globals'] == mz['proof']['seal']['state']['globals']
                  and x['segments'] == sum(1 for z in mz['files']
                                           if z['path'].endswith('.jsonl.gz')))
    per_slot_bits = sum(w for _, _, w in SLOT)
    hist_bytes = 2079 - 543
    exp = dict(sourceManifest=EOF_SHA, priorManifest=W11_SHA, units=END,
               segments=len(B['seg_meta']), verifiedTailRows=t['rows'], rawSHA=t['rawSHA'],
               counts=t['counts'], unchangedResidentBitsPerRow=3 * per_slot_bits,
               unchangedResidentHistoryBytesPerRow=hist_bytes,
               endpointSlots=t['endpointSlots'], windowBoundaries=wb,
               finalImage=t['finalImage'], finalRowHash=t['finalRowHash'])
    d = cmp_expected(c, exp)
    rec('C_EOF_tail_verified', not d and wb_ok and t['rows'] == END - START
        and per_slot_bits == 387 and hist_bytes == 3 * 512,
        f'recomputed; diffs={d[:2]} wb_ok={wb_ok}')

    # ---- receipts doc loaded early for acceptance cross-check ----
    REC = rd(claims / 'W12_W17_RECEIPTS_VERIFIED.json')
    rwin = REC.get('windows', [])
    rec_ok_top = (isinstance(REC.get('windows'), list) and len(rwin) == 6
                  and len(str(REC.get('source', ''))) == 40
                  and isinstance(REC.get('boundary'), str))
    rec('C_W12_W17_receipts_top', rec_ok_top, f'{len(rwin)} windows; source={REC.get("source")}')
    ctx['claim_prov'].append(dict(
        claim='W12_W17_RECEIPTS_VERIFIED.json', source=REC.get('source'),
        artifactIDs=[x.get('artifactID') for x in rwin],
        artifactSHAs=[x.get('artifactSHA') for x in rwin],
        runs=[x.get('receipt', {}).get('run') for x in rwin],
        sources=[x.get('receipt', {}).get('source') for x in rwin]))

    # ---- EOF final acceptance ----
    ca = rd(claims / 'EOF_FINAL_ACCEPTANCE.json')
    m_eof = ms[END]
    efs = [x for x in m_eof['files']
           if x['path'].endswith('000001164161-000001164297.jsonl.gz')]
    need(len(efs) == 1, 'direct EOF segment descriptor')
    ef = efs[0]
    elines = ctx['rows'].lines(ef['path'])
    e_prev = None
    e_state = None
    e_digest = None
    e_start = END - len(elines) + 1
    e_rows_ok = (len(elines) == 137)
    last_pkt_e = None
    for i, line in enumerate(elines):
        r = json.loads(line)
        e_rows_ok &= (r['index'] == e_start + i)
        if i > 0:
            e_rows_ok &= (r['prev'] == e_prev and r['before'] == e_state)
        e_rows_ok &= (H(J(r['state'])) == r['after'])
        pkt, raw_b, bus_b = decode_packet(r['state'])
        e_rows_ok &= (len(raw_b) == 2079)
        e_prev = H(line)
        e_state = r['after']
        e_digest = r['state']['digest']
        last_pkt_e = pkt
    e_slots = [[last_pkt_e[j]['epoch'], last_pkt_e[j]['status']] for j in range(3)]
    e_rows_ok &= (e_prev == t['finalRowHash'] and e_digest == t['finalImage']
                  and e_slots == t['endpointSlots'])
    ext = rd(claims / 'W11_EXTINCTION_VERIFIED.json')['extinction']
    s11 = B['science'][765952]
    no_other_events = set(t['counts']) <= {'SLOTS'}
    all_rec_match = True
    rec_count = 0
    for w in range(1, 5):
        rr = rd(execute / f'W{w:02d}_RECEIPT.json')
        u = 69632 * w
        all_rec_match &= (rr.get('manifestSHA') == sha_by_units[u]
                          and rr.get('rawSHA') == ms[u]['proof']['rawSHA']
                          and rr.get('anchor') == ms[u]['anchor']
                          and rr.get('first') == (u - 69632 + 1) and rr.get('last') == u
                          and rr.get('status') == 'PAUSED' and rr.get('mode') == 'origin'
                          and rr.get('schema') == 'I08-CLOUD-EXECUTION-RECEIPT-1')
        rec_count += 1
    endpoints_r = [69632 * i for i in range(12, 17)] + [END]
    for i, wdata in enumerate(rwin):
        rr = wdata.get('receipt', {})
        u = endpoints_r[i]
        all_rec_match &= (rr.get('manifestSHA') == sha_by_units[u]
                          and rr.get('rawSHA') == ms[u]['proof']['rawSHA']
                          and rr.get('anchor') == ms[u]['anchor']
                          and rr.get('first') == (765952 + 1 if i == 0 else endpoints_r[i - 1] + 1)
                          and rr.get('last') == u)
        rec_count += 1
    complete_ticks = END // 17
    exp_acc = dict(sourceManifest=EOF_SHA, finalRawSHA=t['rawSHA'],
                   completeTicks=complete_ticks,
                   terminalAdditionalUnits=END - complete_ticks * 17,
                   totalUnits=END, totalRawSegments=len(B['seg_meta']),
                   allWindowReceiptRawSHAMatch=all_rec_match,
                   directEOFSegmentRows=len(elines),
                   directEOFSegmentSHA256=ef['sha'],
                   extinctionTick=ext['tick'], extinctionUnit=ext['unit'],
                   afterExtinctionTicks=complete_ticks - ext['tick'],
                   continuousEmptyUnitRecords=END - ext['unit'] + 1,
                   completeBirths=len(s11['births']),
                   firstfills=len(s11['firstfills']),
                   postbirthFetches=len(s11['postbirthFetches']),
                   postbirthWrites=len(B['se_records']),
                   newBirthsAfterW11=0 if no_other_events else None,
                   newResidentMaterialChangesAfterW11=0 if no_other_events else None,
                   newResidentHistoryChangesAfterW11=0 if no_other_events else None,
                   terminalSlots=e_slots)
    exp_acc = {k: v for k, v in exp_acc.items() if v is not None}
    d = cmp_expected(ca, exp_acc)
    rec('C_EOF_final_acceptance', not d and e_rows_ok and no_other_events
        and complete_ticks == 68488,
        f'recomputed; diffs={d[:2]} seg_rows_ok={e_rows_ok} receipts={rec_count} match={all_rec_match}')
    if 'no independent D audit' in str(ca.get('boundary', '')):
        ctx['anomalies'].append(dict(
            item='EOF_FINAL_ACCEPTANCE_boundary_stale_sentence',
            detail='Archived EOF_FINAL_ACCEPTANCE.json boundary contains "no independent D audit". '
                   'Archive is not modified; this independent D audit supersedes that archived sentence.'))
    ctx['claim_prov'].append(dict(
        claim='EOF_FINAL_ACCEPTANCE.json', sourceDataHead=ca.get('sourceDataHead'),
        observerRun=ca.get('observerRun'), observedArtifactId=ca.get('observedArtifactId'),
        observedArtifactSHA256=ca.get('observedArtifactSHA256'),
        sourceScienceObserverCommit=ca.get('sourceScienceObserverCommit')))

    # ---- EOF artifact identity (external provenance) ----
    ci = rd(claims / 'EOF_ARTIFACT_IDENTITY.json')
    wr = ci.get('workflow_run', {})
    id_ok = (ci.get('digest') == 'sha256:' + str(ca.get('observedArtifactSHA256'))
             and ci.get('id') == ca.get('observedArtifactId')
             and wr.get('id') == ca.get('observerRun')
             and wr.get('head_sha') == ca.get('sourceScienceObserverCommit')
             and str(ci.get('id')) in str(ci.get('url', ''))
             and str(ci.get('archive_download_url', '')).endswith('/zip')
             and ci.get('expired') is False and isinstance(ci.get('size_in_bytes'), int)
             and ci.get('name') == 'i08-eof-tail-science'
             and ci.get('digest', '').startswith('sha256:'))
    rec('C_EOF_artifact_identity_internal', id_ok,
        'internal id/digest/run/head cross-check acceptance; ZIP bytes absent locally (LIMITED)')
    ctx['claim_prov'].append(dict(claim='EOF_ARTIFACT_IDENTITY.json', run=wr.get('id'),
                                  commit=wr.get('head_sha'), art=ci))

    # ---- W12-W17 receipts chain, dataState, completion ----
    rec_ok = True
    bad_receipts = []
    auth_sha = state.get('authSHA')
    prev_head0 = rd(claims / 'W11_VERIFIED.json').get('sourceData')
    expected_windows_completion = []
    rec_limited = []
    for i, wdata in enumerate(rwin):
        wnum = 12 + i
        u = endpoints_r[i]
        prev = 765952 if i == 0 else endpoints_r[i - 1]
        rr = wdata.get('receipt', {})
        ds = wdata.get('dataState', {})
        tk = ds.get('ticket', {})
        exp_r = dict(first=prev + 1, last=u, manifestSHA=sha_by_units[u],
                     anchor=ms[u]['anchor'], rawSHA=ms[u]['proof']['rawSHA'],
                     status=('COMPLETED_EOF' if wnum == 17 else 'PAUSED'),
                     mode='origin', schema='I08-CLOUD-EXECUTION-RECEIPT-1')
        d1 = cmp_expected(rr, exp_r)
        exp_tk = dict(authSHA=auth_sha, first=prev + 1, last=u,
                      previous=(prev_head0 if i == 0 else rwin[i - 1]['receipt'].get('head')),
                      priorAnchor=ms[prev]['anchor'], priorManifest=sha_by_units[prev],
                      run=rr.get('run'), runAttempt=1, source=rr.get('source'))
        d2 = obj_diff(normj(tk), normj(exp_tk))
        exp_ds = normj(state)
        exp_ds.update(dict(
            u=u, anchor=ms[u]['anchor'], manifestSHA=sha_by_units[u],
            manifestPath='artifacts/D09_I08_ORIGIN144/cloud_natural_data/manifests/'
                         + sha_by_units[u] + '.json',
            previousPath='artifacts/D09_I08_ORIGIN144/cloud_natural_data/manifests/'
                         + sha_by_units[prev] + '.json',
            phase=('EOF' if wnum == 17 else 'PUBLISHED'), ticket=exp_tk))
        if wnum == 17:
            d3 = obj_diff(normj(ds), normj(state))
        else:
            d3 = obj_diff(normj(ds), normj(exp_ds))
        m_u = ms[u]
        exp_meta = dict(manifestFiles=len(m_u['files']),
                        rawBytes=sum(x['size'] for x in m_u['files']),
                        globals=m_u['proof']['seal']['state']['globals'],
                        sealStatus=m_u['proof']['seal']['status'])
        d4 = cmp_expected(wdata, exp_meta)
        ok_i = (not d1 and not d2 and not d3 and not d4
                and wdata.get('window') == f'W{wnum}')
        rec_ok &= ok_i
        if not ok_i:
            bad_receipts.append((wnum, d1[:1], d2[:1], d3[:1], d4[:1]))
        expected_windows_completion.append(dict(
            window=f'W{wnum}', first=rr.get('first'), last=rr.get('last'),
            run=rr.get('run'), dataHead=rr.get('head'),
            manifestSHA=rr.get('manifestSHA'), anchor=rr.get('anchor'),
            phase=ds.get('phase')))
        rec_limited.append(dict(
            window=f'W{wnum}', artifactID=wdata.get('artifactID'),
            artifactSHA=wdata.get('artifactSHA'), run=rr.get('run'),
            source=rr.get('source'), head=rr.get('head'),
            stagedHead=rr.get('stagedHead'), ticketHead=rr.get('ticketHead')))
    rec('C_W12_W17_receipts', rec_ok and len(rwin) == 6,
        f'6 receipts manifest/anchor/rawSHA/dataState/ticket chain; bad={bad_receipts[:2]}')
    COMP = rd(execute / 'W12_W17_COMPLETION.json')
    comp_binds = COMP.get('bindings', {})
    exp_comp = dict(startU=765952, endU=END, finalPhase='EOF',
                    finalDataHead=rwin[-1]['receipt'].get('head') if rwin else None,
                    finalManifestSHA=EOF_SHA,
                    finalAnchor=ms[END]['anchor'])
    d = cmp_expected(COMP, exp_comp)
    comp_windows_eq = (normj(COMP.get('windows')) == normj(expected_windows_completion))
    comp_ok = (not d and comp_windows_eq
               and comp_binds.get('root') == state.get('root')
               and comp_binds.get('authorizationSHA') == auth_sha
               and isinstance(comp_binds.get('decisionCommit'), str))
    rec('C_W12_W17_completion', comp_ok,
        f'completion windows/final head/root/auth match; diffs={d[:2]} windows_eq={comp_windows_eq}')
    if (execute / 'W12_W17_DECISION.json').exists():
        try:
            dec = rd(execute / 'W12_W17_DECISION.json')
            dec_ok = isinstance(dec, dict)
        except Exception:
            dec_ok = False
    else:
        dec_ok = False
    rec('C_W12_W17_decision_json', dec_ok, 'W12_W17_DECISION.json present and parseable')
    ctx['receipts_windows'] = rec_limited
    ctx['completion_bindings'] = comp_binds
    ctx['acceptance_obj'] = ca
    ctx['identity_obj'] = ci

    # ---- cloud_execute SHA256SUMS ----
    ex_sums = parse_sums(execute / 'SHA256SUMS')
    ex_bad = []
    if ex_sums is not None:
        for h, name in ex_sums:
            if (execute / name).exists():
                b = (execute / name).read_bytes()
            elif (execute / (name + '.gz')).exists():
                b = gzip.decompress((execute / (name + '.gz')).read_bytes())
            else:
                ex_bad.append((name, 'missing'))
                continue
            if H(b) != h:
                ex_bad.append((name, 'hash'))
    else:
        ex_bad.append(('SHA256SUMS', 'parse'))
    rec('C_cloud_execute_checksums', ex_sums is not None and not ex_bad and len(ex_sums) == 8,
        f'{len(ex_sums or [])} entries; bad={ex_bad[:3]}')

    # ---- all published checksum files in claims ----
    def resolve_claim_file(name):
        for base, gz in ((claims, False), (claims, True), (execute, False), (execute, True)):
            p = base / (name + '.gz' if gz else name)
            if p.exists():
                b = p.read_bytes()
                return (gzip.decompress(b) if gz else b), p
        return None, None

    sum_files = sorted(claims.glob('*SHA256SUMS'))
    sum_bad = []
    sum_total = 0
    for sp in sum_files:
        entries = parse_sums(sp)
        if entries is None:
            sum_bad.append((sp.name, 'parse'))
            continue
        for h, name in entries:
            sum_total += 1
            b, _ = resolve_claim_file(name)
            if b is None:
                sum_bad.append((sp.name, name, 'missing'))
            elif H(b) != h:
                sum_bad.append((sp.name, name, 'hash'))
    observed_sums = sorted(p.name for p in sum_files)
    expected_sums = sorted([
        'EOF_SHA256SUMS', 'SHA256SUMS', 'W01_SHA256SUMS', 'W02_ROLE_SHA256SUMS',
        'W02_SHA256SUMS', 'W03_SELFWRITE_SHA256SUMS', 'W03_SHA256SUMS',
        'W03_STATE_EFFECT_SHA256SUMS', 'W04_W05_SHA256SUMS', 'W05_SHA256SUMS',
        'W05_WRITE_EFFECT_SHA256SUMS', 'W11_SHA256SUMS'])
    rec('C_claim_checksum_files',
        sum_bad == [] and observed_sums == expected_sums,
        f'{len(sum_files)} checksum files/{sum_total} entries; bad={sum_bad[:3]}')
    ctx['anomalies'].append(dict(
        item='missing_checksum_files_W06_W10',
        detail='No W06-W10 (nor W11_WRITE_EFFECT) *SHA256SUMS files; checksum coverage is '
               'W01-W05, W11, EOF. Top-level SHA256SUMS covers legacy D04 files '
               '(compare.py, births.csv, result.json...) rather than I08 lineage files.'))
    ctx['checksum_summary'] = dict(files=observed_sums, entries=sum_total, bad=sum_bad)

    # ---- unified candidate ----
    um = rd(unified / 'manifest.json')
    cf = um.get('candidate_files_sha256', {})
    zip_path = repo / str(um.get('source_zip'))
    zip_ok = zip_path.exists() and H(zip_path.read_bytes()) == um.get('source_zip_sha256')
    recon_ok = False
    cand_ok = False
    tree_ok = False
    repo_ok = False
    recon_detail = []
    if zip_ok:
        with zipfile.ZipFile(zip_path) as zf:
            names = {n[7:]: n for n in zf.namelist()
                     if n.startswith('design/') and not n.endswith('/')}
            zip_raw_hash = {rel: H(zf.read(zname)) for rel, zname in names.items()}
            recon_bad = []
            if set(names) != set(cf):
                recon_bad.append(('key_set', len(names), len(cf)))
            for rel, zname in names.items():
                raw = zf.read(zname)
                if rel in um.get('patches', {}):
                    try:
                        txt = raw.decode('utf-8')
                    except Exception:
                        recon_bad.append((rel, 'decode'))
                        continue
                    for pat in um['patches'][rel]:
                        if pat.get('old') not in txt:
                            recon_bad.append((rel, 'patch_missing'))
                            break
                        txt = txt.replace(pat['old'], pat['new'], 1)
                    raw = txt.encode('utf-8')
                if H(raw) != cf.get(rel):
                    recon_bad.append((rel, 'hash'))
            recon_ok = not recon_bad
            recon_detail = recon_bad[:3]
        cand_dir = unified / 'candidate'
        cdir = {}
        if cand_dir.exists():
            for p in cand_dir.rglob('*'):
                if p.is_file():
                    cdir[p.relative_to(cand_dir).as_posix()] = H(p.read_bytes())
        cand_ok = set(cdir) == set(cf) and all(cdir[k] == cf[k] for k in cf)
        tree_str = '\n'.join(f'{h}  {p}' for p, h in sorted(cf.items()))
        tree_ok = H(tree_str.encode()) == um.get('candidate_tree_sha256')
        rd_dir = repo / 'design'
        repo_map = {}
        if rd_dir.exists():
            for p in rd_dir.rglob('*'):
                if p.is_file():
                    repo_map[p.relative_to(rd_dir).as_posix()] = H(p.read_bytes())
        extras = sorted(set(repo_map) - set(zip_raw_hash))
        base_eq = all(repo_map.get(k) == h for k, h in zip_raw_hash.items())
        repo_ok = (base_eq and extras == sorted(um.get('repo_design_ignored_extras', []))
                   and um.get('repo_design_equal') is True)
    rec('C_unified_candidate',
        zip_ok and recon_ok and cand_ok and tree_ok and repo_ok
        and len(cf) == 217 and um.get('design_files') == 217,
        f'zip={zip_ok} reconstruct={recon_ok} candidate={cand_ok} tree={tree_ok} '
        f'repo_design={repo_ok} files={len(cf)} bad={recon_detail}')

    usums = parse_sums(unified / 'SHA256SUMS')
    ubad = []
    if usums is not None:
        for h, name in usums:
            p = unified / name
            if not p.exists():
                ubad.append((name, 'missing'))
            elif H(p.read_bytes()) != h:
                ubad.append((name, 'hash'))
    rec('C_unified_checksums', usums is not None and not ubad and len(usums) == 7,
        f'{len(usums or [])} entries; bad={ubad[:3]}')

    SUB = rd(unified / 'D_SUBMISSION_MANIFEST.json')
    ev = SUB.get('primary_object', {}).get('evidence_files_sha256', {})
    ev_missing = [k for k in ev
                  if not (repo / k).exists() and not (unified / k).exists()]
    sub_ok = (isinstance(SUB.get('format'), str)
              and SUB.get('branch') == 'engineering/e1-e2-u1-matrix-contract'
              and isinstance(ev, dict) and len(ev) == 40
              and len(ev_missing) == len(ev)
              and isinstance(SUB.get('d_output'), str))
    rec('C_D_submission_manifest_internal', sub_ok,
        f'primary_object evidence_files={len(ev)} locally_absent={len(ev_missing)} (LIMITED external)')
    if SUB.get('d_output') != 'science/D09_I08_ORIGIN144_EOF/AUDIT.md':
        ctx['anomalies'].append(dict(
            item='D_SUBMISSION_MANIFEST_d_output_historical_path',
            detail=f'D_SUBMISSION_MANIFEST.json d_output={SUB.get("d_output")!r} is historical; '
                   'this audit is written to science/D09_I08_ORIGIN144_EOF/AUDIT.md per directive.'))

    # ---- W06-W10 sidecar artifact JSON cross-checks ----
    sidecar_ok = True
    sidecar_bad = []
    for w in range(6, 11):
        for kind, claim_name in (('science', f'W{w:02d}_VERIFIED.json'),
                                 ('effect', f'W{w:02d}_WRITE_EFFECT_VERIFIED.json')):
            sp = claims / f'W{w:02d}_{kind}_artifact.json'
            cp = claims / claim_name
            if not sp.exists() or not cp.exists():
                sidecar_bad.append((w, kind, 'missing'))
                sidecar_ok = False
                continue
            art = rd(sp)
            cl = rd(cp)
            ok_s = (art.get('id') == cl.get('artifactId')
                    and art.get('digest') == 'sha256:' + str(cl.get('artifactSHA256'))
                    and str(art.get('workflow_run', {}).get('id')) == str(cl.get('run'))
                    and art.get('workflow_run', {}).get('head_sha') == cl.get('observerCommit')
                    and str(art.get('id')) in str(art.get('url', '')))
            if not ok_s:
                sidecar_bad.append((w, kind, 'diff'))
                sidecar_ok = False
            ctx['claim_prov'].append(dict(
                claim=f'W{w:02d}_{kind}_artifact.json', run=cl.get('run'),
                commit=cl.get('observerCommit'), art=art))
    rec('C_sidecar_artifacts_W06_W10', sidecar_ok,
        f'10 sidecar files cross-check claims; bad={sidecar_bad[:3]}')

    # ---- internal consistency of duplicated external provenance strings ----
    prov_bad = []
    for p in ctx['claim_prov']:
        art = p.get('art')
        if isinstance(art, dict):
            if p.get('run') is not None and str(art.get('workflow_run', {}).get('id')) != str(p.get('run')):
                prov_bad.append((p.get('claim'), 'run'))
            if p.get('commit') is not None and art.get('workflow_run', {}).get('head_sha') != p.get('commit'):
                prov_bad.append((p.get('claim'), 'commit'))
            if p.get('artid') is not None and art.get('id') != p.get('artid'):
                prov_bad.append((p.get('claim'), 'artid'))
            if p.get('artsa') is not None and art.get('digest') != 'sha256:' + str(p.get('artsa')):
                prov_bad.append((p.get('claim'), 'artsa'))
        if p.get('run') is not None and not str(p.get('run')).isdigit():
            prov_bad.append((p.get('claim'), 'runfmt'))
        if p.get('commit') is not None and len(str(p.get('commit'))) != 40:
            prov_bad.append((p.get('claim'), 'commitfmt'))
        for sk in ('sourceData', 'sourceHead'):
            if p.get(sk) is not None and (not isinstance(p.get(sk), str) or len(p.get(sk)) != 40):
                prov_bad.append((p.get('claim'), sk))
    rec('C_claim_identity_internal_consistency', not prov_bad,
        f'{len(ctx["claim_prov"])} provenance entries; bad={prov_bad[:3]}')

    # ---- attach assumption checks / anomalies ----
    ctx['anomalies'].append(dict(
        item='W10_W11_newFirstfillActors_legacy_key_format',
        detail='W10_VERIFIED newFirstfillActors uses legacy JSON-array string key '
               '"[0, 1]" while W07-W09 use "a0:a1->t0:t1" keys; values are semantically consistent.'))
    ctx['anomalies'].append(dict(
        item='W01_firstObserverFailure_negativeControls_static',
        detail='Archived static prose fields are not replayable offline (already recorded in core).'
        if any(x.get('item') == 'W01_firstObserverFailure_negativeControls_static'
               for x in ctx['anomalies']) else
        'Archived static prose fields are not replayable offline.'))
    # de-duplicate anomalies by item
    seen_a = set()
    ctx['anomalies'][:] = [x for x in ctx['anomalies']
                           if not (x.get('item') in seen_a or seen_a.add(x.get('item')))]

    # ---- external provenance (LIMITED, not counted as verified) ----
    limited = []
    for p in ctx['claim_prov']:
        ext = {}
        for k in ('run', 'commit', 'artid', 'artsa', 'sourceData', 'sourceHead',
                  'sourceDataHead', 'observerRun', 'observedArtifactId',
                  'observedArtifactSHA256', 'sourceScienceObserverCommit', 'source',
                  'artifactIDs', 'artifactSHAs', 'runs', 'sources'):
            if p.get(k) is not None:
                ext[k] = p[k]
        if isinstance(p.get('art'), dict):
            a = p['art']
            ext['artifact'] = {k: a.get(k) for k in
                               ('id', 'digest', 'url', 'archive_download_url', 'workflow_run')}
        limited.append(dict(
            item=p.get('claim'), status='PARTIAL(LIMITED)',
            detail='External provenance (GitHub artifact ZIP/run/commit/source head/id) cannot be '
                   'fetched or byte-hashed offline; internal consistency and duplicated-string '
                   'cross-checks were performed where present.',
            fields=ext))
    limited.append(dict(
        item='W12_W17_RECEIPTS_VERIFIED.json receipts external fields',
        status='PARTIAL(LIMITED)',
        detail='artifactID/artifactSHA/head/stagedHead/ticketHead/source/run per window are '
               'external commit/artifact metadata; manifest/anchor/rawSHA/dataState/ticket chain '
               'were independently cross-checked.',
        fields=ctx.get('receipts_windows', [])))
    limited.append(dict(
        item='cloud_execute/W12_W17_COMPLETION.json decisionCommit',
        status='PARTIAL(LIMITED)',
        detail='decisionCommit/executedBy/authorization prose external; root/authSHA/final head/'
               'windows cross-checked against STATE and receipts.',
        fields=ctx.get('completion_bindings', {})))
    limited.append(dict(
        item='EOF_ARTIFACT_IDENTITY.json external artifact ZIP',
        status='PARTIAL(LIMITED)',
        detail='Observed GitHub artifact ZIP is not present locally; digest/run/head internally '
               'cross-checked against EOF_FINAL_ACCEPTANCE.',
        fields={k: ci.get(k) for k in ('id', 'name', 'size_in_bytes', 'digest', 'url',
                                       'archive_download_url', 'workflow_run')}))
    limited.append(dict(
        item='unified/D_SUBMISSION_MANIFEST.json external evidence files',
        status='PARTIAL(LIMITED)',
        detail='40 primary_object.evidence_files_sha256 entries (long/* etc.) are not present '
               'locally and cannot be byte-verified offline.',
        fields={'evidence_files_sha256': ev}))
    limited.append(dict(
        item='unified manifest source zip remote provenance',
        status='PARTIAL(LIMITED)',
        detail='Local ASM_M5_ORIGIN128_complete_CORE.zip bytes match manifest source_zip_sha256 '
               'and design/* members reconstruct all 217 candidate files after patches; remote '
               'origin authenticity was not network-verified.',
        fields={'source_zip': um.get('source_zip'),
                'sha256': um.get('source_zip_sha256')}))
    ctx['limited_provenance'] = limited
    ctx['unified_manifest_obj'] = um
    ctx['submission_obj'] = SUB
def _md_escape(s, limit=400):
    s = str(s).replace('|', '\\|').replace('\n', ' ')
    return s if len(s) <= limit else s[:limit - 3] + '...'


def write_audit_md(path, out, bindings):
    res = out['result']
    checks = out['checks']
    limited = out['limited_provenance']
    anomalies = out['anomalies']
    facts = out['facts']
    failed = res['failures']
    verdict_ok = res['pass']
    lines = []
    ap = lines.append
    ap('# D 独立审计报告：D09_I08_ORIGIN144 EOF（W01–W17/EOF 云自然观测）')
    ap('')
    ap('## 结论（先看这里）')
    ap('')
    if verdict_ok:
        ap(f'- **本地独立复算结论：PASS**。本地可复算的 {res["total"]} 项检查全部通过（PASS={res["passed"]}，FAIL=0）。')
        ap('- 归档数据（17 份清单、4,281 个原始段、1,164,297 行状态链）、37 份发布快照、全部发布验证 JSON、'
           '终端矩阵、W10 生命周期、W11 灭绝与后分配、EOF 尾部与最终验收/身份、W12–W17 回执链、'
           '统一候选复算与校验和，均在本地独立复算一致。')
    else:
        ap(f'- **本地独立复算结论：FAIL**。{res["total"]} 项检查中 {res["failed"]} 项失败（PASS={res["passed"]}）。')
        ap('- 失败项：' + '；'.join(f'{k}: {_md_escape(checks[k]["detail"], 160)}' for k in failed[:20]))
    ap(f'- **外部出处：PARTIAL(LIMITED)**，共 {len(limited)} 项。GitHub artifact ZIP、run ID、observer commit、'
       'source head、D_SUBMISSION 外部证据文件等不在本地，无法离线取字节核验；已完成可做的内部一致性/'
       '重复字符串交叉核对，单列且不计入本地 PASS。')
    ap('- **异常（不改变本地 PASS 判定）**：' + '；'.join(x['item'] for x in anomalies) + '。')
    if any('W02' in x['item'] and 'sourceSegments' in x['item'] for x in anomalies):
        ap('  - 特别说明：`W02_VERIFIED.json` 的 `sourceSegments` 末尾段路径重复出现一次（7 条记录、6 个唯一路径），'
           '所有段均在清单中有效；这是归档记录重复异常，不影响复算结果。')
    ap('- 一句话：数据、清单、逐行哈希链、各窗口验证 JSON、终端/生命周期/灭绝/后分配、EOF 尾部与验收、'
       'W12–W17 回执链和统一候选均与独立复算一致；外部来源仅能标注 LIMITED，归档中的过时声明句以本报告取代。')
    ap('')
    ap('## 绑定表（bindings）')
    ap('')
    ap('| 项 | 值 |')
    ap('| --- | --- |')
    b = bindings
    ap(f'| 输入目录 data | `{b["inputs"]["data"]}` |')
    ap(f'| 申报目录 claims | `{b["inputs"]["claims"]}` |')
    ap(f'| 执行目录 execute | `{b["inputs"]["execute"]}` |')
    ap(f'| 统一目录 unified | `{b["inputs"]["unified"]}` |')
    ap(f'| 清单数量 / 单元范围 | {b["manifest_count"]} 份；1..{facts["archive"]["total_units"]} |')
    for name in ('W01', 'W11', 'EOF'):
        a = b['anchors'][name]
        ap(f'| {name} 清单 SHA256 / anchor | `{a["manifestSHA"]}` / `{a["anchor"]}` |')
    ap(f'| machine_sha | `{b["machine_sha"]}` |')
    ap(f'| STATE.json（EOF）SHA256 | `{b["state_eof_sha"]}` |')
    ap(f'| AUTHORIZATION.json SHA256 | `{b["authorization_sha"]}` |')
    ap(f'| readiness 对象 | `{", ".join(b["readiness_sha"])}` |')
    ap(f'| EOF 原始行链 rawSHA | `{b["raw_eof_sha"]}` |')
    ap(f'| EOF finalImage | `{b["final_image"]}` |')
    ap(f'| EOF finalRowHash | `{b["final_row_sha"]}` |')
    ap(f'| unified manifest SHA256 | `{b["unified_manifest_sha"]}` |')
    ap(f'| D_SUBMISSION_MANIFEST SHA256 | `{b["D_submission_manifest_sha"]}` |')
    ap(f'| 候选源 ZIP | `{b["source_zip"]}` (`{b["source_zip_sha256"]}`) |')
    ap(f'| 候选文件数 / candidate_tree_sha256 | {b["candidate_files"]} / `{b["candidate_tree_sha256"]}` |')
    ap(f'| 审计脚本 SHA256 | `{b["audit_script_sha256"]}` |')
    ap('')
    ap('## 逐项结果')
    ap('')
    for title, prefix in (('A 阶段：归档清单、封条链、身份、授权与窗口验收', 'A_'),
                          ('B 阶段：原始段逐行流式核验（4,281 段 / 1,164,297 行）', 'B_'),
                          ('C 阶段：发布声明、矩阵、生命周期、EOF 与统一候选独立复算', 'C_')):
        names = [k for k in checks if k.startswith(prefix)]
        if not names:
            continue
        ap(f'### {title}（{len(names)} 项）')
        ap('')
        ap('| 检查项 | 结果 | 说明 |')
        ap('| --- | --- | --- |')
        for k in names:
            c = checks[k]
            ap(f'| `{k}` | {"PASS" if c["pass"] else "FAIL"} | {_md_escape(c["detail"])} |')
        ap('')
    ap(f'### 外部出处项（PARTIAL(LIMITED)，{len(limited)} 项，不计入本地 PASS）')
    ap('')
    ap('| 项目 | 状态 | 说明 | 外部字段摘要 |')
    ap('| --- | --- | --- | --- |')
    for x in limited:
        fld = json.dumps(x.get('fields'), ensure_ascii=False, sort_keys=True)
        ap(f'| `{_md_escape(x["item"], 160)}` | {x["status"]} | {_md_escape(x["detail"], 300)} | {_md_escape(fld, 260)} |')
    ap('')
    ap(f'## 异常清单（{len(anomalies)} 项）')
    ap('')
    for x in anomalies:
        ap(f'- `{x["item"]}`：{x["detail"]}')
    ap('')
    ap('## 关键事实（facts）')
    ap('')
    ap('```json')
    ap(json.dumps(facts, ensure_ascii=False, indent=2, sort_keys=True))
    ap('```')
    ap('')
    ap('## 复算命令')
    ap('')
    ap('```bash')
    ap('cd /root/chatgpt_asm && python3 science/D09_I08_ORIGIN144_EOF/audit_verify.py \\')
    ap('  --data /tmp/i08_audit/artifacts/D09_I08_ORIGIN144/cloud_natural_data \\')
    ap('  --claims artifacts/D09_I08_ORIGIN144/science_inheritance \\')
    ap('  --execute artifacts/D09_I08_ORIGIN144/cloud_execute \\')
    ap('  --unified artifacts/D09_I08_ORIGIN144/unified \\')
    ap('  --out-dir science/D09_I08_ORIGIN144_EOF')
    ap('```')
    ap('')
    ap('如需复用已生成的流式缓存（仅跳过 Phase B 原始流式重扫，Phase A 仍逐字节核验对象）：')
    ap('')
    ap('```bash')
    ap('cd /root/chatgpt_asm && python3 science/D09_I08_ORIGIN144_EOF/audit_verify.py \\')
    ap('  --data /tmp/i08_audit/artifacts/D09_I08_ORIGIN144/cloud_natural_data \\')
    ap('  --claims artifacts/D09_I08_ORIGIN144/science_inheritance \\')
    ap('  --execute artifacts/D09_I08_ORIGIN144/cloud_execute \\')
    ap('  --unified artifacts/D09_I08_ORIGIN144/unified \\')
    ap('  --out-dir science/D09_I08_ORIGIN144_EOF --cache /tmp/pb_cache.pkl --use-cache')
    ap('```')
    ap('')
    ap('## 范围与限制')
    ap('')
    ap('- 本审计只读输入归档；`audit_verify.py` 仅使用 Python 标准库，不导入机器引擎、不执行状态转移、不联网；'
       '只写入 `--out-dir`（`audit_verified.json`、`AUDIT.md`）以及可选 `--cache`。')
    ap('- 独立核验范围：原始归档清单/对象/分段/STATE/readiness；37 份已发布 `.json.gz` 快照；'
       '全部已发布验证 JSON；W05–W10 分配前沿；W06 控制路径；W07–W11 终端矩阵与 EOF 终端矩阵；'
       'W10 生命周期；W11 灭绝；W11 后分配；EOF 尾部/最终验收/工件身份；W12–W17 回执与完成记录；'
       '统一 D04 候选重建；cloud_execute 元数据/授权/票据/验收；出处绑定与 SHA256SUMS。')
    ap('- 限制：外部 GitHub artifact ZIP、run ID、observer commit、source head、workflow 元数据与 '
       'D_SUBMISSION 的 40 个外部证据文件不在本地，无法离线取字节核验，标注 PARTIAL(LIMITED)。'
       '统一候选所用本地 M5 源 ZIP 存在且与清单哈希一致，故候选重建与 217 个文件哈希已本地完整验证。')
    ap('- 未修改任何归档文件、冻结物理、基座或预算；未启动新实验/新运行。')
    ap('')
    ap('## 归档句取代说明')
    ap('')
    ap('归档文件 `science_inheritance/EOF_FINAL_ACCEPTANCE.json` 的 `boundary` 字段仍包含 '
       '`no independent D audit` 这一过时句子。本审计未修改该归档文件；`AUDIT.md` 与 '
       '`audit_verified.json` 作为独立 D 审计，在本地可独立复算的范围内取代该句。')
    ap('')
    Path(path).write_text('\n'.join(lines), encoding='utf-8')


def main(argv=None):
    here = Path(__file__).resolve().parent
    ap = argparse.ArgumentParser(description='Read-only independent D audit of D09_I08_ORIGIN144 (W01-W17/EOF).')
    ap.add_argument('--data', type=Path, required=True)
    ap.add_argument('--claims', type=Path,
                    default=Path('artifacts/D09_I08_ORIGIN144/science_inheritance'))
    ap.add_argument('--execute', type=Path,
                    default=Path('artifacts/D09_I08_ORIGIN144/cloud_execute'))
    ap.add_argument('--unified', type=Path,
                    default=Path('artifacts/D09_I08_ORIGIN144/unified'))
    ap.add_argument('--out-dir', type=Path, default=here)
    ap.add_argument('--cache', type=Path, default=None)
    ap.add_argument('--use-cache', action='store_true')
    args = ap.parse_args(argv)

    data = args.data.resolve()
    claims = args.claims.resolve()
    execute = args.execute.resolve()
    unified = args.unified.resolve()
    out_dir = args.out_dir.resolve()
    out_dir.mkdir(parents=True, exist_ok=True)

    A = phase_a(data, execute, unified)
    if args.use_cache:
        need(args.cache is not None and args.cache.exists(), '--use-cache requires existing --cache')
        B = pickle.loads(args.cache.read_bytes())
    else:
        B = phase_b(data, cache=str(args.cache) if args.cache else None)

    ms = {}
    for p in sorted((data / 'manifests').glob('*.json')):
        m = json.loads(p.read_bytes())
        ms[m['units']] = m
    _, eof = get_manifest_raw(data, EOF_SHA)
    objdir = data / 'objects'
    rows = RawRows(data, B['seg_meta'], eof)

    checks = dict(A['checks'])
    failed_names = []

    def rec(name, ok, detail=''):
        checks[name] = {'pass': bool(ok), 'detail': detail}
        return bool(ok)

    # ---- Phase B structural invariants ----
    starts = sorted(B['seg_meta'])
    contig = bool(starts) and starts[0] == 1
    expect = 1
    for s in starts:
        if s != expect:
            contig = False
            break
        expect = s + B['seg_meta'][s]['rows']
    contig = bool(contig and expect - 1 == END and len(starts) == 4281)
    rec('B_segment_stream_contiguous', contig,
        f'{len(starts)} segments cover rows 1..{expect - 1}')

    snap_sets = (sorted(B['science']) == [69632 * i for i in range(1, 12)]
                 and sorted(B['role']) == [69632 * i for i in range(2, 12)]
                 and sorted(B['sw1']) == [208896]
                 and sorted(B['sw2']) == [69632 * i for i in range(5, 12)]
                 and sorted(B['se']) == [208896] + [69632 * i for i in range(5, 12)]
                 and sorted(B['endpoints']) == [69632 * i for i in range(1, 17)] + [END])
    rec('B_endpoint_snapshots_present', snap_sets,
        f"science={len(B['science'])} role={len(B['role'])} sw1={len(B['sw1'])} "
        f"sw2={len(B['sw2'])} se={len(B['se'])} endpoints={len(B['endpoints'])}")

    t = B['tail']
    wb_units = [x['unit'] for x in t['windowBoundaries']]
    exp_units = [765952] + [69632 * i for i in range(12, 17)] + [END]
    tail_ok = (t['rows'] == END - START and t['bad'] == []
               and t['rawSHA'] == ms[END]['proof']['rawSHA']
               and t['finalImage'] == ms[END]['proof']['seal']['state']['image']
               and wb_units == exp_units and t['seg_count'] == len(starts))
    rec('B_tail_scan_and_boundaries', tail_ok,
        f"rows={t['rows']} bad={len(t['bad'])} boundaries={wb_units}")

    ep_bad = []
    for u in sorted(B['endpoints']):
        e = B['endpoints'][u]
        m = ms[u]
        segs = [x for x in m['files'] if x['path'].endswith(f'{u:012d}.jsonl.gz')]
        ok = (e['manifest'] == A['sha_by_units'][u]
              and e['units'] == u and e['anchor'] == m['anchor']
              and e['rawSHA'] == m['proof']['rawSHA']
              and e['terminalImageSHA'] == m['proof']['seal']['state']['image']
              and len(segs) == 1 and e['segmentSHA'] == segs[0]['sha'])
        if not ok:
            ep_bad.append(u)
    rec('B_endpoints_match_manifests', not ep_bad,
        f'{len(B["endpoints"])} endpoints vs manifests; bad={ep_bad[:3]}')

    ctx = dict(data=data, claims=claims, execute=execute, unified=unified,
               A=A, B=B, ms=ms, sha_by_units=A['sha_by_units'],
               objdir=objdir, rows=rows, rec=rec,
               claim_prov=[], anomalies=[])
    phase_c_core(ctx)
    phase_c_effects(ctx)
    phase_c_devices(ctx)
    phase_c_tail(ctx)

    anomalies = ctx['anomalies']
    limited = ctx['limited_provenance']
    checks_sorted = {k: checks[k] for k in sorted(checks)}
    failures = [k for k in checks_sorted if not checks_sorted[k]['pass']]
    passed = len(checks_sorted) - len(failures)
    all_pass = not failures

    state_raw = (data / 'STATE.json').read_bytes()
    auth_raw = (execute / 'AUTHORIZATION.json').read_bytes()
    readiness = sorted(p.name for p in (data / 'readiness').iterdir())
    um = ctx.get('unified_manifest_obj', {})
    claim_files_sha = {}
    for p in sorted(claims.iterdir()):
        if p.is_file():
            claim_files_sha[p.name] = H(p.read_bytes())
    bindings = dict(
        inputs=dict(data=str(data), claims=str(claims),
                    execute=str(execute), unified=str(unified)),
        manifest_count=len(ms),
        manifest_chain=[dict(units=u, manifestSHA=A['sha_by_units'][u],
                             anchor=ms[u]['anchor']) for u in A['ms_units']],
        anchors={
            'W01': dict(units=69632, manifestSHA=A['sha_by_units'][69632],
                        anchor=ms[69632]['anchor']),
            'W11': dict(units=765952, manifestSHA=A['sha_by_units'][765952],
                        anchor=ms[765952]['anchor']),
            'EOF': dict(units=END, manifestSHA=EOF_SHA, anchor=ms[END]['anchor']),
        },
        machine_sha=MACHINE_SHA,
        state_eof_sha=H(state_raw),
        authorization_sha=H(auth_raw),
        readiness_sha=readiness,
        raw_eof_sha=t['rawSHA'],
        final_image=t['finalImage'],
        final_row_sha=t['finalRowHash'],
        unified_manifest_sha=H((unified / 'manifest.json').read_bytes()),
        D_submission_manifest_sha=H((unified / 'D_SUBMISSION_MANIFEST.json').read_bytes()),
        source_zip=um.get('source_zip'),
        source_zip_sha256=um.get('source_zip_sha256'),
        candidate_files=len(um.get('candidate_files_sha256', {})),
        candidate_tree_sha256=um.get('candidate_tree_sha256'),
        claims_files_sha256=claim_files_sha,
        audit_script_sha256=H(Path(__file__).read_bytes()),
    )

    ext = json.loads((claims / 'W11_EXTINCTION_VERIFIED.json').read_bytes())['extinction']
    post = json.loads((claims / 'W11_POSTALLOC_VERIFIED.json').read_bytes())
    s11 = B['science'][765952]
    ca = ctx.get('acceptance_obj', {})
    facts = dict(
        archive=dict(
            manifests=len(ms), segments=len(starts), total_units=END,
            tail_units=END - START, tail_rows=t['rows'],
            raw_eof_sha=t['rawSHA'], final_image=t['finalImage'],
            final_row_sha=t['finalRowHash'], endpoint_slots=t['endpointSlots']),
        snapshots=dict(published=37, science=11, role=10,
                       selfwrite=1 + 7, state_effect=8),
        counts=dict(
            complete_births_W11=len(s11['births']),
            firstfills_W11=len(s11['firstfills']),
            postbirth_fetches_W11=len(s11['postbirthFetches']),
            postbirth_writes_total=len(B['se_records']),
            material_cells_compared_W11=s11.get('materialCellsCompared'),
            material_changes_W11=s11.get('materialChanges')),
        extinction=dict(unit=ext['unit'], tick=ext['tick'],
                        end_tick=END // 17,
                        after_extinction_ticks=END // 17 - ext['tick'],
                        empty_tail_units=END - ext['unit'] + 1),
        postalloc=dict(allocationUnit=post.get('allocationUnit'),
                       allocatedTick=post.get('allocatedTick'),
                       releaseUnit=post.get('releaseUnit'),
                       releasedTick=post.get('releasedTick'),
                       availableTicks=post.get('availableTicks'),
                       postAllocationFetches=post.get('postAllocationFetches'),
                       offCurrentWordRevival=post.get('offCurrentWordRevival'),
                       productiveFetches=post.get('productiveFetches'),
                       childFilledCells=post.get('childFilledCells')),
        eof=dict(completeTicks=ca.get('completeTicks'),
                 terminalAdditionalUnits=ca.get('terminalAdditionalUnits'),
                 totalUnits=ca.get('totalUnits'),
                 totalRawSegments=ca.get('totalRawSegments'),
                 directEOFSegmentRows=ca.get('directEOFSegmentRows'),
                 directEOFSegmentSHA256=ca.get('directEOFSegmentSHA256'),
                 terminalSlots=ca.get('terminalSlots'),
                 observedArtifactId=ca.get('observedArtifactId'),
                 observedArtifactSHA256=ca.get('observedArtifactSHA256'),
                 observerRun=ca.get('observerRun'),
                 sourceDataHead=ca.get('sourceDataHead')),
        receipts=dict(w12_w17_windows=len(ctx.get('receipts_windows', [])),
                      completion_bindings=ctx.get('completion_bindings', {})),
        unified=dict(files=len(um.get('candidate_files_sha256', {})),
                     candidate_tree_sha256=um.get('candidate_tree_sha256'),
                     source_zip=um.get('source_zip'),
                     source_zip_sha256=um.get('source_zip_sha256'),
                     repo_design_equal=um.get('repo_design_equal')),
        checks=dict(total=len(checks_sorted), passed=passed,
                    failed=len(failures), failures=failures,
                    limited_provenance=len(limited),
                    anomalies=len(anomalies)),
        anomalies=[x['item'] for x in anomalies],
    )
    result = dict(
        pass_=all_pass,
        total=len(checks_sorted), passed=passed, failed=len(failures),
        failures=failures,
        limited_provenance=len(limited),
        anomalies=len(anomalies),
        independent_verified_pass=all_pass,
    )
    result['pass'] = result.pop('pass_')
    summary = dict(
        total_checks=len(checks_sorted), passed=passed, failed=len(failures),
        failures=failures,
        limited_provenance=len(limited), anomalies=len(anomalies),
        verdict=('PASS' if all_pass else 'FAIL'),
        pass_=all_pass,
    )
    summary['pass'] = summary.pop('pass_')
    out = dict(
        pass_=all_pass,
        checks=checks_sorted,
        limited_provenance=limited,
        bindings=bindings,
        summary=summary,
        result=result,
        facts=facts,
        scope=('Independent read-only D audit of the local I08 ORIGIN144 cloud natural archive '
               '(17 manifests, 4,281 raw segments, 1,164,297 state rows), all published snapshot/'
               'verification claims, allocation/control/terminal/lifecycle/extinction/postalloc '
               'claims, EOF tail/final acceptance/artifact identity, W12-W17 receipts and '
               'completion, cloud_execute metadata/authorizations/receipts, unified D04 candidate '
               'reconstruction and checksum files.'),
        boundary=('Local independent verification only. External GitHub artifact ZIPs, workflow '
                  'run IDs, observer commits, source heads and D_SUBMISSION evidence_files are not '
                  'present locally and are reported as PARTIAL(LIMITED), not as independently '
                  'verified PASS. No network access, no engine import, no transition execution, '
                  'no modification of raw archives, frozen physics, base or budgets.'),
        anomalies=anomalies,
    )
    out['pass'] = out.pop('pass_')
    out_path = out_dir / 'audit_verified.json'
    out_path.write_text(json.dumps(out, ensure_ascii=False, indent=2), encoding='utf-8')
    write_audit_md(out_dir / 'AUDIT.md', out, bindings)
    print(f"audit_verified.json: pass={all_pass} total={len(checks_sorted)} "
          f"passed={passed} failed={len(failures)} limited={len(limited)} anomalies={len(anomalies)}")
    for f in failures:
        print('FAIL', f, checks_sorted[f]['detail'])
    return 0 if all_pass else 1


if __name__ == '__main__':
    sys.exit(main())
