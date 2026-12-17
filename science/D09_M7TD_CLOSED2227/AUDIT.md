# D · 独立科学审计员｜M7-T-D 实际第131拍零推进闭合（2227 尾）后审

审计日：2026-12-17。审计输入：A 唯一授权提交 `277be85c68275ac87fe25c4dc0656d83a12e6684`；A 闭合结果提交 `1f27df4d6f38dabe3404aaf62298de909a027136`；A 精确增量传输提交 `bd0f94536114463bb0392b9b3b06fcc371011a89`（`m7td_closed2227/exact_transport/`，补足 D 前次 `96535ec` PARTIAL 所缺证据）；D 前轮限域 READY `14fef6414c097ddb05fc3e499858ec5267eff363`（`science/D09_M7TD/AUDIT.md`）；冻结候选 `bd54fb18eefdc566d36e29fd9a8cb52a04999de5`；实际停止源 `e30734ac268e46e1aad6ffdc88b3da1f6016de4b`。D 未修改 A 文档、冻结候选、M1–M7 源码/证据，未执行 `close_tail.py`，未重算前131拍，未推进 2228。

## 一句结论

D 在独立工作目录用此前已完成并经 `14fef641` 审查的停止131场（2325 文件）与停止证据 `inventory.json`（SHA `5bdb12d2…`），实际运行 A 的 `exact_transport/rebuild_delta.py` 成功重建原始 DELTA：966087 B、SHA `03eee8f4…`、16/16 原成员与 5/5 RAW 全符；再运行 payload 内 `restore_closed.py` 得到 2312 文件精确闭合场，运行 `verify_closed.py` 输出与提交的 `verified.json` **逐字节相同**（SHA `48af658a…`）。最终 DB SHA `ceeae690…`、新段清单 `8a778448…`、旧源 2325 文件保持、旧 8 pack 保持、2227 全历史保持、17 散件回收、旧 `IN_PROGRESS`/`inherited_FAILURE` 保持、仅新 `RECOVERY_IN_PROGRESS` 已删、0 新 advance、2 新权威事务、worker 调用 `init=1/ready=1/validate=131` 均经 D 独立复算；授权链与五操作日志亦吻合。**第131拍实际零推进闭合证据采认 READY（限域，工程恢复闭合）**。这不授权 132..144（221 新 unit）、不授权推进 2228、不授权第九组发布；M5 仍唯一正式权威；9a 有界、9b/10 与 I1/I2 未过，冻结物理、CI/部署暂停。本次闭合是未完成观察/归档尾无损恢复的工程能力证据，**不是新自然演化证据**，`0` 新增 machine advance。

## 1. 授权与身份链（D 静态核对）

- 提交关系：`1f27df4` 父提交为 `277be85`，`bd0f945` 父提交为 `96535ec`；`277be85` 授权文本明示 D READY `14fef64…`、冻结 `bd54fb18…`、停止源 `e30734ac…`，限唯一一次全新隔离副本执行 `recover→observe2227→packSegment2227→confirmArchive2227→reclaim2227`，U 固定 2227、A 2210→2227、v 4583→4585、两权威事务、零 advance/零新参考/零新组、失败即停不重试，须回读本提交号填 `a_authorization_commit`。
- 冻结文件 SHA256 与仓库一致：`close_tail.py` `692e5ff1…`、`qualify.py` `142ed75f…`、`PROTOCOL.md` `a83c07e3…`；`tail_close_parameters.json` SHA `de911bca…`，`logs/approval.json` SHA `de3dc13b…`。
- `logs/approval.json` 与 `tail_close_parameters.json` 逐字段相同，唯一新增 `a_authorization_commit=277be85c…`；其余字段满足 `close_tail.py:17-19` 静态门：`decision=A_CLOSE_2227_AFTER_D_READY`、`source_commit=e30734ac…`、`source_db_sha256=2e4f7882…`、`inventory_sha256=5bdb12d2…`、`unit=2227`、`new_advances=0`、三提交 40-hex、`sha256` 三映射与冻结文件相符。操作者本地传输仍非签名（OBS-1 沿用）。

## 2. D 本轮独立执行与结果（全新目录，未重跑机器/未写源）

1. **精确增量重建**：`rebuild_delta.py` 读入 D 已审停止131场 `/tmp/d09_m7td_audit_scene/scene2227` 与 D 既有停止证据 `/tmp/d09_m7tc_stopped131_core`（`inventory.json` 实测 SHA `5bdb12d29ba0c933a4742d265864889c78b42b82833df7641484ecbae4f6b82d`，2325 文件），校验源 DB `2e4f7882…`、段载荷由 `plain/2211..2227` 拼接得 28748 B SHA `7cf37789…`、7 页 XOR patch SHA `104ce0e6…` 解压后得新 DB SHA `ceeae690…`；输出 `ASM_M7_TD_CLOSED2227_DELTA.zip` 实测 **966087 B、SHA `03eee8f404744dbfa0824f1458c9ebe3405035a2f051c09d7c9185ed29564f49`**，与 A 声明完全一致；`members_verified=16`、`raw_verified=5`、`final_files=2312`、source 保持。重建出的 `inventory.json` SHA `bdeab730…`、`logs/approval.json` `de3dc13b…`、`logs/checked.json` `7a59ce8f…`（=停止证据 `result.json`）、`logs/close.time` `97d75165…`、`verified.json` `48af658a…`、`restore_closed.py` `f4e926a1…`、`verify_closed.py` `c328e6a0…` 均与 `ORIGINAL_SHA256SUMS` 及 A 声明一致。
2. **闭合场恢复与核验**：`restore_closed.py` 从停止131场与重建 payload 生成 `/tmp/d09_m7td_closed2227_final`，输出 `exact closed files 2312`；`verify_closed.py` 退出 0，其 stdout 与 `payload/verified.json` **`cmp` 逐字节相等**（SHA `48af658a32626f7bbfaf594d1ddeff3b04c00b7019d5ccc377ef92a150cb9005`）。独立核对最终场：文件数 2312；`ledger.db` SHA `ceeae690172d8006eaa3fa2553769b9686e4606a9b127a966848bc46fb88feee`；段清单 `8a778448…`；无 `RECOVERY_IN_PROGRESS.json`；旧 `IN_PROGRESS.json` 与 `inherited_FAILURE.json` 位保持；`preserved-m3-active-3hvxow9k` 为空目录且原 `m3-active-3hvxow9k` 不存在；原源场仍 2325 文件、DB `2e4f7882…` 未变。
3. **状态/事务独立结论（verify_closed.py 断言 + 输出）**：`status=CLOSED_2227_ZERO_ADVANCE`，最终 token `(u=2227,a=2227,v=4585,unit=d906a843…,archive=8a778448…)`，worker head `{index:2227,digest:d906a843…,state:4f45980a…}`；旧行保留 units 2228/issued 2227/publication 1/conflicts 0/archives 131/obs 2226/requests 4583；新增仅 archives +1、obs +1、requests +2（issued/units/publication/conflicts +0）；`changed_files` 恰 5（`ledger.db`、段 `.json`/`.jsonl.gz`、`recovery_operations.jsonl`、`recovery_result.json`），`reclaimed_files=17`（units 2211..2227 散件），旧 8 pack 保持，2227 全历史字节保持；`worker_calls={init:1,ready:1,validate:131}`（无 advance）；`new_authority_transactions=2`、`new_advances=0`。`recovery_result.json` 直接读取 status/final/head/133 条 worker 调用与上述一致。
4. **原始五操作日志与段清单**：此前 `96535ec` 已独立核对远端两原件；本轮重建 DELTA 内同一成员 SHA 与 RAW 核对（`recovery_operations.jsonl` `2da99c41…`、段 `.json` `8a778448…`）；五操作顺序与 token 转移精确匹配冻结白名单，无 `advance/confirmUnit/publish`。重建 `close.time` 显示退出 0、墙钟 8.95 s、峰值 167224 KiB；`close.stdout/stderr` 为空（SHA `e3b0c442…`）。
5. **授权链补充**：重建 DELTA 内 `logs/approval.json` 即 `de3dc13b…`（含实际回读 `a_authorization_commit`）；`logs/checked.json` 即 `7a59ce8f…`（停止结果原字节）。未发现与授权范围冲突的证据。

## 3. 非阻断观察（OBS）

- **OBS-1（传输形态与信任）**：闭合证据经 A 的精确增量传输到达（DB 以 7 个 4 KiB 页逐字节 XOR patch 表示，段体由已审 `plain` 拼接按原 gzip 参数无损重建，库存由已审源库存与五变更/17回收/目录改名确定性生成；补丁、成员、ZIP 与 `verified.json` 均被硬编码 SHA 或提交清单锁定）。D 验证的是精确重建结果逐字节等于声明原始证据；原宿主实际执行消耗与外部事件仍属 A 侧陈述，但 `close.time` 等原日志字节已随包锁定，操作者本地批准仍非 Git 签名（沿用 OBS-1 既往限定）。
- **OBS-2（工程恢复而非自然证据）**：闭合仅把已存在的 17 个停止单元完成观察确认、段封装/归档确认与散件回收，输出段载荷 SHA 与 D 从停止场拼接值完全一致，0 新增单位/参考/advance。它是“未完成观察/归档尾无损闭合到完整131拍边界”的恢复能力证据，不是新自然演化或科学阴性/阳性证据。
- **OBS-3（远端镜像）**：本轮重建的完整 DELTA（及其 5 原件）仍为离线可复原对象，A 声明远端镜像未全；D 已用既有已审停止场与增量补丁完成独立复算，采认不依赖再次上传整包。后续若需远端归档，可按重建 payload 逐个原件镜像，不应伪称新增实验。
- **OBS-4（授权边界）**：本 READY 仅限本次实际闭合证据后审；不构成 132..144（221 新 unit）执行授权、不授权推进 2228、不授权重算前131拍/重复确认、不授权第九组动态发布或替换 M5。A 须另行裁决后续；D 未运行 `close_tail.py` 的合法批准或 live 路径。M5 仍唯一正式权威，9a 有界、9b/10 与 I1/I2 未过，冻结物理、CI/部署暂停。

## 4. 正式裁决

- **授权与身份链**：PASS（限域；`277be85` 文本、参数、批准、冻结三 SHA、父提交与回读字段一致）。
- **精确增量重建与闭合场独立复算**：PASS（`rebuild_delta.py` 在 D 已审停止场真实运行得 966087 B / `03eee8f4…` DELTA；`restore_closed.py` 精确 2312 文件；`verify_closed.py` 输出与 `verified.json` 逐字节相同；最终 DB `ceeae690…`、段 `8a778448…`、旧 8 pack/2227 历史/旧行/旧 marker 保持，17 散件回收，0 新 advance、2 新权威事务、worker 无 advance；源保持）。
- **证据缺口（前次 PARTIAL 的 E-1）**：已通过 `bd0f945` 精确增量交付闭合并由 D 独立复算解除。
- **阻断性缺陷：无。** 仅 OBS-1..4 非阻断限定。

**结论**：D 对 M7-T-D 第131拍实际零推进闭合给出 **READY（限域，工程闭合证据采认同并记为 PASS）**，绑定 `277be85` 授权、`1f27df4` 结果与 `bd0f945` 精确增量交付，独立复算全部通过。该 READY 不授权 132..144 或 2228 推进、不授权第九组发布、不替换 M5；后续由 A 另行裁决。0 新增 machine advance，M5 唯一正式权威，9a 有界、9b/10 与 I1/I2 未过，冻结物理、CI/部署暂停。
