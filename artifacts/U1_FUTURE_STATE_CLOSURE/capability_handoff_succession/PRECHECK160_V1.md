# §160 v1 zero-step precheck rejection

No §160 machine step has executed. The archived §159 post-birth matrix has resident IDs 8,9,10 at every UID10 full-capacity refusal. UID10's direct producer is UID9, while UID8 remains resident with `child=9`.

The v1 candidate required that no node other than producer/requester reference the direct producer before retiring it. Because UID8.child==UID9, that guard is false at every candidate refusal. v1 introduces no earlier node mutation, so this condition cannot change before the only transition it was meant to enable.

Therefore running v1 would be a predetermined no-op, not a useful machine test. A rejects it at zero machine steps.

Correction stays inside §160: preserve the direct producer UID9 and retire only the older faulted ancestor UID8 after UID10 has dynamically received the writer receipt, holds the inherited delivery relation, and actually expressed the writer. This releases one slot without replaying the refused ALLOC and without removing the most recent producer. The corrected candidate remains subject to the same result ladder and no-extension rule.
