'use strict'
// F4-4 remediation: untrusted checkpoint input contract tests for the frozen
// resident_history/machine.js restore() surface.  Synthetic 2079-byte
// checkpoint on a legal fixture state; zero natural ticks.
const path = require('path'), crypto = require('crypto'), assert = require('node:assert/strict')
const ROOT = path.resolve(process.env.F4_ROOT || path.resolve(__dirname, '../..'))
const PRIMARY = path.join(ROOT, 'artifacts', 'D09_I08_ORIGIN144')
if (!process.env.M5_DESIGN) process.env.M5_DESIGN = path.join(ROOT, 'design')
const M = require(path.join(PRIMARY, 'resident_history', 'machine.js'))
const { D, R, step, checkpoint, restore, engine } = M
const { encode } = require(path.join(PRIMARY, 'unified', 'candidate', 'd04_aligned.js'))
const { B, N, G, ss, sg, put, cell, handle } = D
const H = x => crypto.createHash('sha256').update(x).digest('hex')
const c = { C: 3, t: R.tape(Array(40002).fill(0x110000)) }
function set(a, i, k, v) { a.write(cell(i, k), 2, BigInt(v)) }
function ins(a, i, pc, n) { for (let k = 0; k < 4; k++) set(a, i, 48 + 4 * pc + k, Math.floor(n / 3 ** (3 - k)) % 3) }
function seed(i, j) {
  const a = encode(new D.Words(B + N * 3))
  for (let k = 0; k < 3; k++) {
    D.free(a, k, 0xffffffff); ss(a, k, 'status', k === j ? 1 : 2); ss(a, k, 'born_tick', 0)
    for (let l = 0; l < 92; l++) set(a, k, l, 0)
  }
  ss(a, i, 'child', handle(j, 0xffffffff)); ss(a, j, 'parent', handle(i, 0xffffffff))
  ss(a, i, 'p0', 51); ss(a, i, 'p1', 64); ss(a, i, 'r0', 1); ss(a, i, 'r1', 2)
  set(a, j, 51, 3); set(a, j, 64, 3); set(a, i, 14, 3 - i - j)
  sg(a, 'phase', 5); sg(a, 'slot_cursor', i); sg(a, 'tick_cursor', 0)
  sg(a, 'input_scalar', 0x110000); sg(a, 'work_remaining', 40000)
  put(a, ...G.occupied_at_start_mask, 7n); put(a, ...G.active_mask, BigInt(7 ^ (1 << j)))
  const h = M.fresh(a); h[i][4] = 51; h[i][14] = 1; h[i][73] = 5
  return { a, h }
}
function rejects(fn, why) {
  try { fn() } catch (e) { return { rejected: true, exception: e.constructor ? e.constructor.name : 'Error', why } }
  throw new Error('accepted unexpected input: ' + why)
}
const s = seed(0, 1)
const cp = checkpoint(s, c)
const bytes = cp.bytes, digest = cp.digest
assert.equal(bytes.length, 2079)
assert.equal(H(bytes), digest)
assert.equal(bytes.subarray(0, 64).toString('hex'), engine + c.t.sha)
const back = restore(bytes, digest, c)
assert.equal(checkpoint(back, c).digest, digest)
assert.equal(back.a.tick, s.a.tick)
const result = {
  scope: 'synthetic fixture checkpoint only; zero natural ticks',
  engineHeader: { bytes: 2079, headerBytes: 64, historyBytes: 3 * 512, stateBytes: 479,
    engine: engine, tapeSha: c.t.sha },
  legalRoundtrip: { ok: true, digest: digest, length: bytes.length },
  truncation: { tested: 0, rejected: 0 },
  singleByteFlip: { tested: 0, rejected: 0 },
  identity: {},
  maliciousStructure: {},
  malformedState: {},
  semanticMutation: {},
  contract: {}
}
for (let n = 0; n < 2079; n++) {
  result.truncation.tested++
  rejects(() => restore(bytes.subarray(0, n), digest, c), 'truncation-' + n)
  result.truncation.rejected++
}
for (let pos = 0; pos < 2079; pos++) {
  const m = Buffer.from(bytes); m[pos] ^= 1
  result.singleByteFlip.tested++
  rejects(() => restore(m, digest, c), 'flip-' + pos)
  result.singleByteFlip.rejected++
}
// Header identity mismatch even when attacker recomputes the digest.
{
  const m = Buffer.from(bytes); m[0] ^= 1
  result.identity.headerByteWithRecomputedDigest = rejects(
    () => restore(m, H(m), c), 'header-byte-recomputed-digest')
  const c2 = { C: 3, t: R.tape(Array(40003).fill(0x110000)) }
  result.identity.crossTapeWithRecomputedDigest = rejects(
    () => restore(Buffer.from(bytes), digest, c2), 'cross-tape-header')
  const other = seed(1, 2), ocp = checkpoint(other, c)
  result.identity.crossRunDigestMismatch = rejects(
    () => restore(bytes, ocp.digest, c), 'cross-run-digest')
  result.identity.runIdentityBinding = {
    restoreHasRunArgument: false,
    boundDirectlyByHeader: ['engine', 'tape.sha'],
    conclusion: 'run identity is not encoded in checkpoint bytes; acceptance requires trusted digest provenance (manifest/ledger/journal chain), not untrusted bytes or same untrusted channel',
  }
}
// Structurally invalid history mutations where the attacker recomputes expected digest.
const H0 = 543
const structureCases = [
  ['history0_reserved_470', () => { const m = Buffer.from(bytes); m[H0 + 470] = 1; return m }],
  ['history0_reserved_last', () => { const m = Buffer.from(bytes); m[H0 + 511] = 1; return m }],
  ['history0_stride_ge_92', () => { const m = Buffer.from(bytes); m[H0 + 4] = 200; return m }],
  ['history0_status_out_of_set', () => { const m = Buffer.from(bytes); m[H0 + 5] = 9; return m }],
  ['history0_epoch_mismatch', () => { const m = Buffer.from(bytes); m[H0] = 1; return m }],
  ['history1_reserved_470', () => { const m = Buffer.from(bytes); m[H0 + 512 + 470] = 1; return m }],
]
for (const [name, mk] of structureCases) {
  const m = mk()
  result.maliciousStructure[name] = rejects(() => restore(m, H(m), c), name)
}
// Malformed state payload: zero the packed state region, recompute digest.
{
  const m = Buffer.from(bytes); m.fill(0, 64, 543)
  result.malformedState.zeroedStateWithRecomputedDigest = rejects(
    () => restore(m, H(m), c), 'zeroed-state-recomputed-digest')
  const trunc = Buffer.concat([bytes.subarray(0, 300), bytes.subarray(543)])
  result.malformedState.stateRegionShortened = rejects(
    () => restore(trunc, H(trunc), c), 'state-region-shortened')
}
// Demonstration that restore authenticates against caller expected digest and
// bounds-check structure, but has no complete semantic legality proof for an
// arbitrary history/state pair; a structurally legal mutation with an attacker
// recomputed digest is accepted, so expected must be externally trusted.
{
  const m = Buffer.from(bytes); m[H0 + 6] = 1
  let accepted = false, restored = null
  try {
    restored = restore(m, H(m), c)
    accepted = true
  } catch (e) { accepted = false }
  result.semanticMutation = {
    field: 'history[0][6]', from: 0, to: 1,
    attackerRecomputedDigest: H(m), accepted: accepted,
    implication: 'restore does not establish full untrusted-history semantic legality; the expected digest is a trusted precondition from an externally accepted record (ledger/manifest/journal), never derived from untrusted bytes over the same untrusted channel',
  }
  result.contract = {
    trustedDigestPrecondition: 'restore(bytes, expected, ctx) requires expected = SHA256(bytes) to come from an authority-accepted trusted record (ledger checkpoint/anchor/manifest/journal chain); untrusted bytes or untrusted storage cannot supply expected',
    lengthCheck: 'exactly 2079 bytes; all 2079 truncation lengths rejected',
    digestCheck: 'SHA256(bytes) must equal caller expected; all 2079 single-byte flips rejected',
    identityCheck: 'header must equal engine||tape.sha; cross-tape and header mutation rejected even with recomputed digest',
    structuralCheck: 'state unpack + invariant + per-slot history field/reserved/epoch/pending checks reject listed malicious mutations with recomputed digest',
    runIdentity: 'run identity is not encoded in checkpoint bytes; cross-run replay protection requires trusted digest provenance in the accepting ledger/manifest',
    openBoundary: 'acceptance of structurally legal but semantically altered history under a trusted-but-malicious digest is not closed by restore alone (trusted input assumption)',
    naturalUnits: 0,
  }
}
result.naturalUnits = 0
console.log(JSON.stringify(result, null, 2))
