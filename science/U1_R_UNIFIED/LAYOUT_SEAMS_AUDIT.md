# D 独立审计 · U1-R 92格结构反演第一项（跨角色四格窗口过滤反事实）

- 角色：D（独立审计，非 A）
- 受审提交/HEAD：`9a1828e3296d993413c4b78f40367e608099c1de`（远端 `origin/research/u1r-layout-seams` 同 SHA；基线 `main` = `9025b4f90772007716a74ec19e2545eff14414da`）
- 受审范围：`main..HEAD` 的 3 个提交、固定 G1 40×8 归档窗口五臂反事实证据、脚本口径、报告/CURRENT/HANDOFF 文字与边界；不含新自然运行、冻结物理/基座修改、公开入口或科学阶段裁决。

## 结论

**PASS（限定：固定 G1 归档工程反事实、证据完整性与结论边界复审）。**

A 声称的 320 原事件精确重现、五臂 1600 轨迹拍逆序/恢复、1280 匹配前界反事实、五臂签名/LIVE/状态与冲突统计、40881→40882 因果见证及拒绝全部过滤候选，均由 D 在 `/tmp` 独立复算与证据逐行核对成立；未发现脚本越界、证据篡改、物理/基座改动或结论超出预注册/实测边界。

本 PASS **不签**：
- 自然运行/自然开局授权、新自然 step/fetch/恢复，或把工程归档切片当作自然谱系；
- D09/B2 验收或任何冻结基座/物理修改；
- 公开入口 `u1r.step` 法则替换；
- 92 格结构调整、删窗/增格或指定窗口/地址保护；
- 9b/10 或科学阶段升级；
- U10 完整成本/Q、独立谱系前像或 D04 完整物理成本闭合。

后续若修改源码、测试或形成证据，需按新提交差异重新核验。

## 1. 提交范围、分支身份与门禁（FACT）

- `git rev-parse HEAD origin/research/u1r-layout-seams main`：
  - HEAD = `9a1828e3296d993413c4b78f40367e608099c1de`；
  - `origin/research/u1r-layout-seams` = 同 HEAD；
  - `main` = `9025b4f90772007716a74ec19e2545eff14414da`；`git merge-base main HEAD` = `9025b4f9…`。
- `git log --oneline main..HEAD`（3 提交，按序）：
  1. `cf0127b7` A: pre-register fixed 92-trit layout seam counterfactual runner（新增脚本）；
  2. `f08c5c8f` A: preregister architecture inversion from actual mixed-role relation seams（HANDOFF 预注册）；
  3. `9a1828e3` A: reject layout-seam filtering on 1600 fixed engineering trajectory ticks; archive exact evidence（结果/证据/CURRENT/HANDOFF）。
- `git diff --name-status main..HEAD` 仅 11 项：`CURRENT.md`、`artifacts/U1_R_UNIFIED/HANDOFF.md`、`LAYOUT_SEAMS_RESULT.md`、`layout_seams/{SHA256SUMS,layout_seams_result.json,5 个 .jsonl.gz}`、`bases/U1-R/tests/verify_layout_seams.py`；未改 `bases/U1-R/src/`、`decisions/`、`engineering/`、`science/`、`mathematics/`、`tools/`、`.github/`。
- 基线源码核对：`bases/U1-R/src/u1r/{__init__.py,state.py,physics.py,relations.py,resources.py,transition.py,observe.py,continuity.py}` 与 `main` 逐文件 SHA256 全等；`artifacts/U1_R_G1/world.jsonl.gz` 与 `SHA256SUMS` 在 `main` 与 HEAD 哈希相同（gz=`4b938e58…04c`，raw=`519b0ad2…fa80`）。
- 门禁实际结果（本地执行，无联网；partial clone 无需 fetch/代理）：
  - `python3 -B tools/test_root_contracts.py`：5/5 tests OK，exit 0。
  - `python3 -B tools/check_repository.py`：11 项全部 PASS，exit 0（含 `raw_gzip_manifest`、`package_manifest`、`schemas`、`root_object_contracts`）。
  - 附加 `python3 -B -I bases/U1-R/tests/verify_single_engine.py`：`BOUNDED_SINGLE_ENGINE_PASS`，冷重演 40 窗/320 拍/320 恢复，旧回归字节一致。

## 2. 证据清单、解压核验与独立复算（FACT）

### 2.1 SHA256SUMS 与 gzip 解压

- G1 输入：`artifacts/U1_R_G1/world.jsonl.gz` 解压 320 行，40 组（20 原生段 × `compat`/`unified` 两 profile）× 8 拍；raw gz 与解压内容哈希均与官方 `SHA256SUMS` 及结果 JSON `source_gzip_sha256`/`source_raw_sha256` 一致。
- `layout_seams/SHA256SUMS` 按「原文件名 → 解压后逻辑文件内容哈希」逐条核验 **5/5 通过**，每臂 320 行：
  - `baseline.jsonl` = `53bd590d…a7e5`（gz=`eb33d8a3…034e`）
  - `seam40.jsonl` = `993bcb3c…8418`（gz=`6a875463…7756`）
  - `seam44.jsonl` = `03030c64…a7e9`（gz=`e01bc964…2951`）
  - `both_seams.jsonl` = `47a7dba9…0b75`（gz=`ea934132…078a`）
  - `ordinary_control.jsonl` = `9381d884…635f`（gz=`b759d764…5cb1`）
- 已提交 5 个 gzip 容器哈希与 `layout_seams_result.json` 的 `raw_sha256[*].gzip` 逐一相等；`layout_seams_result.json` 的 `input_commit`、`arms`、`source_*` 与仓库/归档一致。

### 2.2 独立复算（不导入 A 的验证脚本）

- D 在 `/tmp/d_audit_layout/recompute.py` 自行实现归档读取、哈希核验、过滤包装（仅对 `transition._compose_derived` 的组合调用过滤 `r.address`）、签名/首填提取、匹配直接统计与逐窗聚合，复用同一公开 `u1r` 物理内核；脚本输出 `ALL RECOMPUTATION ASSERTIONS PASS`。
- 实际核对值：
  - `baseline_event_exact = 320`：40×8 基线事件与 G1 归档逐字段全等（`st.enc` 比较）。
  - `trajectory_reverse_restore = 1600`：5 臂 × 320 拍，前向/逆序事件相等，完整检查点 `World.restore` 与状态/摘要一致。
  - `matched_same_input_offer_cost = 1280`：4 个干预臂 × 320 拍在精确基线前界同拍配对，`pre_rel`/`offered`/`activated`/`cost` 均与基线相等。
  - 5 臂共 1600 行已提交原始事件与 D 独立重算事件逐行（含全部字段）全等；`windows` 40 项、`summary`、`direct`、`baseline_seams`、`checks` 与已提交 JSON 完全相等。
- 过滤位置核验：源码 `prepare` 产生 `offered`，`evolve_history` 先计算 `delta/support/eligible`，仅在最终 `_compose_derived(X, eligible, t)` 处组合；所有 `offered` 关系地址均为 4 的倍数（`derive` windows 为 `range(0/48,92,4)`），故 blocked `(40,)` 精确对应四格窗 40..43、`(44,)` 精确对应 44..47；材料输入、GATE、扫描、预算、offer 与激活均未被过滤，与预注册一致。
- 五臂汇总实际值（与报告表格一致）：

| 臂 | 基线签名 | 保持/丢失/新增 | 全窗末LIVE | unified末LIVE | 直接状态改变/320 | 直接冲突改变/320 | 直接首填丢/增 |
|---|---:|---|---:|---:|---:|---:|---:|
| baseline | 19 | 19/0/0 | 10 | 0 | — | — | — |
| seam40 | 19 | 19/0/0 | 10 | 0 | 2 | 2 | 0/0 |
| seam44 | 19 | 18/1/1 | 10 | 0 | 1 | 2 | 0/0 |
| both_seams | 19 | 18/1/1 | 10 | 0 | 4 | 4 | 0/0 |
| ordinary_control | 19 | 19/0/0 | 10 | 0 | 5 | 2 | 0/0 |

  - 每臂直接 `live_delta = 0`，`ticks = 320`。
  - `baseline_seams` 实际计数：40 窗 offered（ALLOC 6/HALT 4/LOAD 3/NEXT0 1/READ 1/WRITE 1）、activated（HALT 4/LOAD 3/NEXT0 1/READ 1/WRITE 1）、accepted（HALT 4/READ 1/WRITE 1）；44 窗 offered（ALLOC 1/HALT 3/LOAD 1/READ 2/SET0 2/WRITE 3）、activated（HALT 3/LOAD 1/READ 2/SET0 2/WRITE 3）、accepted（HALT 3/SET0 1/WRITE 3）；`firstfill_producer_44 = 1`。

### 2.3 40881→40882 见证核验（FACT）

- 窗口：`store/writer/segments/000000694961-000000695232.jsonl.gz`，`unified`，`source_boundary = 694977`，拍 40881..40888。
- baseline 40881：`conflict = [[1,2],[1,4]]`；`offered` 含 `(actor=1, address=16, ZERO0, writes=[[[1,2],0]])` 与 `(1,44,SET0,[[[1,2],29]])`；两者因字段 `(1,2)=P0` 异值均未进入 `accepted`，槽1 `P0` 前/后均为 **29**。
- seam44 40881：`conflict = [[1,4]]`；`accepted` 含 `(1,16,ZERO0,[[[1,2],0]])`，槽1 `P0` 29→**0**。
- baseline 40882：`firstfill = [[0,29,0]]`，`accepted` 含 `(1,36,WRITE,[[[0,38],0]])` 与 `(1,76,WRITE,[[[0,38],0]])`（`M+29=38`）；seam44 40882：`firstfill = [[0,0,0]]`，对应写 `(0,9)`（`M+0=9`）。签名由 `(40882,0,2,29,0)` 变为 `(40882,0,2,0,0)`，即窗口 44 排除造成跨拍供址变化，当拍匹配反事实 `lost/gained firstfill` 均为 0。
- 44 窗实际首填生产者唯一记录：`store/writer/segments/000000701761-000000702032.jsonl.gz` `unified` `source_boundary=701777` 拍 41287，`actor=1, address=44, kind=WRITE`，填充 `slot0, k=29, value=0`；与报告“一次实际首填生产者”一致。

### 2.4 A 脚本复跑与复现观察

- 在 `/tmp` 复跑 `python3 -B -I bases/U1-R/tests/verify_layout_seams.py /tmp/d_audit_layout/a_run`：exit 0，checks 为 320/1280/1600；解压后的 5 份 `.jsonl` 与已提交证据逐字节相同，结构化结果除 `raw_sha256[*].gzip` 外全部字段相同。
- **观察（非阻断）**：本机 Python 3.13.5 的 `gzip.compress(..., mtime=0)` 写 gzip 头 OS 字节 `0xff`，已提交容器为 `0x03`，故复跑生成的 gzip 容器字节及 `raw_sha256[*].gzip` 不同；A 已提交的 gzip 与其记录的 gzip 哈希自洽，且协议规定的 `SHA256SUMS` 是按解压原名内容核验，5/5 通过。若需跨 Python 版本容器级字节复现，应固定 gzip 头 OS 字节或只记录/比较解压内容哈希。
- **观察（非阻断）**：`layout_seams/SHA256SUMS` 仅覆盖 5 个原始账本，不含 `layout_seams_result.json`、`LAYOUT_SEAMS_RESULT.md` 或脚本哈希（部分历史清单同时列源码/脚本/结果）；这些文件由 Git 提交固定，不影响本次证据核验与门禁，但清单覆盖范围较窄。

## 3. 文字一致性、边界与残余事项

- `CURRENT.md:15` 与 `HANDOFF.md:88-96` 的记录与复算数值一致：三臂保留/丢失/新增、全窗与 unified 末 LIVE、普通对照、40881/40882 witness 均属实；预注册提交先于结果提交（`cf0127b7`/`f08c5c8f` 先于 `9a1828e3`）。
- `LAYOUT_SEAMS_RESULT.md` 的 7 个相对链接均存在；结论明确限制为限定工程反证：“不宣称完成全部92格结构反演”“非新独立谱系”“并非证明某位数必须保留”“U10完整成本/Q及独立前像OPEN，9a有界，9b/10未过”“没有自然运行许可”“D独立审计待完成”。裁决拒绝所有过滤候选符合预注册成功条件（须同时保持旧首填全保且统一 LIVE>0；实际无任何臂满足），且没有把 seam40 的保签名写成全功能等价。
- **边界观察 1（compat 半区无干预）**：`compat` profile 的窗口从 48 开始，故 40/44 窗过滤在 20 个 compat 组（160/320 拍）上是结构性无操作；实际有效干预只发生在 20 个 unified 组（160 拍/臂）。报告中的“五臂1600轨迹拍/同前界/320”等总计仍准确，且未对外声称 compat 受干预，但后续解释不应把数值外推到 compat 或归档窗口之外。
- **边界观察 2（普通对照解释范围）**：普通对照仅测试单一窗对 `(0,4)`，可证明该匹配少扫描对照不改善统一 LIVE、状态改变不必然导致首填丢失；不能单独作为“任意少扫描”或总体统计推断。预注册已如此限定，报告与裁决未越过该边界。
- **未完成/OPEN（维持不变）**：U10 完整成本/Q 与独立前像仍 OPEN；9a 有界、9b/10 未过；本轮零自然拍，仅是固定 G1 归档上的工程反事实与已有段内因果见证，不构成新自然谱系、全部 92 格结构反演完成、4 格最优或当前布局不可改的证据；未改冻结物理、GRANT、公开入口或科学阶段。

## 4. 审计结论与不签范围

- **最终：PASS（限定）**。无阻断项；上述观察项保留供后续记录与复现注意。
- 证据命令可复算入口：`python3 -B -I bases/U1-R/tests/verify_layout_seams.py /tmp/layout-seams-new`（与已提交解压内容/结构化结果除 gzip 头 OS 字节外一致）；独立复算见本报告第 2 节（脚本位于 `/tmp/d_audit_layout/recompute.py`，仅审计用，未入库）。
- 不签范围：自然运行、D09/B2、冻结物理修改、公开入口切换、92 格结构调整、9b/10 或科学阶段升级；亦不签 D04 完整成本/Q/独立前像闭合。
- 本次审计仅绑定提交 `9a1828e3296d993413c4b78f40367e608099c1de`；除本报告文件外未修改仓库其他文件，未执行 `git commit`。
