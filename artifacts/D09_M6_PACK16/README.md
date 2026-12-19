# M6-PACK16 / storage-only qualification
Input: M5 D acceptance 080a0adfbec20529de0cfa05b247e1b06c1a5c13, M6 protocol 059aa4ef190e085581ed8a8b4bc23fe154978cb2. No new machine advance or authority writes.

This is a self-contained reproducible archive for the storage experiment, not a new integrated runtime. The pinned M5 CORE ZIP is the necessary input dependency. Unzip it in a separate input directory; verify its SHA256 e8a13146289e9aabc1bd39d7e67314b17c4bea18a42c25827a540b5ddc42a766 and run its PACKAGE_SHA256SUMS verification. The preserved input run remains the original authority. From the extracted M6 directory, invoke:

    python pack16.py /path/to/m5 /path/to/m5/run ./reproduced

The output directory must not exist. Reproduced catalog SHA256 must be 1cab21daf71e35327754aa2b181da1c9c22c267c4aaea8dd158e7788fac31905; all group hashes must equal catalog.json. Runtime times and temporary paths can vary. Linux local read leases and SIGIO required; no fallback to metadata-only trust. Source files must be unchanged. First attempt produced the same 8 group bytes and passed through negative and reopen checks but failed final incorrect count assertion (9 vs 10 recorded entries: nine rejection probes plus one blocked writer open); corrected script rerun from same source. Both code versions and logs are included. First-attempt bodies not duplicated; 8/8 hashes identical.

The original M5 runtime still uses 2432 leases. Eight leases refer only to the independent packed store and do not imply integration, live migration, safe reclamation, unbounded history, physical progress, I1/I2 acceptance, or independent D acceptance. The catalog pin must be provided from a trusted separate record. New packed files contain only a lossless deterministic representation of already audited raw M5 files; no new natural dynamics data. They can be regenerated from the pinned remote input and checked against catalog, not reuploaded as redundant raw history.
