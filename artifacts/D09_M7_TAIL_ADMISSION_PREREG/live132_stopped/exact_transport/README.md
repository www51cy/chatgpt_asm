# Exact delivery of STOPPED132 evidence (E-1)
This is a lossless data transport, not a machine replay, new observation, or live authorization. Reuse the D-audited closed2227 scene (2312 files) and its exact inventory.json (SHA256 bdeab7300cfa7a3794d275f22f23a1bb400f6aed87ee572a692df0b154833a88). Use the existing Git live132_stopped directory, including its four original gzip files and logs. Five compressed data streams (26,624 bytes, split into 15 parts) contain all actual changed data: 19 SQLite page XORs, 17 original plain unit bytes (13 writer copies byte-identical), and exact structural leaf patches from the preceding actual observation originals to the 13 new observation originals. The dictionary codec merely substitutes stored typed values and exceptions; it does not call an ASM engine, infer physical outcomes, or regenerate observations. The old source, RAW manifest, all five compressed streams, all 48 raw SHA256s, and exact new inventory are checked before accepting output. Use Python without optimization.

From a checkout of the repository branch, let E point to artifacts/D09_M7_TAIL_ADMISSION_PREREG/live132_stopped, T to E/exact_transport, C to your already audited closed2227 scene, CE to its exact evidence directory, R to the existing dependency root, and F to artifacts/D09_M7_TAIL_ADMISSION_PREREG/m7tf. Choose distinct new output paths O (rebuilt evidence) and S (restored scene), not inside any source. No new machine execution is authorized.

    python -B "$T/rebuild.py" "$C" "$CE" "$E" "$O" > rebuilt.json
    cmp rebuilt.json "$T/rebuilt.json"
    python -B "$T/pack_original.py" "$O" /tmp/ASM_M7_TE_STOPPED132_DELTA.zip
    python -B "$E/restore_delta.py" "$C" "$O" "$S"
    python -B "$E/check_stopped.py" "$R" "$C" "$S" "$CE" > checked132.json
    cmp checked132.json "$E/result.json"
    python -B "$F/verify_candidate.py" "$R" "$S" "$O" > checked_candidate.json
    cmp checked_candidate.json "$F/qualification.json"

The optional pack step recreates the original 1,256,954-byte, 60-member DELTA with SHA256 5d1f0c5444c4c142b653912faa60a7602e9ccbb11e7879bc4d148ba62adc13cd, tested with the original compatible Python/zlib/gzip environment. A different compression library may fail ZIP byte identity; never weaken the hash check. The raw hashes and inventory remain the mandatory identity. The original read-only restore/check and candidate verification are the D obligations, not a new run. To mirror all original gzip members in Git from a connected host, use the already tested host_handoff/mirror132.py on the reconstructed exact ZIP, review the dry-run then apply, commit and read back. Do not upload the ZIP to the Git tree, overwrite existing original bytes or clear old markers. The 44 missing original files are delivered here as an exact reversible transport, not yet a direct raw mirror.
