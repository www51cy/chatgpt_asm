# D · 独立科学审计员｜M4-ORIGIN64 固定原始开局 64 拍完整计算（正式独立复审）

审计日：2026-12-16。审计对象：A 完成记录 `28d7bf895292d9667dfb6f9b9d369d26a17fa97f`（`artifacts/D09_M4_ORIGIN64/RESULT_COMPLETE.md`、`audit_complete.json`、`summary_complete.json` 与 A 记录）及其原始交付原件同步提交 `d717d863e2dd29350f7a3bd90bf319570d135ba4`（后者为 D 按交付说明搬运并校验 A 包原件，不改物理或科学裁决）。审计输入基线：原协议 `4513637724b6b6bf3f745ebe1abf5214775d1146`，原断点 `a062fa039f543c8ea429bcaccef9c187383bf1b1`，恢复授权 `5447d68e3da6d49e6425c14f55f002ca04d2661e`，M3 独立审计 `science/D09_M3/AUDIT.md`（`a8aa31ff8f024d9e8ad31f235c7f6c760b2c5f08`）。协议：`artifacts/D09_M4_ORIGIN64/PROTOCOL.md`（SHA256 `bf73528e40f42395f764fac11183519e75ebb79546f38bde9011fe3d058f0ff9`）、`RESUME_PROTOCOL.md`（SHA256 `5b41eb0fd8326e4d98870c5b9cbb60137c7024c0ee70ed41aff2e9c3c7beb0f1`）。

## 一句结论

在固定 §200 原始开局、完整宽字符词带、64 拍/1088 单元的同域范围内，**未发现阻断性缺陷**；同一权威历史的完整计算、113 单次例外重演、545 已发布尾恢复、四边界认证、完整账本/观察/矩阵/版本与原始交付均可独立复算。本裁决为**限域独立复审通过（LIMITED ACCEPTANCE）**：只覆盖该固定原始开局 64 拍计算及其新增恢复/观察适配，**不**构成任何新运行、扩窗、改物理/输入/观察器、权威容量扩容、I1/I2 正式验收、9b/10 科学结论、部署或 CI 授权；是否进入下一段同根接续与资源契约由 A 另行裁决。

## 1. 身份绑定与原件完整性（D 独立核验）

- 仓库 HEAD 审计前为 `d717d863e2dd29350f7a3bd90bf319570d135ba4`，工作树干净；远端 `origin/engineering/e1-e2-u1-matrix-contract` 回读同 SHA。
- 输入与冻结边界：`git diff 4513637..d717d86 -- engineering/d09/multi engineering/d09/m3 engineering/d09/observe.js engineering/d09/authority.py engineering/d09/m2 design/d04_origin_root.json design/d04_origin_tape.le21.gz` 为空；M4 新增仅 `engineering/d09/m4/` 下 8 文件（474 行），未改原 U1/D04 物理、原 M3/观察器/journal/权威事务。`4513637` 到 `d717d86` 间亦无 `design/` 或 `bases/` 变更。
- 原始包：`ASM_M4_ORIGIN64_complete_CORE.zip` SHA256 `45e811eedb91cb6a85bb2133cb7f0076d43e53779048640894def1aa734a7a34`（本地归档与说明一致）；`ASM_M4_ORIGIN64_RAW_GIT.zip` SHA256 `18831e94fa3cb453d2bcb9aeabf79933b0b8d319c840033930c314240483ba0b`；`partial_source.zip` SHA256 `037d557b5c8270fccdd8b811c32904670a5e53dcf8dcd825b6a15384076e5e9f`。
- 清单验证：从仓库根 `sha256sum -c PACKAGE_SHA256SUMS` 2723/2723 OK；从 `artifacts/D09_M4_ORIGIN64/run64` `sha256sum -c SHA256SUMS` 3572/3572 OK；解包 `partial_source.zip` 后原 `PACKAGE_SHA256SUMS` 1603/1603 OK。`run64/SHA256SUMS` 与 `RAW_GIT_SHA256SUMS` 同为 `2648f028e175822b7c32dbc62b4ecd9a97abe07eb884d992cd36dfaadc2a1389`；`DIRECTORIES.json` 为 `3b9c72eeeb746bf6c3b73721aa98a47587dda4a77b1ab8505d0a571a09569db3`。
- 原始件对账：`run64/final`（2309 文件）与仓库根 `run/`（2309 文件）逐文件相等；`run64/audit`(7)、`continuation`(20)、`observation_shards`(8) 与根对应文件相等；`run64/partial`（1228 文件）与原断点输入解包后的 `run/` 逐文件相等。`artifacts/D09_M4_ORIGIN64/audit_complete.json` 与 `audit/audit.json` 逐字节一致（Git Blob `a94bf1c0364d7faca637bb61d92a352168317733`），`summary_complete.json` 与 `audit/summary.json` 内容一致（Git Blob `c73f9dde237b675aaad0faecab2bed01fc0bb0ec`）。
- 预注册绑定：`resume_origin64.py` SHA256 `802a4b2d8fa2e284340feefef261abe34aa17ddd01745ed5263e3d0318c24678`、`check_unissued_resume.py` SHA256 `cae0212238858e644628280347406ef8fd4d13bb3a00b102f72835282a0463a1`，与 `RESUME_PROTOCOL.md` 预注册值一致；`audit/zero_advance.json` SHA256 `7cfc9686f248653f3bdf249fea668741205ba62d21aec9d32a2ad3e23c810cf8` 与预注册值一致。审计输入所钉定的脚本哈希均与预注册/协议记录一致。

## 2. D 独立复算（全新临时目录实际运行）

1. **参照臂独立重建**：`node engineering/d09/m4/origin_fixture.js /tmp/d09_m4_ref_check`，RC=0；重新生成 1088 个 plain unit，与仓库 `run/plain/000000000001..1088.unit` 逐字节 1088/1088 相等；`root.json` 等于仓库 `run/root.json`；`plain.json.head` 等于 `run/plain.json.head`（index 1088，digest `278877c573ea898ad98a6adce3066f4c3ec69aa95927cb1a8a123e60064ee8e0`，state `bf3a29c9e2456dc99401d020daac7fe665029d490dc6e3449e4bbcf9c0de579c`）。协议根 `a13d7ab292472a052714c68fcac44728dc0649da00778eabc036463579219636`、词带 le21 SHA `85d4f67d…`、UTF8 SHA `0e38f961…`、长度 68488 及 `m3/m3.py`/`multi/access.py` 钉定哈希均独立复算一致。
2. **全量观察与完整审计**：用 `audit_observation_range.py` 在全新输出目录并行重算 8 个 136-unit 分片（覆盖 1..1088），RC=0；8 个分片与仓库 `observation_shards/*.json` 逐字节相同；合计 1088 观察、2,826,368 字访问、139,693 端口、6,401 事件链接。再运行 `audit_complete.py run /tmp/.../audit_out /tmp/.../shards`，RC=0；新生成 `audit.json`/`event_links.csv`/`events.jsonl`/`matrix.csv`/`versions.jsonl` 与仓库 `audit/` 对应文件逐字节相同，并与 A 的 `audit_complete.json` 一致。独立得账本 SHA256 `4a7836cb78b37060fcf20861342f32790fc657a73bc01c97603fe526c3e007f5`，U=A=1088、v=2240、64 归档、0 冲突、2240 回执、1088 观察/issued、1089 units 行（含根行）、事件 INPUT/GATE/FETCH 各 64 与 ALLOC 1、无 WRITE/SEAL/完整新生，`locked=false`。
3. **原断点零推进核查**：解包 `partial_source.zip` 到独立目录并验 1603 项清单后，运行 `check_unissued_resume.py <解包>/run`，RC=0。结果状态 `ZERO_ADVANCE_RECOVERY_READY_COPY_ONLY`、`source_files=1228`、`source_unchanged=true`、`copy_unchanged_except_quarantine=true`、`original_guard_refusal=PRESERVED_ACTIVE_RESIDUE […113.gz, 191989]`、隔离后 `recover` 返回 READY 且 worker_head 为 112/`prev.after`、`new_advances=0`。与仓库 `audit/zero_advance.json` 逐字段比较：语义字段（状态、源文件数、原令牌 `(112,102,230)`、私有观察 113 gzip/raw/参照 unit 哈希、sealed 统计、恢复 READY、full_auths 结构等）全部一致；仅临时目录名、`free_bytes/free_inodes/rlimit_nofile` 与计时/worker pid 因新环境不同。原断点账本 SHA256 `5f68d27224083f922218479b228a2843e29d478d5d6867659fcd8f3c333ca9cc` 一致。
4. **接续历史与切片对账**：独立读取 `continuation/slice-0000..0016.json` 与 `operations.jsonl`：切片状态首尾连续（112/102/230 → … → 1088/1088/2240），16 个推进片 + 1 个终点零推进片，advance 合计 976（113..1088），操作 3122，累计续算 242.634201 秒，`full_auths` 18 次（16 推进片 + 545 尾额外重放 + 终点零推进重启；除 545 为 `has_tail=true` 外均为 `initialize`）。边界记录恰为 272/544/816/1088 四点，状态分别为 `(272,272,560)`、`(544,544,1120)`、`(816,816,1680)`、`(1088,1088,2240)`。545 尾记录：`advance 545` 后关闭重开 `recover` 返回 `PENDING_CONFIRM`，再 `confirmUnit 545`/`observe 545`，`tail_unit=49d5064b55af61f7d6eaca6b068a8ec3f2b03fdaff41013f08fec479fde27284`，未重复发布。最终账本 `requests/issued/obs/units(含根)/archives(含根)` = 2240/1088/1088/1089/65，冲突 0；原 112/102/230 前缀的 issued/units/obs/archives 行与 230 条 requests 与原断点账本完全相同。
5. **原始 113 与最终现场**：`continuation/preserved/m3-active-z6_rmfw3/D04-origin-200-v1-113.gz` gzip SHA256 `da88cf46296e471c9a8813858e803c8f50b7559f6a3630140f1631a22d697e32`，解压后与最终 `run/integrated/writer/obs/00000000113.unit` 逐字节相同（raw SHA256 `956ce35502df38895f4a3980cf5d72f1d2bac1df655d9b6be936c55b54489b52`）；`run/integrated/writer/obs` 为 1088 文件、`segments` 64 段、`units` 0 文件；`run/integrated/writer` 无 `m3-active-*` 且按 `audit_complete.py` 要求无 `inflight`。原 112 计算输入原样保全并已核验；113 私有计算仅计 1 次未发布尝试，未混入 1088 发布单元。

## 3. 源码审查要点（独立于报告的判断）

- **M4-A（固定原始开局适配）**：`run_origin64.py` 只绑定独立进程，钉定原根/词带/M3/`multi/access.py` SHA；将 `multi/access.py` 的 `START=0`、`TAPE=完整 68488` 以内存替换接入；对 `m3/m3.py` 仅将原 `SYNTHETIC_LIVE` 字面替换为 `ORIGIN_LIVE`（`m3.py` 源文件本身未改），保留原权威事务、单写者、根/水位/issued、观察与归档守卫。`origin_fixture.js` 用原 `d04_word_journal`/`d04_origin` 生成参照 arm，并逐单元核对 phase/slot/tick 的 `d04_strict_domain` 相位及 64KiB 上限；`stream_worker.js` 钉定原 M3 worker SHA `9c15eb42…`，只替换 fixture 与 KIND。未发现预置程序、截短词带、改参数、伪造观察或改标签行为。
- **M4-B（恢复/113 例外与守卫）**：`resume_origin64.py` 的 `prepare` 复制已有历史并在副本上核验源清单不变、账本 `(112,102,230)` 与无冲突、仅存在唯一私有 113 观察与空 `inflight`，将二者原样迁移到 run 根外 `preserved/` 并 fsync，源目录不改；`execute` 按切片重复原守卫 `recover`/`advance`/`confirmUnit`/`observe`/归档/回收，113 要求候选单元等于参照且观察等于保全观察，545 在确认前关闭重开按 `PENDING_CONFIRM` 认证，终点只做 `finish` 与全历史断言；遇到异常写 `FAILURE.json` 不自动重试。`check_unissued_resume.py` 只在临时副本上做零推进资格检查，原路径保持只读。
- **M4-C（审计程序与资源）**：`audit_observation_range.py` 以 `p.check(...ORIGIN_LIVE)` 对每个真实观察重放访问/端口/链接并核对 issued/obs/units 行与前一状态；`audit_complete.py` 重建全部 64 归档段、核对 1..1088 行、全部 2240 请求令牌、观察密文哈希、版本/矩阵/事件/链接及空 inflight/units 状态。资源守卫沿用 M3 `WIDTH=17`、活动 spool/stage/temp/RSS 硬界，新增 `stale_guard` 对未知 `m3-active-*` 拒绝并检查 fd≥1280；`preflight` 检查 12GiB 磁盘、fd≥1280 与 1216 并存读租约。本次独立复核峰值（max over slices）：worker RSS 118,948 KiB、driver RSS 105,228 KiB（均 ≤262,144 KiB）、active spool 17 件/28,768 B、stage 196,173 B、active temp 193,987 B、worker batch 17 行、观察原始最大 1,267,672 B、worker request 38,850 B，均在原限制内。未发现绕过守卫、重复发布或把参照/私有观察写成候选原件的路径。

## 4. 非阻断观察（OBS，不影响本限域裁决）

- **OBS-1（初始计时不完整）**：原协议的部分臂在 112 确认后被宿主超时中断，初始 112 的候选 arm 计时未完整保留；本轮续算 242.634 秒为 976 次新增 advance 及恢复累计，不是完整 64 拍候选连续性能，报告已如实 `candidate_timing_complete=false`，不据此作两臂完整性能比或倍率承诺。
- **OBS-2（终点零推进重启与重复 finish）**：终点零推进片在已 `BUDGET_END` 状态下执行 `recover` 与一次幂等 `finish`，`operations.jsonl` 连续出现两条 `finish` 记录，但账本状态保持 `(1088,1088,2240)`、requests 仍 2240、无额外请求/发布；属已授权的终点重启与操作日志表现，不影响完整性，后续可注意记录口径。
- **OBS-3（持久增长与 O(U) 成本）**：M3 的持久档案、观察原件、DB、密封 fd 元数据与 O(U) `inspect` 检查随历史增长的限制继承到 M4；1088 单元/64 段/1216 密封件在本次边界内通过，但未证明任意 N 有界或长期空间/描述符恒定。下一段同根扩窗需按 A 裁决的资源契约评估，不能把本次资源峰值当作长程保证。
- **OBS-4（Git 空目录与同步形态）**：Git 不能跟踪空目录；根终态要求 `run/integrated/writer/inflight` 不存在（`audit_complete.py` 断言）且 `run/integrated/writer/alternate`、`run64` 下 `DIRECTORIES.json` 所列空目录需在新克隆中显式建立。RAW_GIT 以逐件确定性 gzip 传输，D 按说明解压为原名原件放 `artifacts/D09_M4_ORIGIN64/run64/` 并验 SHA；原 partial 现场在 `partial_source.zip` 与 `run64/partial/` 完整保留。A 的 `RESULT_COMPLETE.md`/`HANDOFF.md` 写在同步前仍标 raw 待入库；实际原件与清单已由 `d717d86` 入库并回读一致，本审计按实际内容绑定。
- **OBS-5（零推进复跑环境差异）**：D 在全新临时目录复跑 `check_unissued_resume.py` 得到相同语义结果，但输出文件 SHA 与预注册 `7cfc9686…` 不同，差异仅来自临时目录路径、free_bytes/inodes、rlimit_nofile 与计时/pid 字段；这是环境相关字段，不是状态或结论差异。
- **OBS-6（信任与适用边界）**：固定 §200 原始开局、完整词带、64 拍/1088 单元同域；可信独占本地目录与本地 SQLite 权威；依赖 Linux 本地读租约/SIGIO、SHA-256；SIGKILL/超时是进程级中断而非真实掉电证明；本轮不包含并发故障组合、任意前缀/任意 N 或完整 64 拍连续计时证明。科学上 64 拍无 WRITE/SEAL/完整新生，9a 有界、9b/10 未过，不把工程完成当作递归积累或开放演化结论。

## 5. 正式裁决

- **阻断性缺陷：无。**
- **固定开局与参照等价**：PASS（独立重建参照 1088/1088 单元逐字节一致；全量 1088 观察独立重放并得 2,826,368 字/139,693 端口/6,401 链接）。
- **完整历史与恢复**：PASS（976 次新增 advance、同一历史 U=A=1088/v=2240、2240 回执、64 归档、545 尾及 272/544/816/1088 四边界、113 单次例外与私有观察一致、旧 112/102/230 前缀原样保持）。
- **原始交付与可复算性**：PASS（CORE 2723/2723、RAW 3572/3572、partial 1603/1603 清单通过；`audit_complete.py` 独立输出逐字节一致；`audit.json`/CSV/版本与 `zero_advance` 语义可复核；远端 Git 原件回读一致）。
- **资源与适用边界**：PASS（所测峰值均在原限制内；明确未证任意 N 有界，初始候选计时不完整，不作性能承诺）。

**结论**：D 对 A 的 M4-ORIGIN64 固定原始开局 64 拍完整计算（`28d7bf8` 记录及 `d717d86` 原件同步，输入协议 `4513637`、恢复授权 `5447d68`）在固定同域范围内给予 **LIMITED ACCEPTANCE（限域独立复审通过，无阻断项）**。本轮验收不等同于扩窗、自然运行、物理或观察器修改、I1/I2 验收、部署或 CI；下一段同根接续、权威容量与密封资源契约须由 A 另行裁决和授权。以上 OBS 为后续工程/记录建议，不构成本轮阻断。
