# D09 I08 唯一 204 单元真实工程对照执行记录（d282-run，aa06b534）

2026-12-18；执行主机 `d282-run`；仓库 HEAD `aa06b534aa4f916fcd46b19b3d179653884c94d0`；分支 `engineering/e1-e2-u1-matrix-contract`。执行命令：

```sh
python3 -B artifacts/D09_I08_ORIGIN144/suffix/live_integration/execute_once.py "$(git rev-parse HEAD)"
```

外层退出码 `0`，stdout/stderr 为空，状态 `WAIT_POSTAUDIT`（仅进入后审，不自行替换 M5，不签发通过结论）。

## 事实

- **入口与主机条件**：`execute_once.py` SHA256 `2799c3579f705f81bb8697f91bee11204af52083988807b0bdea636be1564cd5`；主机 `d282-run`；裁决提交 `aa06b534…`；运行后现场保留，未删除 `/root/.asm_i08_v2_once_dc0c256d` 与 `/tmp/asm_i08_v2_once_dc0c256d`，未迁移或重试。
- **12 拍顺序执行**：tick 133..144 各一次独立进程，全部 `exit_code=0`、stderr 空；`approval.json` SHA256 `a3360842c9f1463c6bc07dbdf03fbeb0254fbb154505dae6e8c08851eab5593e`。每拍 17 次 advance，共 204 次；`rg-operations.jsonl` 650 行，末两行 `finish`、`publish`，发布提交 `6d474ed24b26bab8d9508ed2d236d09b0aa8bfa8f2939d8457b4afab28cbe4fa`。
- **时间**：外层纳秒墙钟合计 `1007.658916336 s`（逐拍 76.347290140, 77.030144039, 78.542179821, 79.722194051, 80.886304936, 82.409869610, 83.639630947, 85.202467011, 86.524934816, 87.622527199, 89.392767944, 100.338605822 s），为原 M7-T-G 12 拍外部基线 `3394.208079789 s` 的 `0.29687599954055877`；内部 `rg-tick` `elapsed_s` 合计 `1005.8712656204589 s`，对照原内时 `3376.161 s`。前 6 拍 `474.937982597 s`、后 6 拍 `532.720933739 s`，末拍/首拍 `1.3142392564032923`。GNU time 汇总 user `878.23 s`、sys `135.32 s`、最大 RSS `176924 KiB`。逐拍明细见 `state/tick_summary.json` 与 `logs/`。
- **终态**：`units=2449, issued=2448, obs=2448, archives=145, requests=5040, publication=2, conflicts=0`；`runs=(2448,2448,5040)`；末 unit `9af729c8b918b137bceed1ba5e33d15e2a2f2d953a76bdbacf6a2a29d4f68331`；末 archive `395b8d6c52ff70f8049408c43f177af81bc1ed9e37269f50c97ef5de0e27600d`；末请求 `confirmArchive-2448` token `{u:2448,a:2448,v:5040,unit:9af7…,archive:395b…,locked:false}`。终态 DB SHA256 `b0570b4d68f911ec46cf58b32500d915a753278cf1cef3576a76dd7a17be5b69`，完整性 `ok`；动态第 9 组 `group-08.pack` SHA256 `6499246edbf92071fc93aa65c6b5a11544efbb12f47080e4cb87766afb813771`、28,678,472 字节，发布记录摘要 `6d474ed2…`，`prior` 为 g7 `0682a458…`，272 units/272 obs/16 segments。终态 DB 与第 9 组包原字节均与原 M7-T-G 2448 终态一致。
- **工作副本差异**（相对未修改的 2360 文件 2244 源）：新增 15 文件（`RG_ORIGIN.json`、`rg-operations.jsonl`、12 个 `rg-tick-*.json`、`integrated/packs/group-08.pack`）；移除 76（68 个 2177..2244 `integrated/writer/obs` 原文件 + 8 个对应 segment 清单/段体，均已在第 8 组封存并可读回）；变更 1（`integrated/authority/ledger.db`，`81aa9e4e…` → `b0570b4d…`）。终态工作副本为 2299 文件/11 目录。注：按 V2 入口实现，204 个新单元与观察经确认前逐字节比较后进入 DB/归档，不以独立 `plain/*.unit` 与 `writer/obs/*.unit` 文件物化；原 M7-T-G 工作树里的 `TG_ORIGIN.json`/`tg-*`/`plain/000000002245..2448` 等不在此 V2 工作副本中。比较证据见 `state/work_diff_vs_source.json`、`state/work_inventory.json.gz` 与 `delta/`。

## 文件

- `logs/`：外层退出/空输出、批准、`completed.json`、主机身份，以及 12 拍原始 `external.json`/`stdout`/`stderr`/`time`。
- `delta/` + `RAW_SHA256SUMS`：本次运行产生的 16 个新/变更工作文件（15 新增 + 1 变更）逐文件无损 gzip 与解压后 SHA256。
- `state/`：`work_diff_vs_source.json`、`work_inventory.json.gz`、`terminal_check.json`、`tick_summary.json`。
- `verify_once.py`：stdlib 独立复算器；`verified.json` 为其实际输出。

## 复算

```sh
cd artifacts/D09_I08_ORIGIN144/suffix/live_integration/once_aa06b534
python3 -B verify_once.py . > /tmp/once_verified.json
cmp /tmp/once_verified.json verified.json
sha256sum -c SHA256SUMS
```

## 边界

本包为执行端原件交付，状态 `WAIT_POSTAUDIT`；D 后审与 A 裁决另行进行。未修改冻结物理/观察/权威/归档/原现场，未新增参考、未运行 145 拍、未替换 M5、未启动 CI/部署。M5 仍为唯一正式权威；9a 有界，9b/10 与 I1/I2 未通过。原始工作现场保留于 `/tmp/asm_i08_v2_once_dc0c256d`，独占标记保留于 `/root/.asm_i08_v2_once_dc0c256d`。
