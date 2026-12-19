# D · 独立科学审计员｜M7-T-F 失败后审与 M7-T-F2 精确候选审计（READY 限域，准入级）

审计日：2026-12-17。审计对象：A 纠偏 `8eb345e25706d78828e3e08f83faa823434befc0`（`STABLE_HOST_CORRECTION.md`）、失败证据提交 `03ba1cb700823a6fe83dfa09ba3cf2a2e97fc119`（`live132_sliced/`）、原 frozen 候选 `27fd927062874b47d7df9f5881b030693aa352c3`（`m7tf/`）、精确候选提交 `237c9ef36e1978da1ef29a8d5bc1b625b1f823bc`（`m7tf2/`，A 本地增量包 `ASM_M7_TF2_STABLE_HOST_CANDIDATE_DELTA.zip` 12137 B SHA `05ce1e44…` 已同步入 Git）。D 未修改 A 文档、原 frozen 源码或任何旧证据；未创建批准；未执行 `slice132.py run` 或任何机器推进；未新增参考/事务/归档。

## 一句结论

**失败原始证据与两次调用边界独立复核成立；A 本地增量候选现以精确字节入库于 `237c9ef3`（`slice132.py` `f7b55af7…`、`PROTOCOL.md` `6a0ad939…`、`verify_revision.py` `d764aeb4…`、`qualification.json` `b30635bf…` 均与 A 声明一致），`verify_revision.py` 独立输出与提交 `qualification.json` 逐字节相同，静态与隔离守卫无阻断缺陷。D 对本失败后审与精确冻结候选给出 READY（限域，准入级），无阻断。该 READY 不是 live 授权；A 的条件性授权与操作者新批准生成仍须按 `STABLE_HOST_CORRECTION.md` §10 执行。**

## 1. 失败原始证据与两次调用授权边界（独立复核）

- 对 `live132_sliced/` 独立运行 `python3 -B verify_failure.py .`，退出 0，stdout 与提交 `verified.json` 逐字节相同；`SHA256SUMS` 全部通过。批准 SHA256 `24f7b16e98c633bcdc335abfaee373cdf0d08745790d3a7d34c669a945f9e6a7`，由旧授权 `0dfdd6ef4787b0068c4c1250a7af7195e4529d66` 参数加 `a_authorization_commit=0dfdd6ef…` 生成一次；旧冻结 `slice132.py` `be34ce12…`、`PROTOCOL.md` `27208c5a…` 与提交/授权一致。
- 两次调用：`precondition_failure/slice-0.external.json` 实记 2.215061324 s、exit 1，stderr 显示锁文件打开因 WORK 父目录不存在 `FileNotFoundError`；该次未创建工作场/锁/marker/ASM 状态。执行者随后补建父目录，第二次（实际切片0）外部墙钟 15.19860664 s、GNU time 0:15.19、RSS 109196 KiB、exit 1，stderr 为旧 `slice132.py:94 ValueError: no time reserve for mutating group`，未进入任何变更加权操作组。原授权“任何失败停止、不重试”的字面边界与第二次调用存在偏差，A 保留两份原件并交 D 后审；D 确认两次均未发生 machine advance/权威事务/参考/归档，失败副本封存完整，记录偏差但不构成证据完整性阻断或成功追认。
- 终点独立 SQLite 复核（`verified.json` / `verify_failure.py`）：数据库 SHA `eac170968250cd1f63e721b80dc5235000493d26e00441e94e673ebfe216dd53` 与源相同，`integrity=ok`；七表 `units=2241, issued=2240, obs=2239, archives=132, requests=4610, publication=1, conflicts=0`；末单元 `i=2240, rev=4610, h=e8f379f3…, z=5f08fd8c…`；末归档 `i=2227, rev=4585, h=8a778448…`；publication `(7, 0682a458…)`；末请求 token `{u:2240, a:2227, v:4610, locked:false, unit:e8f379f3…, archive:8a778448…}`；无 `TF_CUT-*`、无 `TF_OPERATIONS.jsonl`、无切片1..5执行。原 SOURCE 2359 文件/11 目录保持（`inventory.json` `0e953880…`）。

## 2. 精确候选 `m7tf2/` 独立核验

- 原 `m7tf/` 未改：`slice132.py` `be34ce127c00ec98e642cba83ca3ac57335d11e5e2e1ce53bceae69fe26e6bd3`、`PROTOCOL.md` `27208c5a984da9b9be955a44654028e7df9e34d44b8c1559a3796c7d01020819` 复核一致。精确候选位于提交 `237c9ef3`，工作目录 `artifacts/D09_M7_TAIL_ADMISSION_PREREG/m7tf2/`。
- 包完整性：源 ZIP 12137 B SHA `05ce1e44a8d9aa2d0b5f8dd715b28401e69e24a057583eba3136d37d6e6eb04a`；解压 8 成员、`SHA256SUMS` 7/7 通过。A 声明四身份全部命中：`slice132.py` `f7b55af712d9a6299cc4132bf71da7ec8e100b42ef038b2e4ece4050b5b8ddf6`、`PROTOCOL.md` `6a0ad939ea067e25f3fd75fbd23f1f87139b45d77d4b2f6a4aeef2501c7df465`、`verify_revision.py` `d764aeb447336c1a86f75e79579a7d66cc937734e7fbe7ac5645f88c96905d32`、`qualification.json` `b30635bf0c304b90b8d5fd546bde957c576cf9d02d23b1701f9f2a6d69dead04`；`failure_recheck.json` `639d43b3…`、`revision.diff` `a71a6b1f…`、`README.md` `0a83fa9a…`。
- 精确六处文本改动（`revision.diff` / `verify_revision.py` 逐项验证且每项唯一命中）：(1) 文档字符串改为 stable-host six-cut；(2) import 增 `socket`；(3) gate decision 改为 `A_STABLE_HOST_SLICE132_AFTER_D_READY` 并绑定 `failed_attempt_commit=03ba1cb7…` 与 `authorized_host=d282-run`；(4) 新增 WORK 父目录存在/非 symlink 与 hostname `d282-run` / machine-id `e801c4db…` / boot-id `9afa5472-…` 校验在 `source_check` 前；(5) 删除 12 秒启动余量门；(6) 删除 20 秒结束墙钟门，保留 `elapsed_s` 内部计时。`plan` 输出与原 frozen 逐字节相同。
- 独立运行 `python3 -B verify_revision.py ../m7tf/slice132.py ../live132_sliced/logs/approval.json > /tmp/m7tf2_verify_out.json`，退出 0，stdout 与提交 `qualification.json` 逐字节相同：`old_sha256=be34ce12…`、`new_sha256=f7b55af7…`、`protocol_sha256=6a0ad939…`、`exact_allowed_text_edits=6`、`plan_byte_identical=true`、`plans=6`；缺批准与旧批准两负例经真实程序拒绝（exit 1、`NO_NEW_AUTHORIZATION`、未建场/锁）；四项隔离守卫（不存在父目录、错 host、slice -1、slice 6）在 mock `gate`、禁止进入 `source_check` 下按预期拒绝且无产物；`new_advances=0`、`new_authority_transactions=0`、`new_reference=0`、`positive_path_executed=false`。
- `failure_recheck.json` 三 marker 原始 SHA 与 SQLite 计数/完整性/token 与 §1 独立复核一致；D 不重复运行 180 秒宿主夹具、不重跑旧候选、不进入正向路径。

## 3. 非阻断观察

- **OBS-1**：两次 slice0 调用中第二次是在补建父目录后发生，与旧授权字面“任一失败即停、不重试”有程序性偏差；两次均 exit 1、未创建工作场/锁或推进机器状态，原件与失败副本完整保留。A/D 记录该偏差，不追认为成功；D 仅认定其未破坏失败后审与候选准入。
- **OBS-2**：A 条件性正向授权在 `STABLE_HOST_CORRECTION.md` §10；执行者生成新批准前必须独立核：候选精确字节已入库、D 本 READY 提交真实存在、当前宿主身份与已验收身份一致、无撤销或新冲突。D 未代签 A、未创建批准、未执行正向。
- **OBS-3**：本 READY 仅准入级，不授权后续 204 单元、第 9 组、扩窗、重算参考、删除旧 marker 或替换 M5。

## 4. 正式裁决

- **失败原始证据完整性**：PASS（`verify_failure.py` 输出逐字节相同；DB/七表/token 保持；0 advance/事务/参考；两次调用偏差已记录且不追认成功）。
- **两次调用边界后审**：PASS（失败封存、原件与失败副本未改；无机器推进）。
- **M7-T-F2 精确候选源码/协议/复算程序/结果身份**：PASS（四 SHA 与 A 声明逐项一致；7/7 清单；`verify_revision.py` 输出逐字节相同；六处改动唯一；plan 逐字节相同；负例与四守卫通过；正向未执行）。
- **阻断性缺陷：无。** 仅 OBS-1..3 非阻断限定。

**结论**：D 对 `03ba1cb7` 失败后审与 `237c9ef3` 中 A 精确冻结候选给出 **READY（限域，准入级）**，绑定 A 纠偏 `8eb345e2…`、候选提交 `237c9ef3…`（源 `f7b55af7…`、协议 `6a0ad939…`、验证程序 `d764aeb4…`、结果 `b30635bf…`）、失败提交 `03ba1cb7…`。该 READY **不是 live 授权**；A 条件授权的实际参数与执行者唯一新批准生成/六切片执行仍须按 `STABLE_HOST_CORRECTION.md` §10 独立核对后进行。当前 token 保持 U2240/A2227/v4610；M5 唯一正式权威；9a 有界、9b/10 与 I1/I2 未过；冻结物理、CI/部署暂停。
