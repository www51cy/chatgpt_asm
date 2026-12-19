# D 独立科学审计：D04 整机 + 有界驻留有限历史候选

## 一句话结论

**本次独立审计未整体通过：F1（历史因果贡献）、F2（执行成本）、F3（观察完整性）在送审限域内 PASS；F4（长程恢复能力）为 PARTIAL，不通过。** 按送审清单的通过条件，四项全部 PASS 且无阻断反例才算通过，因此当前结论是 **NOT PASSED**。A 不得在 F4 补测并通过 D 复核前进入原始开局自然谱系计算。

这是 D 的独立审计结论，不代 A 作正式裁决/授权，也不自签 `READY`。原始开局零推进：本次审计零新增自然拍、零跑 204/145、零部署、未改冻结物理/候选/旧记录/HANDOFF。

## 审计对象与绑定

- 主对象：远端主线 `024353bb667f4e8095b891dfdd3602b0acfd49c2` 的 D04 整机 + 有界驻留有限历史（`long/`、`metered/`、`resident_history/`、`closure/` 证据与实现）。
- 继承提交：`ba594054e31de5627c2ab39d2e642a303453a20f`（`metered/`）、`1cd8730171bbe9fff440e14ce63c969888ff3227`（`resident_history/`）。
- 送审文本/清单由 `c29ffa69`、`a0b54c96` 重定向至远端整机；`024353bb..HEAD` 对送审目录只改了 `HANDOFF.md`、`unified/D_SUBMISSION.md`、`unified/D_SUBMISSION_MANIFEST.json`，主证据目录未变。
- 审计时验证 HEAD：`a0b54c967ad37dfc0a030e7161163bf74219f533`。
- 参考层：217 文件统一冻结候选（仅作基线/历史语义参考，不作为主对象）：manifest SHA `46458c7bb2679aafdcd5a816887cd24a3d747f648f9955ffff6199e785c719bf`，候选树 SHA `122462a95759516f208f7cd3a699d9c71fcaf0613d822f92a0eda01cbc02cda4`，仅补丁 `d04_composition.js`、`d04_isa_rom.js`。M5 CORE zip SHA `e8a13146289e9aabc1bd39d7e67314b17c4bea18a42c25827a540b5ddc42a766`，run200 `SHA256SUMS` SHA `95c2e19c063eebeb310658ba464c96dd1caa5012b8275de929d2b276ce7fb62c`。
- 主对象清单内 40 个证据文件、24 个实现文件 SHA256 全部逐字节匹配；各层 `SHA256SUMS` 全量校验通过（压缩层按解压内容校验且 gz 覆盖精确一致）。

## 独立性、方法与复算

- 审计方（D）未实施该候选，独立复算只在隔离目录 `/tmp/d09audit_whole_20261219/` 进行；为主对象做只读拷贝并只挂接只读基座依赖（`design/`、`bases/`、`local-archive/`、`artifacts/U1_FUTURE_STATE_CLOSURE/`），未改原仓证据。
- 在隔离副本中重跑三条送审复现脚本，全部退出 0，且各自全部 `diff`/校验和比对通过：
  - `resident_history/reproduce.sh`：约 3m06s，退出 0；
  - `metered/reproduce.sh`：约 3m39s，退出 0；
  - `long/reproduce.sh`：约 47.5s，退出 0。
- 独立只读校验器 `science/D09_I08_ORIGIN144_WHOLE_MACHINE/audit_verify.py`（不导入转移函数、不跑自然拍）重算提交绑定、清单/归档哈希、217 候选哈希、关键源码边界断言、跨层 JSON/JSONL/CSV 不变量；输出见同目录 `audit_verified.json`，`all_cross_checks_pass: true`。
- 因旧 D 审计记录已位于 `science/D09_I08_ORIGIN144/AUDIT.md`（提交 `dc0c256d`，M7-T-G/V2 范围），为不改写旧记录，本次整机审计另立目录 `science/D09_I08_ORIGIN144_WHOLE_MACHINE/`。

## 四项审计重点结论

### F1 历史因果贡献 — PASS（限域）

- 证据覆盖完整、同值历史关系可追溯：4352 合成单元 `long/verified.jsonl.gz` 逐行索引/相位/槽位/回执符合 17 步调度；最终状态/图像与 `metered/d05.json` 一致；`join.json`、`production.json`、`cause.json` 与 `resident_history` 交叉一致（含 actual 95 写覆盖 92 址、removed 115 写覆盖 1 址；同值来源差异干预在 31/3534/3568 处实际与对照的差分符合预期；授权 `[[47,0,1,1,91,0,91]]` 与 `[[3584,1,2,207,55,2,53]]` 及步长互质校验成立）。
- 因果归因仅限送审陈述：同值写来源记录确实承重，removed 对照填格 1 vs actual 92；但无 8000 拍真实自然谱系/自然出生/跨代交付结论，`naturalUnits=0`。

### F2 执行成本 — PASS（限域）

- 费用与消耗不变量独立复算通过：active 4096 / p=3 128 的 fee 规则、`used<=fee`、逐相位 cost 上限、回执 peak/history 上限、预算扣减与上限成立。
- 分层计量一致：`replay.json`（53660 行，maxCost 4553）、`consumption.json`（767 单元，otherDifferences=0、receiptDifferences=0、offset 1571、fetch 45、soft 7、alloc 0）、`ports.json`、`static.json`、`archived.json`、`audit.json`（4352 行、最大 unit 4927 字节、16 段）与 `long/result.json` 的 4280 段 + 136 尾单元全部对齐。
- 观察完整性与成本口径一致，无丢行/多余差异；但仅证明送审限域合成成本，不认证生产级长程吞吐。

### F3 观察完整性 — PASS（限域）

- 独立 Python `verify.py` 不导入转移/解码地址，逐字节从原始包重建并断言：2079 字节检查点、543+512×2 固定布局、fee/cost/峰值、填格/写/关系账、封存与授权、实际 92 填格 vs removed 1 填格、孙代 ops（actual 含 op7/8/2/3，removed 无）及峰值拍 17233；复算 `replay.csv.gz` 53660 行 `pre_diff=post_diff=0`。
- `resident_history` 的连续/测试/重启证据闭合：`corruptRejected=2079`（逐位单字节破坏拒绝）、`restarted=8656`、三项 stride 试验 `[91,0,1]` 与填格 `[6,1,6]`、age/epoch/seal/port/credit 断言与 `verified.json` 一致；`d05.jsonl.gz`/`long` 原始文件行数与哈希匹配。
- 观察口径清除了旧账本“同拍多指令”与逐行回归的混用：整机每槽每拍一指令；旧 53660 行只作静态对照，不嵌入原拍。

### F4 长程恢复能力 — PARTIAL（不通过）

已确认的部分（合成、零自然拍）：

- `long/result.json` 显示 1164296 单元调度中的 4280 段 + 136 尾单元；16 个归档段与名单一致；`truncated='EOFError'` 被捕获；恢复中断点 `[[48,'pending'],[272,'archive'],[3536,'archive'],[3585,'observation'],[4352,'archive']]`。
- `metered/d05.json` 中 8704 次请求、16 段、重开 `[272,3536,4352]`、两类单字节损坏拒绝、故障状态序列（48 unit/obs before → PENDING/OBSERVATION_INCOMPLETE；3585 unit after → OBSERVATION_INCOMPLETE；obs after → READY）逐项匹配 `authority_test.py` 的合成流程。
- `long/ledger.py` 绑定并仅内存修补 M5 `authority.py`（`b7a63dde…`）与 `d04_stream_archive.py`（`c3b5ebbb…`）的 1217 上限为 4352；根模式 Node 明确 `A(!natural,'WAIT_D')`、Python `advance` 断言 `mode=='fixture'`，不存在自然推进入口。
- 端到端合成测试覆盖了确认点前后进程杀死的 unit/obs 两种状态、重复确认、段轮转与重开、截断归档拒绝、来源 root 创建/冷开零推进。

不足与阻断：

1. **归档/回收崩溃矩阵缺失**：现有测试未在 archive 发布/确认/回收内部制造崩溃（body temp 写、fsync、hardlink、manifest 写/链接、archive confirm 前后、reclaim 中段）；`d04_stream_archive.py` 的 `.pending-*` 残留清理/隔离无测试证明。只证明“在确认边界杀进程可恢复”，未证明发布事务原子性与回收崩溃安全。
2. **M5 恢复/授权路径未在修补上界下实测**：`long/ledger.py` 绕开 M5 `serve()`/`recover()`，而 M5 自带 `recovery` 测试是旧 1217 上界密集合成测试；修补 1217→4352 后 `serve`/`recover`、完整负向矩阵（CAS 冲突、重复请求冲突、stale/alternate/locked/wrong-epoch、未确认 archive/reclaim 拒绝、overlap/source mismatch、双写者拒绝）未逐项复核到 4352 及长段场景。
3. **存储故障/模型边界未闭合**：盘满 ENOSPC、部分写、只读层、obs/归档中途损坏、真实掉电（I1 明确未建模）均无测试，且未在送审结论中形成可执行的边界契约；`D05_INTERFACE.md` 只声明崩溃抽象保留持久变量，不能替代恢复验收。
4. **不可信状态合法性仍是开放边界**：`resident_history/RESULT.md` 明说“未建立任意不可信状态的完整合法性证明”；对任意破坏检查点的拒绝只覆盖单字节破坏 2079 例与长度断言，缺少对恶意构造/截断/跨 run 身份混用的契约化测试或明确 trusted-digest 输入契约。
5. **端口标记语义等价性未独立固化**：首两程序字均为 `0022` 时回退 M5 端口行为的规则已有 21384 例记录，但该回退相对统一候选项的语义差与接受决定需要显式等价性/差异测试；
6. **长程吞吐与多写者/部署不在已证范围**：单写者本地实验、非部署服务；长程吞吐未认证。送审文本已明示，但 F4 要求未经补测前不能外推到原始自然谱系。

因此 F4 判 **PARTIAL**。按送审清单，A 在以下**零新增自然拍**的有界合成/恢复补测完成且 D 复核通过前，不进入原始开局自然谱系计算：

- 在合成模式（不推进领先自然根，不改变 origin/root tape）对 origin 创建/冷开及 archive 发布/确认/回收各内部崩溃点注入进程杀死，验证重启后恰好一次语义、状态/事件与检查点摘要一致、无丢失/重复单元、`.pending-*` 残留处理明确。
- 在修补 4352 上界下对 `long/ledger.py` 与 M5 `serve()`/`recover()` 两条路径跑完整负向矩阵（重复/冲突确认、stale/alternate/locked/epoch、未确认 archive/reclaim 拒绝、overlap/来源不匹配、双写者），并覆盖 ≥16 段轮转与重开。
- 增加存储错误注入（部分写、ENOSPC、只读、归档/obs 损坏）或将其明确写入不复现的模型边界；把真实掉电/设备故障 I1 作为显式外部边界登记。
- 固化不可信检查点输入契约：要么补齐恶意构造/截断/跨 run 身份混用的拒绝测试，要么把“只接受可信摘要检查点”写入恢复接口与验收前提。
- 为端口标记回退规则补齐与统一候选的等价/差异测试并记录接受决定。
- 所有补测仅合成、零自然拍、不得改写既有主证据；通过后由 D 复核更新 F4 结论，再按 A 的正式裁决进入原始自然谱系计算。

## 边界声明

- 本次审计未创建任何自然拍、未运行 204/145、未部署、未改冻结物理/候选/既有证据，也未改 `CURRENT.md`/`HANDOFF.md`。
- 主证据状态维持审计前状态；D 不自签 `READY`，通过条件未满足，整体结论 **NOT PASSED（F4 PARTIAL）**。
- 本结论只覆盖 `024353bb` 绑定主对象在送审限域内的证据与实现；对主对象改动后，本审计不自动延续。
