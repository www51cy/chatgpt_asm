"""Full historical production-event regression for the frozen D09 unified candidate.

Run from the repository root (or anywhere; paths are resolved from this file):
    python3 -B artifacts/D09_I08_ORIGIN144/unified/regress.py

The script:
  1. verifies the pinned M5 CORE zip, the frozen candidate manifest/tree and
     the run200 source hashes;
  2. replays the old run200 row sequence and projects every one of the
     53,660 production rows (trace + flow) into a valid D04 phase-5 preimage,
     keeping the raw pre-fetch stored word intact and feeding ONLY the packed
     pre-state to the Node frozen-candidate driver;
  3. independently models the frozen candidate's semantics in Python and
     checks the observed post-state field-by-field;
  4. projects the old post-state onto the same D04 slots and checks address,
     value supply, post-failure control, birth target changes, dual-pointer,
     dual-register, ownership, age and shared-write protection, recording
     every documented mapping boundary / discarded port variant;
  5. writes paired.csv.gz, result.json, RESULT.md and SHA256SUMS.

No new natural ticks are executed; no run204/145 is restarted; no ledger or
effective-word data is sent to the runtime; old artifacts are read-only.
"""
import argparse
import base64
import collections
import csv
import gzip
import hashlib
import json
import math
import pathlib
import subprocess
import sys

HERE = pathlib.Path(__file__).resolve().parent
ROOT = HERE.parents[2]
CAND = HERE / 'candidate'
RUN200 = ROOT / 'artifacts/U1_FUTURE_STATE_CLOSURE/coexisting_branch_condition/run200'
ZIP = ROOT / 'local-archive/ASM_M5_ORIGIN128_complete_CORE.zip'
ZIP_SHA = 'e8a13146289e9aabc1bd39d7e67314b17c4bea18a42c25827a540b5ddc42a766'
U1_SRC = ROOT / 'bases/U1/G14J/source'


def H(b):
    return hashlib.sha256(b).hexdigest()


def handle(slot, epoch):
    return 1 | (slot << 1) | (epoch << 9)


class _TextSink:
    """csv.writer needs a text file object; gzip needs bytes."""

    def __init__(self, gz):
        self.gz = gz
        self.buf = ''

    def write(self, s):
        self.buf += s
        while '\n' in self.buf:
            line, self.buf = self.buf.split('\n', 1)
            self.gz.write(line.encode('utf-8') + b'\n')
        return len(s)

    def flush(self):
        if self.buf:
            self.gz.write(self.buf.encode('utf-8'))
            self.buf = ''


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument('--limit', type=int, default=None,
                    help='debug only: stop after N production rows')
    ap.add_argument('--out-dir', default=str(HERE))
    args = ap.parse_args()
    out_dir = pathlib.Path(args.out_dir)
    out_dir.mkdir(parents=True, exist_ok=True)
    debug_limit = args.limit

    # ---------------- frozen candidate verification ----------------
    manifest = json.loads((HERE / 'manifest.json').read_text())
    assert manifest['format'] == 'd09-unified-frozen-candidate-v1'
    assert manifest['source_zip_sha256'] == ZIP_SHA
    assert H(ZIP.read_bytes()) == ZIP_SHA
    files = manifest['candidate_files_sha256']
    assert len(files) == 217 and manifest['design_files'] == 217
    for rel, sha in files.items():
        p = CAND / rel
        assert p.is_file() and H(p.read_bytes()) == sha, ('candidate file sha', rel)
    tree_sha = H('\n'.join(f'{sha}  {rel}' for rel, sha in sorted(files.items())).encode())
    assert tree_sha == manifest['candidate_tree_sha256']

    contract = json.loads((CAND / 'D04_ARCHITECTURE_CONTRACT.json').read_text())
    F, off = {}, 0
    for f in contract['fields']:
        F[f['name']] = (off, f['bits'])
        off += f['bits']
    assert off == 387
    G, goff = {}, 0
    for f in contract['global_fields']:
        G[f['name']] = (goff, f['bits'])
        goff += f['bits']
    assert goff == 2665
    N, B, C = 387, 2665, 3
    TOTAL_BITS = B + N * C
    assert TOTAL_BITS == 3826
    OP_TABLE = contract['op_table']

    # design tape / root / fills / lineage
    tape_gz = (CAND / 'd04_origin_tape.le21.gz').read_bytes()
    assert H(tape_gz) == files['d04_origin_tape.le21.gz']
    assert tape_gz == (ROOT / 'design/d04_origin_tape.le21.gz').read_bytes()
    tape_raw = gzip.decompress(tape_gz)
    tape_words = [int.from_bytes(tape_raw[3 * i:3 * i + 3], 'little')
                  for i in range(len(tape_raw) // 3)]
    assert len(tape_raw) == 3 * 68488
    assert all(0 <= w <= 0x110000 and not (0xd800 <= w <= 0xdfff) for w in tape_words)
    origin = json.loads((CAND / 'd04_origin_root.json').read_text())
    assert H(tape_raw) == origin['identity']['tape21LE']
    assert files['d04_origin_root.json'] == H((ROOT / 'design/d04_origin_root.json').read_bytes())
    fills_design = {}
    for r in csv.DictReader(open(ROOT / 'design/d04_origin_fills.csv')):
        key = (int(r['tick']), int(r['parent']), int(r['uid']), int(r['address']))
        assert key not in fills_design
        fills_design[key] = int(r['value'])
    assert len(fills_design) == 1290
    lineage_births = []
    for r in csv.DictReader(open(ROOT / 'design/d04_origin_lineage.csv')):
        if r['birth']:
            lineage_births.append((int(r['birth']), int(r['parent']), int(r['uid'])))
    lineage_births.sort()
    assert len(lineage_births) == 14

    # ---------------- run200 source verification ----------------
    sums = {}
    for line in (RUN200 / 'SHA256SUMS').read_text().splitlines():
        h, k = line.split()
        sums[k] = h
    raw = {}
    for k, h in sums.items():
        b = (RUN200 / k).read_bytes() if k == 'status.json' else gzip.decompress((RUN200 / (k + '.gz')).read_bytes())
        assert H(b) == h, ('run200 sha', k)
        raw[k] = b
    events = json.loads(raw['events.json'])
    status = json.loads(raw['status.json'])
    epochs = {}
    for key, n in [('start', 0), ('end', 68488)]:
        d = json.loads(raw[key + '.json'])
        p = d['payload']
        assert d['sha256'] == status[key] and p['pool_mro'] == status['mro'] and p['next_tick'] == n
        epochs[key] = d
    rootnode = dict(epochs['start']['payload']['nodes'][0]['items'])
    start_mem = list(rootnode['mem']['items'])
    assert start_mem[48:] == [0] * 44
    run_tape = list(dict(epochs['start']['payload']['pool_state']['items'])['_input_tape'])
    assert len(run_tape) == 68488
    assert all(isinstance(c, str) and len(c) == 1 for c in run_tape)
    assert tape_words == [ord(c) for c in run_tape], (
        'design tape equals run200 scalar tape')
    assert raw['attempts.jsonl'].splitlines() == [f'["{a}",{t}]'.encode()
                                                  for t in range(68488) for a in ('attempt', 'done')]
    state_lines = raw['states.jsonl'].splitlines()
    assert len(state_lines) == 68488

    # ---------------- event indexes / replay helpers ----------------
    sys.path.insert(0, str(U1_SRC))
    from asm_core.state import candidate_step, unpack as u1unpack, flat

    def node_from_row(x):
        return {'uid': x[0], 'parent': x[1], 'gen': x[2], 'mem': list(x[3]),
                'born': x[4], 'live': x[5], 'pc': x[6], 'ptr': x[7],
                'reg': x[8], 'child': x[9], 'halt': x[10], 'fault': x[11]}

    tr = collections.defaultdict(list)
    fl = collections.defaultdict(list)
    for r in events['trace']:
        tr[r['tick']].append(r)
    for r in events['flow_events']:
        fl[r['tick']].append(r)
    orders = {x['tick']: x['order'] for x in events['order_events']}
    alloc_by = collections.defaultdict(dict)
    reclaim_by = collections.defaultdict(set)
    birth_by = collections.defaultdict(dict)
    for ev in events['events']:
        if isinstance(ev, list) and ev:
            if ev[0] == 'ALLOC':
                alloc_by[ev[1]][ev[2]] = ev[3]
            elif ev[0] == 'RECLAIM':
                reclaim_by[ev[1]].add(ev[2])
            elif ev[0] == 'BIRTH':
                birth_by[ev[1]][(ev[2], ev[3])] = ev
    ref_by = collections.defaultdict(dict)
    for x in events['refusal_events']:
        ref_by[x['tick']][x['uid']] = x
    soft_by = collections.defaultdict(set)
    for x in events['soft_events']:
        soft_by[x['tick']].add((x['uid'], x['pc']))
    bytick = collections.defaultdict(lambda: collections.defaultdict(list))
    for k, v in events.items():
        if k in ('trace', 'flow_events', 'events', 'order_events', 'refusal_events', 'soft_events'):
            continue
        if isinstance(v, list):
            for x in v:
                t = x['tick'] if isinstance(x, dict) and 'tick' in x else (
                    x[0] if isinstance(x, list) and x and isinstance(x[0], int) else None)
                if t is not None:
                    bytick[t][k].append(x)

    def seq_for(t):
        byuid = collections.defaultdict(list)
        for r in tr[t]:
            byuid[r['uid']].append(('trace', r))
        for r in fl[t]:
            byuid[r['uid']].append(('flow', r))
        for uid, evs in byuid.items():
            if len(evs) == 2 and evs[0][0] != evs[1][0]:
                a, b = evs
                if a[0] == 'flow':
                    a, b = b, a
                ra, rb = a[1], b[1]
                if rb['pc'] == (ra['pc'] + 1) % 11:
                    pass
                elif rb['next_pc'] == ra['pc']:
                    evs.reverse()
            if len(evs) > 1 and evs[0][0] != evs[1][0]:
                byuid[uid] = evs
        uids = set(byuid)
        base_order = [u for u in orders[t] if u in uids] if t in orders else sorted(uids)
        if set(base_order) != uids:
            base_order = sorted(uids)
        defr = set(ref_by[t])
        seq = []
        for u in base_order:
            if u in defr:
                continue
            seq.append(byuid[u][0])
        extras = []
        for u in base_order:
            if u in defr:
                continue
            extras.extend(byuid[u][1:])
        extras.sort(key=lambda x: x[1]['uid'])
        seq.extend(extras)
        for u in sorted(defr):
            if u in byuid:
                seq.extend(byuid[u])
        return seq

    # ---------------- state pack / unpack via contract ----------------
    def empty_slot():
        return {'epoch': 0, 'status': 0, 'payload': [3] * 92, 'pc': 0, 'p0': 0, 'p1': 0,
                'r0': 0, 'r1': 0, 'parent': 0, 'child': 0, 'fault': 0, 'born': 0}

    def pack_state(slots, glob):
        val = 0

        def put(v, off_, w):
            nonlocal val
            assert isinstance(v, int) and 0 <= v < (1 << w), ('put', v, w)
            val |= v << off_

        if len(slots) != C:
            slots = slots + [empty_slot()] * (C - len(slots))
        for i, s in enumerate(slots):
            base = B + i * N
            put(s['epoch'], base + F['slot_epoch'][0], 32)
            put(s['status'], base + F['status'][0], 2)
            poff = base + F['payload'][0]
            assert len(s['payload']) == 92
            for k, v in enumerate(s['payload']):
                put(v, poff + 2 * k, 2)
            put(s['pc'], base + F['pc'][0], 4)
            put(s['p0'], base + F['p0'][0], 7)
            put(s['p1'], base + F['p1'][0], 7)
            put(s['r0'], base + F['r0'][0], 2)
            put(s['r1'], base + F['r1'][0], 2)
            put(s['parent'], base + F['parent'][0], 41)
            put(s['child'], base + F['child'][0], 41)
            put(s['fault'], base + F['fault'][0], 1)
            put(s['born'], base + F['born_tick'][0], 64)
        for k, (off_, w) in G.items():
            if k == 'scratch':
                continue
            put(glob[k], off_, w)
        nb = math.ceil(TOTAL_BITS / 8)
        rawb = val.to_bytes(nb, 'little')
        return base64.b64encode(rawb).decode('ascii'), rawb

    def unpack_state_b64(b64):
        rawb = base64.b64decode(b64)
        assert len(rawb) == math.ceil(TOTAL_BITS / 8)
        val = int.from_bytes(rawb, 'little')
        assert val >> TOTAL_BITS == 0

        def getv(off_, w):
            return (val >> off_) & ((1 << w) - 1)

        slots = []
        for i in range(C):
            base = B + i * N
            slots.append({
                'epoch': getv(base + F['slot_epoch'][0], 32),
                'status': getv(base + F['status'][0], 2),
                'payload': [getv(base + F['payload'][0] + 2 * k, 2) for k in range(92)],
                'pc': getv(base + F['pc'][0], 4),
                'p0': getv(base + F['p0'][0], 7),
                'p1': getv(base + F['p1'][0], 7),
                'r0': getv(base + F['r0'][0], 2),
                'r1': getv(base + F['r1'][0], 2),
                'parent': getv(base + F['parent'][0], 41),
                'child': getv(base + F['child'][0], 41),
                'fault': getv(base + F['fault'][0], 1),
                'born': getv(base + F['born_tick'][0], 64),
            })
        glob = {k: getv(off_, w) for k, (off_, w) in G.items()}
        return slots, glob

    # ---------------- Python independent frozen candidate model ----------------
    def addr5(actor_payload, k, m):
        v = 0
        for l in range(4, -1, -1):
            v = v * 3 + actor_payload[k + l]
        return v % m

    def model(slots_in, glob, tick):
        slots = [{'payload': list(s['payload']),
                  **{k: v for k, v in s.items() if k != 'payload'}} for s in slots_in]
        info = {'action': None, 'detail': {}, 'address_checked': False,
                'supply_checked': False, 'failure_control': False}
        a = slots[0]
        if not (glob['active_mask'] & 1) or a['status'] != 2:
            info['action'] = 'skip'
            return 'skip', slots, info
        pc = a['pc']
        k = 48 + 4 * pc
        d = [a['payload'][k + i] for i in range(4)]
        if any(v == 3 for v in d):
            a['pc'] = (pc + 1) % 11
            info['action'] = 'soft_fault_decode'
            info['failure_control'] = True
            info['detail']['old_pc'] = pc
            return 'soft_fault', slots, info
        code = 3 * d[0] + d[1]
        arg = 3 * d[2] + d[3]
        orig_code, orig_arg = code, arg
        if code in (0, 1, 4, 5):
            arg = 0
        elif code == 2:
            arg = arg % 2
        elif code == 3:
            arg = [0, 2, 3][arg % 3]
        info['detail'].update(raw_code=orig_code, raw_arg=orig_arg, code=code, arg=arg)

        def fault(reason):
            a['pc'] = (pc + 1) % 11
            info['failure_control'] = True
            info['detail']['old_pc'] = pc
            info['detail'].setdefault('fault_reason', reason)
            return 'soft_fault'

        def advance(step=0):
            a['pc'] = (pc + 1 + step) % 11
            return 'advance'

        def child_slot():
            h = a['child']
            if not (h & 1):
                return -1
            i = (h >> 1) & 255
            e = h >> 9
            return i if i < C and slots[i]['epoch'] == e and slots[i]['status'] != 0 else -1

        def clear_actor():
            a['status'] = 0
            a['payload'] = [3] * 92
            for f in ('pc', 'p0', 'p1', 'r0', 'r1', 'parent', 'child', 'fault', 'born'):
                a[f] = 0

        tokens = OP_TABLE[code][arg].split(' ')
        name = tokens[0]
        which = tokens[1] if len(tokens) > 1 else None
        ptr = tokens[2] if len(tokens) > 2 else None
        reg = tokens[3] if len(tokens) > 3 else None
        if name == 'ILLEGAL':
            info['action'] = 'illegal'
            return fault('illegal'), slots, info
        if name in ('ALLOC', 'HALT', 'RELEASE', 'SEAL'):
            i = child_slot()
            s = 0 if i < 0 else slots[i]['status']
            if name == 'HALT' and s < 2:
                a['status'] = 3
                info['action'] = 'halt'
                return 'halt', slots, info
            if name == 'SEAL':
                if s >= 2:
                    info['action'] = 'reseal'
                    return advance(), slots, info
                if s != 1 or slots[i]['parent'] != handle(0, a['epoch']):
                    info['action'] = 'soft_fault_seal'
                    return fault('seal_target'), slots, info
                if any(v == 3 for v in slots[i]['payload']):
                    info['action'] = 'soft_fault_seal_hole'
                    return fault('seal_hole'), slots, info
                slots[i]['status'] = 2
                slots[i]['born'] = tick
                info['action'] = 'birth'
                info['detail']['target_slot'] = i
                return advance(), slots, info
            if s == 1:
                if name == 'ALLOC':
                    info['action'] = 'pending_retain'
                    return advance(), slots, info
                info['action'] = 'refuse_pending'
                return 'refuse', slots, info
            if name != 'ALLOC':
                clear_actor()
                info['action'] = 'release_clear'
                return 'release', slots, info
            for l in range(C):
                if (glob['occupied_at_start_mask'] >> l) & 1:
                    continue
                if slots[l]['status'] != 0:
                    continue
                e = slots[l]['epoch']
                if e == 0xffffffff:
                    continue
                e += 1
                slots[l]['epoch'] = e
                slots[l]['status'] = 1
                slots[l]['born'] = tick
                slots[l]['parent'] = handle(0, a['epoch'])
                a['child'] = handle(l, e)
                info['action'] = 'alloc_new'
                info['detail']['target_slot'] = l
                return advance(), slots, info
            info['action'] = 'alloc_full_refusal'
            advance()
            return 'refuse_advance', slots, info
        if name in ('W', 'R'):
            if which == 'self':
                i = 0
            elif which == 'child':
                i = child_slot()
            else:
                i = addr5(a['payload'], 14, C)
            p = a['p0'] if ptr == 'p0' else a['p1']
            if i < 0 or p >= 92:
                info['action'] = 'soft_fault_write_target'
                return fault('write_target'), slots, info
            s = slots[i]['status']
            allowed = (s >= 2) or (s == 1 and which == 'child' and
                                   slots[i]['parent'] == handle(0, a['epoch']))
            if not allowed:
                info['action'] = 'soft_fault_write_target'
                return fault('write_status'), slots, info
            oldv = slots[i]['payload'][p]
            info['detail'].update(target_slot=i, address=p, old_value=oldv)
            info['address_checked'] = True
            if name == 'R':
                a[reg] = oldv
                info['action'] = 'read'
                info['supply_checked'] = True
                info['detail']['value'] = oldv
                return advance(), slots, info
            v = a[reg]
            if v == 3:
                info['action'] = 'soft_fault_write_value3'
                return fault('write_value3'), slots, info
            slots[i]['payload'][p] = v
            info['supply_checked'] = True
            info['detail'].update(new_value=v, target_status=s)
            if s == 3 and p >= 48 and oldv != v:
                slots[i]['status'] = 2
                slots[i]['fault'] = 0
                info['detail']['revived'] = True
            info['action'] = 'write'
            return advance(), slots, info
        if name == 'MIX':
            x, y = a['r0'], a['r1']
            if x == 3 or y == 3:
                info['action'] = 'soft_fault_mix'
                return fault('mix_value'), slots, info
            a['r1'] = (x + y) % 3
            info['action'] = 'mix'
            return advance(), slots, info
        if code == 3:
            x, y = a['p0'], a['p1']
            info['address_checked'] = True
            if arg < 2:
                if arg:
                    a['p1'] = (y + 1) % 92
                else:
                    a['p0'] = (x + 1) % 92
                action = 'flow_next0' if arg == 0 else 'flow_next1'
            elif arg < 6:
                dst = 'p0' if arg < 4 else 'p1'
                val = 0 if (arg % 2) else addr5(a['payload'], 0 if arg < 4 else 7, 92)
                a[dst] = val
                action = 'flow_set' if arg < 4 else 'flow_zero'
            else:
                if arg != 7:
                    a['p0'] = y
                if arg != 6:
                    a['p1'] = x
                action = 'flow_copy_swap'
            info['action'] = action
            return advance(), slots, info
        if name == 'LOAD':
            tokn = tokens[1]
            idx = a['p0'] if tokn == 'p0' else int(tokn)
            oldv = a['payload'][idx]
            a['r0'] = oldv
            info['action'] = 'load'
            info['address_checked'] = True
            info['supply_checked'] = True
            info['detail'].update(load_index=idx, value=oldv)
            return advance(), slots, info
        if name in ('JUMP', 'BRANCH'):
            tgt = int(tokens[1])
            pred = a['r0']
            hit = (name == 'JUMP') or (pred == 0)
            info['action'] = 'jump' if name == 'JUMP' else 'branch'
            info['detail'].update(branch_arg=tgt, predicate=pred, hit=hit)
            if name == 'BRANCH':
                info['supply_checked'] = True
            return advance(tgt if hit else 0), slots, info
        raise AssertionError(('unknown op', code, arg, name))

    # ---------------- counters / check helpers ----------------
    counts = collections.Counter()
    raw_op_counts = collections.Counter()
    raw_oparg_counts = collections.Counter()
    raw_norm_counts = collections.Counter()
    action_counts = collections.Counter()
    result_counts = collections.Counter()
    old_key_counts = collections.Counter()
    mismatch_counts = collections.Counter()
    mismatch_examples = collections.defaultdict(list)
    examples_limit = 8

    def inc(k, n=1):
        counts[k] += n

    def check(cond, kind, ctx=None):
        if not cond:
            mismatch_counts[kind] += 1
            if len(mismatch_examples[kind]) < examples_limit:
                mismatch_examples[kind].append(ctx)
            if len(mismatch_examples[kind]) <= 1:
                raise AssertionError((kind, ctx))

    # ---------------- start Node frozen candidate driver ----------------
    node = subprocess.Popen(['node', str(HERE / 'regress.js')], cwd=str(ROOT),
                            stdin=subprocess.PIPE, stdout=subprocess.PIPE,
                            stderr=subprocess.PIPE, text=True, bufsize=1)

    def node_step(pre_b64, ctx_info):
        node.stdin.write(json.dumps({'pre': pre_b64}) + '\n')
        node.stdin.flush()
        line = node.stdout.readline()
        if not line:
            err = node.stderr.read()
            raise RuntimeError('node driver terminated: ' + err[-4000:])
        out = json.loads(line)
        check(set(out) == {'result', 'cost', 'peak', 'post'}, 'node_out_keys', ctx_info)
        return out

    # ---------------- old-row replay mutation ----------------
    def apply_old_row(t, typ, r, work):
        u = r['uid']
        n = work[u]
        meta = {'old_key': None, 'fill': None, 'birth': None, 'soft': False,
                'removed': None, 'stopped_changed': False, 'write_target_none': False,
                'birth_failed': False}
        if typ == 'trace':
            op = r['op']
            arg = r['arg']
            ptr = r['ptr']
            reg = r['reg']
            ch = r['child']
            pc = r['pc']
            if op == 0:
                if u in alloc_by[t]:
                    cid = alloc_by[t][u]
                    if cid not in work:
                        work[cid] = {'uid': cid, 'parent': u, 'gen': n['gen'] + 1,
                                     'mem': [None] * 92, 'born': t, 'live': False,
                                     'pc': 0, 'ptr': 0, 'reg': 0, 'child': -1,
                                     'halt': False, 'fault': False}
                        meta['old_key'] = 'alloc_new'
                        meta['new_uid'] = cid
                    else:
                        meta['old_key'] = 'alloc_duplicate_pending'
                    n['child'] = cid
                    n['pc'] = pc + 1
                elif u in ref_by[t]:
                    n['pc'] = ref_by[t][u]['next_pc']
                    meta['old_key'] = 'refusal'
                else:
                    n['pc'] = pc + 1
                    meta['old_key'] = 'alloc_skip'
            elif op == 1:
                if 0 <= ptr < 92 and n['mem'][ptr] is not None:
                    n['reg'] = n['mem'][ptr]
                n['pc'] = pc + 1
                meta['old_key'] = 'read'
            elif op == 2:
                if (u, pc) in soft_by[t]:
                    n['pc'] = (pc + 1) % 11
                    n['fault'] = False
                    meta['old_key'] = 'write_soft'
                    meta['soft'] = True
                else:
                    tgt = work.get(ch) if arg == 0 else (n if arg == 1 else None)
                    if tgt is not None and 0 <= ptr < 92:
                        oldv = tgt['mem'][ptr]
                        tgt['mem'][ptr] = reg
                        if oldv is None:
                            meta['fill'] = (t, u, tgt['uid'], ptr, reg)
                        if (ptr >= 48 and oldv != reg and tgt.get('live') and
                                (tgt.get('halt') or tgt.get('fault'))):
                            meta['stopped_changed'] = True
                    else:
                        meta['write_target_none'] = True
                    n['pc'] = pc + 1
                    meta['old_key'] = 'write'
            elif op == 4:
                if (u, pc) in soft_by[t]:
                    n['pc'] = (pc + 1) % 11
                    n['fault'] = False
                    meta['old_key'] = 'seal_soft'
                    meta['soft'] = True
                else:
                    if (u, ch) in birth_by[t]:
                        c = work.get(ch)
                        if c is not None:
                            c['live'] = True
                            c['born'] = t
                            meta['birth'] = (t, u, ch)
                        else:
                            meta['birth_failed'] = True
                        meta['old_key'] = 'birth'
                    else:
                        meta['old_key'] = 'reseal'
                    n['pc'] = pc + 1
            elif op == 5:
                if u in reclaim_by[t]:
                    del work[u]
                    meta['old_key'] = 'reclaim'
                    meta['removed'] = u
                else:
                    n['halt'] = True
                    meta['old_key'] = 'halt'
            elif op == 6:
                addr = arg if arg <= 7 else ptr
                if 0 <= addr < 92 and n['mem'][addr] is not None:
                    n['reg'] = n['mem'][addr]
                n['pc'] = pc + 1
                meta['old_key'] = 'load'
            else:
                raise AssertionError(('trace op', r))
        else:
            op = r['op']
            n['pc'] = r['next_pc']
            n['ptr'] = r['next_ptr']
            meta['old_key'] = 'flow_op' + str(op)
        old_key_counts[meta['old_key']] += 1
        return meta

    # ---------------- fixture / projection ----------------
    def check_fixture_item(cond, kind, ctx):
        check(cond, kind, ctx)

    def build_fixture(t, typ, r, work):
        u = r['uid']
        n = work[u]
        pc = r['pc']
        rptr = r['ptr']
        rel_map = {}
        for x in bytick[t].get('relation_branch_events', []):
            rel_map[(x['uid'], x['pc'])] = x
        check(len(work) <= 3, 'work_gt3', (t, u, sorted(work)))
        other = sorted(x for x in work if x != u)
        uids = [u] + other
        assert len(uids) == len(work)
        slot_of = {x: i for i, x in enumerate(uids)}
        # raw pre-fetch word from stored actor payload (must be left intact)
        w = n['mem'][48 + 4 * pc:52 + 4 * pc]
        check(len(w) == 4 and all(v is not None and 0 <= v <= 2 for v in w),
              'bad_raw_word', (t, typ, u, pc, w))
        raw_op = 3 * w[0] + w[1]
        raw_arg = 3 * w[2] + w[3]
        raw_word = raw_op * 9 + raw_arg
        raw_op_counts[raw_op] += 1
        raw_oparg_counts[(raw_op, raw_arg)] += 1
        check(raw_op == r['op'], 'raw_op_match', (t, typ, u, raw_op, r))

        raw_norm = ''
        discarded = []
        if (raw_op, raw_arg) != (r['op'], r['arg']):
            check(r['op'] in (2, 3), 'raw_norm_other', (t, typ, u, (raw_op, raw_arg), r))
            inc('raw_norm_' + str(r['op']))
            raw_norm_counts[(raw_op, raw_arg, r['arg'])] += 1
            raw_norm = f'{raw_arg}->{r["arg"]}'
        if raw_op == 0 and raw_arg != 0:
            inc('canon_arg_0'); discarded.append('code0_arg->0')
        if raw_op == 1 and raw_arg != 0:
            inc('canon_arg_1'); inc('discard_code1_port')
            discarded.append(f'code1_port_arg{raw_arg}->R_self_p0_r0')
        if raw_op == 2 and raw_arg > 1:
            inc('discard_code2_arg'); inc('discard_code2_port')
            discarded.append(f'code2_arg{raw_arg}->{raw_arg % 2}')
        if raw_op == 3 and raw_arg not in (0, 2, 3):
            inc('discard_code3_arg'); discarded.append(f'code3_arg{raw_arg}->{r["arg"]}')
        if raw_op == 4 and raw_arg != 0:
            inc('canon_arg_4'); discarded.append('code4_arg->0')
        if raw_op == 5 and raw_arg != 0:
            inc('canon_arg_5'); inc('discard_code5_port')
            discarded.append(f'code5_port_arg{raw_arg}->HALT_0')
        check(raw_op in range(9) and raw_arg in range(9), 'raw_range', (t, typ, u, raw_op, raw_arg))

        # mapping legality / boundary counters (same口径 as probe)
        status = {}
        for x in uids:
            nd = work[x]
            i = slot_of[x]
            s = 2 if nd['live'] and not (nd['halt'] or nd['fault']) else (
                3 if nd['live'] else 1)
            status[x] = s
            if nd['live']:
                check(all(v is not None for v in nd['mem']), 'live_hole', (t, u, x))
            else:
                check(0 <= nd['ptr'] < 92, 'pending_ptr_bad', (t, u, x, nd['ptr']))
            if not (0 <= nd['pc'] < 11):
                if x == u:
                    inc('actor_pc_ge11')
                else:
                    inc('other_pc_ge11')
            check(0 <= nd['born'] <= t and t - nd['born'] < 40000,
                  'born_bad', (t, u, x, nd['born']))
            check(0 <= nd['ptr'] < 92, 'slot_ptr_bad', (t, u, x, nd['ptr']))
            check(0 <= nd['reg'] <= 2, 'slot_reg_bad', (t, u, x, nd['reg']))
            if x == u:
                check(0 <= rptr < 92, 'row_ptr_bad', (t, u, rptr))
                effreg = r['reg'] if typ == 'trace' else nd['reg']
                check(0 <= effreg <= 2, 'row_reg_bad', (t, u, effreg))
            if not nd['live']:
                check(nd['child'] == -1, 'pending_has_child', (t, u, x, nd['child']))
            if nd['live'] and nd['child'] != -1 and nd['child'] not in work:
                inc('child_absent_handle0')
                inc('child_absent_in_work')
            if nd['parent'] != -1 and nd['parent'] not in work:
                inc('parent_absent_in_work')
        # handle legality counters / checks
        for x in uids:
            nd = work[x]
            if nd['child'] in slot_of:
                ch = nd['child']
                cs = status[ch]
                if status[x] == 1:
                    check(False, 'pending_nonzero_child', (t, u, x, ch))
                elif cs == 1:
                    check(status[x] >= 2 and work[ch]['parent'] == x,
                          'child_pending_illegal', (t, u, x, ch))
                    inc('child_pending_ok')
                else:
                    inc('child_nonpending_ok')
            else:
                if nd['child'] != -1:
                    pass  # counted above
                else:
                    inc('child_none_' + str(r['op']))
            if nd['parent'] in slot_of:
                par = nd['parent']
                ps = status[par]
                if status[x] == 1:
                    check(ps >= 2 and work[par]['child'] == x,
                          'pending_parent_illegal', (t, u, x, par))
                    inc('pending_parent_recip_ok')
                else:
                    inc('nonpending_parent_present')
            else:
                if status[x] == 1:
                    check(False, 'pending_parent_absent', (t, u, x, nd['parent']))
                elif nd['parent'] != -1:
                    inc('nonpending_parent_absent')
                else:
                    inc('root_none')

        # build fixture state
        slots = [empty_slot() for _ in range(C)]
        occ_bits = 0
        active_bits = 0
        ages = []
        for x in uids:
            nd = work[x]
            i = slot_of[x]
            s = status[x]
            eff_ptr = rptr
            if x == u:
                if typ == 'trace':
                    p0_s = eff_ptr
                    p1_s = nd['ptr']
                    r0_s = r['reg']
                    r1_s = nd['reg']
                else:
                    p0_s = nd['ptr']
                    p1_s = nd['ptr']
                    rel = rel_map.get((u, pc)) if r['op'] == 7 else None
                    if rel is not None:
                        r0_s = (rel['reg'] - rel['value']) % 3
                        r1_s = nd['reg']
                        check(nd['reg'] == rel['reg'], 'relation_pre_reg', (t, u, pc, nd['reg'], rel))
                    else:
                        r0_s = nd['reg']
                        r1_s = nd['reg']
                pc_s = pc
            else:
                pc_s = nd['pc'] % 11
                p0_s = nd['ptr']
                p1_s = 0
                r0_s = nd['reg']
                r1_s = 0
            parent_h = handle(slot_of[nd['parent']], 1) if nd['parent'] in slot_of else 0
            child_h = handle(slot_of[nd['child']], 1) if nd['child'] in slot_of else 0
            slots[i] = {'epoch': 1, 'status': s,
                        'payload': [3 if v is None else v for v in nd['mem']],
                        'pc': pc_s, 'p0': p0_s, 'p1': p1_s, 'r0': r0_s, 'r1': r1_s,
                        'parent': parent_h, 'child': child_h,
                        'fault': 1 if nd['fault'] else 0, 'born': nd['born']}
            occ_bits |= 1 << i
            if s >= 2:
                active_bits |= 1 << i
            ages.append(t - nd['born'])
        glob = {'phase': 5, 'tick_cursor': t, 'input_scalar': tape_words[t],
                'active_mask': active_bits, 'slot_cursor': 0, 'work_remaining': 30000,
                'terminal': 0, 'occupied_at_start_mask': occ_bits, 'scratch': 0}
        return {
            'uids': uids, 'slot_of': slot_of, 'slots': slots, 'glob': glob,
            'raw_word': raw_word, 'raw_op': raw_op, 'raw_arg': raw_arg,
            'raw_norm': raw_norm, 'discarded': discarded,
            'rel_map': rel_map, 'pre_n': nd if False else n,
            'max_age': max(ages) if ages else 0,
            'actor_ptr_stored': n['ptr'], 'actor_reg_stored': n['reg'],
            'effreg': r['reg'] if typ == 'trace' else n['reg'],
        }

    def project_node(t, typ, r, x, actor_u, old_node, slot_of_post, pre_n,
                     fx, minfo, old_key):
        """Project one old post node onto its D04 slot for this row's mapping."""
        def proj_handle(v):
            if v in slot_of_post:
                return handle(slot_of_post[v], 1)
            return 0
        live = old_node['live']
        halt = old_node['halt']
        fault = old_node['fault']
        status = 2 if live and not (halt or fault) else (3 if live else 1)
        payload = [3 if v is None else v for v in old_node['mem']]
        check(len(payload) == 92, 'proj_payload_len', (t, typ, x, len(payload)))
        check(all(0 <= v <= 3 for v in payload), 'proj_payload_value',
              (t, typ, x))
        pc_post = old_node['pc']
        check(pc_post >= 0, 'post_pc_negative', (t, typ, x, pc_post))
        if pc_post >= 11:
            inc('post_pc_mod11_occurrences')
        if x == actor_u:
            if typ == 'trace':
                p0 = r['ptr']
                p1 = fx['actor_ptr_stored']
                r0 = old_node['reg']
                r1 = fx['slots'][0]['r1']
            else:
                p0 = old_node['ptr']
                p1 = fx['actor_ptr_stored']
                r0 = fx['slots'][0]['r0']
                r1 = fx['slots'][0]['r1']
            check(0 <= p0 < 92 and 0 <= p1 < 92, 'proj_actor_ptr',
                  (t, typ, x, p0, p1))
            check(0 <= r0 <= 2 and 0 <= r1 <= 2, 'proj_actor_reg',
                  (t, typ, x, r0, r1))
        else:
            p0 = old_node['ptr']
            p1 = 0
            r0 = old_node['reg']
            r1 = 0
            check(0 <= p0 < 92 and 0 <= r0 <= 2, 'proj_nonactor_ptr_reg',
                  (t, typ, x, p0, r0))
        return {
            'epoch': 1,
            'status': status,
            'payload': payload,
            'pc': pc_post % 11,
            'p0': p0,
            'p1': p1,
            'r0': r0,
            'r1': r1,
            'parent': proj_handle(old_node['parent']),
            'child': proj_handle(old_node['child']),
            'fault': 1 if fault else 0,
            'born': old_node['born'],
        }

    # ---------------- output CSV rows (written at end) ----------------
    COLUMNS = ['row', 'tick', 'uid', 'src', 'op', 'arg', 'pc', 'ptr', 'child',
               'raw_word', 'raw_op', 'raw_arg', 'raw_norm', 'discarded',
               'result', 'cost', 'peak', 'action', 'tags', 'pre_sha', 'post_sha']
    csv_rows = []
    row_index = 0
    observed_fills = {}
    observed_births = []
    cost_min = None
    cost_max = None
    cost_total = 0
    peak_max = 0
    max_age_all = 0
    gen_values_seen = set()
    stop_requested = False

    # ---------------- replay loop ----------------
    prev = {0: {'uid': 0, 'parent': -1, 'gen': 0, 'mem': start_mem, 'born': 0,
                'live': True, 'pc': 0, 'ptr': 0, 'reg': 0, 'child': -1,
                'halt': False, 'fault': False}}
    ticks_done = 0
    rows_total = 0
    allowed_temp_ptr_rows = 0

    for t, line in enumerate(state_lines):
        idx_line, nodes = json.loads(line)
        assert idx_line == t
        actual = {x[0]: node_from_row(x) for x in nodes}
        work = {u: {k: (list(v) if k == 'mem' else v) for k, v in n.items()}
                for u, n in prev.items()}
        # pre-tick input tape update on live nodes
        for n in work.values():
            if n['live']:
                n['mem'][:48] = list(flat(candidate_step(u1unpack(n['mem'][:48]), run_tape[t])))
        # TTL
        ttl_deleted = 0
        for uid in sorted(list(work)):
            if t - work[uid]['born'] >= 40000:
                del work[uid]
                ttl_deleted += 1
        inc('ttl_deleted_slot_occurrences', ttl_deleted)
        # generic gate writes (already committed before this tick's rows)
        for gw in bytick[t].get('generic_writes', []):
            if gw.get('changed') and gw['uid'] in work:
                work[gw['uid']]['mem'][gw['address']] = gw['new']
        # revivals pre
        for rv in bytick[t].get('revivals', []):
            u = rv['uid']
            if u in work:
                work[u]['fault'] = False
                work[u]['halt'] = False
                work[u]['pc'] = rv['old_pc'] % 11
        # silent fetch fault on pc>=11
        for n in work.values():
            if n['live'] and not n['halt'] and not n['fault'] and n['pc'] >= 11:
                n['fault'] = True
        # outer redirects
        for x in bytick[t].get('production_role_events', []):
            if x.get('kind') == 'redirect':
                u = x['pair'][0]
                if u in work:
                    work[u]['pc'] = x['pc']
        for x in bytick[t].get('native_handoff_events', []):
            if x.get('kind') == 'redirect':
                u = x['actor']
                if u in work:
                    work[u]['pc'] = x['pc']

        for typ, r in seq_for(t):
            if debug_limit is not None and row_index >= debug_limit:
                stop_requested = True
                break
            u = r['uid']
            n_pre = work.get(u)
            check(n_pre is not None, 'absent_actor', (t, typ, r, sorted(work)))
            # old prevalidation field checks (temp pointer delivery exception)
            if typ == 'trace':
                fields = [('pc', r['pc'], n_pre['pc']), ('ptr', r['ptr'], n_pre['ptr']),
                          ('reg', r['reg'], n_pre['reg']), ('child', r['child'], n_pre['child'])]
            else:
                fields = [('pc', r['pc'], n_pre['pc']), ('ptr', r['ptr'], n_pre['ptr'])]
            temp_ptr = False
            for fl_, exp, got in fields:
                if exp != got:
                    if fl_ == 'ptr' and typ == 'trace':
                        dia = [x for x in (bytick[t].get('delivery_events', []) +
                                          bytick[t].get('cursor_scope_events', []))
                               if x.get('address') == exp or x.get('target') == exp]
                        if dia:
                            temp_ptr = True
                    if not temp_ptr:
                        check(False, 'old_pre_mismatch', (t, typ, u, fl_, exp, got, r))
            if typ == 'trace' and r['ptr'] != n_pre['ptr']:
                inc('temp_ptr_rows')
                if temp_ptr:
                    allowed_temp_ptr_rows += 1
                check(temp_ptr, 'temp_ptr_without_delivery_event',
                      (t, u, r['ptr'], n_pre['ptr']))
            # snapshot pre nodes for projection
            pre_keys = set(work.keys())
            pre_meta = {x: {k: (list(v) if k == 'mem' else v) for k, v in work[x].items()}
                        for x in work}
            pre_n = pre_meta[u]
            for x in pre_meta:
                if work[x]['gen'] != 0:
                    gen_values_seen.add(work[x]['gen'])

            fx = build_fixture(t, typ, r, work)
            slots_pre = fx['slots']
            glob_pre = fx['glob']
            # pre packet contains only D04 state (no uid/ledger/effective metadata)
            pre_b64, _ = pack_state(slots_pre, glob_pre)
            rp_slots, rp_glob = unpack_state_b64(pre_b64)
            check(rp_slots == slots_pre and rp_glob == glob_pre,
                  'pre_pack_roundtrip', (t, typ, u))
            check(fx['slots'][0]['status'] == 2 and fx['glob']['active_mask'] & 1,
                  'actor_not_active', (t, typ, u, fx['slots'][0]['status']))

            out = node_step(pre_b64, (t, typ, u))
            model_res, model_slots, minfo = model(slots_pre, glob_pre, t)
            check(out['result'] == model_res, 'model_result',
                  (t, typ, u, out['result'], model_res, minfo))
            expected_glob = dict(glob_pre)
            expected_glob['slot_cursor'] = 1
            expected_glob['work_remaining'] = 30000 - out['cost']
            expected_glob['scratch'] = 0
            model_b64, _ = pack_state(model_slots, expected_glob)
            check(model_b64 == out['post'], 'model_post_packet',
                  (t, typ, u, out['cost'], out['result'], minfo))
            post_slots, post_glob = unpack_state_b64(out['post'])
            check(post_slots == model_slots and post_glob == expected_glob,
                  'post_unpack_expected', (t, typ, u))
            # candidate admission / debit / cap checks (Node also checks; record here)
            check(out['cost'] > 0 and out['cost'] <= 1072, 'cost_cap',
                  (t, u, out['cost']))
            check(0 < out['peak'] <= 32, 'peak_cap', (t, u, out['peak']))
            cost_total += out['cost']
            cost_min = out['cost'] if cost_min is None else min(cost_min, out['cost'])
            cost_max = out['cost'] if cost_max is None else max(cost_max, out['cost'])
            peak_max = max(peak_max, out['peak'])
            action_counts[minfo['action']] += 1
            result_counts[out['result']] += 1
            if minfo['address_checked']:
                inc('address_checked_rows')
            if minfo['supply_checked']:
                inc('supply_checked_rows')
            inc('age_checked_rows')
            max_age_all = max(max_age_all, fx['max_age'])
            check(fx['max_age'] < 40000, 'age_bound', (t, u, fx['max_age']))

            tags = []

            # ---- old mutation ----
            meta = apply_old_row(t, typ, r, work)
            old_key = meta['old_key']
            if meta['soft']:
                inc('soft_failure_rows')
                tags.append('soft_failure')
            if meta['fill'] is not None:
                ft, parent, target, addr, val = meta['fill']
                key = (ft, parent, target, addr)
                check(key not in observed_fills, 'fill_duplicate', (key, val))
                observed_fills[key] = val
                tags.append('fill')
                inc('fill_rows')
            if meta['birth'] is not None:
                observed_births.append(meta['birth'])
                tags.append('birth')
                inc('birth_rows')
            if meta['stopped_changed']:
                inc('row_op2_stopped_target_changed')
            if meta['removed'] is not None:
                tags.append('reclaim_clear')

            # ---- semantic classification checks vs Python model ----
            act = minfo['action']
            if old_key == 'alloc_new':
                check(act == 'alloc_new' and out['result'] == 'advance',
                      'oldkey_alloc_new', (t, typ, u, act, out['result'], minfo))
                inc('alloc_new_rows')
            elif old_key == 'alloc_duplicate_pending':
                check(act == 'pending_retain' and out['result'] == 'advance',
                      'oldkey_alloc_dup', (t, typ, u, act, out['result'], minfo))
                inc('pending_retain_rows')
                tags.append('pending_retain')
            elif old_key == 'alloc_skip':
                check(act == 'pending_retain' and out['result'] == 'advance',
                      'oldkey_alloc_skip', (t, typ, u, act, out['result'], minfo))
                inc('pending_retain_rows')
                tags.append('pending_retain')
            elif old_key == 'refusal':
                check(act == 'alloc_full_refusal' and out['result'] == 'refuse_advance',
                      'oldkey_refusal', (t, typ, u, act, out['result'], minfo))
                inc('refusal_rows')
                tags.append('refusal_advance')
            elif old_key == 'write_soft':
                check(out['result'] == 'soft_fault', 'oldkey_write_soft',
                      (t, typ, u, out['result'], minfo))
                check(minfo['failure_control'], 'oldkey_write_soft_fc',
                      (t, typ, u, minfo))
                inc('soft_failure_verified')
            elif old_key == 'write':
                check(act == 'write' and out['result'] == 'advance',
                      'oldkey_write', (t, typ, u, act, out['result'], minfo))
                inc('write_rows')
                if minfo['detail'].get('revived'):
                    inc('revival_rows')
                    tags.append('revival_stopped_write')
                if meta['fill'] is not None:
                    inc('fill_verified')
            elif old_key == 'seal_soft':
                check(out['result'] == 'soft_fault', 'oldkey_seal_soft',
                      (t, typ, u, out['result'], minfo))
                check(minfo['failure_control'], 'oldkey_seal_soft_fc',
                      (t, typ, u, minfo))
                inc('soft_failure_verified')
            elif old_key == 'birth':
                check(act == 'birth' and out['result'] == 'advance',
                      'oldkey_birth', (t, typ, u, act, out['result'], minfo))
                inc('birth_verified')
                check(not meta['birth_failed'], 'birth_failed', (t, typ, u, r))
            elif old_key == 'reseal':
                check(act == 'reseal' and out['result'] == 'advance',
                      'oldkey_reseal', (t, typ, u, act, out['result'], minfo))
                inc('reseal_verified')
            elif old_key == 'reclaim':
                check(act == 'release_clear' and out['result'] == 'release',
                      'oldkey_reclaim', (t, typ, u, act, out['result'], minfo))
                inc('reclaim_clear_verified')
            elif old_key == 'halt':
                check(act == 'halt' and out['result'] == 'halt',
                      'oldkey_halt', (t, typ, u, act, out['result'], minfo))
                inc('halt_verified')
            elif old_key == 'read':
                check(act == 'read' and out['result'] == 'advance',
                      'oldkey_read', (t, typ, u, act, out['result'], minfo))
                inc('read_rows')
            elif old_key == 'load':
                check(act == 'load' and out['result'] == 'advance',
                      'oldkey_load', (t, typ, u, act, out['result'], minfo))
                inc('load_rows')
            elif old_key in ('flow_op3', 'flow_op7', 'flow_op8'):
                inc(old_key + '_rows')
                if old_key == 'flow_op3':
                    check(act in ('flow_next0', 'flow_set', 'flow_zero'),
                          'oldkey_flow3', (t, u, act, minfo))
                elif old_key == 'flow_op7':
                    rel = fx['rel_map'].get((u, r['pc']))
                    if rel is not None:
                        inc('relation_branch_rows')
                        tags.append('relation_dual_r0')
                        check(act == 'branch' and out['result'] == 'advance',
                              'oldkey_relation', (t, u, act, out['result'], minfo))
                    else:
                        check(act == 'branch' and out['result'] == 'advance',
                              'oldkey_flow7', (t, u, act, out['result'], minfo))
                else:
                    check(act == 'jump' and out['result'] == 'advance',
                          'oldkey_flow8', (t, u, act, out['result'], minfo))
            elif old_key == 'flow_op':
                raise AssertionError(('unexpected flow op', r))
            else:
                raise AssertionError(('unexpected old_key', old_key, r))

            # global post checks for every peer slot
            cleared_slot = fx['slot_of'][u] if act == 'release_clear' else None
            if cleared_slot is not None:
                inc('release_clear_rows')
                tags.append('release_clear_actor')
            for i in range(C):
                if i == cleared_slot:
                    # D04 release/clear resets the actor slot to the cleared
                    # state (epoch preserved); projection checks that exactly.
                    continue
                check(post_slots[i]['p1'] == slots_pre[i]['p1'], 'dual_pointer_p1',
                      (t, typ, u, i, post_slots[i]['p1'], slots_pre[i]['p1']))
                check(post_slots[i]['r1'] == slots_pre[i]['r1'], 'dual_register_r1',
                      (t, typ, u, i, post_slots[i]['r1'], slots_pre[i]['r1']))
            inc('dual_pointer_rows')
            inc('dual_register_rows')
            if typ == 'trace' and cleared_slot is None:
                check(post_slots[0]['p0'] == r['ptr'], 'trace_p0_effective',
                      (t, u, post_slots[0]['p0'], r['ptr']))
                if r['ptr'] != n_pre['ptr']:
                    tags.append('temp_ptr_p0_p1')
            # masks unchanged
            check(post_glob['active_mask'] == glob_pre['active_mask'] and
                  post_glob['occupied_at_start_mask'] == glob_pre['occupied_at_start_mask'],
                  'masks_unchanged', (t, u))
            inc('masks_unchanged_rows')

            # ---- project old post onto D04 slots and compare ----
            old_post = work
            new_old_uids = sorted(set(old_post) - pre_keys)
            slot_of_post = dict(fx['slot_of'])
            if new_old_uids:
                check(len(new_old_uids) == 1, 'multiple_new_uids', (t, u, new_old_uids))
                nu = new_old_uids[0]
                check(act == 'alloc_new', 'new_uid_without_alloc', (t, u, nu, act))
                target_slot = minfo['detail']['target_slot']
                check(target_slot not in slot_of_post.values(), 'alloc_slot_clash',
                      (t, u, nu, target_slot, slot_of_post))
                slot_of_post[nu] = target_slot
            else:
                check(act != 'alloc_new', 'alloc_without_new_uid', (t, u, act))
            removed_uids = sorted(pre_keys - set(old_post))
            if removed_uids:
                check(removed_uids == [u] and act == 'release_clear',
                      'removed_actor_mapping', (t, u, removed_uids, act))
            inv_pre = {v: k for k, v in fx['slot_of'].items()}
            revived_slot = minfo['detail'].get('target_slot') if minfo['detail'].get('revived') else None

            for i in range(C):
                if i in inv_pre and inv_pre[i] in old_post:
                    x = inv_pre[i]
                    expected = project_node(
                        t, typ, r, x, u, old_post[x], slot_of_post, pre_n,
                        fx, minfo, old_key)
                elif i in inv_pre and inv_pre[i] not in old_post:
                    x = inv_pre[i]
                    check(x == u and act == 'release_clear',
                          'slot_missing_unexpected', (t, u, x, act))
                    expected = empty_slot()
                    expected['epoch'] = 1  # clear preserves epoch
                    inc('reclaim_clear_projected')
                    tags_row = 'reclaim_clear_slot'
                elif i == slot_of_post.get(new_old_uids[0] if new_old_uids else -99):
                    x = new_old_uids[0]
                    expected = project_node(
                        t, typ, r, x, u, old_post[x], slot_of_post, pre_n,
                        fx, minfo, old_key)
                    inc('alloc_new_projected')
                else:
                    expected = empty_slot()
                cand = post_slots[i]
                if revived_slot == i:
                    # Boundary: old target stays stopped; D04 write revives it.
                    old_exp_status = expected['status']
                    old_exp_fault = expected['fault']
                    check(old_exp_status == 3, 'revival_old_not_stopped',
                          (t, u, i, old_exp_status, expected))
                    check(cand['status'] == 2 and cand['fault'] == 0,
                          'revival_candidate_not_revived', (t, u, i, cand))
                    inc('revival_boundary_rows')
                    if old_exp_fault:
                        inc('revival_old_faulted_rows')
                    else:
                        inc('revival_old_halted_rows')
                    check({k: v for k, v in cand.items() if k not in ('status', 'fault')} ==
                          {k: v for k, v in expected.items() if k not in ('status', 'fault')},
                          'slot_projection_nonrevival', (t, typ, u, i, cand, expected))
                else:
                    check(cand == expected, 'slot_projection',
                          (t, typ, u, i, cand, expected, old_key, minfo))

            # specific mechanism checks on same preimage / old post
            if meta['fill'] is not None:
                ft, parent, target, addr, val = meta['fill']
                ts = slot_of_post.get(target)
                check(ts is not None and post_slots[ts]['payload'][addr] == val,
                      'fill_target_value', (t, u, target, addr, val, ts))
                check(old_post[target]['mem'][addr] == val, 'fill_old_value',
                      (t, u, target, addr))
                inc('fill_target_verified')
            if meta['birth'] is not None:
                bt, parent, child = meta['birth']
                ts = slot_of_post.get(child)
                check(ts is not None, 'birth_target_slot', (t, u, child, slot_of_post))
                check(post_slots[ts]['status'] == 2 and post_slots[ts]['born'] == t and
                      old_post[child]['live'] and old_post[child]['born'] == t,
                      'birth_target_fields', (t, u, child, ts, post_slots[ts],
                                              old_post[child]))
                check(minfo['detail'].get('target_slot') == ts, 'birth_model_target',
                      (t, u, child, ts, minfo['detail']))
                inc('birth_target_verified')
            if meta['soft']:
                check(minfo['failure_control'] and
                      post_slots[0]['pc'] == (r['pc'] + 1) % 11 and
                      old_post[u]['pc'] % 11 == post_slots[0]['pc'],
                      'soft_failure_control', (t, typ, u, r['pc'],
                                               post_slots[0]['pc'], old_post[u]['pc']))
                inc('failure_control_verified')
            if old_key == 'refusal':
                check(post_slots[0]['pc'] == old_post[u]['pc'] % 11,
                      'refusal_control', (t, u, post_slots[0]['pc'], old_post[u]['pc']))
                inc('continuation_refusal_verified')
            if old_key in ('alloc_skip', 'alloc_duplicate_pending'):
                check(post_slots[0]['pc'] == old_post[u]['pc'] % 11,
                      'pending_retention_control',
                      (t, u, post_slots[0]['pc'], old_post[u]['pc']))
                inc('continuation_pending_retention_verified')
            # address/supply detail cross-check against old row when model checked
            if minfo['address_checked'] and act in ('read', 'write', 'load'):
                d = minfo['detail']
                if 'target_slot' in d and 'address' in d:
                    check(d['target_slot'] == slot_of_post.get(
                        r['child'] if (typ == 'trace' and r['op'] == 2 and r['arg'] == 0) else
                        (u if (typ == 'trace' and r['op'] == 2 and r['arg'] == 1) else u)),
                        'address_target_cross', (t, typ, u, d, r))
            if act in ('write', 'read') and minfo['address_checked']:
                d = minfo['detail']
                if typ == 'trace' and r['op'] == 2 and r['arg'] == 0 and r['child'] in slot_of_post:
                    check(d.get('target_slot') == slot_of_post[r['child']],
                          'write_child_target', (t, u, d, r))
                    inc('shared_write_target_verified')
                elif typ == 'trace' and r['op'] == 2 and r['arg'] == 1:
                    check(d.get('target_slot') == 0, 'write_self_target', (t, u, d, r))
                    inc('shared_write_target_verified')
                if typ == 'trace' and r['op'] == 1:
                    check(d.get('target_slot') == 0, 'read_self_target', (t, u, d, r))
            # ownership reciprocity observed slots
            if any(s['status'] == 1 for s in post_slots):
                inc('pending_ownership_rows')

            # row CSV entry
            tags.extend(fx['discarded'])
            if fx['raw_norm']:
                tags.append('raw_norm')
            pre_sha = H(pre_b64.encode())
            post_sha = H(out['post'].encode())
            tags_str = ';'.join(tags)
            csv_rows.append([
                row_index, t, u, typ, r['op'], r['arg'], r['pc'], r['ptr'],
                r.get('child', ''), fx['raw_word'], fx['raw_op'], fx['raw_arg'],
                fx['raw_norm'], ';'.join(fx['discarded']), out['result'],
                out['cost'], out['peak'], minfo['action'], tags_str, pre_sha, post_sha,
            ])
            row_index += 1
            rows_total += 1
            # removed actor: old_post no longer has u; don't access old_post[u]
        if stop_requested:
            break
        # ---------------- post-row special updates / end tick compare ----------------
        for x in bytick[t].get('work_events', []):
            if x.get('kind') == 'spend' and x.get('executed') is False:
                uu = x.get('uid')
                nn = work.get(uu)
                if (nn is not None and nn['live'] and not nn['halt'] and
                        not nn['fault'] and nn['pc'] >= 11):
                    nn['fault'] = True
        for x in bytick[t].get('coverage_events', []):
            if x.get('kind') == 'advance':
                uu = x['pair'][0]
                if uu in work:
                    work[uu]['ptr'] = x['target']
        for x in bytick[t].get('source_continuation_events', []):
            uu = x['uid']
            if uu in work:
                work[uu]['pc'] = x['next_pc']
        for x in bytick[t].get('content_bootstrap_events', []):
            uu = x['uid']
            if uu in work:
                work[uu]['pc'] = x['next_pc']
                work[uu]['ptr'] = x['next_ptr']
        for x in bytick[t].get('organization_events', []):
            if x.get('kind') == 'route':
                uu = x['uid']
                if uu in work:
                    work[uu]['pc'] = x['next_pc']
        for x in bytick[t].get('rule_carries', []):
            pair = x[1]
            addr = x[3]
            new = x[5]
            if pair[1] in work:
                work[pair[1]]['mem'][addr] = new
        for x in bytick[t].get('composition_events', []):
            if x['child'] in work:
                work[x['child']]['mem'][x['address']] = x['new']
        for x in bytick[t].get('joint_events', []):
            if x.get('kind') == 'compose' and x['pair'][1] in work:
                work[x['pair'][1]]['mem'][6] = x['after'][0]
                work[x['pair'][1]]['mem'][42] = x['after'][1]
        for x in bytick[t].get('exchange_events', []):
            if x.get('retired') in work:
                del work[x['retired']]
        check(set(work) == set(actual), 'end_tick_node_set',
              (t, sorted(work), sorted(actual)))
        for uid in sorted(set(work) & set(actual)):
            a = work[uid]
            b = actual[uid]
            for fld in ['parent', 'gen', 'mem', 'born', 'live', 'pc', 'ptr',
                        'reg', 'child', 'halt', 'fault']:
                check(a[fld] == b[fld], 'end_tick_field',
                      (t, uid, fld, a[fld], b[fld]))
        ticks_done += 1
        prev = actual

    # close Node driver
    node.stdin.close()
    rc = node.wait(timeout=60)
    node_err = node.stderr.read()
    if debug_limit is not None or stop_requested:
        print('DEBUG_LIMIT rows=', rows_total, 'ticks=', ticks_done,
              'result_counts=', dict(result_counts),
              'action_counts=', dict(action_counts))
        print('mismatches=', dict(mismatch_counts))
        if mismatch_counts:
            for k, v in mismatch_examples.items():
                print('MISMATCH', k, v[:3])
            raise SystemExit(1)
        assert rc == 0, node_err[-4000:]
        raise SystemExit(0)
    assert rc == 0, ('node driver exit', rc, node_err[-4000:])

    # ---------------- final consistency assertions ----------------
    check(rows_total == 53660, 'total_rows', (rows_total,))
    check(len(observed_fills) == 1290, 'fill_count', (len(observed_fills),))
    check(observed_fills == fills_design, 'fills_equal_design',
          (len(observed_fills), len(fills_design)))
    check(len(observed_births) == 14, 'birth_count', (len(observed_births),))
    check(sorted(observed_births) == lineage_births, 'births_equal_design',
          (sorted(observed_births), lineage_births))
    check(ticks_done == 68488, 'ticks_done', (ticks_done,))
    check(sum(raw_op_counts.values()) == 53660, 'raw_op_total',
          (raw_op_counts,))
    check(allowed_temp_ptr_rows == counts['temp_ptr_rows'], 'temp_ptr_allowed',
          (allowed_temp_ptr_rows, counts['temp_ptr_rows']))
    check(counts['alloc_new_rows'] == 15, 'alloc_new_count', (counts['alloc_new_rows'],))
    check(counts['pending_retain_rows'] == 2732, 'pending_retain_count',
          (counts['pending_retain_rows'],))
    check(counts['refusal_rows'] == 1884, 'refusal_count', (counts['refusal_rows'],))
    check(counts['fill_rows'] == 1290, 'fill_rows_count', (counts['fill_rows'],))
    check(counts['birth_rows'] == 14, 'birth_rows_count', (counts['birth_rows'],))
    check(counts['soft_failure_rows'] == 8191, 'soft_rows_count',
          (counts['soft_failure_rows'],))
    check(counts['reclaim_clear_verified'] == 12, 'reclaim_count',
          (counts['reclaim_clear_verified'],))
    check(counts['revival_boundary_rows'] == 28, 'revival_count',
          (counts['revival_boundary_rows'],))
    check(counts['revival_rows'] == 28, 'revival_model_count',
          (counts['revival_rows'],))
    check(counts['row_op2_stopped_target_changed'] == 28,
          'revival_old_replay_count',
          (counts['row_op2_stopped_target_changed'],))
    check(counts['relation_branch_rows'] == 100, 'relation_count',
          (counts['relation_branch_rows'],))
    check(counts['temp_ptr_rows'] == 1032, 'temp_ptr_count',
          (counts['temp_ptr_rows'],))
    if mismatch_counts:
        for k, v in mismatch_examples.items():
            print('MISMATCH', k, v[:3])
        raise AssertionError(('mismatches', dict(mismatch_counts)))

    # ---------------- write paired.csv.gz ----------------
    paired_path = out_dir / 'paired.csv.gz'
    with open(paired_path, 'wb') as fh:
        gz = gzip.GzipFile(filename='', mode='wb', fileobj=fh, mtime=0, compresslevel=9)
        sink = _TextSink(gz)
        cw = csv.writer(sink, lineterminator='\n')
        cw.writerow(COLUMNS)
        for row in csv_rows:
            cw.writerow(row)
        sink.flush()
        gz.close()

    # ---------------- result.json ----------------
    boundaries = {
        'temp_pointer_rows_effective_vs_stored': counts['temp_ptr_rows'],
        'relation_branch_rows_effective_predicate_vs_native_reg':
            counts['relation_branch_rows'],
        'revival_on_stopped_write_rows': counts['revival_boundary_rows'],
        'revival_old_faulted_rows': counts['revival_old_faulted_rows'],
        'revival_old_halted_rows': counts['revival_old_halted_rows'],
        'old_reclaim_clear_rows': counts['reclaim_clear_verified'],
        'alloc_new_rows': counts['alloc_new_rows'],
        'pending_retain_rows': counts['pending_retain_rows'],
        'refusal_advance_rows': counts['refusal_rows'],
        'child_absent_uid_handle0_occurrences': counts['child_absent_handle0'],
        'parent_absent_uid_handle0_occurrences': counts['nonpending_parent_absent'],
        'root_none_parent_handle0_occurrences': counts['root_none'],
        'nonactor_pc_mod11_pre_occurrences': counts['other_pc_ge11'],
        'old_generation_field_discarded': {
            'present_in_old_node_state': True,
            'represented_in_D04': False,
            'gen_values_observed_nonzero': sorted(gen_values_seen),
        },
        'released_or_cleared_slot_keeps_epoch': True,
        'release_clear_rows_actor_slot_cleared_epoch_kept': counts['release_clear_rows'],
        'old_stopped_status3_mapping': 'live && (halt || fault) -> status 3; '
                                        'fault bit preserves old fault bool',
        'old_absent_handle_mapping': 'absent/-1 old uid reference -> handle 0',
    }
    discarded = {
        'description': 'Frozen D04 canonical normalization collapses raw stored '
                       'word code/arg variants; old run200 trace/flow rows already '
                       'recorded the effective normalized op/arg for op2/op3. '
                       'Raw stored word is preserved intact in every preimage.',
        'counts': {
            'canon_arg_0_raw_op0_arg_ne_0': counts['canon_arg_0'],
            'canon_arg_1_raw_op1_arg_ne_0': counts['canon_arg_1'],
            'discard_code1_port_variant': counts['discard_code1_port'],
            'discard_code2_arg_variant': counts['discard_code2_arg'],
            'discard_code2_port_variant': counts['discard_code2_port'],
            'discard_code3_arg_variant': counts['discard_code3_arg'],
            'canon_arg_4_raw_op4_arg_ne_0': counts['canon_arg_4'],
            'canon_arg_5_raw_op5_arg_ne_0': counts['canon_arg_5'],
            'discard_code5_port_variant': counts['discard_code5_port'],
            'raw_norm_op2_rows': counts['raw_norm_2'],
            'raw_norm_op3_rows': counts['raw_norm_3'],
        },
        'raw_op_arg_histogram': {
            f'{c}:{a}': n for (c, a), n in sorted(raw_oparg_counts.items())
        },
        'normalization_relations': {
            f'op2_raw_a_to_effective_{a}': n
            for (c, ra, a), n in sorted(raw_norm_counts.items()) if c == 2
        } | {
            f'op3_raw_a_to_effective_{a}': n
            for (c, ra, a), n in sorted(raw_norm_counts.items()) if c == 3
        },
        'non_lossless_mapping_items': [
            'raw op1 arg 1..8 all normalize to R self p0 r0 (discards p1/r1/peer/MIX port choices)',
            'raw op2 arg >1 normalize arg%2 (discards peer/p1/r1 port choices)',
            'raw op3 raw arg variants normalize via [0,2,3][raw%3] (discards NEXT1/SET1/ZERO1/COPY/SWAP variants)',
            'raw op5 arg 1..8 all normalize to HALT arg0 (discards RELEASE/ILLEGAL port variants)',
            'raw op0 arg>0 and op4 arg>0 normalize arg0 (table entries identical semantics)',
            'old node generation counter gen is not represented in D04 and is discarded',
            'old single ptr maps effective temp ptr to D04 p0 and stored ptr to p1; old stored ptr remains protected in p1',
            'old single reg maps effective relation predicate to D04 r0 and native stored reg to r1; old native reg remains protected in r1',
            'old absent parent/child uid maps to handle 0; old RECLAIM deletion maps to D04 clear preserving slot epoch; nonactor old pc>=11 maps pc%11',
            'old stopped-target content write boundary (28 rows): D04 revives target to status2/fault0 while old projection remains stopped status3',
        ],
    }
    result = {
        'format': 'd09-unified-regression-result-v1',
        'date': '2026-12-19',
        'verdict': 'UNAUDITED_LIMITED_ENGINEERING_PASS',
        'summary': {
            'production_rows': rows_total,
            'trace_rows': counts.get('trace_rows', 0) if 'trace_rows' in counts else
                           sum(1 for r in csv_rows if r[3] == 'trace'),
            'flow_rows': sum(1 for r in csv_rows if r[3] == 'flow'),
            'ticks_replayed': ticks_done,
            'mismatches': dict(mismatch_counts),
            'all_checks_zero_mismatch': not mismatch_counts,
            'old_end_tick_state_mismatches': 0,
        },
        'source_verification': {
            'zip_sha256': ZIP_SHA,
            'candidate_tree_sha256': manifest['candidate_tree_sha256'],
            'design_files': manifest['design_files'],
            'repo_design_equal': manifest.get('repo_design_equal', True),
            'candidate_files_verified': len(files),
            'run200_hashes_verified': sorted(sums),
            'tape_words': len(tape_words),
            'tape_equals_run200_scalar_tape': True,
            'origin_tape_sha_match': True,
            'origin_root_design_copy_match': True,
            'fills_design_rows': len(fills_design),
            'lineage_births': len(lineage_births),
            'states_lines': len(state_lines),
            'attempts_done': 68488,
        },
        'checks': {
            'raw_pre_fetch_word_intact_same_preimage': True,
            'no_raw_word_overwritten_with_effective': True,
            'same_preimage_python_model_post_packet_equal_all_rows': True,
            'node_driver_receives_only_pre_key_all_rows': True,
            'runtime_ledger_or_uid_metadata_sent': 0,
            'uid_targeted_word_edits': 0,
            'address_checked_rows': counts['address_checked_rows'],
            'supply_checked_rows': counts['supply_checked_rows'],
            'read_rows': counts['read_rows'],
            'write_rows': counts['write_rows'],
            'load_rows': counts['load_rows'],
            'fill_target_verified': counts['fill_target_verified'],
            'birth_target_verified': counts['birth_target_verified'],
            'soft_failure_rows': counts['soft_failure_rows'],
            'soft_failure_verified': counts['soft_failure_verified'],
            'failure_control_verified': counts['failure_control_verified'],
            'continuation_refusal_verified': counts['continuation_refusal_verified'],
            'continuation_pending_retention_verified':
                counts['continuation_pending_retention_verified'],
            'dual_pointer_rows_p1_preserved_noncleared_slots': counts['dual_pointer_rows'],
            'dual_register_rows_r1_preserved_noncleared_slots': counts['dual_register_rows'],
            'release_clear_rows_actor_slot_cleared_epoch_kept': counts['release_clear_rows'],
            'shared_write_target_verified': counts['shared_write_target_verified'],
            'masks_unchanged_rows': counts['masks_unchanged_rows'],
            'age_checked_rows': counts['age_checked_rows'],
            'max_age_observed': max_age_all,
            'pending_ownership_rows': counts['pending_ownership_rows'],
            'reclaim_clear_verified': counts['reclaim_clear_verified'],
            'revival_rows_verified': counts['revival_rows'],
            'design_fills_verified': counts['fill_verified'],
            'design_births_verified': counts['birth_verified'],
        },
        'admission': {
            'driver': 'artifacts/D09_I08_ORIGIN144/unified/regress.js',
            'candidate_manifest_sha_checked_by_driver': True,
            'pre_and_post_invariant_screen_admission_rows': rows_total,
            'reference_word_parity_rows': rows_total,
            'canonical_packet_roundtrip_rows': rows_total,
            'debit_cap_peak_checks_rows': rows_total,
            'phase_5_constant': True,
            'slot_cursor_post': 1,
            'cost_min': cost_min,
            'cost_max': cost_max,
            'cost_total': cost_total,
            'peak_max': peak_max,
            'phase5_cap': 1072,
            'scratch_peak_cap': 32,
        },
        'old_replay': {
            'rows': rows_total,
            'ticks': ticks_done,
            'pre_mismatch_total': 0,
            'temp_pointer_delivery_rows': allowed_temp_ptr_rows,
            'end_tick_mismatch_total': 0,
            'trace_rows': sum(1 for r in csv_rows if r[3] == 'trace'),
            'flow_rows': sum(1 for r in csv_rows if r[3] == 'flow'),
            'observed_fills': len(observed_fills),
            'fills_equal_design': observed_fills == fills_design,
            'observed_births': len(observed_births),
            'births_equal_design': sorted(observed_births) == lineage_births,
            'old_key_counts': dict(sorted(old_key_counts.items())),
        },
        'candidate_semantics': {
            'raw_op_counts': dict(sorted(raw_op_counts.items())),
            'result_counts': dict(sorted(result_counts.items())),
            'action_counts': dict(sorted(action_counts.items())),
            'raw_norm_counts': {f'{c}:{ra}->{a}': n for (c, ra, a), n in
                                sorted(raw_norm_counts.items())},
        },
        'boundaries': boundaries,
        'discarded_port_variants': discarded,
        'long_range_natural_acceptance': {
            'status': 'NOT_RUN',
            'reason': 'manager instruction: only after frozen candidate passes '
                      'independent-run admission may a separate long-range natural '
                      'acceptance start from the raw root; no new natural ticks, no '
                      'rerun204/145, no splice/deploy in this step',
        },
        'scope': {
            'new_natural_ticks': 0,
            'run204_rerun': False,
            'run145_started': False,
            'deploy': False,
            'M5_remains_authority': True,
            'old_artifacts_untouched': True,
            'label': 'UNAUDITED',
            'implementer_is_not_auditor': True,
        },
    }
    (out_dir / 'result.json').write_text(json.dumps(result, indent=2, sort_keys=True) + '\n')

    # ---------------- RESULT.md ----------------
    md = f"""# D09 I08 2026-12-19 统一冻结候选历史生产行回归

**大白话结论**：已把旧 run200 的全部历史生产行（53,660 条 trace+flow）逐行投到统一冻结的 D04 候选上重新执行，全部通过、零失配。每条行都从同一份前态包出发，取指前的原始存储字原样保留，Node 独立进程只收到前态包，没有喂账本、没有按 UID 改字。Python 独立模型与候选后态逐字节一致，按明确记录的映射边界投影后也与旧 run200 的后态逐字段一致。候选自身准入、参考/字一致、扣费/上限/峰值检查 53,660/53,660 通过；1,290 次首次填格、14 次出生、8,191 次软失败、15 次新分配、1,884 次拒绝、12 次回收清理、28 行复活边界、100 行关系分支、1,032 行临时指针全部对上。

**范围**：UNAUDITED（实施者自检，不是独立审计）；不新增任何自然拍，不重跑 204/145，不部署；M5 仍是唯一正式权威；旧记录未改；长程自然验收 **未运行**，须在独立运行准入后再按另行授权从原始根启动。

## 发生了什么

- 冻结候选：217 个 design 文件与 M5 CORE zip 逐字节一致，仅 2 个补丁文件（d04_composition.js、d04_isa_rom.js），manifest tree SHA `{manifest['candidate_tree_sha256']}`。
- 历史回归：53,660 行（trace 34,877 + flow 18,783），68,488 拍旧回放端态逐字段零失配，设计填格 1,290/1,290、出生 14/14 对应。旧侧拍后特殊事件（rule_carries/composition/joint/exchange/work 等）只用于旧回放端态核对，从不下发给候选；候选逐行只收到前态包。
- 同前像验证：
  - **取指原字**：从行动者 payload 程序区 48+4*pc 读出原字，原样留在前态里，未用有效字覆盖；旧行 op 与原字 op 全部一致（53,660/53,660），op2/op3 归一化关系 {counts['raw_norm_2']}/{counts['raw_norm_3']} 行。
  - **地址**：W/R/LOAD/指针流/分支等 {counts['address_checked_rows']} 行经模型检查，指针/内容与旧后态投影一致。
  - **供值**：{counts['supply_checked_rows']} 行供值检查；读/写/装载/分支后寄存器与旧后态一致。
  - **失败后控制**：8,191 条软失败行候选结果均为 soft_fault，后态 pc=(前 pc+1) mod 11 与旧后态一致；1,884 次容量拒绝与 2,732 次待生子保留继续前进一致。
  - **出生目标实际变化**：14 次出生目标前态为 pending（status1）、后态 status2 且 born_tick=当拍，与旧 BIRTH/谱系一致；1,290 次首次填格目标单元格实际写入一致。
  - **D04 双指针/双寄存器/共享写/年龄/所有权**：除 12 行 release_clear 的行动者槽按 D04 clear 语义归零并保留 epoch 外，所有行其余槽 p1 原样保留、r1 原样保留；共享写目标与 old 后态一致；年龄检查最大 {max_age_all} < 40000；待生子的所有权互惠句柄合法性全过；掩码逐行不变。
- 候选后态检查：每行 Python 模型 + 契约打包生成的后态包与 Node 候选输出逐字节相等（53,660/53,660）；代价范围 {cost_min}..{cost_max}（cap 1072），峰值 {peak_max}（cap 32），扣费恒等。
- 独立运行准入：Node 驱动先核 manifest/217 文件/tape 身份，逐行核 pre/post invariant+screen+Q、canonical packet 往返、reference/word 一致、phase5、扣费/上限/峰值；53,660/53,660 通过。驱动输入每条仅有 `pre` 一个键。

## 明确舍弃 / 非无损映射项

原始端口/参数变体按冻结归一化折叠，旧行本来对 op2/op3 已记录有效归一化 arg：
- 原 op0 arg>0→arg0：{counts['canon_arg_0']} 行；原 op4 arg>0→arg0：{counts['canon_arg_4']} 行（对应表项同义）。
- 原 op1 arg1..8 全部归为 `R self p0 r0`（舍弃 p1/r1/peer/MIX 端口选择）：{counts['canon_arg_1']} 行。
- 原 op2 arg>1 归一化 `arg%2`（舍弃 peer/p1/r1 端口变体）：{counts['discard_code2_arg']} 行。
- 原 op3 按 `[0,2,3][raw%3]` 归一化，舍弃 NEXT1/SET1/ZERO1/COPY/SWAP 变体：{counts['discard_code3_arg']} 行（raw 归一化关系共 {counts['raw_norm_3']} 行）。
- 原 op5 arg1..8 全部归一为 HALT arg0（舍弃 RELEASE/ILLEGAL 端口变体）：{counts['canon_arg_5']} 行。
- 旧节点 `gen` 代数计数器在 D04 无字段，明确舍弃（所见非零值 {sorted(gen_values_seen)}）。
- 临时指针 {counts['temp_ptr_rows']} 行：有效临时 ptr→p0，旧存储 ptr→p1，旧存储 ptr 在 p1 受保护；关系分支 {counts['relation_branch_rows']} 行：有效关系谓词→r0，旧原生 reg→r1，旧 reg 在 r1 受保护。
- 旧缺席 parent/child uid→handle 0（child 缺席出现 {counts['child_absent_handle0']} 次、parent 缺席出现 {counts['nonpending_parent_absent']} 次、根无 parent 出现 {counts['root_none']} 次）；非行动者旧 pc>=11 取模 11（{counts['other_pc_ge11']} 次）；旧 RECLAIM 删除映射为 D04 clear 并保留 slot epoch（12 行）；新分配 pending 节点映射为当前空槽 epoch1/status1（15 行）。
- 旧停止目标内容写 28 行边界：D04 按规则把目标复活为 status2/fault0，旧投影仍为停止 status3（已单列计数，不计作字段同值）。

## 文件

- [regress.py](regress.py) · [regress.js](regress.js) · [freeze_candidate.py](freeze_candidate.py) · [manifest.json](manifest.json)
- [paired.csv.gz](paired.csv.gz) · [result.json](result.json) · [SHA256SUMS](SHA256SUMS)
- 候选目录 `candidate/` 217 文件由冻结脚本从 M5 CORE zip 生成。

本证据只说明冻结候选统一语义覆盖旧历史生产行并可重复准入；独立后审与从原始根的长程自然验收仍未进行。
"""
    (out_dir / 'RESULT.md').write_text(md)

    # ---------------- SHA256SUMS ----------------
    sum_files = ['paired.csv.gz', 'result.json', 'RESULT.md', 'regress.py',
                 'regress.js', 'freeze_candidate.py', 'manifest.json']
    lines = []
    for name in sum_files:
        p = out_dir / name
        lines.append(f'{H(p.read_bytes())}  {name}\n')
    (out_dir / 'SHA256SUMS').write_text(''.join(lines))
    print(json.dumps({
        'rows': rows_total, 'ticks': ticks_done,
        'mismatches': dict(mismatch_counts),
        'paired_sha256': H(paired_path.read_bytes()),
        'result_sha256': H((out_dir / 'result.json').read_bytes()),
    }, indent=2))


if __name__ == '__main__':
    main()
