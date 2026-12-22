# D 独立审计 · U1-R 固定工作字竞争表（word competition）

- 角色：D（独立审计，非 A）
- 受审 HEAD：`0034393ab423a55b382382c1e5af4c3ff6143bef`（PR#8 `research/u1r-packed-competition`；基线 `main` = `53f8302ac356f64e4cd6d45abd4c3308285b9789`；`git merge-base main HEAD` = `53f8302a…`）
- 审计范围：增量 `9194d0e4..HEAD` 的 5 个提交（`b66d5125` 勘误、`c8726a29` 脚本事先、`2e11f801` HANDOFF 预注册、`72e82c65` 实算与证据、`0034393a` 文字澄清）；前置 D 审计 [PACKED_COMPETITION_AUDIT.md](PACKED_COMPETITION_AUDIT.md) 绑定 `a014cb7d`、提交 `9194d0e4`。核对 `artifacts/U1_R_UNIFIED/{PACKED_COMPETITION_RESULT.md,WORD_COMPETITION_RESULT.md,word_competition/*,packed_competition/*,HANDOFF.md}`、`CURRENT.md`、`bases/U1-R/tests/{verify_packed_competition.py,verify_word_competition.py}`。

## 结论

**PASS（限定：仅固定字表工程等价、访问计数与前置勘误闭合的增量复审）。**

前置 D 条件已实际闭合：`b66d5125` 从报告、汇总 JSON 与复算脚本删除无依据的 `control_reserved_bits: 128` / `remaining_after_control_reserve: 159`，仅保留 `2048-1761=287` 并明确为纯算术差、非可用余量；旧受审提交 `a014cb7d` 仍在历史中，原 `packed_competition` 收据、`SHA256SUMS`、D 审计文件在本区间未改；重跑 `verify_packed_competition.py` 后解压收据原始 SHA256 仍为 `9ed7fb3ac38095d39748f34805cb8abab1d6ab63897bc4750f985e9cb94499f0`。

新增的 28×64 位固定字竞争表结论经 D 独立重跑与原函数对照成立：920 归档事件（320 默认 + 600 形成）逐事件、正序/逆序及正逆检查点恢复保持，原 69-offer `CREDIT_REJECT` 保持，306 字段 187272 次读回核对与 9 组预置压力组合通过，收据原始字节与汇总字段逐项复现；独立测试见表/等价检查。5 个提交只改测试、证据、`CURRENT.md`、`HANDOFF.md`，未改 `bases/U1-R/src/`、冻结基座、`GRANT`、公开 `u1r.step` 或 92 格/授权结构。

本 PASS **不签**：
- 自然运行/自然开局授权，或把归档工程切片当作自然谱系；
- D09/B2 验收或任何冻结基座/物理修改；
- 公开入口 `u1r.step` 替换、`GRANT`/预算调整或删除/改变 `128/offer` 预留；
- 92 格结构调整、删格或指定地址/关系保护；
- D04 完整控制/成本/Q/独立前像闭合，或把 28 字/1792 位/256 位算术差当作整机 scratch/费用可行；
- 9a 以外的 9b/10 或任何科学阶段升级；不批准 PR#8 并入 main。

## 1. 前置条件与提交范围（FACT）

- `git log --oneline 9194d0e4..HEAD` 恰 5 提交：`b66d5125`、`c8726a29`、`2e11f801`、`72e82c65`、`0034393a`，无 merge。
- `git diff --name-status 9194d0e4..HEAD` 共 10 路径：`CURRENT.md`、`HANDOFF.md`、`PACKED_COMPETITION_RESULT.md`、`packed_competition_result.json`（均 M）、`WORD_COMPETITION_RESULT.md`、`word_competition/{SHA256SUMS,receipts.jsonl.gz,word_competition_result.json}`、`verify_word_competition.py`（均 A）、`verify_packed_competition.py`（M）。`bases/U1-R/src/`、`bases/`（除上述两个测试脚本）、`decisions/`、`engineering/`、`tools/`、`.github/`、`design/` 相对 `main` 与相对 `9194d0e4` 均 0 字节变化；`state.py` 的 `GRANT=53248` 未变；公开 `u1r.step` 未改。
- `b66d5125` 对 `packed_competition_result.json` 仅删 `control_reserved_bits` 与 `remaining_after_control_reserve` 两字段；`PACKED_COMPETITION_RESULT.md` 改为“纯算术差287位；并未证明这是实际可用余量”；`verify_packed_competition.py` 一行删除对应两键。`PACKED_COMPETITION_AUDIT.md`、`packed_competition/receipts.jsonl.gz`、`packed_competition/SHA256SUMS` 相对 `9194d0e4` 无差异。
- 独立重跑 `python3 -B -I bases/U1-R/tests/verify_packed_competition.py /tmp/d_audit_packed_result.json`：exit 0，无 stderr；按行 `json.dumps(r,sort_keys=True,separators=(',',':'))` 重建收据 120 行/280236 字节，与归档解压 raw 逐字节相同、SHA256=`9ed7fb3ac38095d39748f34805cb8abab1d6ab63897bc4750f985e9cb94499f0`（gz=`a6f74e9f…e699`）；除 `receipts` 外的汇总字段与已提交 JSON（去 `receipts_sha256`）全等。
- 门禁本地实测：`python3 tools/test_root_contracts.py` → 5 tests OK、exit 0（`python3 -I` 下因 `import check_repository` 同目录路径不可见而 ModuleNotFoundError，属调用方式，非仓库缺陷）；`python3 -I tools/check_repository.py` → `PASS`、exit 0（含 `root_object_contracts`、`schemas`、`map_provenance`）。工作树审计前 clean。

## 2. 固定字表实算独立复核（FACT）

- 独立重跑 `python3 -B -I bases/U1-R/tests/verify_word_competition.py /tmp/d_audit_word_result.json`：exit 0，无 stderr，17.1 s。
- 由重跑输出按行 compact JSON 重建收据：120 行、378320 字节、SHA256=`98031d05510f19810e049f68b49b4cd50887a549d21a485f70f4ad65668fad61`，与归档 `receipts.jsonl.gz` 解压 raw **逐字节相同**；gz 47248 字节、SHA256=`2c9969dba160df96ead72bb70504a147e810ba269b722720a3ced6ef0741bdae`，与 `word_competition/SHA256SUMS` 所列一致；`word_competition_result.json` SHA256=`5ebcb10d71dd16e65891e7b635ca2686a06276d65e9661a3a8ceb3f8902a4fee` 亦与清单一致。汇总 JSON 与重跑输出的 `table/checks/archived_peaks/field_test/stress/original_credit_reject_preserved/source/status` 全等；JSON 额外字段 `preregistered_commit=2e11f801…` 与 HANDOFF 预注册提交相符，`receipts` 哈希元数据与文件相符。
- 表几何：`len(WIDTH)=102`、`sum(WIDTH)=383`；306 字段（3×102），标签 612 位 + 值 1149 位 = 1761 位；`WORDS=28`、`28×64=1792` 存储位，尾部未用 31 位（`BITS%64=33`，`Table.finish` 断言末字 `>>33==0`）；`2048-1792=256` 仅为算术差（报告已声明非可用余量）。共 14 个字段跨 64 位字边界（先标签平面 612 位、后值平面）。
- 逐字段测试 `field_test`：306 字段各置位/清零，每个状态读回全表 306 字段（value+tag），核对数 2×306²=187272；统计 `field_loads=374544`、`field_stores=1224`、`cross_word_field_loads=8568`、`cross_word_field_stores=28`、`word_loads=384364`、`word_stores=1252`、`word_clear_stores=28`、`word_cleanup_stores=28`，与实现公式一致。
- 归档事件：320 default + 600 formation = 920；每事件 `stats` 恰 2 条（前向/逆序组合），收据共 1840 条统计。全部统计满足 `word_loads=field_loads+cross_word_field_loads+field_stores+cross_word_field_stores`、`word_stores=field_stores+cross_word_field_stores`、清零/清理各 28，0 例外。分量峰值与 JSON `archived_peaks` 一致：`word_loads=1935`、`word_stores=429`、`field_loads=1590`、`field_stores=417`、`cross_word_field_loads=24`、`cross_word_field_stores=12`、`requests=541`、`accepted_requests=321`、`relations=31`、`conflict_fields=4`、`request_read_checks=753`（报告已声明分量峰值不保证同拍）。脚本断言每事件 `st.enc(event)` 与原归档相等、正逆状态/事件相等，并对 `n` 与 `rn` 均执行 `World.restore(checkpoint)==state`，920/920 通过。
- 原 69-offer 边界：`boundary('unified',0)` `replay` 得 `CREDIT_REJECT` 且 `len(offered)==69`，其 pre-rel 69 关系实测 writes=0、reads=414；patch 前后事件/状态保持。压力量化来自 `stress()`：
  - `one_live_two_free_alloc`：23 ALLOC、2369 写请求；all/actor0 接受 23（`word_loads=10139`、`word_stores=311`），none 接受 0（7562/208），conflict 0，均 `COMMIT`。
  - `two_live_one_free_alloc`：46 ALLOC、4738 写请求、1 冲突字段、全部关系因冲突拒绝（accepted 0，status 仍 `COMMIT` 非分配），三 permit 的 `word_loads=10510`、`word_stores=216`。
  - `three_live_self_write`：69 WRITE offer、69 写请求；all 接受 69（591/9）、actor0 接受 23（541/7）、none 接受 0（516/6），conflict 0，均 `COMMIT`。
  - 9 组均另含清零/清理各 28；均与 `_compose_derived` 正序、反序相等。

## 3. 独立等价与访问计数测试（FACT）

D 自写 `/tmp` 测试（不复用 A 脚本的断言逻辑）对公共 `_compose_derived` 与 `word_compose` 比较 `(rows, accepted, conflict, status)` 及 stats：

- `Table`：306 字段逐一写最大位宽值/标签（含 64 位 BORN 至 bit 1760）并读回，末字高 31 位恒 0，`finish()` 后 28 字全零；越界位置/位宽/负值/非 int（含 bool/float）均拒绝；跨字字段读写计数递增；14 个跨字字段与手算一致。
- 组合：空关系（`field_loads=306`、`word_loads=306`、无写、清零/清理 28）；对 3 行×102 字段逐字段单写（306 组，含跨字字段）均正序/逆序/原组合器相等；冲突、同值多写、同值幂等、写回原值、关系内重复键（异值/同值）、冲突关系带其他字段、其他关系写非冲突字段；`permit=None/全允许/全拒绝/actor0`；`Q_REJECT`（`P0=100` 超合法域、live 行写 `S=0`、`FAULT=1`、材料格写 `3=HOLE`、`S=3`）返回原 rows 与相同冲突；`BORN=2^64-1` 在 `t=MASK` 下提交一致；过期读、非法字段键、越界宽值（`FAULT=2`、`P0=128`、`BORN=2^64`、负值）均按域拒绝（`word_compose` 对越界宽值抛 `ValueError`，`_compose_derived` 无宽度检查但原 `legal` 拒绝，域外差异不影响归档/合法派生域）。
- 访问计数合理性：对非跨字字段单写手算 `field_loads=310`、`field_stores=3`、`word_loads=313`、`word_stores=3`、`requests=1`、`accepted_requests=1`，实测吻合（`put` 内读改写计入 `word_loads`；`word_clear_stores=28` 为建模初始化，`cleanup` 直接清零并计数，报告已声明计数非 CPU 指令/非 D04）。
- 有界随机：固定种子 400 组，唯一 `(actor,address)`、0–5 关系、每关系 0–4 写、值取 0/1/随机/满位宽，混合 permit，`word_compose` 正序/反序与 `_compose_derived` 全部 0 不一致；输入 rows 未被修改。
- 脚本 `stress()` 夹具独立重建确认：三组 `X` 均 `st.legal`，关系种类分别为 23/46/69 条 ALLOC/WRITE，写请求数 2369/4738/69 与报告文字一致。

## 4. 文字与结论边界核对（FACT）

- `WORD_COMPETITION_RESULT.md`、`CURRENT.md`、`HANDOFF.md` 对数值的描述与独立重跑/JSON 一致：28 字/1792 存储位/1761 有效位/31 未用位、306 字段/187272 核对、920 事件及正逆恢复、9 组压力（2369/4738/69 写、23/46/69 offer、23/4738 等接受与冲突数）、1935/429 峰值、10510/216 压力访问、69-offer `CREDIT_REJECT` 保持。
- 边界声明到位：明确 256 位（及继承的 287 位差）仅为算术差、非可用余量；明确访问计数不是宿主 CPU 指令或 D04 全费用；明确未精化宿主排序、关系对象/读取集合、输出行、许可判定、事件记录、完整 Q、原子发布与工作字微操作；明确不修改公开入口/物理/GRANT/128/offer/92 格、不启动自然运行、9a 有界、9b/10 未过、U10 保持、独立前像 OPEN。未发现过度宣称或把有限等价当整机成本闭合的文字。
- 预注册次序：脚本及其压力夹具在 `c8726a29` 固定，HANDOFF 预注册在 `2e11f801` 引用该脚本提交并定于结果前，结果在 `72e82c65` 提交，之后脚本未改；`0034393a` 仅把 HANDOFF 的“47xx”精确为“4738”，与收据一致。

## 5. 残余观察（非阻断，不改本 PASS）

1. 与原审计同源：`evolve_history` 在 `base+fixed+compare>GRANT` 时先于 `_compose_derived` 短路 `CREDIT_REJECT`，故原生 69-offer 边界上 patch 后的重演不实际执行 `word_compose`；该边界仅证明事件/状态保持，且其 69 关系写数为 0。有写压力的 69-offer 路径由独立 `three_live_self_write` 压力覆盖。报告/文字未声称边界重演调用了 `word_compose`，表述可接受。
2. 汇总 JSON（含 `preregistered_commit`、`receipts` 哈希元数据）与 gzip 包装不是 `verify_word_competition.py` 直接产出的；脚本只写含 `records` 的结果。D 已独立确认重建收据与 gzip 解压 raw 逐字节一致、汇总字段与重跑一致；属复算入口便利性弱点，非数据错误。
3. 清零/清理与访问计数是字段访问器模型约定（初始化零数组计为 28 次 clear，清理直接置零计 28 次 cleanup，`put` 的读改写计入 load），不是硬件指令计量；报告已限定为字段/字访问计数且非 D04 费用。`unallocated_arithmetic_difference_to_2048: 256` 键名中 “unallocated” 易被误读，报告文字已明确仅为算术差、非可用余量。
4. `field_test` 是对同一 `Table` 实现的穷举读回（每状态读全表 value+tag），验证布局不串位与跨字正确；不是独立物理故障注入。`word_compose` 与 `_compose_derived` 在越界宽值/重复键/无变化对象身份上存在已披露或实际域外差异；合法派生域与归档重演内一致。

## 6. 边界

本次审计只读仓库/归档并执行本地脚本与测试，唯一写入为 `science/U1_R_UNIFIED/WORD_COMPETITION_AUDIT.md`，未改其他文件、未提交、未推送。审计对象为固定归档工程重演与私有竞争表示的有限等价，不构成自然运行证据、D09/B2 验收、冻结基座或物理修改许可、公开入口切换、92 格结构变更、GRANT 变更、D04 完整成本/Q/独立前像闭合、9b/10 或科学阶段升级。若后续修改源码、脚本、归档或报告/JSON 任一绑定内容，须按新提交差异重新核验。
