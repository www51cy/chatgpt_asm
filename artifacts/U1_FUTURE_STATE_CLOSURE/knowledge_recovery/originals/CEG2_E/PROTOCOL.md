# E3-D6-C2-E protocol — distinct recursive mechanism formation

## Frozen basis
CEG2-v1, CEG1-v1 and EGC1 remain unchanged. The exact C2-D package is included as the direct upstream dependency. No instruction, memory, cost, transition, or supply rule is added or modified.

## Question
Can B's material effect be read by a later operation, and can that reader's output cause a real control-word change that forms a different instruction type C, which is then invoked and changes material?

## Search
Start from all 207 A→B candidate rows retained by C2-D. For each:
1. Invoke B under full supply and require B to change its target rule cell.
2. Explore all graph-reachable states while that changed cell remains unchanged.
3. Find every reachable `READ j` or `APPLY j` that reads that exact cell; invoke the reader.
4. Preserve its accumulator output while exploring all reachable control-write states.
5. Require the second control write to change its target program word, not merely rewrite the same code.
6. Require the new C code to be primitive and different from B.
7. Invoke C and require an actual rule/data material change.

## Matched arms
Six arms share each exact supply schedule:
- Actual.
- A-output ablation (`A -> ADD 0`).
- B material-effect ablation (`B -> ADD 0`).
- B material-destination redirect (`B -> WRITE 1`).
- A→B control-write destination redirect.
- B→C control-write destination redirect.

All arms must have identical per-step resource bills and PC/energy trajectories. Strict pass requires every intervention to change the predicted B/C formation or target as specified, and both B and C must actually change material.

## Closure criterion
A chain remaining inside an SCC is not sufficient for long-term closure. The SCC must be terminal under all nine supply pairs and productive under the frozen criterion. Also test whether the C post-state can reach any terminal productive SCC.

## Audit
`run.py` uses the direct transition implementation and checks every step against the integer reference. `audit.py` independently replays every saved arm using only the integer reference transition, verifies resource/PC-energy matching, and reconstructs SCC and terminal reachability.
