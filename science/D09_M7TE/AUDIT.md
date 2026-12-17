# D · 独立科学审计员｜M7-T-E 剩余13拍（132..144）接续准入冻结候选增量审计

审计日：2026-12-17。审计对象：A 提交 `190627daa410892af75d597e224326434be9c9ab`（`artifacts/D09_M7_TAIL_ADMISSION_PREREG/m7te/` 9 项清单；含 `continue2227.py`、`PROTOCOL.md`、`README.md`、`RESULT.md`、`SHA256SUMS`、`qualification.json`、两组拒绝日志）；输入实际 closed131 源 `1f27df4d6f38dabe3404aaf62298de909a027136`，D 已审闭合后审 `a2eb51a9dcf1e8c2ff8390eeda5a75faaa5f959f`（`science/D09_M7TD_CLOSED2227/AUDIT.md`），D 前轮 READY `14fef6414c097ddb05fc3e499858ec5267eff363`；冻结依赖 `m7tc/closure.py` `c8893a78…`、`m7tc/resume.py` `340c996a…`、`m7tail/tail.py` `e1b23cdf…`（由既有已审依赖根复核）。D 未修改 A 文档、候选源码或任何 M1–M7 证据；未执行 `run` 正向路径、未创建合法批准、未新增单位/参考/权威事务。

## 一句结论

D 在全新依赖根 `/tmp/d09_m7te_audit`（使用既有已审 M5/M6-A/M7/M7-I/M7-R/M7-T/M7-T-C 依赖、A 的 `m7te` 原件及 D 通过精确增量已复算的 closed2227 2312 文件场）独立运行 `continue2227.py qualify`：退出 0，输出与提交 `qualification.json` **逐字节相同**（SHA `f7455b68…`）；缺批准与旧闭合批准两负例均退出 1、`NO_NEW_AUTHORIZATION`、未创建工作目录，行号 31/32/73/118 与现行源码一致。源码静态审查确认新 wrapper 只继承已闭合 2227 边界、独立 `TAIL_*`/`tail-*` 命名空间、明确单拍参数、写标记先于 recover、换用 `closure.py`/`resume.py` 身份并保留旧停止标记与原日志；未发现阻断缺陷。D 对 `190627d` 冻结候选的**准入资格与源码适配给 READY（限域，增量准入）**。此 READY **不是 live 运行授权**：不授权 132..144（221 新单位）、不授权推进 2228、不授权第九组发布或重算/重放旧拍；A 须读取本提交后另行绑定授权；0 新增 machine advance，M5 仍唯一正式权威，9a 有界、9b/10 与 I1/I2 未过，冻结物理、CI/部署暂停。

## 1. 身份绑定与清单

- 候选文件 SHA256 与 `m7te/SHA256SUMS` 一致：`continue2227.py` `9493ecef63db31c9d650cc3283a67da6ac2fafdede6b3bc6250d28530027e172`、`PROTOCOL.md` `5fc26356…`、`README.md` `483549e9…`、`gate_missing.log` `6fd43351…`、`gate_old.log` `5fefa14c…`、两 stdout 均为空 `e3b0c442…`、`qualification.json` `f7455b6840a9d5659493263bc93e7ac45e2b8fec5b2e1cb4c15ce1567d4c0864`。
- 依赖：`closure.py` `c8893a78…`、`resume.py` `340c996a…`、`tail.py` `e1b23cdf…`、`m5/run/integrated/authority/ledger.db` `a5e78b40…` 与 D 既有已审依赖根一致；`continue2227.py:13-14,26` 自身显式 pin 前两项与 M5 原账本，`closure.configure` 内继续 pin tail 与 M7-I/M7-R 来源身份。
- 离线包：`SHA256SUMS` 第 4 行 `dependency/ASM_M7_TD_CLOSED2227_complete_CORE.zip`（声明 SHA `646f9d86…`）与 A 声明 M7-T-E 完整 CORE（`c109975b…`，78875601 B，10 成员/9 清单）未在 Git 或本轮同步主机 `/tmp` 出现；D 本轮未核这两个 ZIP 打包哈希，全部实质输入使用 Git 候选原件与 D 已独立复算的 closed2227 2312 文件场/停止证据（见 OBS-2）。

## 2. D 独立复算（实际运行）

1. **`qualify` 独立复算**：在 `/tmp/d09_m7te_audit` 以 `continue2227.py qualify /tmp/d09_m7td_closed2227_final <evidence目录>` 运行，退出 0；stdout 与提交 `qualification.json` `cmp` 逐字节相等（SHA `f7455b68…`）。输出：`status=READY_2227_ZERO_ADVANCE_WAIT_D`；token `u=2227,a=2227,v=4585,unit=d906a843…,archive=8a778448…,locked=false`；head `{index:2227,digest:d906a843…,state:4f45980a…}`；`history_rows=2227`、`requests=4585`、`leases=65`、`source_and_copy_files=2312`、`new_advances=0`、`new_authority_transactions=0`；五负例 `advance/confirmUnit/observe/packSegment→NO_ADVANCE_AUTHORIZATION`、`publish→NO_PUBLICATION_AUTHORIZATION`；源与临时副本均 2312 文件且未变（源 DB 仍 `ceeae690…`）。该复算真实打开只读 `recover` 并校验完整 2227 历史、旧 publication g=7 与 4585 请求，非仅重放静态 JSON。
2. **门拒绝负例**：`continue2227.py run <source> <evidence> <work> <approval> 132` 对（a）不存在的 approval 与（b）旧闭合批准 `payload/logs/approval.json`（`de3dc13b…`）均退出 1，`ValueError: NO_NEW_AUTHORIZATION`，未创建工作目录（`/tmp/m7te_gate_missing_work`、`gate_old_work` 均不存在）；拒绝位置分别在 `gate` 的 approval 存在性与 decision/range/source/closure/post/DB/INV/root/prior 字段检查，与提交 `gate_missing.log`/`gate_old.log` 除宿主路径前缀外行号逐行对应（31/32/73/118）。D 未生成合法批准、未运行 `run` 正向路径。
3. **入口与配置**：`continue2227.py` 语法通过；`import closure as c` 成功；`c.t.p`/`need`、`p.ROOT`、`p.DB` 绑定既有 M5 配置；`configured(True/False)` 设 FD 软限 512、pin 目录并 `m.reset()`；`source_check` 校验 `inventory.json` SHA `bdeab730…`（2312 文件）、源 DB `ceeae690…`、源 `recovery_result.json` 为 `CLOSED_2227_ZERO_ADVANCE` 且终点 `boundary(2227)=(2227,2227,4585)`、无 advance 调用、旧 `IN_PROGRESS.json` 存在且无 `RECOVERY_IN_PROGRESS.json`、closure/resume/M5 账本身份、盘余≥12 GiB、FD 硬限≥512。

## 3. 源码审查要点（`continue2227.py` 119 行）

- **身份与门**：`START=2227`、`END=2448`；`boundary(u)=(u,u,2*u+u//17)`（`u%17==0` 时 v=35*tick，144 拍终点 2448/v5040）；`INV=bdeab730…`、`DB=ceeae690…`、`PRIOR=0682a458…`、`SOURCE=1f27df4…`、`POST=a2eb51a9…`。`gate` 要求 `decision=A_RESUME_2227_AFTER_D_READY`、`range=[2228,2448]`、source/closure_d/start_db/inventory/root/prior 精确匹配，三提交字段 40-hex，`sha256` 映射 `continue2227.py/PROTOCOL.md/closure.py/resume.py` 等于现行冻结件；返回批准 SHA256 绑定跨拍。
- **新命名空间与旧证据**：所有新文件用 `TAIL_ORIGIN.json`、`TAIL_IN_PROGRESS.json`、`TAIL_FAILURE.json`、`tail-reference-N.json`、`tail-tick-N.json`、`tail-operations.jsonl`；不复用/不改旧 `IN_PROGRESS.json`、`operations.jsonl`、`recovery_*`、`tick-129/130.json`、`reference-*`、`plain/*`、`integrated/packs/*`。首拍 132 才允许从源复制并写 `TAIL_ORIGIN`（含 inventory/DB/approval/source 身份）；`TAIL_ORIGIN` 身份不符、旧标记或 `TAIL_FAILURE` 存在即 fail-closed，无自动重试。
- **逐拍合同**：每次调用显式 tick（132..144），一拍一进程；要求清洁上边界 `u=(tick-1)*17`、`START<=u<END`、token=`boundary(u)`；首拍源 DB 与 `r['final']` 必须等于闭合 2227 终点，后续拍要求上一 `tail-tick-{tick-1}.json` 的 `final`、`approval_sha256` 与当前一致（同一批准字节跨拍）；旧 publication g=7 仍为 `PRIOR`、`plain` 单元数等于 u。写 `TAIL_IN_PROGRESS.json`（含 initial/approval_sha256/tick）后再 `a.act('recover')`（返回 READY 且 token=start）；运行 `node reference144.js plain u+1 u+17`（需 before=worker_head、advances=17），随后逐单元 `advance`（期望 `PENDING_CONFIRM`，并逐字节比对 worker/reference 单元一致）→`confirmUnit`（`OBSERVATION_INCOMPLETE`）→`observe`（非终点 `READY`、终点 `BUDGET_END`）；拍末 `packSegment/confirmArchive/reclaim` 于 i=u+17。完成后要求 token=boundary(u+17)、无 active spool、worker_head=ref.head、leases≤312、`_obs_complete`、conflicts=0；终点 2448 额外 `a.publish()`，保留旧 g=7 publication 行不变，校验新 g=8 记录 `prior=PRIOR`、`last.index=2448`、9 leases，`op('finish', status='BUDGET_END')` 且 token 不变；每拍校验 `a.l.history()==plain 1..i` 全历史、继承 7 表旧行子集（units/archives/obs/requests/issued/publication/conflicts）、源文件/目录与复制场旧文件未变（`preserved`）；最后写 `tail-tick-{tick}.json` 并删除新 `TAIL_IN_PROGRESS`。异常写 `TAIL_FAILURE.json`（error/last state）并保留新 marker，不重试。
- **继承与不碰旧门**：沿用 `closure.configure` 对 M5/M7-I/M7-R/M7-T 的既有物理与事务路径（只改外部 horizon/边界/发布适配）；原 T-C/T-D 的停止授权与旧门字段不满足新 decision，本轮实测旧闭合批准被拒。末拍发布使用已审 `recover.py` 的动态 group 8（第九组 2177..2448）路径与 9 lease 断言，不预写新 pack 哈希。

## 4. 非阻断观察（OBS）

- **OBS-1（批准信任/传递依赖）**：新批准 JSON 是操作者可信传输而非签名，映射 4 个文件 SHA，不直接含全部传递依赖；安全依赖操作者按 PROTOCOL 读取实际远端 A/D 提交并核对全部冻结依赖与 D READY/A 授权对应同一冻结范围。D 本轮复算根使用既有已审依赖根与 D 独立重建的 closed2227，未改变依赖身份。
- **OBS-2（离线 CORE 打包未达）**：`m7te` 完整 CORE 与 dependency closed2227 CORE 未在 Git/同步主机出现；本轮 D 核验的是 9 项清单中全部 8 个可读候选原件、已审依赖根和精确重建的 2312 文件 closed2227 场，未核两个 ZIP 的打包字节哈希；前序远端 raw 镜像不全仍未闭合。此为交付/OBS，不阻断本准入复算（所依赖的 closed2227 内容已由 D 在前轮逐字节验证，qualification 输出与提交逐字节一致）。
- **OBS-3（旧文件保全断言范围）**：`preserved()` 显式逐字节锁定 `IN_PROGRESS.json`、`RESUME_ORIGIN.json`、`approval.json`、`inherited_FAILURE.json`、`operations.jsonl`、`recovery_operations.jsonl`、`recovery_result.json`、全部 `plain/*` 与 `integrated/packs/*`，并校验源场全库存不变；旧段文件（2177-2193 等）、`tick-129/130.json`、`reference-129..131.json` 等旧日志由代码只读/不触碰路径保全，但不在 `preserved()` 显式逐项哈希集合中。静态未见任何写入旧路径，非阻断登记。
- **OBS-4（正向路径未执行）**：D 未创建合法批准、未运行 `run`，故 132..144 的真实 advance/每拍 reference/最终 2448 第九组发布仅经源码静态审查与既有 M7-T-C/T-D 已审 runner 对照；实际每拍耗时/RSS、宿主同步超时、掉电/中断/并发、恢复现场等未验证。`run` 的异常处理对 marker 前失败（如源/边界检查）不写 `TAIL_FAILURE`，但此类失败未产生机器操作；marker 后失败保留 marker 与原现场不重试。
- **OBS-5（裁决范围）**：本 READY 仅覆盖 `190627d` 冻结候选的零推进/read-only 准入资格与源码适配，不授权正向运行、不授权 132..144、不授权 2228..2448 推进、不授权重算前 131 拍/参考、不授权第九组发布或替换 M5；也不解除 9a 有界与 9b/10、I1/I2 未过状态及 CI/部署暂停。闭合 2227 仅为工程恢复证据，不是新自然演化证据。

## 5. 正式裁决

- **冻结候选身份/清单**：PASS（限域；8/9 候选原件存在且 SHA 与 `SHA256SUMS` 一致；离线 CORE 打包未达见 OBS-2）。
- **`qualify` 独立复算**：PASS（退出 0，输出与 `qualification.json` 逐字节相等 `f7455b68…`；closed2227 2312 文件/DB `ceeae690…`、token `(2227,2227,4585)`、4585 请求、2227 历史、65 lease、五负例拒绝、0 advance/0 权威事务、源与副本不变）。
- **门拒绝负例**：PASS（缺失/旧闭合批准均退出 1 `NO_NEW_AUTHORIZATION`、无工作目录创建；日志行号与现行源码一致）。
- **源码适配审查**：PASS（无阻断缺陷；逐拍边界/17 单位/transactions/reference 比对、新标记与旧证据隔离、marker 先于 recover、终点 g=8 发布动态绑定与旧行/全历史/旧 pack 断言齐备）。
- **阻断性缺陷：无。** 仅 OBS-1..5 非阻断限定。

**结论**：D 对 M7-T-E 冻结候选（提交 `190627d` 中的 `continue2227.py`/`PROTOCOL.md`/`qualification.json` 等）给出**限域 READY（增量准入）**，绑定实际 closed131 源 `1f27df4` 与 D 闭合后审 `a2eb51a9`；A 须读取本提交后另行记录授权，方可在同一冻结范围执行 13 拍 132..144（221 新单位、每拍 17 单位/35 事务、终点 2448/v5040、动态第九组 2177..2448），且每次调用显式 tick、无重放/扩窗/重试。此前不得推进或计算参考；live 运行后须再做 D 独立后审。0 新增 machine advance，M5 唯一正式权威，9a 有界、9b/10 与 I1/I2 未过，冻结物理、CI/部署暂停。
