'use strict'
// F4-5 remediation: explicit equivalence/difference test for the port-marker
// fallback (both marker program words 0022 and op in {1,2,3,5} selects the
// classic M5 port core; otherwise the unified candidate core is selected).
// Recomputes the full 21384-case synthetic grid from primary ports/seed
// construction and compares selected behavior against the unified candidate.
// Zero natural ticks.
const path = require('path'), crypto = require('crypto'), assert = require('node:assert/strict')
const ROOT = path.resolve(process.env.F4_ROOT || path.resolve(__dirname, '../..'))
const PRIMARY = path.join(ROOT, 'artifacts', 'D09_I08_ORIGIN144')
if (!process.env.M5_DESIGN) process.env.M5_DESIGN = path.join(ROOT, 'design')
const M = require(path.join(PRIMARY, 'resident_history', 'machine.js'))
const { D, R, step, checkpoint, fresh } = M
const baseDir = path.join(PRIMARY, 'unified', 'candidate')
const classicDir = path.resolve(process.env.M5_DESIGN)
const baseRes = require(path.join(baseDir, 'd04_resume.js'))
const baseWord = require(path.join(baseDir, 'd04_word.js'))
const classRes = require(path.join(classicDir, 'd04_resume.js'))
const classWord = require(path.join(classicDir, 'd04_word.js'))
const { encode } = require(path.join(baseDir, 'd04_aligned.js'))
const { B, N, G, ss, sg, put, cell, handle } = D
const H = x => crypto.createHash('sha256').update(x).digest('hex')
const ser = o => JSON.stringify(o, (k, v) => typeof v === 'bigint' ? v.toString() : v)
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
  const h = fresh(a); h[i][4] = 51; h[i][14] = 1; h[i][73] = 5
  return { a, h }
}
const FALLBACK_OPS = new Set([1, 2, 3, 5])
const grid = { pairs: 0, pcs: 11, masks: 4, words: 81, total: 0, marked: 0, regular: 0 }
const selection = { matched: 0, selectedCoreMatchesClassic: 0, candidateCoreMatchesUnmarked: 0, unmarkedMatchesCandidate: 0 }
const sel = {
  marked: 0, postEqual: 0, postDiff: 0, coreReceiptEqual: 0, coreReceiptDiff: 0,
  byOp: {}, diffExamples: [], equalExamples: [], triggerOpArgs: {},
}
const all = { postEqual: 0, postDiff: 0, receiptDiff: 0 }
function addOp(op) {
  const k = String(op)
  if (!sel.byOp[k]) sel.byOp[k] = { cases: 0, postEqual: 0, postDiff: 0, receiptEqual: 0, receiptDiff: 0, diffN: [] }
  return sel.byOp[k]
}
for (let i = 0; i < 3; i++) for (let j = 0; j < 3; j++) if (i !== j) {
  grid.pairs++
  for (let pc = 0; pc < 11; pc++) for (let mask = 0; mask < 4; mask++) for (let n = 0; n < 81; n++) {
    grid.total++
    const s = seed(i, j); ss(s.a, i, 'pc', pc); ins(s.a, i, pc, n)
    ins(s.a, i, (pc + 9) % 11, (mask & 1) ? 8 : 0)
    ins(s.a, i, (pc + 10) % 11, (mask & 2) ? 8 : 0)
    let pre = null, post = null
    const out = step(s, c, o => { pre = o.pre; post = o.post })
    const op = Math.floor(n / 9), arg = n % 9
    const expectedExt = mask === 3 && FALLBACK_OPS.has(op)
    const ext = Boolean(out.q && out.q.ext)
    if (ext !== expectedExt) throw new Error(`selection mismatch i=${i} j=${j} pc=${pc} mask=${mask} n=${n}`)
    selection.matched++
    if (expectedExt) grid.marked++; else grid.regular++
    const tick = D.gf(baseRes.unpack(pre, 3), 'tick_cursor')
    const extObj = { word: c.t.at(tick), length: c.t.length }
    const aCand = baseRes.unpack(pre, 3)
    const receiptCand = baseWord.commit(aCand, extObj)
    const postCand = R.pack(aCand)
    // Mirror machine.js classic wrapper: classic commit mutates its own
    // unpacked Aligned; its w is copied back into the candidate Aligned before packing.
    const wireClass = baseRes.unpack(pre, 3)
    const aClass = classRes.unpack(pre, 3)
    const receiptClass = classWord.commit(aClass, extObj)
    wireClass.w = aClass.w.slice()
    const postClass = R.pack(wireClass)
    const selectedPost = ext ? postClass : postCand
    const selectedReceipt = ext ? receiptClass : receiptCand
    if (post !== selectedPost) throw new Error(`machine post differs from selected core at i=${i} j=${j} pc=${pc} mask=${mask} n=${n} ext=${ext}`)
    if (ext) {
      if (post === postClass) selection.selectedCoreMatchesClassic++; else throw new Error('classic core mismatch')
    } else {
      if (post === postCand) selection.candidateCoreMatchesUnmarked++; else throw new Error('candidate core mismatch')
    }
    const strippedReceipt = { ...out.receipt }; delete strippedReceipt.fee
    if (ser(strippedReceipt) !== ser(selectedReceipt)) throw new Error(`machine receipt differs from selected core at n=${n}`)
    const postEqual = postCand === postClass
    const keys = new Set([...Object.keys(receiptCand), ...Object.keys(receiptClass)])
    const rdiff = [...keys].filter(k => ser(receiptCand[k]) !== ser(receiptClass[k])).sort()
    if (postEqual) all.postEqual++; else all.postDiff++
    if (rdiff.length) all.receiptDiff++
    if (expectedExt) {
      const b = addOp(op)
      sel.marked++; b.cases++
      if (postEqual) { sel.postEqual++; b.postEqual++ } else {
        sel.postDiff++; b.postDiff++
        if (!b.diffN.includes(n)) b.diffN.push(n)
        if (sel.diffExamples.length < 12) sel.diffExamples.push({
          i, j, pc, mask, n, op, arg, postEqual: false, receiptDiffKeys: rdiff,
          selectedCore: 'classic', candidatePostSha: H(Buffer.from(postCand, 'base64')), classicPostSha: H(Buffer.from(postClass, 'base64')),
        })
      }
      if (rdiff.length) { sel.coreReceiptDiff++; b.receiptDiff++ } else { sel.coreReceiptEqual++; b.receiptEqual++ }
      if (sel.equalExamples.length < 8 && postEqual && !rdiff.length) sel.equalExamples.push({ i, j, pc, mask, n, op, arg })
    } else {
      selection.unmarkedMatchesCandidate++
    }
  }
}
const triggerOpArgs = {}
for (const [k, v] of Object.entries(sel.byOp)) {
  triggerOpArgs[k] = {
    rawArgs: Array.from({ length: 9 }, (_, i) => i),
    cases: v.cases, postEqual: v.postEqual, postDiff: v.postDiff,
    receiptEqual: v.receiptEqual, receiptDiff: v.receiptDiff,
    diffRawN: v.diffN.sort((a, b) => a - b),
  }
}
delete sel.byOp
const result = {
  scope: 'synthetic port-marker grid only; zero natural ticks',
  selectionRule: {
    trigger: 'both marker words at (pc+9)%11 and (pc+10)%11 equal 0022 (each 8) AND op in {1,2,3,5}',
    selectedCoreWhenTriggered: 'classic M5 design (M5_DESIGN/d04_word.js) on unpacked pre-state',
    selectedCoreOtherwise: 'unified candidate (unified/candidate/d04_word.js)',
  },
  grid,
  selection,
  selectedMarked: {
    marked: sel.marked,
    postEqual: sel.postEqual,
    postDiff: sel.postDiff,
    coreReceiptEqual: sel.coreReceiptEqual,
    coreReceiptDiff: sel.coreReceiptDiff,
    byOp: triggerOpArgs,
    diffExamples: sel.diffExamples,
    equalExamples: sel.equalExamples,
  },
  allCasesCoreDifference: all,
  historicalSample: {
    documentedInPrimaryResult: 'primary resident_history/RESULT.md states the historical sample never triggered the marker',
    triggerCountInSyntheticGridOnly: grid.marked,
  },
  acceptanceDecision: {
    id: 'F4-PORT-FALLBACK-BOUNDED-ACCEPTANCE',
    status: 'RECORDED_BY_IMPLEMENTER_FOR_D_REVIEW',
    decision: 'Accept the marker-triggered fallback as an explicitly bounded, behavior-changing compatibility island, not as full D04 port compatibility or semantic equivalence: record the exact 2376/2376 marked-case difference table (all marked post/receipt states differ from the unified candidate), keep the marker rule unchanged, and require future natural runs to count marker triggers and report trigger-dependent scientific effects separately; no long-range multi-port production contribution is claimed.',
    equivalence: 'No marked trigger case is post/receipt equal to the unified candidate (0/2376 equal, 2376/2376 differ); unmarked 19008/19008 select and match the unified candidate; differences are exactly enumerated in selectedMarked/byOp; this is not an equivalence claim.',
    evidenceStatus: 'UNAUDITED pending D re-review',
  },
  naturalUnits: 0,
}
console.log(JSON.stringify(result, null, 2))
