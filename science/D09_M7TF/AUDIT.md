# D · 独立科学审计员｜M7-T-E 实际第132拍宿主中断（STOPPED_2240）与 M7-T-F 六短调用候选增量审计（PARTIAL）

审计日：2026-12-17。审计对象：A 提交 `8b47eb77406f6d72b18e13c0d978e595e7a871d4`（M7-T-E 唯一接续授权，D 前轮 READY `0bfa07beb2b100aac5ba934bcf8a092245a37981`）、`a2c4bfee45dc1bd3b6c4b22db1676474eb4cb943`（实际停止132证据）、`27fd9270`（M7-T-F 冻结候选）、`0a6e7a3b`（镜像短调用夹具12原件）；追加中间提交 `63e86d6a`/`e2cb4f32`/`08341b34`（2240 只读重开与宿主/短调用非 ASM 夹具）。D 未修改 A 文档、候选源码或任何 M1–M7 证据；未创建合法批准、未执行 `slice132.py run` 正向路径、未新增单位/参考/权威事务。

## 一句结论

**证据缺口仍在，本轮给 PARTIAL（限域），不发 READY。** D 独立核验了 A 声明的 4 个 Git 内停止132原件（`TAIL_IN_PROGRESS.json`/`TAIL_ORIGIN.json`/`tail-reference-132.json`/`tail-operations.jsonl`，SHA 与 `RAW_SHA256SUMS` 逐项相符）、48 项原始清单分类、token/操作链与 `m7tf/qualification.json` 四参考哈希；对 `slice132.py` 做静态审查未发现阻断缺陷，`plan` 输出与 `plan.json` 逐字节相同，缺批准/旧批准两负例实测退出 1 `NO_NEW_AUTHORIZATION` 且未创建工作目录或锁。但停止场 48 个变更原件中 **44 个未到达**（DB `eac17096…`、17 个 `plain/2228..2244`、13 个 `integrated/writer/units/2228..2240`、13 个 `integrated/writer/obs/2228..2240`）且 `inventory.json`（声明 SHA `0e953880…`）缺失；D 无法重建 2359 文件现场，故 **未能执行** `restore_delta.py`、`check_stopped.py` 或 `verify_candidate.py`，无法确认实际 DB 行/13 单位/13 观察/17 参考字节及 `result.json` 声明的全部内容。A 须精确交付该 44 原件（或声明 SHA `5d1f0c54…` 的 1.256954 MB 停止 DELTA 包）与 `inventory.json`；D 复算通过后再发限域 READY，A 方可另行授权六次短调用。此 PARTIAL **不是 live 授权**：不授权原132剩余推进、不授权 2241..2244/后续 204 单元、第九组或重算旧参考；0 新增 machine advance，M5 仍唯一正式权威，9a 有界、9b/10 与 I1/I2 未过，冻结物理、CI/部署暂停。

## 1. 身份与可用原件

- 授权：A `8b47eb77…` `AUTHORIZATION.md`/`authorization_parameters.json`（SHA `81398a2b…`，不含 `a_authorization_commit`）；实际运行批准 `live132_stopped/logs/approval.json` SHA `89c3e70cccc77163a7e5f6131bcffae807182a1e0be59ab2466d26cc6c649bb3`（decision `A_RESUME_2227_AFTER_D_READY`、`a_authorization_commit=8b47eb77…`、`d_review_commit=0bfa07b…`、冻结 `190627d…`、源 `1f27df4…`、DB `ceeae690…`、库存 `bdeab730…`、窗 2228..2448），与已冻结 `continue2227.py` 身份一致；`m7te/` 冻结源码未改。
- 停止132证据 `live132_stopped/`：`RAW_SHA256SUMS` SHA `6a9572ef92c94c6c1cfddeef77cdcfd2317c5c3ae2eb03f6268b4583da7e16c4`（48 行、48 项：DB×1、plain×17、units×13、obs×13、`TAIL_IN_PROGRESS`/`TAIL_ORIGIN`/`tail-reference-132`/`tail-operations.jsonl` 各 1）；`result.json` SHA `a9f97a71e60c5465077e9a794675994fef76a55a3c0339f2d5305ca21554647f`；`check_stopped.py` `e469d72b…`、`restore_delta.py` `10dddb0d…`；`host_handoff/preflight2240.py` 与 `m7tf/preflight2240.py` 同为 `c1a329cd8f940dc2286ce12baa286003c84f474ef11e77363f7e2adba191ea3d`，`preflight.json` SHA `6facf5f630c85b3ada7632b508a55e093ec1a0ac8c7426e0164b1f6e3fdfbf5c`（与 `verify_candidate.py` 内置 pin 一致；`preflight.time` 记录 9.77 s/160892 KiB/exit 0，但 D 无法重跑，因缺现场）。
- M7-T-F 候选 `m7tf/`：`slice132.py` SHA `be34ce127c00ec98e642cba83ca3ac57335d11e5e2e1ce53bceae69fe26e6bd3`、`PROTOCOL.md` SHA `27208c5a984da9b9be955a44654028e7df9e34d44b8c1559a3796c7d01020819`、`verify_candidate.py` `1d2ffeb7…`、`plan.json`/`qualification.json` 均在；负例日志行号 123/62/38（missing）与 123/62/40（旧批准）与现行源码一致。
- 缺件：本地 `/tmp`、同步主机 `root@192.168.1.79:/tmp`、`local-archive/` 及 Git 中均无 `ASM_M7_TE_STOPPED132_DELTA.zip`（A 声明 1256954 B / SHA `5d1f0c54…`）、`ASM_M7_TE_STOPPED132_complete_CORE.zip`（80156424 B / `e7e38c43…`）、M7-T-F CORE（80180044 B / `38597066…`）与增量（14978 B / `86070562…`）；同步主机只有旧 `ASM_M7_TD_D05_TAIL2227_PREREG_v2_complete_CORE.zip`。`live132_stopped/delta/` 仅 4 个 gzip。

## 2. D 独立复算（实际执行）

1. **4 个原件解压核验**：`TAIL_IN_PROGRESS.json`（302 B，`0abe4cda…`）、`TAIL_ORIGIN.json`（317 B，`042b9f84…`）、`tail-reference-132.json`（363 B，`6ed7b9bd…`）、`tail-operations.jsonl`（19263 B，`cabcd7eb…`）解压 SHA 全部等于 `RAW_SHA256SUMS` 对应行。`TAIL_IN_PROGRESS` 含 `approval_sha256=89c3e70c…`（=实际批准）、`tick=132`、`initial=(2227,2227,4585)` 与闭合2227边界及 D 前轮已审状态一致；`TAIL_ORIGIN` 含库存 `bdeab730…`、源 `1f27df4…`、源 DB `ceeae690…`，与已审闭合2227一致。
2. **参考与操作链**：`tail-reference-132.json` `before=(2227,d906a843…,4f45980a…)` 等于闭合2227终点、`head=(2244,6f36b002…,fd632d96…)`、`advances=17`；`tail-operations.jsonl` 37 行恰为 units 2228..2239 各 `advance/confirmUnit/observe` 加 `advance 2240`，状态与 token 序列经逐行复算完全吻合（advance 2240 返回 `(2239,2227,4609)` `PENDING_CONFIRM`，与 DB 终点 `(2240,2227,4610)` 仅差未写日志的 `confirmUnit 2240` 相符，无 `observe 2240`）。这些是 A 声明停止现场的自洽证据，不是对缺失 DB 的独立替代。
3. **清单交叉核对**：`RAW_SHA256SUMS` 的 `plain/2241..2244` 哈希分别等于 `m7tf/qualification.json` 的 `existing_reference_only` 四项（`362440c0…`/`c36189e1…`/`037b82c0…`/`6f36b002…`），`plain/2240.unit` SHA `e8f379f3…` 等于 `result.json` `confirmed_head.digest`；`confirmUnit/observe` 2228..2239 的 token unit 摘要均等于对应 `plain` 哈希。
4. **M7-T-F 静态与负例**：`python3 -B m7tf/slice132.py plan` 输出与 `m7tf/plan.json` `cmp` 逐字节相同（6 切片、4 次 advance、10 事务、终态 2244/2244/4620）；在 `/tmp` 以 `/tmp/d09_m7te_audit`、`/tmp/d09_m7td_closed2227_final`、`live132_stopped` 运行 missing 与旧 `logs/approval.json` 两负例，均退出 1、`ValueError: NO_NEW_AUTHORIZATION`（行 38/40），未创建工作目录或 `.tf.lock`。`verify_candidate.py` 因 `source_check` 需要 2359 文件与 `evidence/inventory.json`（缺失）**未能执行**，`qualification.json` 只做字段与可得哈希交叉核对。
5. **宿主夹具分账**：对 `host_acceptance_20261217/RAW_SHA256SUMS`（9 项）与 `host_sliced_20261217/RAW_SHA256SUMS`（12 项）逐项解压原始 gzip 核对 SHA，9/9、12/12 通过（`host_sliced` 12 原件为最新提交 `0a6e7a3b` 刚镜像补齐）。二者为**非 ASM 合成夹具**：前者证当前容器同步调用约 33 s 后被中断、后者证 10 段×18 步合成链可跨短调用继承；均不调用 ASM 物理、不构成自然/演化证据，也不等于稳定科研主机资格或 I1/I2 通过。

## 3. 源码静态审查（`slice132.py` 124 行）

- **门与边界**：`gate` 要求 decision `A_SLICE132_AFTER_D_READY`、`source_commit=a2c4bfee…`、DB `eac17096…`、库存 `0e953880…`、root/prior/range=[2241,2244]/slices=[0..5]/reference `6ed7b9bd…`、四提交 40-hex 与四文件 SHA 映射；`source_check` 校验 2359 文件库存/DB/参考/依赖 closure `c8893a78…`/resume `340c996a…`/资源；`run` 先 `gate` 后 `source_check`，负例在触及工作场与锁前退出。
- **六切片合同**：`plan(k)` 硬编码每切片起终 token 与操作集：k=0 仅 `observe 2240`→4611；k=1..4 各单单元 `advance/confirmUnit/observe`→2244/v4619（每切片 1 advance、2 事务）；k=5 仅 `packSegment/confirmArchive/reclaim 2244`→2244/2244/4620。`Restricted.act` 白名单按当前切片操作拒绝一切越界/发布（`publish` 恒拒）；`original_files` 锁旧 2359 原件（DB 除外；k=5 要求 13 旧 units 已回收）；每切片先写 `TF_IN_PROGRESS.json` 再 recover，写 `TF_CUT-k.json` 前核全历史、阶段覆盖、冲突 0、对源库七表差值、advance 数、<20 s，成功才删 marker；异常写 `TF_FAILURE.json` 并保留 marker，不重试；切片间以同一批准哈希与前一 cut 库存哈希/目录链校验，防跳切片/重放。
- **未发现阻断缺陷**。仅提示非阻断观察：12 s 启动余量与 20 s 结束检查不保证外部同步调用时限（A 已注明）；`slice132.py run` 的 marker 在构造 `Restricted`/rename 空残留前后若失败亦留 FAIL 与 marker，属 fail-closed；全部真实耗时仍待实跑。

## 4. 非阻断观察（OBS）

- **OBS-1（证据缺口，阻断 READY）**：48 变更原件仅 4 个在 Git；缺 DB、17 plain、13 units、13 obs 与 `inventory.json`。D 无法独立确认 `result.json` 的 DB 行/观察/单位/参考字节、无法执行 `restore_delta.py`/`check_stopped.py`/`verify_candidate.py`，也无法核 A 声明的三个离线 ZIP 的 SHA/成员。此为前轮同类缺口，需精确增量传输解除。
- **OBS-2（远端镜像）**：`host_sliced` 12 原件已由 `0a6e7a3b` 补齐；`live132_stopped` 仍 4/48，离线 DELTA/CORE 未上同步主机；`mirror132.py`（`27f2e149…`）与隔离夹具 `mirror_test.json` 仅证明脚本可验收，不是实际远端镜像。
- **OBS-3（授权形态）**：批准为操作者可信传输非签名，沿既有 OBS；`authorization_parameters.json` 与实际 `approval.json` 差 `a_authorization_commit` 字段属预期。
- **OBS-4（宿主结论范围）**：容器约 33 s 中断与 10×18 步短调用夹具均为非 ASM 工程诊断，不能推断机器物理损坏，也不证明任一真实 ASM 切片完整耗时 <20 s；科研主机稳定资格仍未实测。
- **OBS-5（裁决范围）**：PARTIAL 仅覆盖本轮可核验部分，不是对停止132全部证据的采认、不是 M7-T-F 候选 READY、不是 live 授权；不授权 2241..2244、后续 204 单元、第九组、重算旧参考或删旧 marker；0 新 advance/事务/参考，M5 唯一正式权威，9a 有界、9b/10/I1/I2 未过，冻结物理、CI/部署暂停。

## 5. 正式裁决

- **宿主夹具分账**：PASS（限域，非 ASM 合成；9/9 与 12/12 原件 SHA 复算通过）。
- **停止132可用原件/自洽链**：PASS（限域，4/48 原件 SHA、清单分类、参考头、operations token 链与 qualification 参考哈希交叉通过）。
- **停止132证据完整性**：**PARTIAL / 缺口**（44 原件 + `inventory.json` 未达；无法重建 2359 文件与独立执行 `check_stopped.py`/`verify_candidate.py`）。
- **M7-T-F 候选源码静态与负例**：PASS（限域；`plan` 逐字节同、两负例退出 1 无场/锁、静态无阻断缺陷）；`verify_candidate.py` 实跑**未完成**（缺现场）。
- **阻断性缺陷：无已发现**；但证据缺口 **E-1** 阻断任何 READY。

**结论**：D 对当前提交给 **PARTIAL（限域）**，不通过 M7-T-F 准入。A 下一步须交付停止132的 44 个缺失原件（或声明 SHA `5d1f0c54…` 的 1.256954 MB DELTA）与 `inventory.json`（或按 `mirror132.py` 实际补全 48/48 并回读）；D 在独立根用已审依赖与 closed2227 复算 `restore_delta.py`/`check_stopped.py` 并与 `result.json` 逐字节比对、复算 `verify_candidate.py` 与 `qualification.json` 后，再发限域 READY。此前不授权 2241..2244、不授权后续 204 单元、不授权第九组或任何重算/重试；0 新增 machine advance，M5 仍唯一正式权威，9a 有界、9b/10 与 I1/I2 未过，冻结物理、CI/部署暂停。
