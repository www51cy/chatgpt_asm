# ASM E3-D6-C2-C — causal identity and reuse of program-level mechanisms

## Frozen basis

- CEG2-v1, CEG1-v1 and EGC1 source are inherited unchanged from `ASM_E3_D6_C2_B_CEG2_recurrent_recovery_complete_v1.zip`.
- Required upstream archive SHA256: `59a96910eaa6ad9a8af25ce8dc5a05eff0425c83f31e4fb00a77f280d189a674`.
- No ISA, transition law, material layout, resource cost, instruction capacity, or supply rule is changed.

## Question

Does the output of an already active nonidentity processing instruction causally participate in writing a different executable instruction, and does that generated instruction actually execute and alter the machine? This is stricter than observing control-word change or a different short-horizon response.

## Source scope

Rebuild the 25 terminal productive strongly connected components from the complete upstream `GRAPH.json` states and all 39,186 supply-labelled edges. A productive terminal SCC is closed under all nine resource-supply pairs, contains paid nonidentity ADD/APPLY edges of both inventory labels 1 and 2, and contains at least one actual control-word change.

Enumerate candidate two-edge sequences internal to one such SCC:

1. The current instruction is a paid nonidentity `ADD 1`, `ADD 2`, or `APPLY 1` (CEG2 instruction codes 5, 6, or 16), and the operation changes the accumulator.
2. The next instruction is a paid control `WRITE` that changes a different program word, and the written word becomes a primitive program instruction (code below 17).

Deduplicate by exact source state, both resource-supply pairs, target word and trit. This produces 5,424 candidate sequences.

## Three matched arms

For each candidate and each accumulator probe value 0, 1, 2:

- **Actual:** execute the original source operation, then its original control write.
- **Source-function ablation:** replace only the source operation invocation with `ADD 0`; preserve its processing cost, control cost, PC advance, both resource-supply pairs, and the subsequent original control write.
- **Destination placebo:** retain the original source operation and same control-write cost, but redirect the written accumulator to a different program word at the same trit position.

After the two-edge formation phase, set the accumulator to the same probe value in all three arms. This diagnostic normalization isolates the downstream effect of the generated control word from the already different accumulator values. Then use full supply (2,2) until the target word is the next instruction and invoke it. Reject a probe arm if the target is not a primitive instruction, is overwritten before invocation, or cannot be reached within the three-slot instruction cycle.

A candidate is a strict causal-reuse positive only when, across the three probe values, the actual generated target-code vector differs from both controls and the actually invoked program-level response (accumulator, rule material, data material) differs from both controls.

## Natural continuation check

Separately, do not normalize the accumulator. Starting from each actual graph source state, replay the two original graph edges, then use full supply (2,2) until the exact generated target instruction is invoked. Verify every state remains in the same terminal productive SCC. Record whether invocation changes the accumulator, rule material, or data material.

## Independent verification

- Main execution uses `ceg2.on` and checks each ordinary transition against `ceg2.ref`.
- Intervention functions are implemented twice: direct material operations via `egc_original.step`, and integer reference operations via `egc_original.reference`.
- `audit.py` independently regenerates the candidate set using the integer-reference implementation, uses Kosaraju SCC decomposition, replays all matched rows reference-only, verifies resource ledgers, checks the natural continuations, and replays `WITNESS.json`.
- The original upstream graph's exported `productive` and `terminal_productive` arrays are empty because the upstream exporter stored the compatibility-subgraph result in those fields. This round does not rely on them: all 25 full-graph terminal productive SCCs are independently rebuilt and exported as `TERMINAL_PRODUCTIVE_SCCS.json`.

## Interpretation limits

This tests causal reuse within historical cut states already selected from prior gain-with-writer events and within the 25 terminal productive SCCs. It is not a whole-CEG2 initial-state search and does not establish spontaneous origin from blank. The three accumulator probes are controlled diagnostic interventions, not three naturally sampled environments. The natural continuation is separately verified on the unmodified source trajectory. Program-level response differences are not automatically independent reusable modules or open-ended functional accumulation.
