# 执行报告｜M7-T-F2 稳定主机六切片闭合第132拍（2026-12-17）

## 一句结论

六切片 0..5 在 `d282-run` 同一新建工作副本上按顺序各执行一次，全部退出 0；第132拍闭合，最终 `U=A2244 / v=4620`，4 个新增 advance、5 个新增观察、1 个新归档、10 个权威事务、0 新参考。全部实际输入、输出、日志与终态原始文件已按原名 SHA/单文件 gzip 入库；D 独立后审与 A 对后续204单元/第9组的决定另议，本报告不自签。

## 授权与身份

- 授权：`../STABLE_HOST_CORRECTION.md`（A 纠偏提交 `8eb345e25706d78828e3e08f83faa823434befc0`）；精确候选 `../m7tf2/`（提交 `237c9ef36e1978da1ef29a8d5bc1b625b1f823bc`），其 `slice132.py` SHA `f7b55af712d9a6299cc4132bf71da7ec8e100b42ef038b2e4ece4050b5b8ddf6`、`PROTOCOL.md` SHA `6a0ad939ea067e25f3fd75fbd23f1f87139b45d77d4b2f6a4aeef2501c7df465`；D 独立 READY 提交 `a0fcf339875d1254f4e3312c570c0d7e8c909ab5`（准入级，非 live 授权）。
- 新批准：按 `0dfdd6ef4787b0068c4c1250a7af7195e4529d66` 模板替换为 `A_STABLE_HOST_SLICE132_AFTER_D_READY`，绑定失败尝试 `03ba1cb700823a6fe83dfa09ba3cf2a2e97fc119`、宿主 `d282-run`、候选提交、D 提交、A 纠偏提交及两文件精确 SHA；生成一次，SHA256 `b19914e4ef63664b6e51a8c3ae1b41ad13e0c4bedbd91827ca10f3250c2d77f8`；旧失败批准未使用。
- 宿主与源：`d282-run`（machine-id `e801c4db80a644fda3962a0280812f08`、boot-id `9afa5472-9280-40fc-a5e6-5f1911aebac8`）由 `slice132.py` 在 source_check 前校验；原 SOURCE 2359 文件/11目录保持，`inventory.json` SHA `0e9538808be0239ab5db150d944aa39162cb343cea3b1e973da3fda4288dbf4d`；初始 DB `eac17096…`、参考 `6ed7b9bd…`、publication `(7,0682a458…)`。失败旧工作副本未动。

## 六切片实际执行

每切片外部墙钟由 `run_slice.py` 以纳秒墙钟记录，GNU time 与 RSS 另存；无12秒/20秒正确性时限。切片0..4 实际均超过20秒并合法完成。

| 切片 | 退出 | 外部墙钟(s) | GNU wall | RSS(KiB) | 内部 elapsed(s) | 初始 -> 最终 (u,a,v) | 新 advance | cut inventory SHA |
|---|---:|---:|---:|---:|---:|---|---:|---|
| 0 | 0 | 24.719904502 | 0:24.71 | 110272 | 24.612279 | 2240,2227,4610 -> 2240,2227,4611 | 0 | `58146982…` |
| 1 | 0 | 23.903906878 | 0:23.90 | 110896 | 23.789045 | 2240,2227,4611 -> 2241,2227,4613 | 1 | `637057a7…` |
| 2 | 0 | 23.845690143 | 0:23.84 | 99836 | 23.738896 | 2241,2227,4613 -> 2242,2227,4615 | 1 | `b75f7818…` |
| 3 | 0 | 24.295395705 | 0:24.29 | 111080 | 24.186914 | 2242,2227,4615 -> 2243,2227,4617 | 1 | `c3913324…` |
| 4 | 0 | 24.492985125 | 0:24.49 | 102608 | 24.377278 | 2243,2227,4617 -> 2244,2227,4619 | 1 | `f55b52bb…` |
| 5 | 0 | 15.777165190 | 0:15.77 | 109748 | 15.660907 | 2244,2227,4619 -> 2244,2244,4620 | 0 | `1ba21b90…` |

- 16 条 `TF_OPERATIONS.jsonl` 顺序与协议一致：`observe 2240`；`advance/confirmUnit/observe 2241..2244`；`packSegment/confirmArchive/reclaim 2244`；状态分别为 `READY` / `PENDING_CONFIRM` / `OBSERVATION_INCOMPLETE` / `READY` / `READY` / `READY` / `READY`。
- 各切片 stdout 与对应 `TF_CUT-k.json` 逐字节相同；stderr 全空；`TF_IN_PROGRESS.json` 与 `TF_FAILURE.json` 终态均不存在；六切片各一次，无重试，无外部超时。

## 终态与完整性

- 终态数据库：SHA256 `81aa9e4ecf69121fc76828f884d5ee9b41fbc0ab5f8d9ec504526c75c70356e0`，size 3,788,800 B，`integrity=ok`。
- 七表：`units=2245, issued=2244, obs=2244, archives=133, requests=4620, publication=1, conflicts=0`。
- 末单元：`i=2244, rev=4618, h=6f36b002d8c1b2bc9ab95f73e89c9fb2c840842461ae02354036da1a19c87d44, z=fd632d960a7a57e0393f355051e03533d47b3d7963cfcb1d27630f02e8b3ea70`。
- 末归档：`i=2244, rev=4620, h=6968f45d48d3ea5a41939a4fa1b098838646e8067e1bdde90a181fda9c999e79`。
- 末请求 token：`{u:2244, a:2244, v:4620, locked:false, unit:6f36b002…, archive:6968f45d…}`；publication 仍为 `(7,0682a458a080de5359913deda494533ba71911621718af4c3c7e212eed191bba)`。
- 终态工作副本相对源：新增 14 文件（`TF_ORIGIN.json`、`TF_CUT-0..5.json`、`TF_OPERATIONS.jsonl`、obs 2241..2244、新 segment 两件），修改 1 文件（`ledger.db`），回收删除旧 units 2228..2240 共13件（原字节仍在未改 SOURCE 的 `inventory.json` 引用中）；目录仅因切片0把空残留 `m3-active-nzmsa1ji` 改名为 `preserved-m3-active-nzmsa1ji`。
- 原 SOURCE 2359 文件/11目录逐项与 `../live132_stopped/inventory.json` 一致；继承 marker `IN_PROGRESS.json`、`TAIL_IN_PROGRESS.json`、`TAIL_ORIGIN.json`、`inherited_FAILURE.json` 在工作副本中未改。

## 证据封存

- 15 个新增/变更实际原始文件按原名 + `.gz` 单文件无损 gzip 存于 `delta/`，`RAW_SHA256SUMS` 列原名与解压后内容 SHA；`SHA256SUMS` 列本目录所有存储文件哈希。
- 日志（批准、stdout/stderr/time/external）、构建与调用脚本、2360 文件终态 inventory 摘要、diff、terminal_check、独立 replay `verify_success.py` 及实际输出 `verified.json` 全部在本目录。
- 复算：

      python3 -B verify_success.py . > checked.json
      cmp checked.json verified.json
      sha256sum -c SHA256SUMS

## 边界

执行者只登记实际执行结果；D 独立后审和 A 对剩余204单元/第9组的决定另行进行。M5 仍唯一正式权威；9a 有界，9b/10 与 I1/I2 未过；不扩展后续单元、不启动第9组、不扩窗、不重算参考、不删旧 marker、不替换 M5、不改冻结物理/观察器/权威/归档算法；CI/部署暂停。
