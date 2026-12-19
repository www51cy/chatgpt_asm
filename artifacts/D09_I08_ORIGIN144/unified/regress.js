'use strict'
// Independent admission driver for the frozen unified candidate.
// Reads only canonical pre-state packets from stdin (one JSON object per line:
// {"pre": base64}).  No historical trace, event, ledger, UID, or effective-word
// data is accepted here.  Every step must pass the frozen candidate's own
// canonical codec, Q/screen/invariant admission, reference/word parity,
// debit identity, cap and peak checks.
const fs = require('node:fs')
const A = require('node:assert/strict')
const zlib = require('node:zlib')
const crypto = require('node:crypto')
const readline = require('node:readline')

const here = __dirname
const cand = here + '/candidate/'
const manifest = JSON.parse(fs.readFileSync(here + '/manifest.json', 'utf8'))
const H = b => crypto.createHash('sha256').update(b).digest('hex')

// The candidate tree is pinned by the frozen manifest.
for (const [name, sha] of Object.entries(manifest.candidate_files_sha256)) {
  A.equal(H(fs.readFileSync(cand + name)), sha, 'candidate file sha ' + name)
}
A.equal(manifest.design_files, Object.keys(manifest.candidate_files_sha256).length)

const tapeGz = fs.readFileSync(cand + 'd04_origin_tape.le21.gz')
A.equal(H(tapeGz), manifest.candidate_files_sha256['d04_origin_tape.le21.gz'])
const tape = zlib.gunzipSync(tapeGz)
const origin = require(cand + 'd04_origin_root.json')
A.equal(H(tape), origin.identity.tape21LE)

const ctx = { C: 3, t: { at: t => BigInt(tape.readUIntLE(Number(t) * 3, 3)) } }
const { commit } = require(cand + 'd04_word')
const { project } = require(cand + 'd04_composition')
const { invariant } = require(cand + 'd04_word_guard')
const { pack, unpack } = require(cand + 'd04_resume')
const { decode } = require(cand + 'd04_aligned')
const { gf, sg } = require(cand + 'd04_composition')

function stepPre(pre) {
  const x = unpack(pre, 3)
  A.equal(invariant(x, ctx), 5, 'pre invariant/screen admission')
  const prePack = pack(x)
  A.equal(prePack, pre, 'canonical pre packet')
  const before = gf(x, 'work_remaining')
  const { a, result } = project(decode(x))
  const { cost, peak } = commit(x)
  A.equal(invariant(x, ctx), 5, 'post invariant/screen admission')
  A.equal(gf(x, 'phase'), 5n, 'phase stays in ISA')
  A.equal(gf(x, 'tick_cursor'), gf(unpack(pre, 3), 'tick_cursor'), 'tick unchanged')
  A(cost > 0 && cost <= 1072, 'phase5 cap')
  A(peak > 0 && peak <= 32, 'scratch peak')
  A.equal(before - gf(x, 'work_remaining'), BigInt(cost), 'debit identity')
  sg(a, 'work_remaining', gf(x, 'work_remaining'))
  A.deepEqual(a.w, decode(x).w, 'reference/word parity')
  return { result, cost, peak, post: pack(x) }
}

const rl = readline.createInterface({ input: process.stdin, crlfDelay: Infinity })
rl.on('line', line => {
  if (!line.trim()) return
  const msg = JSON.parse(line)
  A.deepEqual(Object.keys(msg).sort(), ['pre'], 'input carries only pre state')
  const out = stepPre(msg.pre)
  process.stdout.write(JSON.stringify(out) + '\n')
})
rl.on('close', () => {})
