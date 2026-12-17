# 执行报告｜外部宿主前检与停止132原件复算/镜像（2026-12-17）

授权：`../EXTERNAL_HOST_PREFLIGHT_AUTHORIZATION.md`（输入 `d9cd3a9e`；执行时 HEAD `f4bab147`，含 D 限域 READY）。执行者按授权第二步在本机全新临时目录运行既有合成夹具；本报告不自签 READY，D 独立签批与 A 最终裁决另行完成。0 新增 machine advance/权威事务/参考；未创建 `approval.json`，未运行 `slice132.py run`，未改冻结源码/物理/旧 marker，未发布第九组。

## 1. 原件复算、恢复与入库（授权第1项）

- 复用 D 已审 closed2227 现场（2312 文件，inventory `bdeab730…`，DB `ceeae690…`）与依赖根（closure `c8893a78…`、resume `340c996a…`、tail `e1b23cdf…`、M5 账本 `a5e78b40…`），身份复核通过。
- 在全新目录 `/tmp/asm_ext_host_20261217/` 运行精确交付：
  - `rebuild.py` 重建原 48 变更原件 + 2359 文件库存；输出与 `exact_transport/rebuilt.json` 逐字节相同（`d9e09d9d…`；inventory `0e953880…`，DB `eac17096…`，48 RAW `6a9572ef…`）。
  - `pack_original.py` 复原原 DELTA ZIP：1,256,954 B，SHA256 `5d1f0c5444c4c142b653912faa60a7602e9ccbb11e7879bc4d148ba62adc13cd`，与声明一致。
  - `restore_delta.py` 恢复 2359 文件场；`check_stopped.py` 输出与 `live132_stopped/result.json` 逐字节相同（`a9f97a71…`）；`verify_candidate.py` 输出与 `m7tf/qualification.json` 逐字节相同（`674b3d99…`）。三者退出 0。
- 在联网主机按授权执行 `mirror132.py`：先 dry-run（缺 44 raw，已有 4 raw），再 `--apply` 写入 46 个新文件（44 原 gzip + `live132_stopped/inventory.json` + `live132_stopped/SHA256SUMS`），随后 dry-run 复核 `new_files=0`、`raw_present_before=48`。独立解压全部 48 个 delta gzip 核对 RAW_SHA256SUMS 48/48 通过，inventory SHA `0e953880…` 通过。已提交并回读为 `df3b7605dc330139b42d1d3d721c95816cf0df1f`。原始 44 件直镜像缺口现已闭合；`exact_transport/` 保留不动。

## 2. 本机 180 秒合成夹具实测（授权第2项）

- 主机身份（详见 `environment.json`）：`d282-run`，Debian 13 (trixie)，kernel `7.0.14-24-pve` x86_64，machine-id `e801c4db80a644fda3962a0280812f08`，boot-id `9afa5472-9280-40fc-a5e6-5f1911aebac8`；CPU `Intel(R) Xeon(R) CPU E5-2620 v2 @ 2.10GHz` ×12；内存总量 100,663,296,000 B（可用约 53.07 GB）；cgroup `cpu.max=max 100000`、`memory.max=max`、`memory.events` oom/oom_kill=0；磁盘可用：`/tmp` 45,043,564,544 B（≥12 GiB），仓库文件系统 930,484,322,304 B；FD soft/hard 524,288；Python 3.13.5（CPython）；Node v26.13.0；Git 2.47.3；DNS `getent hosts github.com` exit 0；`git ls-remote` 分支 exit 0 返回 `df3b7605…`，Git 网络可用。未记录任何密钥凭据。
- 命令与结果（全新目录 `/tmp/asm_ext_host_preflight_20261217/fixture180`，日志/元数据见下）：
  - `python3 -B artifacts/D09_M7_TAIL_ADMISSION_PREREG/host_acceptance_20261217/probe.py run <newdir> --seconds 180`：退出码 0；外部墙钟 180.061941 s（UTC 06:04:11→06:07:11）；夹具内部 `elapsed_s=180.000558`；180 条连续状态（i=1..180）摘要链与 DB 180 行一致；`integrity=ok`；`rss_kib=19308`；末条 `kind=complete`，digest `53b1e69d3c31cc54cd2c95dd7eba8d4c4ff846d012b2ba184bfa84a1d1653ea5`；进程结束后不存在。
  - `... probe.py verify <newdir>`：退出码 0，`steps=180`、`db_rows=180`、`complete=true`、`integrity=ok`、`digest` 同上。
  - 自包含复算 `verify_fixture.py .` 输出与 `verified.json` 逐字节相同；3/3 raw 原字节解压 SHA 与 `RAW_SHA256SUMS` 一致。
- 证据路径：`raw/fixture180/{fixture.db.gz,heartbeat.jsonl.gz,result.json.gz}`、`RAW_SHA256SUMS`、`run_observation.json`、`environment.json`、`logs/`、`verify_fixture.py`、`verified.json`、`README.md`、`SHA256SUMS`。

## 3. 边界

- 本结果为合成非 ASM 夹具在新宿主的一次低负载 180 秒同步完整运行；不是满负荷/掉电/整机验收，不构成自然/演化证据，不证明任一真实 ASM 切片或六短调用 <20 s。宿主夹具与 ASM 物理分账。
- 授权禁止项保持：本报告不是 `A_SLICE132_AFTER_D_READY`，0 新 advance/事务/参考，未执行任何写操作；旧授权仍 STOPPED。是否签发六短调用正向授权由 A 在审阅 D 签批与新宿主实测后另行裁决。M5 保持唯一正式权威，9a 有界、9b/10 与 I1/I2 未过，冻结物理、CI/部署暂停。
