# D 独立审计 · U1-R 私有统一 packed trial 候选（等价、无新能力）

- 角色：D（独立审计，非 A）
- 受审提交/HEAD：`72e40c3e8dd0cf71ecda378f410692fd1dfb1bb4`（`A: correct packed trial per-step stats (forward/reverse separate)`；前序 `2be88267`、基线 `6b134e22`）
- 受审范围：`git diff 6b134e22..72e40c3e` 的 7 个路径——新增 `bases/U1-R/src/u1r/packed_trial.py`、`bases/U1-R/tests/verify_packed_trial.py`，以及 `artifacts/U1_R_UNIFIED/{PACKED_TRIAL_RESULT.md,PACKED_TRIAL_SHA256SUMS,packed_trial_result.json}`、`CURRENT.md`、`artifacts/U1_R_UNIFIED/HANDOFF.md`。工作树干净。
- 未修改：冻结基座 U1/L567/I08、`bases/U1-R/src/u1r/{__init__,state,transition,relations,resources,physics,observe,journal,continuity}.py`、公开 `u1r.step`、`GRANT=53248`、`128/offer` 预留、92 格布局及自然授权。

## 结论

**CONDITIONAL PASS（限定：固定归档 920 事件工程等价、私有 shared ALLOC + 28×64 位表语义、单步访问统计、哈希与 69-offer 信用边界独立复核成立；条件仅为 A 修正 `CURRENT.md` 中残留的翻倍旧峰值数字）。**

A 声称的 920 事件（320 默认 + 600 formation）逐字段精确、正逆/检查点恢复、单步统计 `offers=35/derive=46/alloc_reused=9/logical_writes=542/relations=31/requests=318/word_loads=1178/word_stores=429` 且前向=逆向、固定 GRANT 合法 69-offer 边界仍 `CREDIT_REJECT`（cost 46532、余 credit 6716、后态等于 `pre_rel`、无 accepted）均经 D 在 `/tmp` 独立重跑/自写测试/源码核对成立；未发现语义错误、越界修改或过度能力宣称。等价与"无新能力、停止优化路线"结论成立。

**条件（须修正，非阻断核心证据）**：`CURRENT.md` 第 17 行仍写"单步峰值70 offer/62关系/2356字加载"，与同一 HEAD 的 `PACKED_TRIAL_RESULT.md` / `packed_trial_result.json`（本审计独立复现）的 **35 offer / 31 关系 / 1178 字加载** 矛盾；70/62/2356 恰为正逆两次调用值之和，正是 `72e40c3e` 提交信息所称已纠正的"forward/reverse separate"前旧口径。`CURRENT` 是唯一长期科研追踪页，须改为单步单向前向=逆向的 35/31/1178（或明确区分口径）；核心候选结论不依赖此数字，故不判 BLOCKED。

本结论 **不签**：
- 自然运行/自然开局授权、新自然 step/fetch/恢复，或把固定归档工程重演当自然谱系；
- D09/B2 验收、任何冻结基座/物理修改或旧能力替代；
- 公开入口 `u1r.step` 切换、公开包默认导入该候选或真实机器发布；
- `GRANT`、预算、`128/offer` 预留调整或删除；
- 92 格结构调整/删格/保护；
- D04 完整成本、完整 Q、scratch 上界或独立前像闭合；
- 9b/10、科学阶段升级或新整机能力增量；U10 保持有限有界，原成本/信用反证保留。

## 1. 范围、身份与门禁（FACT）

- `git diff --name-only 6b134e22..72e40c3e` 仅上述 7 路径；`git status --short` 为空。`packed_trial.py` 在不被显式导入时不在 `sys.modules`，`import u1r` 后 `u1r.evolve_history.__module__=='u1r.transition'`（独立子进程核对）；`__init__._core_source_pins` 不包含新模块，故默认机器身份不变。
- `sha256sum -c artifacts/U1_R_UNIFIED/PACKED_TRIAL_SHA256SUMS` 7 项全部 OK：`packed_trial.py=0118c133…a9551`、`verify_packed_trial.py=dee44f12…75127`、`packed_trial_result.json=5a8bb258…eca2`、`PACKED_TRIAL_RESULT.md=c71958d9…22cdc`、`relations.py=431f3f6e…24eeb`、`resources.py=64ea91b4…9ce59`、`transition.py=fde052e5…f28a05`；与 JSON `source_sha256` 一致。
- 独立运行（本地命令）：
  - `python3 -B tools/test_root_contracts.py`：5 tests OK，exit 0（`python3 -I` 因隔离模式不含脚本目录而找不到 `check_repository`，属调用方式）。
  - `python3 -B -I tools/check_repository.py`：`PASS`，exit 0（entry_and_links、design_inventory、package_manifest、raw_gzip_manifest、tracked_caches、root_hygiene、payload_manifest_scope、dead_workflow_references、schemas、root_object_contracts、map_provenance 全 PASS）。
  - `python3 -B -I bases/U1-R/tests/verify_packed_trial.py /tmp/packed_recheck.json`：exit 0，输出 JSON 与已提交 `packed_trial_result.json` **逐字节相同**。
  - `python3 -B -I bases/U1-R/tests/verify_single_engine.py`：exit 0，`BOUNDED_SINGLE_ENGINE_PASS`，320 默认 G1/G0 精确/逆序/恢复/拆分、46 prior intervention、EOF/非法 history 拒绝保持。
  - `verify_formation_integration.py`（600 拍旧回归）与 `verify_expression_holdout.py`（280 拍留出）在本 worktree **无法整跑**：其 `source_pins.json` 指向的 `artifacts/D09_I08_ORIGIN144/cloud_natural_data/objects/*` 原始对象不在仓库 checkout（`find` 0 命中），缺输入即 stopped，未越界改代码或造数据；作为残余事项保留。600 拍 sealed 归档事件本身已由下述独立重演核验。

## 2. 源码语义独立核对与自写测试（FACT）

- `packed_trial.shared_prepare`：仅 `dependencies is None` 走共享路径，否则委托原 `transition.prepare`。ALLOC（op=0）分支不读取四字 `arg`；对同一 actor 同一 `rows`/`tick`/`occupied`/`active`，任一含 `(0,0)` 且无 3 的窗口都走相同 child/空闲槽选择与写作用，所以模板 `writes` 复用成立；复用关系为每个窗口重新拼回本窗四格 `reads`（`common` 仅去除了首窗四格；不同 4 格窗口不重叠），并保留 `Rel` 独立对象与排序；非 ALLOC/首 ALLOC/child 状态 1 空写情形均与原 `derive` 一致。逆序在列表构建后 `reverse`，与原 `prepare` 顺序一致。
- `packed_trial.shared_compose`：先全量校验 reads 与字段/类型、构建竞争表（EMPTY/SINGLE/CONFLICT），再按 `(actor,address)` 排序逐关系判冲突→`permit`→接受；冲突关系不调用 `permit`；共享仅对 `r.kind=='ALLOC' and seen[actor] is r.writes`（同一写元组对象身份）跳过重复表标记，但每个关系仍独立 `permit`、独立计入 `accepted`；空写、停止行 `None` 关系、不同写值冲突、多关系冲突重复、排序、冲突列表顺序、`patch` 等值结果、`legal` 失败时 `Q_REJECT` 返回 `(rows,(),conflict,'Q_REJECT')` 均与原 `_compose_derived` 对齐。写作用域内合法 `derive` 输出值均在 `WIDTH` 位宽内。
- `Table` 28×64 位布局独立验证：306 字段、`BITS=1761`、`WORDS=28`、`itemsize==8`；对全部 306 字段写入随机值/标签并逐字段回读、最大掩码值写入回读，覆盖跨字字段（`cross_word_field_loads=28`、`cross_word_field_stores=14`）与相邻字段隔离，全部通过；`finish` 清 28 字并断言高 31 位零。`prepare_primary stats` 只在传入 dict 时累加；每次调用独立 dict 无隐式全局累积。
- 自写独立测试（`/tmp/audit_check.py`，未依赖 A 验证脚本断言）：
  - 4 类构造合法边界（全零 ALLOC、混合 op、STOPPED 行、S=1 子体空写）× `unified/compat` × token 0/ABSENT × 正逆：`shared_prepare` 与 `transition.prepare` 9 元组逐项相等；`evolve_history` 与 `transition.evolve_history` 的 after image、完整 `Trace` 及 `base_cost/compare_cost/delta/support/eligible` 逐项相等，正逆重复调用 stats 稳定；共 96 项通过。
  - 44 项合成器对照：真实派生关系全量/逆序/子集/空集 × 4 种 permit，及自构空写、同值重复、异值冲突、跨 actor、非法 BORN 触发 `Q_REJECT`、共享重复等，输出 `(rows,accepted,conflict,status)` 全等；stale read/非法键/非 int 值异常行为一致。
  - 观察：`shared_compose` 对超位宽写值显式抛 `ValueError('outside derived-write domain')`，原 `_compose_derived` 无此检查（可能落入 `legal` 拒绝）；经核对任何合法 `derive` 输出都不会越界，属不可达私有直调差异，非路径等价缺陷。

## 3. 关键数值独立复算（FACT）

- 独立解压 `artifacts/U1_R_G1/world.jsonl.gz` 与 `artifacts/U1_R_UNIFIED/formation_integration_world.jsonl.gz`：formation gzip SHA256=`8c4f34af…656e2db`、raw SHA256=`6e9cd98b…99bb0e0` 与报告一致；320 + 600 行，分组 40×(8) 与 80 组共 600 事件。根 `G1 World` 摘要与每事件 `before` 校验通过。
- 对全部 920 事件独立重放 packed 前向、packed 逆向与原 `transition.evolve_history`（`formation_trial` 按归档标签）：
  - 逐事件完整 `Trace` 字段（token/active/occupied/after_input/releases/gates/pre_rel/offered/accepted/conflict/status/cost）、`base_cost/compare_cost/delta/support/eligible` 与观测 event 及归档 event 逐字段相等；`default_exact=320`、`formation_exact=600`、`reverse_restore=920`；
  - 前向与逆向 `G1 World` 检查点 `restore` 均等式通过；每事件前向 stats 与逆向 stats **逐项相等**（920/920），重复调用不串值；发生 `prepare_alloc_reused>0` 的事件 120 个。
  - 独立汇总单步最大值与提交 JSON `maxima` 完全相等：`prepare_offers=35`、`prepare_derive_calls=46`、`prepare_alloc_reused=9`、`prepare_alloc_templates=2`、`prepare_logical_writes=542`；`compose_relations=31`、`compose_logical_requests=541`、`compose_requests=318`、`compose_request_read_checks=753`、`compose_accepted_requests=115`、`compose_logical_accepted_requests=321`、`compose_conflict_fields=4`、`compose_aggregate_reused=3`、`compose_conflict_reused=3`、`compose_mark_reused=2`、`compose_word_loads=1178`、`compose_word_stores=429`、`compose_field_loads=766`、`compose_field_stores=417`、`compose_cross_word_field_loads=6`、`compose_cross_word_field_stores=12`、`compose_word_clear_stores=28`、`compose_word_cleanup_stores=28`。这些是私有 payload 访问/请求计数，**不是** D04 完整费用或 scratch 界。
- 固定 GRANT 合法边界（`verify_formation_cost.boundary('unified',0)`，零自然拍）独立重放：packed 与原 `transition` 完整 trace/image 相等；`offered=69`、`status='CREDIT_REJECT'`、`cost=46532`、`credit=6716`、`accepted=()`、`conflict=()`、`after.base.rows==pre_rel`，观测 event 同值；未改 `GRANT=53248` 与 `128/offer` 预留（`transition.py` diff 为空）。
- 仓库内独立脚本输出与提交 JSON 相同且过哈希核对；报告 `PACKED_TRIAL_RESULT.md` 正文所列 35/46/9/542/31/541/318/753/115/4/1178/429/6/12/28/28 与 JSON、独立复算一致。

## 4. 报告/治理文字与边界核对

- `PACKED_TRIAL_RESULT.md`、`HANDOFF.md` 增量与 JSON：将候选限定为私有等价工程对照，明确无新能力、无自然运行、未改公开入口/GRANT/128/冻结物理/92 格，明确 69-offer 固定 GRANT 仍拒绝且完整 D04 成本、Q、scratch、独立前像未闭合，停止单点表示优化路线；未发现过度宣称或把访问计数写成 D04 成本。
- `CURRENT.md` 唯一不一致：`**2026-12-22 A · 统一私有候选综合实算…**` 段的"单步峰值70 offer/62关系/2356字加载"仍是 `72e40c3e` 纠正前数值（等于前向+逆向两次之和），须按第 1 节条件的 35/31/1178 修正；同段其余数值（920 精确/恢复、69-offer 46532 余 6716、128/offer 未改、等价无新能力）与实测一致。

## 5. 残余观察/阻断项（非核心阻断）

1. **条件项**：`CURRENT.md` 上述 70/62/2356 残留数字需 A 纠正（D 不代改）。
2. **旧回归整跑缺口**：`verify_formation_integration.py`（600 拍）与 `verify_expression_holdout.py`（280 拍留出）依赖的 `artifacts/D09_I08_ORIGIN144/cloud_natural_data/objects/*` 原始对象不在本 worktree，无法端到端重跑；320 单引擎回归已重跑 PASS，600 formation 归档事件已独立逐字段重演 PASS，280 留出结论本轮未独立复算，标为未复核残余。
3. **私有直调差异**：`shared_compose` 对越界写值抛 `ValueError`，原 `_compose_derived` 无显式宽度检查；合法 `derive` 路径不可达，属私有 API 防御差异。
4. **计数口径**：`word_clear_stores/word_cleanup_stores=28` 是表初始化/清理的记账常数（`array('Q')` 初始化未逐次 `store`），全部数字仅 payload 访问/逻辑请求，不是物理 ROM 指令、宿主内存或 D04 成本。
5. **有限验证边界**：本审计对 920 归档、构造边界、随机表位域与源码推理支持"在该私有候选与当前合法 ALLOC 语义下等价"，不是一般动力学定理或独立前像/反事实证明；若后续改变 `relation.derive`、字段位宽、公开入口或预算，须重新核验。

本次仅写入 `science/U1_R_UNIFIED/PACKED_TRIAL_AUDIT.md`，未改其他仓库文件、未提交；复算脚本与临时输出均在 `/tmp`。本审计不构成上述未签事项或后续自然运行/结构变更的授权。
