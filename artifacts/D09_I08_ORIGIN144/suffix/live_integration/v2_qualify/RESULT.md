# V2 修订入口零推进资格实测（d282-run，2026-12-18）

依据 [HANDOFF](../../../HANDOFF.md) 最新裁决及 [A 复审](../A_REVIEW.md)：输入 1efd0d2d，d282-run 仅执行修订入口 `regression_v2.py qualify` 与跨拍 `check_cuts.py` 复核。只测零推进资格与跨拍历史，不启动 `run`、不生成新批准/参考、不执行 204、不重算 145 拍。固定输入/场/参考包保持只读。

## 1. 固定原件与命令

FACT：`regression_v2.py` SHA `cd4cb64c7d3b239741d54b19e2a8036f07d6c81d6f359088ae06209768e1d1b1`；候选 `live_obs_batch.py` SHA `a5d9f501235d907e57b6f7186ea11232a4be3f172b3a9514d24cf919ec420c78`；12 项依赖 SHA 全等；四棵固定树（deps 5169 文件/`0b35ad0a…`、源 2244 2360 文件/`0f07d42b…`、evidence 51 文件/`4b910fbf…`、封存参考包 522 文件/`04683034…`）运行前后不变；源库 SHA `81aa9e4e…`、源 token u2244/a2244/v4620/unit `6f36b002…`/archive `6968f45d…`、head index2244/digest 同 unit/state `fd632d96…`；参考包 `RAW_SHA256SUMS` SHA `2771cd31…`。

在仓库根实际执行（输出路径空闲，进程整体另由 `/usr/bin/time -v` 计时）：

- `python3 -B artifacts/D09_I08_ORIGIN144/suffix/live_integration/regression_v2.py qualify --output /tmp/i08-v2-result.json --timings /tmp/i08-v2-timing.json`
- `python3 -B artifacts/D09_I08_ORIGIN144/suffix/live_integration/check_cuts.py artifacts/D09_M7_TAIL_ADMISSION_PREREG > /tmp/i08-cuts-check.json`

FACT：qualify 退出 0，两次完整复跑 `result.json` 逐字节相同（SHA `7ec0fc4f43febd5314a974dc780838a6a3bdae3e36b4d1ef1f6d18e3ede5c983`）；`check_cuts.py` 两次输出逐字节相同且与冻结 `cuts.json` 全等（SHA `b383826a6ef786cb61c796292e77d46c521f68af03d1a7a6f1149c8e2fd00f24`）。

## 2. 增量核查（FACT，实测）

- 真实只读恢复后历史核验：在独立源克隆上以候选派生类恢复，`READY`，token/head 与源全等；recover pread 2448 次/229,424,058B、leases 84、lease_checks 74,936；`_obs_complete()` 为真；history 2244 行与旧 plain 逐字节相等；requests=4620，publication g7=`0682a458…`；副本与源树/DB 未变。恢复后 `inspect=False` 为 READY（0 pread/84 checks），`receipt 2244` 行规范 SHA `4c645536…`、token/unit 一致，`finish` 拒绝 `incomplete`（0 pread/84 checks）；9 个负例（advance/confirmUnit/observe/packSegment/confirmArchive/reclaim 为 `NO_ADVANCE_AUTHORIZATION`，publish 为 `NO_PUBLICATION_AUTHORIZATION`，advance 2449 为 `bounded index`）均 0 pread/0 lease_checks；post token/head 未变，worker 调用 134 次且 advance 0，auths 1 次/stage sealed 2244/missing 0。与 V1 零推进实测字段逐项相等。
- 确认前对照隔离：比较器自测通过精确原字节（2245 unit+obs），单位/观察任一变体被拒绝为 `sealed reference disagreement: unit 2245` / `observation 2245`，自测期间 worker 0 调用；参考原件仅内存只读，`sealed_reference_never_written_to_work`、`sealed_reference_used_as_engine_input=false`、不使用 `reference144.js` 生成；`run_locked` 中真实 advance 后、confirmUnit 前逐字节比较真实 spool unit 与 writer obs 的代码路径保留未执行。
- 压缩字节一致性：参考包 460 条 raw gzip 全部流式解压并与 `RAW_SHA256SUMS` 逐项匹配，总 55,377,845B；类别 plain204/obs204/segments24/references12/ticks12/operations1/origin1；204 plain（规范 `J(unit)+\n`）与 204 obs（规范 `J(obs)`）逐项、链及 pair 聚合 `4018e71f…` 全等；封存终库 SHA `b0570b4d…` 完整性 ok、units2449/obs2448/issued2448/requests5040/archives145/publication2/conflicts0、g7/g8 与 204 绑定全等；12 refs 链至 terminal head `9af729c8…`；650 操作顺序/状态全等。跨拍复核另实际解压 24 份段文件（12 段）共 204 行，与封存 plain 摘要及终库 units 一致；12 个切点 start token、manifest/archives、g8 publication 全等；9 负例全部拒绝。
- 操作和收据：跨拍复核核对 420 笔真实收据（原 DB requests 行、token rev 连续、操作结果一致）及 650 操作、204 单元；源端 receipt 2244 行 SHA 与 V1 相等。零推进资格内 requests=4620 与 g7 未变。
- 资源计时（单次实测，非承诺）：整体进程 run1 墙钟 27.40s、user 24.92s、sys 2.76s、maxrss 160,096 KiB；run2 墙钟 27.63s、maxrss 161,980 KiB；脚本内部 total_s 27.298s（外部 inventory 前/后 4.705/4.656s、clone 零推进臂 13.757s、recover 6.781s、preserved 2.591s）；IO file read 2,797,818,279B/29,157 次，pread 230,273,749B/2,832 次；起始磁盘空闲 43,480,432,640B；rlimit soft/hard 512/524288。
- 失败保全：缺批准与旧批准均 `NO_NEW_AUTHORIZATION`，未创建新批准；真实排他锁争用被拒；负例与结束态无状态/原件变化；`run_locked` 的 `RG_FAILURE` durable 记录后重抛路径按源码保留（未执行 `run`，未产生失败运行）；源/克隆 inventory、DB 与固定树前后一致，临时目录已清理，无 `__pycache__`。

## 3. 边界与复算文件

BOUNDARY：本轮仅修订入口零推进 qualify 与跨拍复核；未执行 `run_locked`/204/新事务/新参考/145 拍/反事实/CI/部署；确认前对照隔离与失败路仅代码级保留加自测/负例，不是实际 204 运行验收；D 独立审计（2448 终点、九组发布、V2 精确候选）与 A 204 批准均未发生。执行者未自签 READY。M5 保持，I1/I2、9b/10 未过，9a 有界。

文件：`result.json`、`timing.json`、`timing_repeat.json`、`process_time_run1.txt`、`process_time_run2.txt`、`cuts_check.json`、`RESULT.md`、`SHA256SUMS`。复算命令同 §1；`cmp` 结果 `result.json` 与复跑相同、`cuts_check.json` 与 `../cuts.json` 相同。
