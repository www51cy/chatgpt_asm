# D 独立审计 · U1-R 共享 ALLOC 作用（私有精化）

- 角色：D（独立审计，非 A）
- 受审提交/HEAD：`21e4b027a50c683bda4be7eae5f4fe7a04c6d66f`（PR#8 `research/u1r-packed-competition`；基线 `main` = `53f8302ac356f64e4cd6d45abd4c3308285b9789`；前审提交 `791edb15` 审计 `0034393a`）
- 受审范围：`791edb15..HEAD` 的 3 个提交（`d297172a` 冻结测试脚本、`326a884f` HANDOFF 预注册、`21e4b027` 实算证据与 A 裁决），涉及 7 路径：`CURRENT.md`、`artifacts/U1_R_UNIFIED/HANDOFF.md`、`SHARED_ALLOC_RESULT.md`、`shared_alloc/{SHA256SUMS,receipts.jsonl.gz,shared_alloc_result.json}`、`bases/U1-R/tests/verify_shared_alloc.py`。不含新自然运行、冻结物理/基座修改、公开入口或科学阶段裁决。

## 结论

**PASS（限定：固定归档 920 事件工程重演、私有共享 ALLOC 派生/合成与 `_compose_derived` 的域内等价性、证据哈希及报告数值独立复核）。**

提交范围与身份、归档前向/逆序 `prepare`、原合成器/固定字表/共享合成等价、前向与逆序终态检查点恢复、原 69-offer `CREDIT_REJECT` 保持、120 组 920 事件收据与原报告全部核心数值，均经 D 独立重跑与自写构造/随机测试成立；`bases/U1-R/src/`、冻结基座、`GRANT=53248`、公开 `u1r.step`、92 格与 `128/offer` 均未变。无阻断性数据错误，未发现需先修正才可接受本轮有限工程继承的缺陷；残余观察见第 5 节。

本 PASS **不签**：
- 自然运行/自然开局授权、新自然 step/fetch/恢复或把固定归档重演当自然谱系；
- D09/B2 验收、任何冻结基座/物理修改或旧能力替代；
- 公开入口 `u1r.step` 切换、法则替换或真实机器发布；
- `GRANT`、预算、`128/offer` 预留调整或删除；
- 92 格结构调整/删格/保护；
- D04 完整成本、Q、独立前像闭合或 scratch 界；
- 9b/10 或科学阶段升级；U10 保持有限有界，原信用/分配反证未解除。

## 1. 提交范围、预注册顺序与门禁（FACT）

- `git diff --name-status 791edb15..HEAD` 仅上述 7 项；`bases/U1-R/src/`、`bases/` 冻结基座、`decisions/`、`engineering/`、`tools/`、`.github/`、项目治理文档均无差异（`verify_shared_alloc.py` 为新增测试脚本）。
- 提交顺序：`d297172a` 仅新增固定脚本；`326a884f` 仅向 HANDOFF 追加数学命题、验收项与失败/边界条件，未含实算数值；`21e4b027` 才提交结果、收据、CURRENT/HANDOFF 实算文字。脚本在 `d297172a` 与 HEAD 字节一致。`shared_alloc_result.json` 的 `preregistered_commit=326a884fae4f3b4fa346a467b88f2df1efc2ffcd` 与 HANDOFF 预注册提交相符。
- `state.py` 在受审 HEAD 与 `791edb15` 中均为 `GRANT=53248`；公开 `u1r.step` 未改。
- 本地实际命令：
  - `python3 tools/test_root_contracts.py`：5 tests OK，exit 0（`python3 -I` 因隔离模式不加入脚本目录导致找不到 `check_repository`，属调用方式而非仓库缺陷）。
  - `python3 -I tools/check_repository.py`：`PASS`，exit 0（含 `raw_gzip_manifest`、`schemas`、`root_object_contracts`、`map_provenance` 等 11 项）。
  - `python3 bases/U1-R/tests/verify_shared_alloc.py /tmp/shared_alloc_recheck_1328143.json`：exit 0，无断言失败。

## 2. 证据、哈希与独立复算（FACT）

- 输入归档：G1 gz=`4b938e583df5334783964badc241ccb0b234dada79842f7012c4936964fab04c`、raw=`519b0ad2ba027f3aaaaa5a7f233427808ce6cf781aeae931a89763293747fa80`；formation gz=`8c4f34afa8188087a519b03521f256d0229e9aa2889fbd1e4c39eb4d4656e2db`、raw=`6e9cd98b0cdb761d6b71c3f2de7a488bf2da12944652054351d5c890e99bb0e0`；与结果 JSON `source` 及既有归档哈希一致。
- `shared_alloc/SHA256SUMS`：`receipts.jsonl.gz`=`b3a3d0339ff1440e7e3306d89e59a03a48942316611840f33962b1107d3efaac`、`shared_alloc_result.json`=`0767f6e87f62e234693f50a2c100fb43f1cddc363291e99736a210d146600a76`，与文件实测一致。独立解压 gzip 得 raw 820358 字节、SHA256=`4f1619ce01f7aa7ff9647b00220ac3dbefd8bcbf46a746fd3bc187a306b0c9b1`，与 JSON `receipts` 元数据及报告一致；gz 大小 55845 字节。
- 收据 120 行、920 记录（default 320 + formation 600），每条含 `tick/event_sha256/prepare(2 次，前向+逆序)/compose(2 次，word+shared)`；所有 `prepare`/`compose` 数组长度为 2。
- 独立重跑脚本：输出 JSON 与已提交汇总 JSON 的 `status/source/checks/archived_forward_totals/stress/original_credit_reject_preserved` **完全相等**；脚本输出 `records` 按 `json.dumps(obj,sort_keys=True,separators=(',',':'))+'\n'` 重序列化后与归档解压 raw **逐字节相同**（820358 字节）。
- 归档前向实测值复核：
  - 派生次数：`derive_calls=18207` + `alloc_reused=405` = 18612；`alloc_templates=347`。
  - 关系/逻辑请求不变：`offers=3544`、`logical_writes=10598`、`relations=2072`、`logical_requests=5742`、`request_read_checks=21395`、`conflict_fields=223`、`logical_accepted_requests=1644`。
  - 第一轮写处理 `5742→4094`（`word_requests=5742`、`shared_requests=4094`）；共享接受阶段实际写标记 `word=1644→shared=1335`，逻辑接受写仍 1644（报告只写“写处理 5742→4094”和“1644 逻辑接受写不变”，数值属实）。
  - 表访问：字加载 `302125→297962`（减 4163，约 1.38%），字保存 6239 不变，清零/清理各 25760 不变；字字段加载 `295744→291677`、字段保存 6139 不变。
- 固定夹具（16 条 = 4 夹具×4 permit）复核与报告一致：单 LIVE 全许可 23 offer/2369 逻辑写/103 第一轮写处理/字加载 `10139→1031`/23 接受，隔地址许可 11 接受且字加载仍 1031；双 LIVE 46 offer/4738 逻辑写/`46→2` derive/写处理 `4738→206`/字加载 `10510→852`（约 91.89%）/1 冲突字段/0 接受，报告明确标注并非分配成功；混合窗口全许可写处理 `2267→104`、字加载 `9732→1038`；三 LIVE 自 WRITE 69 offer 无共享、字加载 591 不变；同 actor 不同写作用负控冲突 1 字段、0 接受。
- 原 69-offer `CREDIT_REJECT`：重放事件相等且保持 69 offered；独立补充检查该 69 关系全为空写，`_compose_derived`/`word_compose`/`shared_compose` 顺逆序在 `permit=None` 与全拒下结果全等（accepted 69/0，结果一致）。须注意 `evolve_history` 在超信用时于合成前短路，脚本该处重演本身不执行合成；但结果事件/信用保持成立。

## 3. 共享派生/合成语义独立核对（FACT + 代码检查）

代码检查 `relations.derive` 与 `transition.prepare` 后确认：

- 当前 `derive` 中 op=0（ALLOC）仅依赖 `rows`、`occupied`、`active`、`t` 与 actor `j`，不读取 `arg`/源字四格值来决定写作用；无 HOLE 时同一 LIVE actor 各窗口的 `writes` 与非源字段读完全一致。源字四格读随窗口地址不同，仍逐关系保留；目标 FREE 行不等于 LIVE actor，且 `derive` 末尾把写目标前像并入 `reads`，共享保留这些读检查。
- `shared_prepare` 仅对 `dependencies is None` 路径执行共享；`dependencies` 审计路径直接回退原 `prepare`。复用关系重新附加各自源字四格 `reads` 并构造独立 `Rel`；非 ALLOC 或首 ALLOC 调用原 `derive`。未改 `Rel` 身份字段或事件结构。
- `shared_compose` 仅在 `r.kind=='ALLOC'` 且 `seen[r.actor] is r.writes`（同一不可变 `writes` 元组对象身份）时跳过重复聚合；先对全部关系建立全局冲突表，再逐关系判冲突与 `permit`；冲突关系不调用 `permit`；共享组冲突则组内各关系均拒绝；无冲突时每个关系独立 `permit`，接受元组保留每个关系，接受写标记每组只做一次；不同写作用或不同元组对象按原逻辑处理。读检查、逻辑请求/接受计数逐关系保留，输出、冲突排序、`Q_REJECT/COMMIT` 与 `_compose_derived` 一致。
- D 独立自写测试（不调用 A 的断言封装）：
  - 400 个随机合法状态（含 LIVE/STOPPED/FREE、混合 op 与部分 ALLOC 窗口、`unified`/`compat`、随机 tick、随机 CHILD/PARENT），其中 271 个发生 ALLOC 复用：`prepare` 前向/逆序与原函数完全相等，`_compose_derived`/`word_compose`/`shared_compose` 及逆序输入在 4 种 permit（全/无/actor0/隔地址）下全部 `(rows,accepted,conflict,status)` 相等，0 不一致。
  - 边界构造：无空槽 ALLOC 空写 23 offer（复用后 accepted 23/0/11 与逻辑接受数保持）；CHILD 为 `S=1` 的 ALLOC 空写同样全等；同 actor 同标签不同写作用负控冲突 1 字段、0 接受；同一 `Rel` 对象重复别名；冲突先于 `permit`（冲突时 `permit` 调用 0 次）；两个共享关系各自调用 `permit` 2 次；读前像失配双方均抛 `ValueError`；`STOPPED` 行不产生的 `None` 关系与原函数一致；`dependencies` 路径审计记录逐项相等（23 窗口测试）。
  - 读检查与资格/事件保留由 `prepare` 返回的关系元组逐字段相等及 `event_sha256`/归档事件逐字段相等直接验证。
- 域边界：`shared_compose` 对写值宽度做字段掩码检查并校验读键；合法 `derive` 输出值均在 `WIDTH` 位宽内（32/2/7/7/2/2/41/41/1、92×2、64），随机与归档测试未越界。共享依赖 `shared_prepare` 产出的同一 `writes` 对象；外部等值但不同对象不会共享（仍正确）。此等价仅绑定当前 ALLOC 语义、合法快照与私有调用约束，不覆盖其他 op 或未来物理变更。

## 4. 报告与治理文字核对

- `SHARED_ALLOC_RESULT.md` 与 `CURRENT.md`/`HANDOFF.md` 增量均把本轮限定为固定归档工程重演与私有精化，明确：不把压力 91.89% 当整机收益（真实归档字加载仅降 1.38%）；未计共享引用、排序、重建 reads、原始物理、许可、Q、发布、存储、原子执行与 scratch；保留 `GRANT`/128/offer、公开入口、92 格与原物理；原信用反证与完整 Q/独立前像保持 OPEN；U10 保持，9a 有界、9b/10 未证，无自然授权；PR#8 保持草稿；下一步倾向综合候选而非继续单 op 微优化。文字未超出已核实范围。

## 5. 残余观察（非阻断）

1. **产物生成方式延续前轮弱点**：`verify_shared_alloc.py` 直接输出含 `records` 的 JSON，不直接生成已提交的 `shared_alloc_result.json`（其中 `records` 被 `preregistered_commit`+`receipts` 元数据替换）与 `receipts.jsonl.gz`。D 已独立重建并确认逐字节一致，但复算入口便利性仍弱于单一脚本产物。
2. **SHA256SUMS 命名口径**：该清单列的是 `receipts.jsonl.gz` 的 gzip 文件哈希，raw 内容哈希写在 JSON 元数据与报告中；与 `word_competition` 既有约定一致且 `check_repository` 通过，仅与 AGENTS 第 10 条“列原文件名”的字面读法存在口径差异，非数据错误。
3. **计数口径**：所有数字为固定字表 payload 操作计数，非全机/D04 费用或 scratch。报告“写处理 5742→4094”指第一轮写处理，接受阶段共享实际标记为 1335（原 1644），逻辑接受写保持 1644；逻辑接受/读检查/资格未省略，但引用数字时应区分两阶段。报告未把这一差别写成收益，故不构成问题。
4. **共享身份机制**：以对象身份 `is` 判定共享写作用是私有 `shared_prepare` 契约；对未复用或外部等值不同对象不共享但语义正确。未来若 `derive` 的 ALLOC 语义或字段位宽变化，须重做等价性验证。
5. 920 事件复核包含前向/逆序终态检查点恢复，但不是完整独立前像证明或反事实搜索；本 PASS 不把归档重演外推为自然能力或完整成本闭合。

## 6. 边界

本次审计只读仓库/归档、在 `/tmp` 运行复算与自写测试，唯一写入为 `science/U1_R_UNIFIED/SHARED_ALLOC_AUDIT.md`，未提交、未改其它文件。若 A 修改脚本、结果、归档哈希、`CURRENT`/`HANDOFF` 科学结论，或后续改动 `bases/U1-R/src/` 与冻结物理/授权，须按新提交差异重新核验；本结论不构成第 6 节所列任何未签事项的授权。
