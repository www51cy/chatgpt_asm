# M7-T-F2 local verified candidate increment (not live authorized)

The parent attempt 03ba1cb700823a6fe83dfa09ba3cf2a2e97fc119 stopped before any mutation. Retain its evidence and never use the old approval. This increment contains the candidate, protocol, actual local negative/byte-delta verifier and result, and the failure recheck. It has not been independently approved by D and has not executed the positive path.

Reuse the frozen M7-T-F source and actual old approval from Git. From this extracted directory, run:

    python -B verify_revision.py /path/to/m7tf/slice132.py /path/to/live132_sliced/logs/approval.json > checked.json
    cmp checked.json qualification.json

The two authorization refusal cases use the real program. The four parent/host/range cases use an isolated mock gate return, with source access forbidden, so no legal live approval was generated and no ASM operation was executed. The failure recheck used the old DELTA's database gzip after matching its Git blob with both remote DB objects, and the three remote marker gzip bytes (SHA checked), SQLite read-only counts/integrity/token. The source archive identity and failed copy must remain unchanged. See the actual failure directory in Git for full independent reconstruction. Do not run until the A conditional authorization and D independent READY are satisfied.
