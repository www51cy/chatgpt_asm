# §149 — verified reverse raw-evidence transport (engineering method asset)
Actual raw/evidence commit `6867d7089492dafe4cc944a175bc3fc2fd12978f`, tree `8a30d5eb08bde639875c3fac9c5492bbbb31891a`. All 18 submitted object paths and local Git hashes matched the committed tree. For six raw files, fetched path at that exact commit with base64 encoding and compared the full byte representation against the locally verified compressed payload. All six matched. This is actual reuse of existing file and GitHub interfaces, not a new computation platform or a change to Bridge v3.1. Container GitHub DNS remains blocked.

| Remote raw path under run149 | Exact bytes | Git blob SHA |
|---|---:|---|
| attempts.jsonl.gz | 16646 | 6a2786fecadd48bb8c835fd12cf0ca6471b60f29 |
| end.json.gz | 413218 | b3292b343a584a8153196806331e478d644bed66 |
| events.json.gz | 78247 | 48cf33ae4b5a6ddfd795e0d3d4d343120201f4ef |
| start-delta.json.gz | 2560 | 1049add857e1175d51554fd6912c672bf087abfc |
| start.json.gz | 277271 | 6c736f32570cfa2189301ba97134ef56d539eea4 |
| states.jsonl.gz | 182888 | 7de4574a063ef7896aebb8bc25410f9f7791747b |

Use logical original SHA256SUMS. For originals already named .gz, preserve their native compressed bytes and filename (no double compression). For other originals, gzip losslessly and verify decompressed logical SHA256. Generate Git blob SHA1 over `blob <length>\0` + exact bytes, and base64 encode with 512-character lines. Use temporary files through the authorized existing file storage interface; read back pages of at most128 lines, verify range and exact encoded length before concatenation. Submit only complete verified bytes through authorized GitHub create_blob(base64). Compare returned Git blob identity to local. Create a tree from latest HEAD and update the branch with expected parent SHA (no force); preserve concurrent work. Read committed tree; fetch_file at the exact revision with encoding=base64, compare full returned encoded bytes (whitespace removed) with the local transport. Logical content hashes follow from exact compressed byte equality and local decompression/hash tests. Clean up temporary transport files created for this purpose, not other user files. If a batch exceeds tool-call limit, continue remaining reads in a separate call, not a repeated machine run. Binary fetch_blob/general text fetch rejected; path-based base64 fetch succeeds. Do not equate blob creation before tree commit with a complete mirror.

For remote restoration of run149, keep native events.json.gz/states.jsonl.gz exactly as stored; decompress start.json.gz, end.json.gz, start-delta.json.gz, attempts.jsonl.gz to original logical filenames in a working copy; check SHA256SUMS before invoking verify149.py. Original §138 reference is separately mirrored and its exact logical hashes are pinned by verify149. This procedure only establishes byte integrity and archival closure, not independent D science audit.
