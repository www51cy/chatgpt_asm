# ASM E3-D6-C2-E — distinct mechanism formation through recursive material reuse

## Scientific ruling

**Finite causal formation and execution of a third, different instruction type is demonstrated.** The exhaustive alternate-path search finds a strict matched-intervention family in which A forms B=`WRITE 0` (code 13); B changes rule material R0; a later `APPLY 0` reads that changed R0; the reader's output is written into the program and changes the target instruction from code 13 to code 10 (`STORE 1`); C is actually invoked and changes data material X1.

This corrects the narrower C2-D conclusion that C always had B's opcode. C2-D selected one shortest/first BFS route to a reader and a subsequent control writer. It did not enumerate all reachable reader/control-writer alternatives. In the alternate routes audited here, the second control write is a genuine code-changing write, and C is a different instruction type.

## Exact witness

Initial state:
- Rule material R = `(1,1)`.
- Data material X = `(1,0)`.
- Accumulator = `0`.
- Program = `(16,18,15)`, PC = 0.

Instruction sequence:
1. **A — `APPLY 1` (code 16):** with R1=1, accumulator changes `0 -> 1`.
2. **A→B control write (code 18):** writes the A output into word 0, changing `16 -> 13`. B is now `WRITE 0`.
3. **B — `WRITE 0` (code 13):** changes R0 `1 -> 2`.
4. **Reader — `APPLY 0` (code 15):** consumes the B-modified R0=2; accumulator changes `1 -> 0`.
5. **B-material→C control write (code 18):** writes the reader output into word 0, changing `13 -> 10`. C is now `STORE 1`.
6. **C — `STORE 1` (code 10):** executes and changes X1 `0 -> 2`.

Thus:
`APPLY 1 output -> form WRITE 0 -> WRITE 0 changes R0 -> APPLY 0 reads changed R0 -> control write forms STORE 1 -> STORE 1 changes X1`.

## Matched causal interventions

Six arms use the exact same supply schedule:
- Actual.
- A-output ablation: replace A with same-cost `ADD 0`.
- B material-effect ablation: replace B with same-cost `ADD 0`.
- B material-destination redirect: replace B with same-cost `WRITE 1`.
- A→B control-write destination redirect.
- B→C control-write destination redirect.

The strict-positive family requires all of the following:
- A ablation changes the B code.
- B ablation leaves the B target material unchanged and changes the C code.
- Redirecting B's material destination changes the C code.
- Both control-write destination placebos prevent the intended target code from forming.
- B and C each actually change material.
- Every arm has identical resource bills and PC/energy trajectories.

Results:
- 4,968 different-opcode C candidate path rows were found after requiring a real second control-word change and actual C invocation/material effect.
- 2,484 rows pass all matched causal controls.
- These are path/resource combinations, not independent machines.
- 864 distinct structural state-path configurations.
- 8 unique source states, 6 reader states, and 12 control-writer states.
- Every strict-positive chain has B code 13 and C code 10.

The independent integer-reference audit replayed all six arms for all 2,484 rows: 198,720 transition checks, all matching.

## Long-term closure boundary

All 2,484 strict-positive paths remain inside SCC 139, a 483-state strongly connected component. This is a stronger result than the selected C2-D path family, whose C invocations left the source SCC.

However, SCC 139 is **not terminal**:
- 36 outgoing edges leave it.
- It cannot reach any of the 25 terminal productive SCCs in the inherited graph.
- No C2-E post-state reaches a terminal productive SCC.

Therefore this is finite recursive functional diversification inside a nonterminal recurrent component, not sustained operation in an all-supply closed productive organization.

## Rebuilt search scope

- Frozen upstream archive: `ASM_E3_D6_C2_D_CEG2_recursive_reuse_complete_v1.zip`.
- Upstream SHA256 is fixed in `run.py` and `UPSTREAM_SHA256.txt`.
- Full inherited graph: 4,354 states, 39,186 supply-labelled edges, 141 SCCs, 25 terminal productive SCCs.
- Search begins from all 207 A→B candidate rows retained by C2-D and expands every reachable state in which the B-modified material persists, every matching `READ/APPLY` reader, and every reachable control-write destination that preserves the reader output.
- A second control write is counted as C formation only if it actually changes the target program word. No-op writes are excluded.
- C must be a primitive instruction, have an opcode different from B, be invoked, and change rule or data material.

## Reproduction

From this directory:
```bash
python run.py
python audit.py
```

`run.py` reconstructs the alternate-path search and six matched arms. `audit.py` independently replays the saved six-arm ledger using the integer reference transition and rebuilds SCC/terminal reachability.

No ISA, memory, instruction cost, transition rule, or supply rule was modified.
