# U1 原始件远端存储格式（Codex 工程约定）

新节的原始逐拍账本与检查点（`attempts.jsonl`、`start.json`、`end.json`、`events.json.gz`、`states.jsonl.gz`）**默认**以**单文件无损 gzip** 形式提交进普通 git，`<run>/SHA256SUMS` 保留归档的原始文件名与内容哈希；只有明确标注「无需远端核验」并说明理由才允许分离存放，不得默认分离。本文件说明理由与核验口径，不改变任何物理、运行授权或科学裁决。

## 为什么要放远端

源码不足以核验「从检查点续跑」类实验：`start.json`/`end.json` 是恢复前像，`start-delta.json` 是对某个基准检查点的 RFC-6902 增量，离开基准不可独用。只有原文与源码同仓，后续窗口才能不依赖离线包逐字节复算。此前 §140/§141 的 raw 只在离线包，导致远端缺口；§137 起改为 raw 入仓。

## 为什么用单文件 .gz，不用 zip

- zip 是容器归档：git 层面是单个不透明二进制，无法去重、无法部分取用，且与「仓库保存源码+证据、原件单独封装」的归档纪律冲突；每次更新都要重打整包。
- 单文件 `.gz` 与源码同级、按文件名可读，`git` 对其按 blob 处理；单文件小（本批每个 run 目录约 1.9 MB，最大单文件 <0.5 MB），远低于 GitHub 100 MB/文件硬限。
- gzip 通用：Python 标准库、7-Zip、Windows 资源管理器均可解；无需额外工具。

## 具体口径

- 体积较大的明文（`attempts.jsonl`/`start.json`/`end.json`，以及 `split.json` 等数十 MB 级的大检查点）用 `gzip -9 -n` 产出确定性 `.gz`（无时间戳、无原名），磁盘名为 `<name>.gz`；小明文（`start-delta.json`、`birth*.json`、`selection.json`、`summary.json`、`eligibility.json` 等）原样存明文。
- 本已是 gzip 的 `events.json.gz`/`states.jsonl.gz` **原样拷贝**，不重复压缩（保证字节等同归档原件）。
- `<run>/SHA256SUMS` 内容与离线包内 `runNNN/SHA256SUMS`、以及节级 `runNNN.sha256` 逐字节一致：列**原始文件名**与哈希。
- 核验按**清单所列原文件名**判定哈希口径，再按磁盘存储形态取值：条目名以 `.gz` 结尾（`events.json.gz`/`states.jsonl.gz`）→ 哈希对应**存储的 .gz 字节**，直接比对；条目名为明文（`attempts/start/end/split/start-delta/birth*` 等）→ 哈希对应**明文内容**，磁盘为明文 `<name>` 则直比、磁盘为 `<name>.gz`（大文件）则解压后比。清单始终只列原文件名。
- 节级 `runNNN.sha256`（RESULT 中「原件哈希/账本与检查点哈希」链接）与 `<run>/SHA256SUMS` 内容相同，二者可互为参照；原始件紧邻其清单存放于 `<run>/<arm>/`。

## 不回改老节

已提交的大检查点（如 51.9 MB 的 `cp_end.json`）不回溯重压缩：git 历史不可变，重压缩会打断既有证据链哈希绑定，收益有限；且它们已在硬限内。约定只对**新增**需要远端核验的节生效。

## 本批落盘

- §138 `allocation_arc_continuity/run138/`（arc、control）
- §140 `source_cursor_deferral/run140/`（deferral、control）
- §141 `source_cursor_preimage/run141/`（preimage、control）
- §143 `offer_consumption_contract/run143/`（单臂；清单含 `start-delta.json`）
- §144 `reciprocal_rule_composition/run144/`（单臂；`run144/SHA256SUMS` 与节级 `run144_SHA256SUMS` 相同）
- §145 `birth_boundary_composition/run145/`（单臂；清单含 `start-delta.json`）

补缺（依赖与前序 raw、派生/桥接证据，均按原字节入 git）：

- §112 依赖 raw `inherited_execution/run112/`（清单 6 项，含 `summary.json` 明文）
- §142 依赖 raw `inherited_seal_continuity/run130/opening/`（清单 11 项，含 4 个 `birth*.json`、`selection.json`、`summary.json` 明文）
- §144 派生/桥接 `reciprocal_rule_composition/` 的 `arc_end_{execution,memory}.csv`、`reciprocal_end_{execution,memory}.csv`、`bridge_manifest144.json`
- §145 派生/桥接 `birth_boundary_composition/` 的 `arc_end_{execution,memory}.csv`、`boundary_end_{execution,memory}.csv`、`bridge_manifest145.json`、`bridge_reuse145.json`
- §146 `resource_succession/run146/`（单臂；清单 6 项 `attempts/end/events/start-delta/start/states`，`start-delta.json` 按清单存明文）与派生/桥接 `succession_end_{execution,memory}.csv`、`arc_end_{execution,memory}.csv`、`bridge_manifest146.json`、`bridge_reuse146.json`
- §138/§140/§141 补全：各 `runNNN/SHA256SUMS` 列 12 项（10 个臂 `.gz` + `eligibility.json` + `start-delta.json`），补入后三节均 12/12 通过
- §147–§149（另一窗口入仓）：`postbirth_write_causality/run147/`（6 项）、`topological_resource_exchange/run148/`（两臂 + `split.json` 大检查点 + `ablation-delta.json`，共 13 项）、`resident_resource_relation/run149/`（6 项）；四节（含 §146）按 manifest 复算 6/6、6/6、13/13、6/6 通过。`run148/split.json` 为 ~30 MB 大检查点，按大明文口径存 `.gz`、清单列明文名与明文哈希，核验时解压比对。

每节清单项均已解压复算通过（明文解压后、已 gz 原字节、start-delta/小 json 明文直比三类均与 `SHA256SUMS` 一致）；派生/桥接 CSV 与 JSON 经 sha256 与离线包原件逐字节比对一致。§137 此前已按同一口径落盘（`run137/SHA256SUMS`），无需改动。§142 `completion_role_admission` 自身无 run raw（其 partial 状态指科学上缺 raw 输入，非包截断），其依赖的 run130/opening raw 已按上列补入；§146–§149 raw 均已按上列入 git。

## 与冻结基座的关系

本约定只涉及**每轮 raw**。冻结基座（`bases/U1/G14J/source` 等）在 git 中**只存一份、按 SHA 引用，不随轮重复**；各节目录不携带基座副本。自包含的"基座+实验+依赖"只属于**离线完整包**（AGENTS 第10条 (a)），不是 git 每轮的入库内容。

## 边界

纯存储与核验格式约定，零机器拍、零物理改动。不升级任何科学阶段；D 对 §138/§140/§141 的审计仍待完成。
