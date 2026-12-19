# A D09 M7-T 活动尾缺口接入与最小真实回归入口资格：零推进实测（WAIT_D / NO_NEW_AUTHORIZATION）

2026-12-18，主机 d282-run，仓库 HEAD d186c44407d46b60f38183cc9343cd44439869ab（分支 engineering/e1-e2-u1-matrix-contract）。依据 [HANDOFF](../../HANDOFF.md) 第3、4条及既有 M5 唯一正式权威、M7-T-G 真实 2244→2448 历史、I08 batch_read 候选。本轮只做零推进实际 M3/M7 接口接入对照、最小真实回归入口构造与原件资格、零推进实测；没有 D 审计、没有生成新批准、没有启动 204 单元真实回归、没有调用 reference144.js 生成参考、没有新物理/反事实/145拍/CI/部署。全部结论限本机独立临时克隆与固定原件。

## 1. 真实 M3/M7 活动尾接入对照（live_obs_integration.py）

FACT（固定输入）：依赖 12 文件 SHA 全等（closure.py c8893a78…、resume.py 340c996a…、tail.py e1b23cdf…、integrate.py 9d3d5da6…、recover.py b8d69dcb…、m3.py 2a266a30…、store.py 39d8d3e5…、controller.py 64f29e4a…、authority.py b7a63dde…、extend.py add47977…、continue2244.py 0b934ead…、M5 ledger.db a5e78b40…）；候选文件 live_obs_batch.py SHA a5d9f501235d907e57b6f7186ea11232a4be3f172b3a9514d24cf919ec420c78；五棵固定树前后逐字节保持：deps 5169文件/0b35ad0a…、2240现场2359文件/433f5605…、work132 2360文件/0f07d42b…、work2448 2515文件/34da0312…、封存参考包522文件/04683034…、证据51文件/4b910fbf…。原 DB：2240现场 eac17096…、work132 81aa9e4e…、work2448 b0570b4d…；原输入全部前后SHA不变。

FACT（实际构造）：独立派生类 CandidateObsTail，MRO 为 CandidateObsTail→Tail→Recovering→Integrated→Extended→OriginResident→StreamingResident→System；相对冻结 M7-T 仅替换有效 `_obs_complete`（globals只增 `packed_verify`），其余成员恒等；错误有效方法在构造期以 `unexpected effective observation method co_code` 拒绝；未自动安装到任何原模块。批读取最多17件，仍逐件 os.pread 并核验原包索引hash与权威obs hash；批首尾各执行真实 Sealed 全域 guard。

FACT（真实2240现场，双独立克隆）：原现场锁定 m3-active-nzmsa1ji 仅在同临时克隆中按原残留语义隔离为 preserved-m3-active-nzmsa1ji（父目录fsync），输入现场未改。原方法与候选方法表示相同状态与操作语义；`recover` 返回 OBSERVATION_INCOMPLETE，token u2240/a2227/v4610/unit e8f379f3…/archive 8a778448…、head index2240/digest e8f379f3…/state 5f08fd8c…一致；recover pread 4624次/458123591B 双方相等；inspect/receipt/finish 每次 pread 2176次/228699533B 双方相等；租约检查原 vs 候选：recover 401385 vs 85993、inspect/receipt/finish 各 335244 vs 19852（差值每项 315392，仅重复全域检查计数下降；内容读取与哈希未削减）；auth、stats、worker调用、原观察原件、DB与收据未改；0 advance/0 权威事务/0 参考。finish 在READY语义为 `incomplete`，未授权操作拒绝与原件一致。

FACT（故障与直接负例）：9类真实路径故障新旧两臂结论一致：catalog_tamper=`catalog identity`；inter_batch_real_lease_invalidation/inter_batch_real_path_swap/intra_batch_real_path_replace=`lease/path identity`；packed_original_tamper=`sealed content mismatch`；preserved_active_residue=`PRESERVED_ACTIVE_RESIDUE`；preserved_stage=`PRESERVED_STAGE`；root_tamper_after_auth=`wrong root`；wrong_authority_observation_hash=`packed observation`。候选直接负例：18件/空批=`packed batch bound`、非包路径=`not packed`、无关原包替换在尾guard=`lease/path identity`、错误缓存摘要/错误期望权威hash=`packed observation identity`；recover 正例成功。

FACT（只读既有入口）：work132 READY_2244 与 work2448 BUDGET_END_2448 只读克隆比较，原/候选状态、token、head、auths、stats、worker调用、pread计数、租约检查、原观察原件、DB未变全部一致；work2448 finish=BUDGET_END 双方一致；0 advance/0 事务/0 参考。work132/work2448 的真实原输入树前后保持。

计时（本机 d282-run，单次执行，仅实测非承诺）：总墙钟 234.944s（phase main_2240 60.607s、faults_2240 106.223s、work132_readonly 20.349s、work2448_readonly 23.556s、tree inventory前后 7.309+7.377s、direct negatives 8.643s、其余见 timing.json）；运行最大RSS 131484 KiB；磁盘空闲 43,526,361,088B；rlimit 524288/524288。结果文件两次完整复跑逐字节相同（SHA 0b713852d22eaf1ed05ff7f6aca9b7b7b9c97242066e65fffeae102b8cf41572）。

## 2. 最小真实回归入口构造与资格（minimal_regression_entry.py）

FACT（入口构造）：从 M7-T-G 实际 `continue2244.py` 的 `run_locked` 义务派生（原件 SHA 0b934ead…）；脚本 SHA 950f78aea1c1d29f29fb30de2217810fe3380895a5b4ff7fb4982f071fda097d。使用同一特权域内的真实 resident/M3/M7 栈（closure.configure/c.check）、真实 authority DB/worker/确认/恢复/归档/回收/发布路径，候选类仅以冻结 `build_for_resident` 派生并替换有效 `_obs_complete`。不使用 reference144.js 生成参考；封存参考204单元与204观察仅作为内存只读比较材料，绝不写入工作目录、不进入引擎/worker、不作为尾输入。

FACT（新批准门）：`run` 需要新决定 `A_MINIMAL_REAL_REGRESSION_204_AFTER_D_READY`，范围[2245,2448]、source_commit eb8ef9dd…、主机 d282-run、start_db 81aa9e4e…、inventory 9c6bc8b7…、root、prior 0682a458…、封存参考包 sha 2771cd31…、候选 sha a5d9f501…、4个提交身份及 frozen sha256 映射；缺失与旧204批准均返回 `NO_NEW_AUTHORIZATION`；脚本不创建任何批准。实际以旧批准运行CLI在第47行拒绝，且 `/tmp/d09_rg_negwork` 未创建。

FACT（封存参考资格，只读）：RAW_SHA256SUMS 460条/55,377,845B 逐项流式gzip解压校验SHA并通过；类别 plain204/obs204/segments24/references12/ticks12/operations1/origin1；terminal_check SHA ed328bd3…、inventory gz SHA 55da1c35…/raw SHA 3b2efde5…；204份 plain（规范 `J(unit)+\n`）与204份 obs（规范 `J(obs)`）逐一对齐、index连续2245..2448、链自 source head fd632d96… 到 terminal head 9af729c8…；pair聚合 SHA 4018e71f…；封存终库只读完整性ok、units2449/obs2448/issued2448/requests5040/archives145/publication2/conflicts0、publication g7 0682a458…、g8 6d474ed2…、publication_base [(6,0d6d0bba…)]、逐行units/obs/issued绑定204全等；12个tg-reference前后链与terminal head全等；650行操作顺序（每单元advance/confirmUnit/observe、每17单元packSegment/confirmArchive/reclaim、末finish/publish）与状态全等；终库 inventory 2515文件/11目录中232条raw/inventory哈希相等，另228条为已打包回收的obs/segments（原路径不在终工作目录，语义一致）。比较器自测：封存2245原件通过，单位/观察任一字节变异拒绝为 `sealed reference disagreement: unit 2245` / `observation 2245`，且不调用worker。

FACT（真实入口义务保留，未执行204）：run路径保留原起始tick133/144复制与身份、RG_ORIGIN、RG_IN_PROGRESS、RG_FAILURE异常停机、逐tick rg-tick/运行前prev cut身份、原source与sealed reference双预检、preserved、每op c.check、durable操作日志、packSegment/confirmArchive/reclaim、i=2448时保留g7不变、g8发布(prior/last/index/9 leases)与finish BUDGET_END、publish后记录、全历史核对（旧plain1..2244+封存参考2245..i，内存比较）、继承七表行保持、请求数/advance17计数、回收后原观察pack读取核验、outer flock排他非阻塞、failure durable后重抛、tick记录与marker清理。每次advance后、confirmUnit前同时逐字节比较实际 `spool` 单元与实际 `writer/obs` 观察与封存参考；实际引擎生成的未来字节才写入自身工作spool，封存原件从未写工作目录或喂给引擎。

FACT（原件零推进实测，allow_advance=False）：独立临时克隆 work132（复制前后inventory全等），候选 resident recover 返回 READY、token u2244/a2244/v4620/unit 6f36b002…/archive 6968f45d…、head fd632d96…；recover pread 2448次/229,424,058B、租约检查74936、租约84；`_obs_complete` 真；history 2244行与旧plain逐字节全等；requests=4620、g7 digest=0682a458…；inspect=READY（0 pread/84检查）；receipt 行规范 `J(row)` SHA 4c64553640ab58f9e0922754d1fe81791562b774094ce84c760102d617fbc7a4，token/unit一致；finish=`incomplete`；9个负例（advance/confirmUnit/observe/packSegment/confirmArchive/reclaim/inspect(True) 为 NO_ADVANCE_AUTHORIZATION、publish 为 NO_PUBLICATION_AUTHORIZATION、advance 2449 为 bounded index）均0 pread/0租约检查；post token与head同源、worker调用134次且advance调用0；克隆inventory与源全等、DB SHA 81aa9e4e…未改、源树未改；失败拒绝不产生状态变化。总墙钟27.708s；最大RSS 160376 KiB；磁盘空闲43,526,098,944B；rlimit 软512/硬524288（脚本按原义务设软限512）；IO计数：文件读取29,157次/2,797,818,279B（含前后外部inventory与参考复算），pread 2,832次/230,273,749B；真实排他锁测试第二fd争用被拒；两次完整qualify结果逐字节相同（SHA 9d37cbf4074feb8f0cb434d46b43b9f9f1811ea1f41e04778fa03ba22a89236b）。

## 3. 边界与裁决状态

BOUNDARY：本轮是候选接入真实M3/M7接口的零推进实际对照与最小回归入口构造/资格/零推进测量；不是D审计、不是真实整机接入验收、不是204执行、不是速度/资源承诺。批首尾guard使单次检查间隔扩大，租约信任边界与故障停机语义、非分离活动尾适用性仍需独立D审查。未做并发写、掉电、独立持久域或真实Tik相位验收；未来真实整机提速未测。未给出任何新批准；D端点后审与真实候选READY均缺；204整机对照保持 `NEGATIVE/BLOCKED_NO_D_READY`（`NO_NEW_AUTHORIZATION`）。M5唯一正式权威、冻结件、既有授权、反事实/145拍/参考重算/部署禁令均未改。科学结论不变（9a有界，9b/10与I1/I2未过）。独立D后续按HANDOFF增量审计；执行者不自签READY、不写AUDIT.md、不执行204。

## 4. 复算与文件

从固定 HEAD d186c444 取得 `suffix/integration/active_obs/live_obs_batch.py`（SHA a5d9f501…）与依赖 M7-T-G 固定树；输入为 `/tmp/d09_s132_scene`（2240现场）、`/tmp/asm_ext_host_tf2_20261217/work132`、`/tmp/asm_ext_host_tg_20261217/work2448`、`artifacts/D09_M7_TAIL_ADMISSION_PREREG/live132_tf2` 与 `m7tg_2448`。
执行（python3 -B，sys.dont_write_bytecode）：
- `python3 -B artifacts/D09_I08_ORIGIN144/suffix/live_integration/live_obs_integration.py --output /tmp/new_result.json --timings /tmp/new_timing.json`，随后 `cmp /tmp/new_result.json artifacts/D09_I08_ORIGIN144/suffix/live_integration/result.json`。
- `python3 -B artifacts/D09_I08_ORIGIN144/suffix/live_integration/minimal_regression_entry.py qualify --output /tmp/new_regression_result.json --timings /tmp/new_regression_timing.json`，随后 `cmp /tmp/new_regression_result.json artifacts/D09_I08_ORIGIN144/suffix/live_integration/regression_result.json`。
- 入口拒绝验证：`python3 -B .../minimal_regression_entry.py run <source> <evidence> <package> /tmp/work <package>/logs/approval.json 133` 必须为 `NO_NEW_AUTHORIZATION` 且不创建工作目录。

文件：`live_obs_integration.py`、`result.json`、`timing.json`、`minimal_regression_entry.py`、`regression_result.json`、`regression_timing.json`、`RESULT.md`、`SHA256SUMS`。计时文件名仅记录本机实测，不要求复算时间相同；result/regression_result 确定性字节相同。
