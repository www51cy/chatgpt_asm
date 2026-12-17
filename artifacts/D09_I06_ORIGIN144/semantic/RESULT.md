# I-06 原144拍真实全史微动作语义认证与可执行依赖适配器｜执行结果

授权：`artifacts/D09_I07_ORIGIN144/EXTERNAL_AUTHORIZATION.md`（2026-12-17，输入 `7e3fd17804c12d8a29a6ead1946cd4d2f1a0e3a2`，分支 `engineering/e1-e2-u1-matrix-contract`）。本目录为单一有限零推进任务的实际执行结果；未运行任何新机器 unit、未新增 advance/权威事务/参考、未改机器物理、未改观察器/账本/CI/部署，M5 保持唯一正式权威。结论状态：**READY_FOR_D**（工程交付与派生证据就绪，候 D 独立审计；执行者未自签审计，科学 9b/10/I1/I2 均未过）。

## 固定输入（原字节 SHA-256）

- 终点 U=A2448/v5040，终态 DB 解压 `b0570b4d68f911ec46cf58b32500d915a753278cf1cef3576a76dd7a17be5b69`（gz `77ba5777a115891a75e2d5b2fa64ca02802e469b74d723939f13e77e16de5eca`）；integrity_check=ok，units 2449、obs 2448、issued 2448、runs=(2448,2448,5040)。
- 原 M5 完整 CORE ZIP `/tmp/ASM_M5_ORIGIN128_complete_CORE.zip` `e8a13146289e9aabc1bd39d7e67314b17c4bea18a42c25827a540b5ddc42a766`；root `a13d7ab292472a052714c68fcac44728dc0649da00778eabc036463579219636`。
- 原 g8 包 `artifacts/D09_M7_TAIL_ADMISSION_PREREG/m7tg_2448/delta/integrated/packs/group-08.pack.gz` gz `911defabccc98077b8bb2309eb98e3c94bc7e6aa6f2962cdad358c3e9419cab9`，解压 `6499246edbf92071fc93aa65c6b5a11544efbb12f47080e4cb87766afb813771`。
- `design/d04_version_edges.py` `0efc900c0948e9e8aa934d17b73fc20bf7307a75cb3a809af7b1272638454a8d`；`design/d04_word_rom.js` `7f76d5fa6f82106416932383f6f83914d9ca3e01333547eaca3c3cee93b48a71`；原观察器 `engineering/d09/observe.js` `f46f613bdb18621f5a630d1a578bd29340fdb632fe5292b807fa09d765b01148`（schema `D09-rom-word-v1`）。
- 原纸带 `design/d04_origin_tape.le21.gz` `cdee7601150cea51c5c996023358e69bcc61d29b44c791420303b0a86c24a5cd`（解压 `85d4f67ddd1a48f326b8fd38b3c4855cac41b8ca210f4bd9966347f3cf13cc11`，68,488 words）。
- 旧 checker：`engineering/d09/multi/access.py` `889a9fb21ac0d83c7affb83e25315c11c0d3ed7e1f876857685d56e23fc92a77`；`m7tc/closure.py` `c8893a78a6044180bfe99d5807dee1a8743cc501aa6d0f6fdaebf5588ec7f9cd`；`m7tail/tail.py` `e1b23cdf870be02eb3db2d416d620863181844f14700dfd6876a5ac0ea0f0552`；`engineering/d09/m4/run_origin64.py` `3d4f04172a9b561d740bf79ca88e4a782abe8f94e39ebc75084e671c9e82a0c5`；`engineering/d09/m3/m3.py` `2a266a303923baba9f300187f1c196fae3305ff89c50c84bb3e92f02995e8d1c`。
- I06 材料版本流 `/tmp/i06_rerun_check/material_versions.jsonl` `e39dbb29b85b10b119a56397e5fce56168b1409612b55dc32b876923a8fe7e54`（21,503 条）。
- 本轮源码：`baseline_recheck.py` `5e702ce0137d29a7b0ecbfe8d2fef337e1914649c4b350e17476ee5fda034dbe`；`certify_micro.py` `19c80c0f3919826ca1135e61dc394480cbd4f25fafc65a0cfb130a81550f3a36`；`dependency_adapter.py` `67c51802cf77c676a05b7d9d4440539436ff0ec08f06beacbe6df9e1c0f074bc`；`negative_checks.py` `44b17e7eaaae2c6b92af06dad6bfba1ea5812994129071f78bf2e53d000cb657`。

## 复算命令（仓库根）

```
python3 -B artifacts/D09_I06_ORIGIN144/semantic/baseline_recheck.py artifacts/D09_I06_ORIGIN144/semantic/baseline_recheck.json
python3 -B artifacts/D09_I06_ORIGIN144/semantic/certify_micro.py
python3 -B artifacts/D09_I06_ORIGIN144/semantic/dependency_adapter.py /tmp/ASM_M5_ORIGIN128_complete_CORE.zip artifacts/D09_M7_TAIL_ADMISSION_PREREG/m7tg_2448 <out_dir>
python3 -B artifacts/D09_I06_ORIGIN144/semantic/negative_checks.py <out_dir>
```

`baseline_recheck.json`：I06 `observe_history.py` 与 I07 `production.py` 原样复跑均 `match=true`，`originals_unchanged=true`，`all_matches=true`。

## 1. 全量真实微动作语义认证（2448 条）

`certify_micro.py` 一次正常配置（原 `access.py` + `closure.py` + `run_origin64.py` + `m3.py`，`START=0`、`kind=ORIGIN_LIVE`、原纸带；configured BUDGET=2448、WIDTH=17、BOUNDARY_POINTS=(2176,2193,2448)），从原根/M5/原 g8 只读提取 1..2448 unit 与 sidecar，逐原字节核对权威 units/issued/obs、前后状态链、元数据与元组字段，并调用冻结 checker 的 `m.m1.ports.check` 核验真实 ROM/端口/信用：

- 结果：`units_attempted=2448`、`units_certified=2448`、`failures=[]`；`WORKER_CALLS=0`。
- 总量：steps 856,718；accesses 9,156,592（ld 170,004 / r 903,044 / rd 3,790,392 / fix 136,423 / w 701,389 / wr 2,568,159 / put 6,942 / bit 864 / expire 144 / base 22,225 / external 288 / next 856,718）；words 6,358,551；ports 314,233；links 14,401；events 433（INPUT 144、GATE 144、FETCH 144、ALLOC 1）。
- 工件：`micro_certification.jsonl.gz` 350,494B `44ec8a0c5785a554346124313aa59162fc12d6da5e4e5dacb0ff073d73df63e4`（逻辑 2,595,857B `97f4a67cae9a6a709ba58c6cfa0af358084146441dc9f83dc31f821403838440`）；`micro_certification_coverage.csv` 1,338,068B `50d528c9322071a2ab25891f5bb76bfb8c0053adcc10709338502777604b0280`；`micro_certification_summary.json` `9a94331d1fc1612d066ebbe6c4c4a4c97c8891306974f25fa2cde96d7e9029c0`；耗时 76.25s、RSS 355,884KiB（`micro_certification_run.json`，逐单元耗时/RSS 在 `micro_certification_resources.jsonl` `c10ac468f3deaf509a8a48517013ee2da40b05f11960e49146206e6b0fba7004`）。
- 边界：核验的是原 2448 单元真实微动作语义（既有冻结 checker 口径）；不证明完整控制/寄存器/资源因果语义，不做跨原件去重，不声明 I2 完整。

## 2. I-06 可执行依赖适配器（全 2448 unit）

`dependency_adapter.py` 生成 schema `D09-I06-dep-v1` 的微动作命名空间依赖记录（`MICRO`；与原观察事件 `D09-rom-word-v1` 严格分开），以 `(run, unit sha, index, step ordinal, access ordinal, atom ordinal)` 为身份，构建 Endpoint/VersionRef/Dependency/Coverage：读取/供值、暂存/提交、guard 拒绝、资源扣费、阶段 skip 均按真实 ROM 语义区分，不使用 ROM IP 或同值推断来源，每条边绑定真实 sidecar 原始见证与 I06 材料版本绑定字段。

- 全量总计：atoms 7,090,223、records 7,089,119、raw witness entries 6,358,551、witness refs 6,358,551、material reads 15,044、material writes 7,280、material changed 4,162、I06 bindings 28,325、divergence atoms 862、event refs 42,732、units 2448；逻辑流 5,032,904,518B（可由固定原件全量复算，未镜像；保留 9 个关键单元 158,776 条记录/112,874,157B 逐字节再审）。
- 依赖类：REG 4,462,117、RESOURCE 1,715,166、FIXED 856,718；角色含 exec_ip_read/threshold_read/rom_next/store_next_ip/work_remaining_debit/work_remaining_guard_read 各 856,718，r_read 903,044，w_write 701,389，fix_write 136,432，ld_read 170,703，base_derive 22,225，put_write 7,338，init_* 各 2,448/144，et al；相位入口 map `{ADMIT:0, AGE:1464, FINISH:7328, GATE:1645, INPUT:39, ISA:5626, SNAPSHOT:25}`。
- guard/控制：debit_guards 856,718 全接受；unit-start reserve guards 2,448、reserve_writes 144、external_length/word 各 144。
- 真实关键路径：ALLOC 事件 1（单元14，给 (slot1,epoch1) 92 格）；144 次 FETCH：1 advance、143 refuse（`alloc_fetch_outcomes.jsonl.gz` 145 行）；5 个原有 I06 预填夹具在 9 个关键单元中按原始访问保留与重核（单元 1/5/11/14/31/538/1082/2102/2113，记录数 100/11,854/33,032/1,359/689/33,359/33,193/33,336/11,854）。
- 显式 OPEN 旗标（不猜来源、不造依赖）：`OBSERVER_PRELOOP_READ_UNTRACKED` 5,040；`I06_SOURCE_PROJECTION_DIVERGENCE` 862（149 个单元，顶部 22:96、549:96、2113:94）；`NO_I06_MATERIAL_READ_RECORD` 639；`NO_I06_MATERIAL_WRITE_RECORD` 274；`SAME_VALUE_EXTRA_WRITEBACK` 274。
- 工件：`dependency_coverage.csv` 1,711,122B `edc58a2097ba10d22977e4d454e50e62d2398c2bfdd07e926d2efb24bc7b63de`；`dependency_coverage_matrix.csv` 33,722B `a534e440425fc9832b280bf04d254245f685c782431ba42568ac8b8e46e862cc`；`key_unit_dependencies.jsonl.gz` 3,852,294B `dbdfc35a23b4a3a014db88c16bac366115263c3014c9a425ec27710db7aa1ff9`（逻辑 `8ef8e1c59378065de0541983f9cfe5f6bf6599a8da0a86a91b22f4b7eda4c453`）；`alloc_fetch_outcomes.jsonl.gz` 7,157B `6db49ca75ae81b5c5e612ba25c04e388a636c49d336055c4f74d2cc0d78ed48f`；`dependency_schema.json` 12,311B `d8a16310ff6066a4cf220d7785459662692334d4063e293736071f7412469b80`；`dependency_summary.json` 5,882B `51183dc095e48587d878db5b773ba3887ffd6f314236263b06da3e6f75ae2ea3`；`dependency_manifest.json` `b7968b15e5443691cb5d9da5c023c129aa60547eed9a5571a7b9f06f34ef8c5c`；耗时 324.47s、RSS 493,828KiB。
- 边界：控制/寄存器/资源/生命周期仅有 schema 绑定与显式 OPEN 旗标，不是 I2 完整语义证明；矩阵、对照和统计不证明未来因果作用。

## 3. 拒绝探针与非干扰

`negative_checks.py` 使用已有合法原件副本执行 31 个真实探针（4 正控 + 27 拒绝），结果 `negative_results.json` 17,166B `a5af4deb60ffdc6773f3c069796f73773b70edef0766ed065a4f2a1ffbbc46c1`：

- 固定 checker（12 个）：3 个真实单元原复核 ACCEPT（单元 5/14/538）；9 个实际拒绝（错 root、错 unit SHA、错 index、错 sidecar SHA、缺 sidecar 文件、缺实际收据 KeyError、错 epoch 状态、错 step 序、错 control next；篡改均使 sidecar/metadata 哈希自洽后仍拒绝）。
- 依赖构建器独立验证器（19 个）：1 个全 9 关键单元 158,776 条记录原样 ACCEPT；18 个实际拒绝（错 root/unit SHA/record sidecar SHA/version 命名空间/wrong epoch/record 错序/重复记录事实/重复绑定时同原子/缺源版本/缺 I06 绑定记录/缺 raw witness/错 raw witness/错 event ref/同值不同源绑定值/伪造绑定值/缺 divergence 旗标/错 changed 位/错 step ip）。
- 非干扰：`noninterference_attestation.json` 158,822B `08b3aea9f6ba0ead8deb4a0e747d694d9367e82727754959d738fd9354620a81`；运行前后对 562 个文件（含原 M5 zip、原包 522 文件、m7tc/m7tail、仓库设计/观察器/旧 checker、I06 导出与结果、本目录语义工件）快照一致 `1e92b4dc082010f17f7b5d3781cf43a782141d09a358538d1003a1b522be3b4b`，`unchanged=true`；DB 只读副本 integrity=ok，确认水位前后均 `{u:2448,a:2448,rev:5040}`，无任何新 unit/advance/事务/参考。
- 两次确定性比对：`dependency_twoway.json`（`7b25a288a000721bfcb22cf708ee3dfbc47f1efb91cce3f26599070d23584f3b`）6 个依赖工件两次逐字节相同；`negative_twoway.json`（`793016776ab7ec4ed60701ff738d9482e8e640022188f8b9106f1b30c0d2781a`）`negative_results.json` 与 `noninterference_attestation.json` 两次逐字节相同。仅运行耗时/RSS 日志 `dependency_run.json`、`negative_run.json` 标为非确定性更新，未参与确定性比对。

## 未证义务（保持 OPEN，不升级）

- `I2_complete_NOT_CLAIMED`；完整控制/寄存器/资源依赖语义仅 schema 绑定且显式旗标；跨原件去重未完成；观察器 pre-loop 读未跟踪 5,040；未绑定材料额外写回/记录分块读旗标 639/274/274；I06 源投影分歧 862。
- 未运行任何新自然/反事实单位；功能、递归证书、ArmSpec、后生生产及任何正例因果问题未运行/未授权，需新授权新物理时留 OPEN 回 A；科学 9b/10、I1/I2 未过。
- D 独立审计尚未进行（执行者不代签）；本目录交付供 D 独立终点后审。
