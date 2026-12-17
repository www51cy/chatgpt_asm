# 执行报告｜M7-T-F 六短调用在 d282-run 停止于切片0（2026-12-17）

授权：`../m7tf/AUTHORIZATION.md`（提交 `0dfdd6ef4787b0068c4c1250a7af7195e4529d66`，parent `cd953fbae157170c2617b89c8e19a6ce57b96f97`），参数见 `../m7tf/authorization_parameters.json`。执行前核实 HEAD/远端分支均为 `0dfdd6ef` 且包含本授权，无冲突/撤销；冻结 `slice132.py` SHA `be34ce127c00ec98e642cba83ca3ac57335d11e5e2e1ce53bceae69fe26e6bd3`、`PROTOCOL.md` SHA `27208c5a984da9b9be955a44654028e7df9e34d44b8c1559a3796c7d01020819`，依赖 `closure.py` `c8893a78…`、`resume.py` `340c996a…`、M5 账本 `a5e78b40…`、tail `e1b23cdf…`。原依赖根 `/tmp/d09_m7te_audit` 的 `m7tc_SHA256SUMS` 17/17 现存条目一致（CORE ZIP 本身未在根内），`m5/PACKAGE_SHA256SUMS` 5043/5043 一致；`verify_candidate.py /tmp/d09_m7te_audit /tmp/asm_ext_host_20261217/restored_scene /tmp/asm_ext_host_20261217/rebuilt_evidence` 退出 0，输出与 `../m7tf/qualification.json` 逐字节相同，2359 文件/11 目录库存 SHA `0e953880…`、DB `eac17096…`、48 RAW SHA、原 marker 均一致。

宿主：`d282-run`，machine-id `e801c4db80a644fda3962a0280812f08`，boot-id `9afa5472-9280-40fc-a5e6-5f1911aebac8`（与已审前检 environment.json 一致，未重启/换宿主）；Python 3.13.5、Node v26.13.0、`/tmp` 可用约 45 GB、FD 硬限 524288、内存可用约 53 GB、Git 网络可用。为执行授权中的原始计时命令，宿主机原先缺少 `/usr/bin/time`，安装 Debian `time` 1.9-0.2 包；未改冻结源码/物理/原场。

## 执行与停止

批准按固定提交参数加 `a_authorization_commit=0dfdd6ef…` 生成一次，SHA256 `24f7b16e98c633bcdc335abfaee373cdf0d08745790d3a7d34c669a945f9e6a7`。新 WORK `/tmp/asm_ext_host_sliced_20261217/work132`、LOGDIR `logs/`。

- 首次调用因尚未创建 WORK 父目录，在锁文件打开阶段即失败（`FileNotFoundError: .../work132.tf.lock`，外部墙钟 2.215 s）；未创建工作场、锁、marker 或任何 ASM 状态，原样保留于 `precondition_failure/`。补齐父目录（WORK 仍不存在）后执行授权的唯一实际切片0。
- **切片0实际执行**：退出码 1；外部墙钟 15.19860664 s（`logs/slice-0.external.json`），GNU time 墙钟 0:15.19、RSS 109196 KiB；stderr 为 `slice132.py:94 ValueError: no time reserve for mutating group`（源检查、复制 2359 文件、rename 副本内空残留、recover 及头部校验后超过 12 s 预留门，故未进入任何变更加权操作组）。
- 按授权保存停止：`TF_IN_PROGRESS.json`、`TF_FAILURE.json` 保留；未重试切片0；未启动切片1..5。

## 实际终点与完整性

- 水位/令牌：`U2240 / A2227 / v4610` 不变；`units=2241`、`issued=2240`、`obs=2239`、`archives=132`、`requests=4610`、`publication=1`（g7 digest `0682a458…`）、`conflicts=0`；数据库 SHA `eac17096…` 与源逐字节相同，`integrity=ok`。
- 0 新增 machine advance、0 权威事务、0 新参考、0 观察确认、0 完整拍归档、0/4 字节推进对照；`TF_CUT-0.json` 不存在、无 `TF_OPERATIONS.jsonl`；切片1..5未执行。
- WORK 相对源仅新增 `TF_ORIGIN.json`、`TF_IN_PROGRESS.json`、`TF_FAILURE.json`，以及副本内空残留 `integrated/writer/m3-active-nzmsa1ji` 改名为 `preserved-m3-active-nzmsa1ji`；无旧文件被修改/删除。
- 原 SOURCE 2359 文件/11 目录保持，与 `inventory.json`（SHA `0e953880…`）逐项一致；原 `TAIL_IN_PROGRESS.json`、`TAIL_ORIGIN.json`、`IN_PROGRESS.json`、`inherited_FAILURE.json` 保持原样；未在原停止场写入。

## 边界

失败按授权封存，不宣称成功；不启动后续204单元或第9组，不删旧 marker，不重跑。D 独立后审与 A 另行裁决；执行者未自签 D/A。M5 仍唯一正式权威，9a 有界、9b/10 与 I1/I2 未过，冻结物理、CI/部署暂停。
