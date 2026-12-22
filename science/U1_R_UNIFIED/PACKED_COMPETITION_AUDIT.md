# D 独立审计 · U1-R 有界竞争表示候选（packed competition）

- 角色：D（独立审计，非 A）
- 受审提交/HEAD：`a014cb7dc1e2b7fdc02889f775b7b3f9070c9aa5`（PR#8 `research/u1r-packed-competition`；基线 `main` = `53f8302ac356f64e4cd6d45abd4c3308285b9789`；`git merge-base main HEAD` = `53f8302a…`）
- 受审范围：`main..HEAD` 的 3 个提交（`a3c62dbf` 预注册、`41222861` 预注册/接受前审计、`a014cb7d` 实算与证据），`artifacts/U1_R_UNIFIED/PACKED_COMPETITION_RESULT.md`、`packed_competition/{packed_competition_result.json,receipts.jsonl.gz,SHA256SUMS}`、`CURRENT.md`/`HANDOFF.md` 增量与 `bases/U1-R/tests/verify_packed_competition.py`。不含新自然运行、冻结物理/基座修改、公开入口或科学阶段裁决。

## 结论

**CONDITIONAL PASS（限定：固定归档工程重演的 920 事件精确性与私有竞争组合表示的有限等价性复审）。**

A 声称的 920 归档事件逐字段精确重现、逆序事件等同、前向完整检查点恢复、69 offered `CREDIT_REJECT` 保持、102 字段/383 值位+204 标签位/1761 逻辑载荷位计算，以及私有 `packed_compose` 与 `u1r.relations._compose_derived` 的域内等价性，均经 D 独立复算与代码核对成立；`main..HEAD` 只改测试脚本、证据、`CURRENT.md`、`HANDOFF.md`，未改冻结基座、`bases/U1-R/src/`、`GRANT` 或公开 `u1r.step`。

条件：`PACKED_COMPETITION_RESULT.md` 与 `packed_competition_result.json` 中的 `control_reserved_bits: 128` / `remaining_after_control_reserve: 159`（报告文字“扣除128位控制保留后余159位”）在 D04 原件中**没有依据**，须删除或改标为未证假设；已证实的只有 `2048-1761=287` 这一算术余量，且报告自身已声明 1761 位只是逻辑载荷、不是 scratch/成本闭合。核心等价与重演结论不依赖该数字，故不判 BLOCKED；但该字段作为实测数值写入 JSON 会误导后续预算判断，须修正后方可按本 PASS 引用。

本 PASS **不签**：
- 自然运行/自然开局授权、新自然 step/fetch/恢复或把工程归档切片当自然谱系；
- D09/B2 验收或任何冻结基座/物理修改；
- 公开入口 `u1r.step` 法则替换、`GRANT`/预算/`128/offer` 调整；
- 92 格结构调整、删格或指定地址/关系保护；
- D04 完整控制/成本/Q/独立谱系前像闭合，或“1761<2048 即预算可行”；
- 9a 以外的 9b/10 或科学阶段升级。

## 1. 提交范围与门禁（FACT）

- `git diff --name-status 53f8302a..HEAD` 仅 7 项：`CURRENT.md`（+2 行）、`artifacts/U1_R_UNIFIED/HANDOFF.md`（+11 行）、`PACKED_COMPETITION_RESULT.md`、`packed_competition/SHA256SUMS`、`packed_competition/packed_competition_result.json`、`packed_competition/receipts.jsonl.gz`、`bases/U1-R/tests/verify_packed_competition.py`。
- 未改 `bases/U1-R/src/`、`bases/` 冻结基座、`decisions/`、`engineering/`、`tools/`、`.github/`；`state.py` 中 `GRANT=53248` 未变；公开 `u1r.step` 未改。
- 门禁本地实际结果：
  - `python3 tools/test_root_contracts.py`：5 tests OK，exit 0（`python3 -I` 会因 `import check_repository` 找不到同目录模块而失败，属 `-I` 路径语义，不是仓库缺陷）。
  - `python3 -I tools/check_repository.py`：exit 0，`PASS`（含 `root_object_contracts`、`schemas`、`map_provenance`）。
- `verify_packed_competition.py` 本地实际执行（输出到 `/tmp/audit_new_packed.json`）：exit 0，无 stderr。

## 2. 证据文件、哈希与独立复算（FACT）

### 2.1 输入归档

- G1：`artifacts/U1_R_G1/world.jsonl.gz` gz=`4b938e583df5334783964badc241ccb0b234dada79842f7012c493696f4fab04c`、raw=`519b0ad2ba027f3aaaaa5a7f233427808ce6cf781aeae931a89763293747fa80`，解压 320 行，与结果 JSON `source` 字段一致。
- formation：`artifacts/U1_R_UNIFIED/formation_integration_world.jsonl.gz` gz=`8c4f34afa8188087a519b03521f256d0229e9aa2889fbd1e4c39eb4d4656e2db`、raw=`6e9cd98b0cdb761d6b71c3f2de7a488bf2da12944652054351d5c890e99bb0e0`，解压 600 行，与结果 JSON 一致。

### 2.2 收据与已提交结果

- `packed_competition/SHA256SUMS` 声明 `receipts.jsonl` = `9ed7fb3a…49f0`；D 独立解压 `receipts.jsonl.gz`（45040 字节，gz sha=`a6f74e9f…e699`）得到 raw 恰好 120 行、SHA256=`9ed7fb3ac38095d39748f34805cb8abab1d6ab63897bc4750f985e9cb94499f0`，与 `SHA256SUMS` 及 JSON `receipts_sha256.raw/gzip` 一致。
- 120 组 = 40 default（320 事件）+ 80 formation（600 事件），共 920 条事件收据；每事件 `stats` 长度为 2（前向 + 逆序两次组合调用），共 1840 条统计记录。
- D 独立重跑 A 脚本后，按报告所述线编码 `json.dumps(r,sort_keys=True,separators=(',',':'))+'\n'` 重新序列化脚本输出 `receipts`，得到字节串与归档解压 raw **逐字节相同**；脚本输出除 `receipts` 外的全部字段与已提交 `packed_competition_result.json`（去掉 `receipts_sha256`）**完全相等**。
- 收据重算最大值与 JSON 一致：`relations=31`、`read_checks=753`、`requests=541`、`accepted_requests=321`、`conflict_fields=4`、`packed_bit_length=1709`、`field_visits=306`。
- 920 事件复核由脚本断言 `st.enc(event)==st.enc({k:ref[k] for k in event})`，D 运行通过；`reverse_restore=920` 计数来自对前向终态执行 `World.restore(n.checkpoint())==n` 的断言（逆序仅比较事件/状态相等，未显式调用逆序恢复；见残余观察）。

## 3. `packed_compose` 与 `_compose_derived` 独立等价性检查（FACT）

D 在 `/tmp` 自写测试（不依赖 A 脚本的断言逻辑），对公共 `_compose_derived` 与候选 `packed_compose` 比较 `(rows, accepted, conflict, status)`：

- 构造臂全部通过：空集合；单值；同值多关系；异值冲突；冲突关系带其他字段（整关系拒绝）；混合多关系；零写关系；`permit=False` 全拒；按 actor 的 `permit`；`Q_REJECT`（`S=3`、`P0=100` 位宽内但非法、`FAULT=1`、非 FREE 行 `S=0`）；`permit=None` 时同值写零冲突；合法非 FREE 边界状态（来自 `verify_formation_cost.boundary`）上的单写/冲突/同值/同值幂等/Q 拒绝均等价。
- 实际派生域 1500 次随机测试（关系键 `(actor,address)` 唯一，符合 `derive` 每个窗口至多一关系）全部 `a==b==reversed(b)`，0 不一致。
- 位宽：`WIDTH` 长度 102、和 383（`E32,S2,P0/P1 7,R0/R1 2,PARENT/CHILD 41,FAULT1,M92×2,BORN64`），与 `state.legal` 的值域逐一相符；`3*(383+2*102)=1761`。最大位宽写与冲突写实测 `packed_bit_length` 分别为 1208/1697（含值 2^64-1、2^41-1、2^32-1），未越界。
- 域边界：写入值超出字段位宽（如 `FAULT=2`）时 `packed_compose` 抛 `ValueError`；`_compose_derived` 无此宽度检查但结果会由 `legal` 拒绝。合法派生的实际写值均在位宽内，故域内一致；报告已明确该限定域。
- 细微差异（实际引擎路径无影响）：`_compose_derived` 无变化时经 `patch` 返回原 `rows` 对象身份，`packed_compose` 总是构造相等新元组；若输入含重复 `(actor,address)` 键，`accepted` 元组顺序按稳定排序依赖输入序（原函数同样如此），`derive` 不产生重复键，实际域内顺序无关成立。

## 4. 69 offered 边界与重演口径（FACT）

- 脚本在 `verify_formation_cost.boundary('unified',0)` 上重建 `CREDIT_REJECT` 且 `len(offered)==69`，与原归档事件相等；D 复跑确认。
- 需注意 `evolve_history` 在 `base+fixed+compare>GRANT` 时在调用 `_compose_derived` **之前**短路为 `CREDIT_REJECT`，因此该边界上“patch 后重演相等”并未实际执行 `packed_compose`；真正的 `packed_compose` 比较来自脚本随后对固定 pre-rel 的显式 `_compose_derived` vs `packed_compose` 调用。该压力例 `requests=0`、`packed_bit_length=0`（69 条均为无写/空写关系），未覆盖写聚合路径；报告已如实写明“该例全部槽占满，69 条关系在此实际无写请求，不能当作最坏写集合或一般 scratch/费用验证”。all/none permit 与顺逆序比较结果一致（accepted 69/0，conflict 0）。

## 5. 残余观察与需修正项

1. **无出处的 128 位控制保留（需修正）**：`PACKED_COMPETITION_RESULT.md`“扣除128位控制保留后余159位”与 JSON `control_reserved_bits:128`、`remaining_after_control_reserve:159` 未在 D04 原件中找到依据。仓库 D04 原件为：`design/D04_ARCHITECTURE.md:78` 2048 scratch 设计分配 1946、余 102；`design/D04_ARCHITECTURE.md:110` / `CURRENT.md:382-383` GATE 参考布局 1923/2048（余 125）。`128` 在 U1-R 中是 `FORMATION_PER_OFFER=128` 的信用预留，不是位保留。已证实的仅为 `2048-1761=287` 的纯算术差，且 1761 未含控制、存储、遍历、Q、原子发布。建议删除 `control_reserved_bits`/`remaining_after_control_reserve` 两字段及文字，只保留 287 并维持“非闭合”声明。
2. 提交产物（summary JSON、gzip、`SHA256SUMS`）不是 `verify_packed_competition.py` 直接生成或校验的；脚本只输出含 `receipts` 的完整 JSON，summary 编码/压缩/哈希绑定依赖报告文字说明。D 已独立复算确认三者一致，但复算入口的可验证性弱于 LAYOUT_SEAMS 的脚本口径。
3. 检查点恢复仅对前向终态断言 920 次；逆序重演断言事件与状态相等，未显式做逆序检查点 `restore`。
4. “37 旧首填+2 新增、两组统一 LIVE 增量保持”是既有形成证据经事件精确等同继承的结果，本脚本未重新计算该统计；“920 事件逐字段相同”是脚本直接断言的，足够支撑继承推理但不等于新算该统计。
5. 920 事件逐字段精确重现已核实；新增原件仅为 120 窗事件 SHA 与两次组合计数（stats），未重复归档事件字节，符合报告描述。

## 6. 边界

本次审计只读仓库/归档与执行本地脚本与测试，唯一写入为 `science/U1_R_UNIFIED/PACKED_COMPETITION_AUDIT.md`。审计对象为固定归档的工程重演与私有组合表示，不构成自然运行证据、D09/B2 验收、冻结基座或物理修改许可、公开入口切换、92 格结构变更、GRANT 变更、D04 完整成本/Q/独立前像闭合、9b/10 或科学阶段升级。若 A 按第 5 节第 1 项修正报告/JSON 或后续修改源码/脚本，须按新提交差异重新核验。
