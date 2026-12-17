# 执行报告｜M7-T-G 第133—144拍十二拍连续运行与动态第九组发布（2026-12-17）

## 一句结论

按 A 条件授权在 `d282-run` 上以精确候选连续执行第133—144拍，十二拍各跑一次、全部退出 0；真实跑到 `U=A2448 / v=5040`：新增204实际推进+204参考推进、420权威事务、12归档、1次动态第九组发布，零冲突、零超窗。终态库摘要 `b0570b4d…`、`integrity_check=ok`，终态工作副本2515文件/11目录与归档库存逐文件一致；整机只读重开验收通过（`recover → BUDGET_END`、D=U、O(U)、2448历史行、5040请求、越界五动作全拒、零新增）。本报告只登记执行者实际计算与证据，不代替 D 对2448终点的独立后审与 A 裁决。

## 实际执行

- 身份：`d282-run`，machine-id `e801c4db80a644fda3962a0280812f08`，boot-id `9afa5472-9280-40fc-a5e6-5f1911aebac8`，Linux 7.0.14-24-pve，Python 3.13.5，Node v26.13.0。
- 单一批准：`logs/approval.json` SHA `dce33c7d30b05996799be51976cb4c54899ab3c645f1a21d7b0e57f526729ac1`；绑定源库存 `9c6bc8b7…`、源库 `81aa9e4e…`、root `a13d7ab2…`、prior `0682a458…`、候选 `0b934ead…`、clos/协议/resume SHA；批准来自真实提交 `eb8ef9dd…` 与 D READY `534a1cc1…`，frozen/A 授权 `0f7f47cf…`。
- 十二拍按序各执行一次（同一新工作副本 `/tmp/asm_ext_host_tg_20261217/work2448`），全部退出 0、stdout/stderr 空；外部实测墙钟（秒）188.460、206.296、221.295、240.158、255.169、273.051、291.016、308.079、323.709、340.273、362.299、384.403；GNU time 最大 RSS 107116–150364 KiB。
- 每拍结束单元/请求：2261/4655、2278/4690、2295/4725、2312/4760、2329/4795、2346/4830、2363/4865、2380/4900、2397/4935、2414/4970、2431/5005、2448/5040；每拍17实际+17参考推进、35事务；第144拍完成动态第九组发布（组8）。

## 终态与整机验收

- 终态计数：`units=2449, issued=2448, obs=2448, archives=145, requests=5040, publication=2, conflicts=0`；`runs=(u2448,a2448,rev5040)`；末单元 `9af729c8…`、末归档 `395b8d6c…`、末请求 token `{u:2448,a:2448,v:5040,locked:false}`；发布 g7 摘要 `0682a458…`、g8 摘要 `6d474ed2…`，g8 包 SHA `6499246e…`。
- 终态库原字节 `b0570b4d68f911ec46cf58b32500d915a753278cf1cef3576a76dd7a17be5b69`、完整性 `ok`；源工作副本（work132）库仍 `81aa9e4e…` 未动，七表加 publication_base 旧行全为终态超集。
- 终态工作副本2515文件/11目录，与 `state/work_inventory.json.gz` 逐文件一致；相对源增231、删76、改1（库）；旧8包与 catalog 保持；`TG_ORIGIN.json` 在，`TG_IN_PROGRESS/TG_FAILURE` 不在；原 IN_PROGRESS/TAIL/origin/FAILURE/RESUME 标记保持。
- 完整复算（`verify_success.py`，退出0）：460份原始文件 gzip/SHA 全过；终端库与发布记录精确；从2176锚经旧4段+新12段共16段、272观测逐行重放至2448头部；204 plain/obs 与库三向绑定全等；12拍记录/参考/日志/租约/650行操作序逐项精确。
- 整机验收（`accept_terminal.py`，退出0）：源现场零改动；七表旧行保持；204个新观测全部通过真实 `m1.ports.check`（总 words 529888、ports 26187、links 1200），两类篡改负例（改 unit、改 access，均配新摘要）均被拒；隔离副本只读重开 `recover → BUDGET_END`，token/head 精确，D=U、O(U)，2448历史行、5040请求、g7/g8发布保持，advance/confirm/observe/pack 越界拒、publish 无授权拒，advance worker 调用0，副本与原现场逐文件未变。

## 证据与复算

完整原始证据在 `delta/`（460份原字节无损 gzip）与 `RAW_SHA256SUMS`；主机、批准、逐拍日志与纳秒墙钟在 `logs/`；库存/差异/终态检查在 `state/`；脚本 `run_tick.py`、`verify_success.py`、`accept_terminal.py` 与输出 `verified.json`、`state/full_acceptance.json`；`SHA256SUMS` 覆盖本目录全部存储文件。

    python3 -B verify_success.py . > checked.json
    cmp checked.json verified.json
    sha256sum -c SHA256SUMS

## 边界

本目录是执行者真实运行与只读验收的原始归档；D 对2448终点及第九组的独立后审、A 对交付的裁决另行进行，本报告不自签审。未扩窗、未重算早期参考、未删旧标记、未替换 M5、未改冻结物理/观察/权威/归档算法，M5仍唯一正式权威；科学 9a 有界，9b/10 与 I1/I2 未过；CI/部署暂停。
