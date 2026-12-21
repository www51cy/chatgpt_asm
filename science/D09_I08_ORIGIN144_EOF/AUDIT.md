# D 独立审计报告：D09_I08_ORIGIN144 EOF（W01–W17/EOF 云自然观测）

## 结论（先看这里）

- **本地独立复算结论：PASS**。本地可复算的 136 项检查全部通过（PASS=136，FAIL=0）。
- 归档数据（17 份清单、4,281 个原始段、1,164,297 行状态链）、37 份发布快照、全部发布验证 JSON、终端矩阵、W10 生命周期、W11 灭绝与后分配、EOF 尾部与最终验收/身份、W12–W17 回执链、统一候选复算与校验和，均在本地独立复算一致。
- **外部出处：PARTIAL(LIMITED)**，共 40 项。GitHub artifact ZIP、run ID、observer commit、source head、D_SUBMISSION 外部证据文件等不在本地，无法离线取字节核验；已完成可做的内部一致性/重复字符串交叉核对，单列且不计入本地 PASS。
- **异常（不改变本地 PASS 判定）**：W01_firstObserverFailure_negativeControls_static；W02_VERIFIED_sourceSegments_duplicate；W05_ALLOC_FRONTIER_VALIDATION_static；EOF_TERMINAL_MATRIX_no_checksum_or_verified_json；EOF_FINAL_ACCEPTANCE_boundary_stale_sentence；missing_checksum_files_W06_W10；D_SUBMISSION_MANIFEST_d_output_historical_path；W10_W11_newFirstfillActors_legacy_key_format。
  - 特别说明：`W02_VERIFIED.json` 的 `sourceSegments` 末尾段路径重复出现一次（7 条记录、6 个唯一路径），所有段均在清单中有效；这是归档记录重复异常，不影响复算结果。
- 一句话：数据、清单、逐行哈希链、各窗口验证 JSON、终端/生命周期/灭绝/后分配、EOF 尾部与验收、W12–W17 回执链和统一候选均与独立复算一致；外部来源仅能标注 LIMITED，归档中的过时声明句以本报告取代。

## 绑定表（bindings）

| 项 | 值 |
| --- | --- |
| 输入目录 data | `/tmp/i08_audit/artifacts/D09_I08_ORIGIN144/cloud_natural_data` |
| 申报目录 claims | `/root/chatgpt_asm/artifacts/D09_I08_ORIGIN144/science_inheritance` |
| 执行目录 execute | `/root/chatgpt_asm/artifacts/D09_I08_ORIGIN144/cloud_execute` |
| 统一目录 unified | `/root/chatgpt_asm/artifacts/D09_I08_ORIGIN144/unified` |
| 清单数量 / 单元范围 | 17 份；1..1164297 |
| W01 清单 SHA256 / anchor | `16eaf50111a7cd0df97108e3fdafbfa77f1a08c0c9f49bd837d6c766a24f92b6` / `83c68d4c0b5c98c9d3868ab33d4545f22a8e28f44fb90df67f08fb220ea04e25` |
| W11 清单 SHA256 / anchor | `75a658eb35a314df9175b7e6c476654751ea4924b9f876efc8412f21358132d9` / `a41c0d5c5167ee8482ebf8f6fd9a360023224016a3bbf5c9575ed101a4289c79` |
| EOF 清单 SHA256 / anchor | `1423100edcc4d09fb661786d9353d8a4103e574f03952faff9025a4e79a383b8` / `eaf9b6e9fd016f956104da2c2b30bb77cbd2180b9388f8d9e68613796044b41a` |
| machine_sha | `c21372a96d111d01d169c5c4db7f62de46b9aa43527e1508687fcf2e996815f7` |
| STATE.json（EOF）SHA256 | `a68ba336b7dc9618da2b49229b5f33912cb5241e1eb79edd0a74173d7292654b` |
| AUTHORIZATION.json SHA256 | `49d578b456fa4f78ecabb9d460073dcd4dbc037b6ff70fccf5a0a4b8b700d5bc` |
| readiness 对象 | `9fbbf151322c02585d453c9ed4da9cf0e6ab45b207452fddc8197d75aa4c3c81` |
| EOF 原始行链 rawSHA | `a7657641c777ec1ba38faa43beb625691b1cf5e3f10e34ebaca86ddcbf7e8b2c` |
| EOF finalImage | `6bdc94e89bfd80c13751e8e6d11fc286e9c5676caa8530fdae0876c17565d0e8` |
| EOF finalRowHash | `1a01b1b015a3a20dc7789c007681886d8ce90ca4f90ebb56a6dc78effd61e994` |
| unified manifest SHA256 | `46458c7bb2679aafdcd5a816887cd24a3d747f648f9955ffff6199e785c719bf` |
| D_SUBMISSION_MANIFEST SHA256 | `73286411c373f5dcfc84a3bf3b6f6be25caed0122835adf56d477f653f9a44a5` |
| 候选源 ZIP | `local-archive/ASM_M5_ORIGIN128_complete_CORE.zip` (`e8a13146289e9aabc1bd39d7e67314b17c4bea18a42c25827a540b5ddc42a766`) |
| 候选文件数 / candidate_tree_sha256 | 217 / `122462a95759516f208f7cd3a699d9c71fcaf0613d822f92a0eda01cbc02cda4` |
| 审计脚本 SHA256 | `93944ac1153e11a35855de13b5c565a5141ae4cc60f5c9d39ee919c826a43d26` |

## 逐项结果

### A 阶段：归档清单、封条链、身份、授权与窗口验收（36 项）

| 检查项 | 结果 | 说明 |
| --- | --- | --- |
| `A_cloud_execute_authorization` | PASS |  |
| `A_cloud_execute_workflow_binding` | PASS | workflow.yml sha=f374877812ac4505482670bcc0b59e8a74ef1d575b7464a4d123d103e4cc2270 driver.py sha=fef7e25808558ef5933a29eb5596b1a15991a687e64b36d356e98d0cc60a437d |
| `A_identity_fields` | PASS | engine=10c503609a61ca57a58d0f824d6472551289b343586d01a0bea3e8bd755459e0 journal=2cf7519b616f237f00b17b1f22b85324e070682676d48990fa2ebdbd698dfc35 run=I08-origin-v1 tape=85d4f67ddd1a48f326b8fd38b3c4855cac41b8ca210f4bd9966347f3cf13cc11 |
| `A_logical_files_sha256` | PASS | 8598 unique logical files verified; bad=0 [] |
| `A_manifest_chain_binding` | PASS | previous/sha, seal prev/first/identity/root/anchor/token endpoints |
| `A_manifest_chain_immutability` | PASS | only store/authority/ledger.db changes across windows; no prior path lost |
| `A_manifest_count` | PASS | 17 cumulative windows ending 1164297 |
| `A_manifest_schema` | PASS | all ASM-V2-remote-window-1 |
| `A_manifest_sha_0133775153c7` | PASS | manifest filename == sha256(bytes) |
| `A_manifest_sha_04407aeab5f0` | PASS | manifest filename == sha256(bytes) |
| `A_manifest_sha_1423100edcc4` | PASS | manifest filename == sha256(bytes) |
| `A_manifest_sha_16eaf50111a7` | PASS | manifest filename == sha256(bytes) |
| `A_manifest_sha_35aeea939810` | PASS | manifest filename == sha256(bytes) |
| `A_manifest_sha_4f2f6c54353c` | PASS | manifest filename == sha256(bytes) |
| `A_manifest_sha_5a313b97db53` | PASS | manifest filename == sha256(bytes) |
| `A_manifest_sha_75a658eb35a3` | PASS | manifest filename == sha256(bytes) |
| `A_manifest_sha_7d1b02148872` | PASS | manifest filename == sha256(bytes) |
| `A_manifest_sha_84fb98274e2b` | PASS | manifest filename == sha256(bytes) |
| `A_manifest_sha_907153f6c933` | PASS | manifest filename == sha256(bytes) |
| `A_manifest_sha_99c9c1312ce6` | PASS | manifest filename == sha256(bytes) |
| `A_manifest_sha_a170c575ec36` | PASS | manifest filename == sha256(bytes) |
| `A_manifest_sha_c0c63d88d334` | PASS | manifest filename == sha256(bytes) |
| `A_manifest_sha_c9086c7241e2` | PASS | manifest filename == sha256(bytes) |
| `A_manifest_sha_deb5f04af6ce` | PASS | manifest filename == sha256(bytes) |
| `A_manifest_sha_e52ae353a054` | PASS | manifest filename == sha256(bytes) |
| `A_object_bytes_sha256` | PASS | 14874 object files hashed; bad=0 |
| `A_object_set_exact` | PASS | objects=14874 chunks=14874 |
| `A_ready_and_receipt` | PASS | READY.json + readiness-mode receipt match STATE readiness object |
| `A_running_ticket` | PASS | initial cloud ticket W01 1..69632 with matching authorization/root |
| `A_seal_inventory_and_globals` | PASS | seal.files store inventory digest and sealed globals at every window |
| `A_state_eof_binding` | PASS | STATE.json EOF fields, readiness object hash/size, previous W16 manifest path |
| `A_state_ticket_auth` | PASS | STATE ticket binds previous manifest/anchor and authorization sha |
| `A_w12_w17_completion_decision` | PASS | W12-W17 completion/decision bindings, start W11 manifest/anchor, six window ranges |
| `A_window_acceptances_recomputed` | PASS | W01:ok W02:ok W03:ok W04:ok W05:ok W06:ok W07:ok W08:ok W09:ok W10:ok W11:ok |
| `A_window_shas` | PASS | W01/W11/EOF manifest shas bound |
| `A_writer_root_identity` | PASS | store/writer/root identity matches all seals and sealed state root |

### B 阶段：原始段逐行流式核验（4,281 段 / 1,164,297 行）（4 项）

| 检查项 | 结果 | 说明 |
| --- | --- | --- |
| `B_endpoint_snapshots_present` | PASS | science=11 role=10 sw1=1 sw2=7 se=8 endpoints=17 |
| `B_endpoints_match_manifests` | PASS | 17 endpoints vs manifests; bad=[] |
| `B_segment_stream_contiguous` | PASS | 4281 segments cover rows 1..1164297 |
| `B_tail_scan_and_boundaries` | PASS | rows=398345 bad=0 boundaries=[765952, 835584, 905216, 974848, 1044480, 1114112, 1164297] |

### C 阶段：发布声明、矩阵、生命周期、EOF 与统一候选独立复算（96 项）

| 检查项 | 结果 | 说明 |
| --- | --- | --- |
| `C_D_submission_manifest_internal` | PASS | primary_object evidence_files=40 locally_absent=40 (LIMITED external) |
| `C_EOF_artifact_identity_internal` | PASS | internal id/digest/run/head cross-check acceptance; ZIP bytes absent locally (LIMITED) |
| `C_EOF_final_acceptance` | PASS | recomputed; diffs=[] seg_rows_ok=True receipts=10 match=True |
| `C_EOF_tail_verified` | PASS | recomputed; diffs=[] wb_ok=True |
| `C_EOF_terminal_matrix` | PASS | 276 rows regenerated from direct raw endpoints |
| `C_W01_verified` | PASS | recomputed fields match; diffs=[] |
| `C_W02_postbirth_writes` | PASS | 7 write rows match independent se records and raw rows |
| `C_W02_role_persistence` | PASS | recomputed fields match; diffs=[] |
| `C_W02_self_program_consumption` | PASS | 2 self-program write/fetch pairs cross-check raw rows (cells 62, 57) |
| `C_W02_sourceSegments` | PASS | 7 listed segments all match W02 manifest; duplicates=True |
| `C_W02_verified` | PASS | recomputed fields match; diffs=[] |
| `C_W02_word_transition` | PASS | input manifest + 6 unique source segments + 2 checks align with consumption rows |
| `C_W03_selfwrite` | PASS | recomputed fields match; diffs=[] |
| `C_W03_state_effect` | PASS | recomputed fields match; diffs=[] |
| `C_W03_verified` | PASS | recomputed fields match; diffs=[] |
| `C_W04_verified` | PASS | recomputed fields match; diffs=[] |
| `C_W05_alloc_frontier` | PASS | recomputed frontier rows=1258 groups=5; diffs=[] csv_eq=True |
| `C_W05_alloc_validation_static` | PASS | static validation document matches expected literal (not raw-recomputed) |
| `C_W05_verified` | PASS | recomputed fields match; diffs=[] |
| `C_W05_write_effect` | PASS | recomputed; diffs=[] missing=[] extra=[] cross=True prefix=True |
| `C_W06_alloc_frontier` | PASS | recomputed frontier rows=1259 groups=6; diffs=[] csv_eq=True |
| `C_W06_control_path` | PASS | recomputed witnesses=3 loops=2 rows=824; diffs=[] |
| `C_W06_verified` | PASS | recomputed fields match; diffs=[] |
| `C_W06_write_effect` | PASS | recomputed; diffs=[] missing=[] extra=[] cross=True prefix=True |
| `C_W07_alloc_frontier` | PASS | recomputed frontier rows=1641 groups=7; diffs=[] csv_eq=True |
| `C_W07_terminal` | PASS | direct raw segments prior=417792 current=487424; diffs=[] meta=True csv_eq=True |
| `C_W07_verified` | PASS | recomputed fields match; diffs=[] |
| `C_W07_write_effect` | PASS | recomputed; diffs=[] missing=[] extra=[] cross=True prefix=True |
| `C_W08_alloc_frontier` | PASS | recomputed frontier rows=1875 groups=8; diffs=[] csv_eq=True |
| `C_W08_terminal` | PASS | direct raw segments prior=487424 current=557056; diffs=[] meta=True csv_eq=True |
| `C_W08_verified` | PASS | recomputed fields match; diffs=[] |
| `C_W08_write_effect` | PASS | recomputed; diffs=[] missing=[] extra=[] cross=True prefix=True |
| `C_W09_alloc_frontier` | PASS | recomputed frontier rows=1876 groups=9; diffs=[] csv_eq=True |
| `C_W09_terminal` | PASS | direct raw segments prior=557056 current=626688; diffs=[] meta=True csv_eq=True |
| `C_W09_verified` | PASS | recomputed fields match; diffs=[] |
| `C_W09_write_effect` | PASS | recomputed; diffs=[] missing=[] extra=[] cross=True prefix=True |
| `C_W10_alloc_frontier` | PASS | recomputed frontier rows=1881 groups=10; diffs=[] csv_eq=True |
| `C_W10_lifecycle` | PASS | two exact committed transitions/segments recomputed; diffs=[] |
| `C_W10_terminal` | PASS | direct raw segments prior=626688 current=696320; diffs=[] meta=True csv_eq=True |
| `C_W10_verified` | PASS | recomputed fields match; diffs=[] |
| `C_W10_write_effect` | PASS | recomputed; diffs=[] missing=[] extra=[] cross=True prefix=True |
| `C_W11_extinction` | PASS | direct segment/row + candidate guard proof recomputed; diffs=[] proof=True tail=True |
| `C_W11_postalloc` | PASS | 15 child fetches, 14 off-current-word revivals; diffs=[] |
| `C_W11_terminal` | PASS | direct raw segments prior=696320 current=765952; diffs=[] meta=True csv_eq=True |
| `C_W11_verified` | PASS | recomputed fields match; diffs=[] |
| `C_W11_write_effect` | PASS | recomputed; diffs=[] missing=[] extra=[] cross=True prefix=True |
| `C_W12_W17_completion` | PASS | completion windows/final head/root/auth match; diffs=[] windows_eq=True |
| `C_W12_W17_decision_json` | PASS | W12_W17_DECISION.json present and parseable |
| `C_W12_W17_receipts` | PASS | 6 receipts manifest/anchor/rawSHA/dataState/ticket chain; bad=[] |
| `C_W12_W17_receipts_top` | PASS | 6 windows; source=edbc85e91c8989e5132d46f811199b2b23c12102 |
| `C_claim_checksum_files` | PASS | 12 checksum files/31 entries; bad=[] |
| `C_claim_identity_internal_consistency` | PASS | 35 provenance entries; bad=[] |
| `C_cloud_execute_checksums` | PASS | 8 entries; bad=[] |
| `C_machine_rom_composition_rules` | PASS | candidate ROM/composition hashes and frozen ALLOC/AGE scan guards; rom=True comp=True scan=True |
| `C_machine_sha` | PASS | resident_history/machine.js sha == c21372a96d11 |
| `C_published_snapshots_37` | PASS | 37 published snapshots; differences=[] |
| `C_sidecar_artifacts_W06_W10` | PASS | 10 sidecar files cross-check claims; bad=[] |
| `C_snapshot_W01_SCIENCE` | PASS | science[69632] recomputed state == published minus prose key 'boundary' |
| `C_snapshot_W02_ROLE_PERSISTENCE` | PASS | role[139264] recomputed state == published minus prose key 'scope' |
| `C_snapshot_W02_SCIENCE` | PASS | science[139264] recomputed state == published minus prose key 'boundary' |
| `C_snapshot_W03_ROLE_PERSISTENCE` | PASS | role[208896] recomputed state == published minus prose key 'scope' |
| `C_snapshot_W03_SCIENCE` | PASS | science[208896] recomputed state == published minus prose key 'boundary' |
| `C_snapshot_W03_SELFWRITE` | PASS | sw1[208896] recomputed state == published minus prose key 'scope' |
| `C_snapshot_W03_STATE_EFFECT` | PASS | se[208896] recomputed state == published minus prose key 'boundary' |
| `C_snapshot_W04_ROLE_PERSISTENCE` | PASS | role[278528] recomputed state == published minus prose key 'scope' |
| `C_snapshot_W04_SCIENCE` | PASS | science[278528] recomputed state == published minus prose key 'boundary' |
| `C_snapshot_W04_W05_SELFWRITE` | PASS | sw2[348160] recomputed state == published minus prose key 'scope' |
| `C_snapshot_W04_W06_SELFWRITE` | PASS | sw2[417792] recomputed state == published minus prose key 'scope' |
| `C_snapshot_W04_W07_SELFWRITE` | PASS | sw2[487424] recomputed state == published minus prose key 'scope' |
| `C_snapshot_W04_W08_SELFWRITE` | PASS | sw2[557056] recomputed state == published minus prose key 'scope' |
| `C_snapshot_W04_W09_SELFWRITE` | PASS | sw2[626688] recomputed state == published minus prose key 'scope' |
| `C_snapshot_W04_W10_SELFWRITE` | PASS | sw2[696320] recomputed state == published minus prose key 'scope' |
| `C_snapshot_W05_ROLE_PERSISTENCE` | PASS | role[348160] recomputed state == published minus prose key 'scope' |
| `C_snapshot_W05_SCIENCE` | PASS | science[348160] recomputed state == published minus prose key 'boundary' |
| `C_snapshot_W05_STATE_EFFECT` | PASS | se[348160] recomputed state == published minus prose key 'boundary' |
| `C_snapshot_W06_ROLE_PERSISTENCE` | PASS | role[417792] recomputed state == published minus prose key 'scope' |
| `C_snapshot_W06_SCIENCE` | PASS | science[417792] recomputed state == published minus prose key 'boundary' |
| `C_snapshot_W06_STATE_EFFECT` | PASS | se[417792] recomputed state == published minus prose key 'boundary' |
| `C_snapshot_W07_ROLE_PERSISTENCE` | PASS | role[487424] recomputed state == published minus prose key 'scope' |
| `C_snapshot_W07_SCIENCE` | PASS | science[487424] recomputed state == published minus prose key 'boundary' |
| `C_snapshot_W07_STATE_EFFECT` | PASS | se[487424] recomputed state == published minus prose key 'boundary' |
| `C_snapshot_W08_ROLE_PERSISTENCE` | PASS | role[557056] recomputed state == published minus prose key 'scope' |
| `C_snapshot_W08_SCIENCE` | PASS | science[557056] recomputed state == published minus prose key 'boundary' |
| `C_snapshot_W08_STATE_EFFECT` | PASS | se[557056] recomputed state == published minus prose key 'boundary' |
| `C_snapshot_W09_ROLE_PERSISTENCE` | PASS | role[626688] recomputed state == published minus prose key 'scope' |
| `C_snapshot_W09_SCIENCE` | PASS | science[626688] recomputed state == published minus prose key 'boundary' |
| `C_snapshot_W09_STATE_EFFECT` | PASS | se[626688] recomputed state == published minus prose key 'boundary' |
| `C_snapshot_W10_ROLE_PERSISTENCE` | PASS | role[696320] recomputed state == published minus prose key 'scope' |
| `C_snapshot_W10_SCIENCE` | PASS | science[696320] recomputed state == published minus prose key 'boundary' |
| `C_snapshot_W10_STATE_EFFECT` | PASS | se[696320] recomputed state == published minus prose key 'boundary' |
| `C_snapshot_role-w11` | PASS | role[765952] recomputed state == published minus prose key 'scope' |
| `C_snapshot_science-w11` | PASS | science[765952] recomputed state == published minus prose key 'boundary' |
| `C_snapshot_state-effect-w11` | PASS | se[765952] recomputed state == published minus prose key 'boundary' |
| `C_snapshot_writes-w04-w11` | PASS | sw2[765952] recomputed state == published minus prose key 'scope' |
| `C_unified_candidate` | PASS | zip=True reconstruct=True candidate=True tree=True repo_design=True files=217 bad=[] |
| `C_unified_checksums` | PASS | 7 entries; bad=[] |

### 外部出处项（PARTIAL(LIMITED)，40 项，不计入本地 PASS）

| 项目 | 状态 | 说明 | 外部字段摘要 |
| --- | --- | --- | --- |
| `W01_VERIFIED.json` | PARTIAL(LIMITED) | External provenance (GitHub artifact ZIP/run/commit/source head/id) cannot be fetched or byte-hashed offline; internal consistency and duplicated-string cross-checks were performed where present. | {"artifact": {"archive_download_url": "https://api.github.com/repos/www51cy/chatgpt_asm/actions/artifacts/17353245951/zip", "digest": "sha256:1c183970159fcf7adc90a96cf8b1a78ce7a109945bf46745adff8490aba3dbe7", "id": 17353245951, "url": "https://api.github.co... |
| `W02_VERIFIED.json` | PARTIAL(LIMITED) | External provenance (GitHub artifact ZIP/run/commit/source head/id) cannot be fetched or byte-hashed offline; internal consistency and duplicated-string cross-checks were performed where present. | {"artifact": {"archive_download_url": "https://api.github.com/repos/www51cy/chatgpt_asm/actions/artifacts/17353640240/zip", "digest": "sha256:532cdba4226689b8aa48ffb368a75809dbe5fecd73b6f191b00035c3c00216b4", "id": 17353640240, "url": "https://api.github.co... |
| `W02_ROLE_VERIFIED.json` | PARTIAL(LIMITED) | External provenance (GitHub artifact ZIP/run/commit/source head/id) cannot be fetched or byte-hashed offline; internal consistency and duplicated-string cross-checks were performed where present. | {"artifact": {"archive_download_url": "https://api.github.com/repos/www51cy/chatgpt_asm/actions/artifacts/17353209143/zip", "digest": "sha256:008751a3bfcd9a4502ebadaee6fe71ceb7c054195380d265b7db8ed7e57e1f5c", "id": 17353209143, "url": "https://api.github.co... |
| `W03_VERIFIED.json` | PARTIAL(LIMITED) | External provenance (GitHub artifact ZIP/run/commit/source head/id) cannot be fetched or byte-hashed offline; internal consistency and duplicated-string cross-checks were performed where present. | {"artifact": {"archive_download_url": "https://api.github.com/repos/www51cy/chatgpt_asm/actions/artifacts/17353528111/zip", "digest": "sha256:a99ee0629f264ff4599b6d86db1a79ace443862c2433f9f84aed4a632d5bbd2b", "id": 17353528111, "url": "https://api.github.co... |
| `W03_SELFWRITE_VERIFIED.json` | PARTIAL(LIMITED) | External provenance (GitHub artifact ZIP/run/commit/source head/id) cannot be fetched or byte-hashed offline; internal consistency and duplicated-string cross-checks were performed where present. | {"artifact": {"archive_download_url": "https://api.github.com/repos/www51cy/chatgpt_asm/actions/artifacts/17354325171/zip", "digest": "sha256:a42601fbc6d5e4653695ddd96b0664fcee769cb774e6724de414f14a85689068", "id": 17354325171, "url": "https://api.github.co... |
| `W03_STATE_EFFECT_VERIFIED.json` | PARTIAL(LIMITED) | External provenance (GitHub artifact ZIP/run/commit/source head/id) cannot be fetched or byte-hashed offline; internal consistency and duplicated-string cross-checks were performed where present. | {"artifact": {"archive_download_url": "https://api.github.com/repos/www51cy/chatgpt_asm/actions/artifacts/17353528111/zip", "digest": "sha256:a99ee0629f264ff4599b6d86db1a79ace443862c2433f9f84aed4a632d5bbd2b", "id": 17353528111, "url": "https://api.github.co... |
| `W04_VERIFIED.json` | PARTIAL(LIMITED) | External provenance (GitHub artifact ZIP/run/commit/source head/id) cannot be fetched or byte-hashed offline; internal consistency and duplicated-string cross-checks were performed where present. | {"artid": 17354053832, "commit": "7afb5d26b0c5e9201e9d0d8b606b0af267125ddb", "run": 50597293374, "sourceData": "10103b2b946d5096e57fb34a658737a4e26ba977"} |
| `W05_VERIFIED.json` | PARTIAL(LIMITED) | External provenance (GitHub artifact ZIP/run/commit/source head/id) cannot be fetched or byte-hashed offline; internal consistency and duplicated-string cross-checks were performed where present. | {"artid": 17362545073, "commit": "c22a178e386cbf32e525eaea8e0fa6bf859a783d", "run": 50616251088, "sourceData": "124cc3abd50e320a8c27d5a1611015c3b2badca6"} |
| `W06_VERIFIED.json` | PARTIAL(LIMITED) | External provenance (GitHub artifact ZIP/run/commit/source head/id) cannot be fetched or byte-hashed offline; internal consistency and duplicated-string cross-checks were performed where present. | {"artid": 17363090402, "commit": "682d67af372a19b6a211e003e3ac608b7effcde1", "run": 50617444275, "sourceData": "f249639b96a449c324f05c31e9f1f784dba38137"} |
| `W07_VERIFIED.json` | PARTIAL(LIMITED) | External provenance (GitHub artifact ZIP/run/commit/source head/id) cannot be fetched or byte-hashed offline; internal consistency and duplicated-string cross-checks were performed where present. | {"artid": 17362574046, "commit": "4ac8f800e1283883e347801df736fe3dd7d38243", "run": 50619207208, "sourceData": "f9053754a36360d71d311d66b4a3d72edd6d9ac9"} |
| `W08_VERIFIED.json` | PARTIAL(LIMITED) | External provenance (GitHub artifact ZIP/run/commit/source head/id) cannot be fetched or byte-hashed offline; internal consistency and duplicated-string cross-checks were performed where present. | {"artid": 17364402232, "commit": "783003d84d2b3d0319c5ae6c2a2cf2bf880e3613", "run": 50621520934, "sourceData": "c8807923706fef65dde21f5df3d012d2603d5698"} |
| `W09_VERIFIED.json` | PARTIAL(LIMITED) | External provenance (GitHub artifact ZIP/run/commit/source head/id) cannot be fetched or byte-hashed offline; internal consistency and duplicated-string cross-checks were performed where present. | {"artid": 17364983086, "commit": "cc2c9328ac1258ef6a82cc7616ca78b7e1f845ff", "run": 50623259138, "sourceData": "688a963aeccd21e06b93082369c44aef8615524f"} |
| `W10_VERIFIED.json` | PARTIAL(LIMITED) | External provenance (GitHub artifact ZIP/run/commit/source head/id) cannot be fetched or byte-hashed offline; internal consistency and duplicated-string cross-checks were performed where present. | {"artid": 17366746244, "commit": "c797edbb30cd23c5cb4f7e0c731c4a366b48f708", "run": 50626803651, "sourceData": "da6fd106c9940499a54c9507f7427105401d085e"} |
| `W11_VERIFIED.json` | PARTIAL(LIMITED) | External provenance (GitHub artifact ZIP/run/commit/source head/id) cannot be fetched or byte-hashed offline; internal consistency and duplicated-string cross-checks were performed where present. | {"artid": 17367683170, "commit": "fd90499a3c382665928350111fc701638a0851b2", "run": 50630429820, "sourceData": "493d6e8015536c65fffbd2505391e71cd0be3d91"} |
| `W05_WRITE_EFFECT_VERIFIED.json` | PARTIAL(LIMITED) | External provenance (GitHub artifact ZIP/run/commit/source head/id) cannot be fetched or byte-hashed offline; internal consistency and duplicated-string cross-checks were performed where present. | {"artid": 17362306132, "commit": "51d7b25211853c3f099db6fe630b435230fa788b", "run": 50616349351, "sourceData": "124cc3abd50e320a8c27d5a1611015c3b2badca6"} |
| `W06_WRITE_EFFECT_VERIFIED.json` | PARTIAL(LIMITED) | External provenance (GitHub artifact ZIP/run/commit/source head/id) cannot be fetched or byte-hashed offline; internal consistency and duplicated-string cross-checks were performed where present. | {"artid": 17362463109, "commit": "682d67af372a19b6a211e003e3ac608b7effcde1", "run": 50617444275, "sourceData": "f249639b96a449c324f05c31e9f1f784dba38137"} |
| `W07_WRITE_EFFECT_VERIFIED.json` | PARTIAL(LIMITED) | External provenance (GitHub artifact ZIP/run/commit/source head/id) cannot be fetched or byte-hashed offline; internal consistency and duplicated-string cross-checks were performed where present. | {"artid": 17362944113, "commit": "4ac8f800e1283883e347801df736fe3dd7d38243", "run": 50619207208, "sourceData": "f9053754a36360d71d311d66b4a3d72edd6d9ac9"} |
| `W08_WRITE_EFFECT_VERIFIED.json` | PARTIAL(LIMITED) | External provenance (GitHub artifact ZIP/run/commit/source head/id) cannot be fetched or byte-hashed offline; internal consistency and duplicated-string cross-checks were performed where present. | {"artid": 17364146791, "commit": "783003d84d2b3d0319c5ae6c2a2cf2bf880e3613", "run": 50621520934, "sourceData": "c8807923706fef65dde21f5df3d012d2603d5698"} |
| `W09_WRITE_EFFECT_VERIFIED.json` | PARTIAL(LIMITED) | External provenance (GitHub artifact ZIP/run/commit/source head/id) cannot be fetched or byte-hashed offline; internal consistency and duplicated-string cross-checks were performed where present. | {"artid": 17365345577, "commit": "cc2c9328ac1258ef6a82cc7616ca78b7e1f845ff", "run": 50623259138, "sourceData": "688a963aeccd21e06b93082369c44aef8615524f"} |
| `W10_WRITE_EFFECT_VERIFIED.json` | PARTIAL(LIMITED) | External provenance (GitHub artifact ZIP/run/commit/source head/id) cannot be fetched or byte-hashed offline; internal consistency and duplicated-string cross-checks were performed where present. | {"artid": 17366277871, "commit": "c797edbb30cd23c5cb4f7e0c731c4a366b48f708", "run": 50626803651, "sourceData": "da6fd106c9940499a54c9507f7427105401d085e"} |
| `W11_WRITE_EFFECT_VERIFIED.json` | PARTIAL(LIMITED) | External provenance (GitHub artifact ZIP/run/commit/source head/id) cannot be fetched or byte-hashed offline; internal consistency and duplicated-string cross-checks were performed where present. | {"artid": 17367613807, "commit": "fd90499a3c382665928350111fc701638a0851b2", "run": 50630429820, "sourceData": "493d6e8015536c65fffbd2505391e71cd0be3d91"} |
| `W10_LIFECYCLE_VERIFIED.json` | PARTIAL(LIMITED) | External provenance (GitHub artifact ZIP/run/commit/source head/id) cannot be fetched or byte-hashed offline; internal consistency and duplicated-string cross-checks were performed where present. | {"sourceHead": "da6fd106c9940499a54c9507f7427105401d085e"} |
| `W12_W17_RECEIPTS_VERIFIED.json` | PARTIAL(LIMITED) | External provenance (GitHub artifact ZIP/run/commit/source head/id) cannot be fetched or byte-hashed offline; internal consistency and duplicated-string cross-checks were performed where present. | {"artifactIDs": [17372518748, 17373759012, 17376016336, 17377058550, 17378853589, 17381186571], "artifactSHAs": ["160028a44e1d3b570d1b5329c4cfbdb31ff5007a525925d49c291b63054cd17d", "2166ac5dbd719583ddf2ce0b7b0ad930d7d888536a948e97f89e75b458776641", "50bd0fd... |
| `EOF_FINAL_ACCEPTANCE.json` | PARTIAL(LIMITED) | External provenance (GitHub artifact ZIP/run/commit/source head/id) cannot be fetched or byte-hashed offline; internal consistency and duplicated-string cross-checks were performed where present. | {"observedArtifactId": 17397387563, "observedArtifactSHA256": "63f297dad661b3a17311cfb0e59bc37f0657ccbf912b4017f0f6282e67dea187", "observerRun": 50703700726, "sourceDataHead": "e2cab65423d04a4117e00ad10bc1eaac4f9bc80f", "sourceScienceObserverCommit": "073f3... |
| `EOF_ARTIFACT_IDENTITY.json` | PARTIAL(LIMITED) | External provenance (GitHub artifact ZIP/run/commit/source head/id) cannot be fetched or byte-hashed offline; internal consistency and duplicated-string cross-checks were performed where present. | {"artifact": {"archive_download_url": "https://api.github.com/repos/www51cy/chatgpt_asm/actions/artifacts/17397387563/zip", "digest": "sha256:63f297dad661b3a17311cfb0e59bc37f0657ccbf912b4017f0f6282e67dea187", "id": 17397387563, "url": "https://api.github.co... |
| `W06_science_artifact.json` | PARTIAL(LIMITED) | External provenance (GitHub artifact ZIP/run/commit/source head/id) cannot be fetched or byte-hashed offline; internal consistency and duplicated-string cross-checks were performed where present. | {"artifact": {"archive_download_url": "https://api.github.com/repos/www51cy/chatgpt_asm/actions/artifacts/17363090402/zip", "digest": "sha256:d6ea505574b23f368b798fa91c5939e58e75923a74ce529807091cb93e634764", "id": 17363090402, "url": "https://api.github.co... |
| `W06_effect_artifact.json` | PARTIAL(LIMITED) | External provenance (GitHub artifact ZIP/run/commit/source head/id) cannot be fetched or byte-hashed offline; internal consistency and duplicated-string cross-checks were performed where present. | {"artifact": {"archive_download_url": "https://api.github.com/repos/www51cy/chatgpt_asm/actions/artifacts/17362463109/zip", "digest": "sha256:2be9040268e0a2545c78b8e559686fd75e66783395d62510c6de410313c6c9af", "id": 17362463109, "url": "https://api.github.co... |
| `W07_science_artifact.json` | PARTIAL(LIMITED) | External provenance (GitHub artifact ZIP/run/commit/source head/id) cannot be fetched or byte-hashed offline; internal consistency and duplicated-string cross-checks were performed where present. | {"artifact": {"archive_download_url": "https://api.github.com/repos/www51cy/chatgpt_asm/actions/artifacts/17362574046/zip", "digest": "sha256:34493ce30f1487724c032131122648c965fc52599107c4dbbe445d37486d7221", "id": 17362574046, "url": "https://api.github.co... |
| `W07_effect_artifact.json` | PARTIAL(LIMITED) | External provenance (GitHub artifact ZIP/run/commit/source head/id) cannot be fetched or byte-hashed offline; internal consistency and duplicated-string cross-checks were performed where present. | {"artifact": {"archive_download_url": "https://api.github.com/repos/www51cy/chatgpt_asm/actions/artifacts/17362944113/zip", "digest": "sha256:2e968768f9cf1a79e1ab4b2270d2788ba42eaa5810d56ef13ebad343119dc9b4", "id": 17362944113, "url": "https://api.github.co... |
| `W08_science_artifact.json` | PARTIAL(LIMITED) | External provenance (GitHub artifact ZIP/run/commit/source head/id) cannot be fetched or byte-hashed offline; internal consistency and duplicated-string cross-checks were performed where present. | {"artifact": {"archive_download_url": "https://api.github.com/repos/www51cy/chatgpt_asm/actions/artifacts/17364402232/zip", "digest": "sha256:02281b16600ad2873a6c6f82496b2bc7fa746577c561bb9dbe056975389bf5d7", "id": 17364402232, "url": "https://api.github.co... |
| `W08_effect_artifact.json` | PARTIAL(LIMITED) | External provenance (GitHub artifact ZIP/run/commit/source head/id) cannot be fetched or byte-hashed offline; internal consistency and duplicated-string cross-checks were performed where present. | {"artifact": {"archive_download_url": "https://api.github.com/repos/www51cy/chatgpt_asm/actions/artifacts/17364146791/zip", "digest": "sha256:092aef975a1717a047ffa73db5f1d31b054b405849abca87dfefcc0c7c3a03bb", "id": 17364146791, "url": "https://api.github.co... |
| `W09_science_artifact.json` | PARTIAL(LIMITED) | External provenance (GitHub artifact ZIP/run/commit/source head/id) cannot be fetched or byte-hashed offline; internal consistency and duplicated-string cross-checks were performed where present. | {"artifact": {"archive_download_url": "https://api.github.com/repos/www51cy/chatgpt_asm/actions/artifacts/17364983086/zip", "digest": "sha256:5b6f6f689035ca2bc0d9a21e83725e35e219faa6dc8a015d3c7ea980ef160bcf", "id": 17364983086, "url": "https://api.github.co... |
| `W09_effect_artifact.json` | PARTIAL(LIMITED) | External provenance (GitHub artifact ZIP/run/commit/source head/id) cannot be fetched or byte-hashed offline; internal consistency and duplicated-string cross-checks were performed where present. | {"artifact": {"archive_download_url": "https://api.github.com/repos/www51cy/chatgpt_asm/actions/artifacts/17365345577/zip", "digest": "sha256:ba8e2a22733fc04f143ef1a385ce87ab7279c65acd870d33e8d18b2275de6d3f", "id": 17365345577, "url": "https://api.github.co... |
| `W10_science_artifact.json` | PARTIAL(LIMITED) | External provenance (GitHub artifact ZIP/run/commit/source head/id) cannot be fetched or byte-hashed offline; internal consistency and duplicated-string cross-checks were performed where present. | {"artifact": {"archive_download_url": "https://api.github.com/repos/www51cy/chatgpt_asm/actions/artifacts/17366746244/zip", "digest": "sha256:eb966ee1986e97b4d97eaa6aec78c3d1f7cfd903d7c7b8135b62b23f9e88953a", "id": 17366746244, "url": "https://api.github.co... |
| `W10_effect_artifact.json` | PARTIAL(LIMITED) | External provenance (GitHub artifact ZIP/run/commit/source head/id) cannot be fetched or byte-hashed offline; internal consistency and duplicated-string cross-checks were performed where present. | {"artifact": {"archive_download_url": "https://api.github.com/repos/www51cy/chatgpt_asm/actions/artifacts/17366277871/zip", "digest": "sha256:1a5e34ecfc1fd008a70c6efc1b327e326307dcbf7671c202cbfef0b9dbdeecfe", "id": 17366277871, "url": "https://api.github.co... |
| `W12_W17_RECEIPTS_VERIFIED.json receipts external fields` | PARTIAL(LIMITED) | artifactID/artifactSHA/head/stagedHead/ticketHead/source/run per window are external commit/artifact metadata; manifest/anchor/rawSHA/dataState/ticket chain were independently cross-checked. | [{"artifactID": 17372518748, "artifactSHA": "160028a44e1d3b570d1b5329c4cfbdb31ff5007a525925d49c291b63054cd17d", "head": "526395bf35d918f849772b7aa51a6f9d4615df70", "run": "50640476466", "source": "8450aae115a82544a94a7695ee12448602fa9ac3", "stagedHead": "c0... |
| `cloud_execute/W12_W17_COMPLETION.json decisionCommit` | PARTIAL(LIMITED) | decisionCommit/executedBy/authorization prose external; root/authSHA/final head/windows cross-checked against STATE and receipts. | {"authorizationSHA": "49d578b456fa4f78ecabb9d460073dcd4dbc037b6ff70fccf5a0a4b8b700d5bc", "decisionCommit": "0d7abae059e38f4f4568723967452919bedfdc3c", "root": "86926d72c434fb5a4b561583eb585027e05554fc067ef7c5e22a61cfcb5a1d13"} |
| `EOF_ARTIFACT_IDENTITY.json external artifact ZIP` | PARTIAL(LIMITED) | Observed GitHub artifact ZIP is not present locally; digest/run/head internally cross-checked against EOF_FINAL_ACCEPTANCE. | {"archive_download_url": "https://api.github.com/repos/www51cy/chatgpt_asm/actions/artifacts/17397387563/zip", "digest": "sha256:63f297dad661b3a17311cfb0e59bc37f0657ccbf912b4017f0f6282e67dea187", "id": 17397387563, "name": "i08-eof-tail-science", "size_in_b... |
| `unified/D_SUBMISSION_MANIFEST.json external evidence files` | PARTIAL(LIMITED) | 40 primary_object.evidence_files_sha256 entries (long/* etc.) are not present locally and cannot be byte-verified offline. | {"evidence_files_sha256": {"long/RESULT.md": "f4e7ea05ada831c0086468cc11473508ad82651c2bdfe3fbd9699e9075fba5f5", "long/SHA256SUMS": "a6de876b9986be917be77d52b3ce8219a1487095719cbcd34c3729aa34b75a7b", "long/cause.json": "ca6da45a7106c28744dcfaa68931339655a6e... |
| `unified manifest source zip remote provenance` | PARTIAL(LIMITED) | Local ASM_M5_ORIGIN128_complete_CORE.zip bytes match manifest source_zip_sha256 and design/* members reconstruct all 217 candidate files after patches; remote origin authenticity was not network-verified. | {"sha256": "e8a13146289e9aabc1bd39d7e67314b17c4bea18a42c25827a540b5ddc42a766", "source_zip": "local-archive/ASM_M5_ORIGIN128_complete_CORE.zip"} |

## 异常清单（8 项）

- `W01_firstObserverFailure_negativeControls_static`：W01_VERIFIED carries archived firstObserverFailure and negativeControls prose (failed early run log and local test-manifest negative controls); not independently replayable from the downloaded raw archive; treated as archival statements only.
- `W02_VERIFIED_sourceSegments_duplicate`：W02_VERIFIED.sourceSegments lists 7 entries but only 6 unique segments; duplicate path(s) ['store/writer/segments/000000076433-000000076704.jsonl.gz']. All listed sha256 values match the manifest; duplicate is a listing defect only.
- `W05_ALLOC_FRONTIER_VALIDATION_static`：W05_ALLOC_FRONTIER_VALIDATION.json is a three-key static statement (false_advance/missing_allocation/repeat), not derivable from the raw archive; recorded as archived claim only.
- `EOF_TERMINAL_MATRIX_no_checksum_or_verified_json`：EOF_TERMINAL_MATRIX.csv has no companion *_VERIFIED.json and is not listed in EOF_SHA256SUMS or any SHA256SUMS file; content independently regenerated here.
- `EOF_FINAL_ACCEPTANCE_boundary_stale_sentence`：Archived EOF_FINAL_ACCEPTANCE.json boundary contains "no independent D audit". Archive is not modified; this independent D audit supersedes that archived sentence.
- `missing_checksum_files_W06_W10`：No W06-W10 (nor W11_WRITE_EFFECT) *SHA256SUMS files; checksum coverage is W01-W05, W11, EOF. Top-level SHA256SUMS covers legacy D04 files (compare.py, births.csv, result.json...) rather than I08 lineage files.
- `D_SUBMISSION_MANIFEST_d_output_historical_path`：D_SUBMISSION_MANIFEST.json d_output='science/D09_I08_ORIGIN144/AUDIT.md' is historical; this audit is written to science/D09_I08_ORIGIN144_EOF/AUDIT.md per directive.
- `W10_W11_newFirstfillActors_legacy_key_format`：W10_VERIFIED newFirstfillActors uses legacy JSON-array string key "[0, 1]" while W07-W09 use "a0:a1->t0:t1" keys; values are semantically consistent.

## 关键事实（facts）

```json
{
  "anomalies": [
    "W01_firstObserverFailure_negativeControls_static",
    "W02_VERIFIED_sourceSegments_duplicate",
    "W05_ALLOC_FRONTIER_VALIDATION_static",
    "EOF_TERMINAL_MATRIX_no_checksum_or_verified_json",
    "EOF_FINAL_ACCEPTANCE_boundary_stale_sentence",
    "missing_checksum_files_W06_W10",
    "D_SUBMISSION_MANIFEST_d_output_historical_path",
    "W10_W11_newFirstfillActors_legacy_key_format"
  ],
  "archive": {
    "endpoint_slots": [
      [
        2,
        0
      ],
      [
        1,
        0
      ],
      [
        1,
        0
      ]
    ],
    "final_image": "6bdc94e89bfd80c13751e8e6d11fc286e9c5676caa8530fdae0876c17565d0e8",
    "final_row_sha": "1a01b1b015a3a20dc7789c007681886d8ce90ca4f90ebb56a6dc78effd61e994",
    "manifests": 17,
    "raw_eof_sha": "a7657641c777ec1ba38faa43beb625691b1cf5e3f10e34ebaca86ddcbf7e8b2c",
    "segments": 4281,
    "tail_rows": 398345,
    "tail_units": 398345,
    "total_units": 1164297
  },
  "checks": {
    "anomalies": 8,
    "failed": 0,
    "failures": [],
    "limited_provenance": 40,
    "passed": 136,
    "total": 136
  },
  "counts": {
    "complete_births_W11": 1,
    "firstfills_W11": 170,
    "material_cells_compared_W11": 211402752,
    "material_changes_W11": 2193174,
    "postbirth_fetches_W11": 17514,
    "postbirth_writes_total": 1266
  },
  "eof": {
    "completeTicks": 68488,
    "directEOFSegmentRows": 137,
    "directEOFSegmentSHA256": "5c83027acaaba3af112d599e213c410995aa4ce96bdda6fb9acb32a75cb55c93",
    "observedArtifactId": 17397387563,
    "observedArtifactSHA256": "63f297dad661b3a17311cfb0e59bc37f0657ccbf912b4017f0f6282e67dea187",
    "observerRun": 50703700726,
    "sourceDataHead": "e2cab65423d04a4117e00ad10bc1eaac4f9bc80f",
    "terminalAdditionalUnits": 1,
    "terminalSlots": [
      [
        2,
        0
      ],
      [
        1,
        0
      ],
      [
        1,
        0
      ]
    ],
    "totalRawSegments": 4281,
    "totalUnits": 1164297
  },
  "extinction": {
    "after_extinction_ticks": 26246,
    "empty_tail_units": 446175,
    "end_tick": 68488,
    "tick": 42242,
    "unit": 718123
  },
  "postalloc": {
    "allocatedTick": 40885,
    "allocationUnit": 695060,
    "availableTicks": 1357,
    "childFilledCells": 0,
    "offCurrentWordRevival": 14,
    "postAllocationFetches": 15,
    "productiveFetches": 0,
    "releaseUnit": 718123,
    "releasedTick": 42242
  },
  "receipts": {
    "completion_bindings": {
      "authorizationSHA": "49d578b456fa4f78ecabb9d460073dcd4dbc037b6ff70fccf5a0a4b8b700d5bc",
      "decisionCommit": "0d7abae059e38f4f4568723967452919bedfdc3c",
      "root": "86926d72c434fb5a4b561583eb585027e05554fc067ef7c5e22a61cfcb5a1d13"
    },
    "w12_w17_windows": 6
  },
  "snapshots": {
    "published": 37,
    "role": 10,
    "science": 11,
    "selfwrite": 8,
    "state_effect": 8
  },
  "unified": {
    "candidate_tree_sha256": "122462a95759516f208f7cd3a699d9c71fcaf0613d822f92a0eda01cbc02cda4",
    "files": 217,
    "repo_design_equal": true,
    "source_zip": "local-archive/ASM_M5_ORIGIN128_complete_CORE.zip",
    "source_zip_sha256": "e8a13146289e9aabc1bd39d7e67314b17c4bea18a42c25827a540b5ddc42a766"
  }
}
```

## 复算命令

```bash
cd /root/chatgpt_asm && python3 science/D09_I08_ORIGIN144_EOF/audit_verify.py \
  --data /tmp/i08_audit/artifacts/D09_I08_ORIGIN144/cloud_natural_data \
  --claims artifacts/D09_I08_ORIGIN144/science_inheritance \
  --execute artifacts/D09_I08_ORIGIN144/cloud_execute \
  --unified artifacts/D09_I08_ORIGIN144/unified \
  --out-dir science/D09_I08_ORIGIN144_EOF
```

如需复用已生成的流式缓存（仅跳过 Phase B 原始流式重扫，Phase A 仍逐字节核验对象）：

```bash
cd /root/chatgpt_asm && python3 science/D09_I08_ORIGIN144_EOF/audit_verify.py \
  --data /tmp/i08_audit/artifacts/D09_I08_ORIGIN144/cloud_natural_data \
  --claims artifacts/D09_I08_ORIGIN144/science_inheritance \
  --execute artifacts/D09_I08_ORIGIN144/cloud_execute \
  --unified artifacts/D09_I08_ORIGIN144/unified \
  --out-dir science/D09_I08_ORIGIN144_EOF --cache /tmp/pb_cache.pkl --use-cache
```

## 范围与限制

- 本审计只读输入归档；`audit_verify.py` 仅使用 Python 标准库，不导入机器引擎、不执行状态转移、不联网；只写入 `--out-dir`（`audit_verified.json`、`AUDIT.md`）以及可选 `--cache`。
- 独立核验范围：原始归档清单/对象/分段/STATE/readiness；37 份已发布 `.json.gz` 快照；全部已发布验证 JSON；W05–W10 分配前沿；W06 控制路径；W07–W11 终端矩阵与 EOF 终端矩阵；W10 生命周期；W11 灭绝；W11 后分配；EOF 尾部/最终验收/工件身份；W12–W17 回执与完成记录；统一 D04 候选重建；cloud_execute 元数据/授权/票据/验收；出处绑定与 SHA256SUMS。
- 限制：外部 GitHub artifact ZIP、run ID、observer commit、source head、workflow 元数据与 D_SUBMISSION 的 40 个外部证据文件不在本地，无法离线取字节核验，标注 PARTIAL(LIMITED)。统一候选所用本地 M5 源 ZIP 存在且与清单哈希一致，故候选重建与 217 个文件哈希已本地完整验证。
- 未修改任何归档文件、冻结物理、基座或预算；未启动新实验/新运行。

## 归档句取代说明

归档文件 `science_inheritance/EOF_FINAL_ACCEPTANCE.json` 的 `boundary` 字段仍包含 `no independent D audit` 这一过时句子。本审计未修改该归档文件；`AUDIT.md` 与 `audit_verified.json` 作为独立 D 审计，在本地可独立复算的范围内取代该句。
