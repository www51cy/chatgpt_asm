# D 独立成功后审与新候选准入审计｜M7-T-F2 成功运行（eb8ef9dd）与 M7-T-G 精确候选 + 实际2244只读qualify

2026-12-17；D 独立审计；输入依据 `artifacts/D09_M7_TAIL_ADMISSION_PREREG/m7tg/AUTHORIZATION.md` 所托两项义务。独立 验证器 `science/D09_M7TG/audit_verify.py` 实际执行退出 0，全量输出存 `science/D09_M7TG/audit_verified.json`。本审计不执行正向 advance/publish，不修改任何源、证据或库文件；零新 advance、零新权威事务、零新参考。

## 一句结论

两项义务均 READY，无阻断差异：**（1）D 对精确候选 237c9ef3 在条件授权 8eb345e2 下的实际成功运行 eb8ef9dd 的独立成功后审 READY；（2）D 对 M7-T-G 精确新候选 `continue2244.py` SHA `0b934ead…` / `PROTOCOL.md` SHA `d5317b1e…` 及实际2244只读 qualify 结果的独立候选准入 READY。** 二者由同一 D 提交声明，分别成立。

## 一、成功后审（成功运行 eb8ef9dd，六段实际执行）

- **提交与身份**：失败尝试 03ba1cb7、候选提交 237c9ef3、D 前置 READY a0fcf339、A 条件授权 8eb345e2、成功运行 eb8ef9dd、qualify 证据 fdb73640 均为 HEAD 祖先，真实提交与工作树 blob 一致；`m7tf2/slice132.py` SHA `f7b55af7…`、`PROTOCOL.md` SHA `6a0ad939…`、`closure.py` `c8893a78…`、`resume.py` `340c996a…` 与批准 SHA 映射逐项一致。
- **原始证据**：`live132_tf2` SHA256SUMS 50/50 精确覆盖且全通过；`verify_success.py` 实际复算退出 0，输出与 `verified.json` 逐字节一致；15 份原始 gzip 原文件集精确（TF_ORIGIN、TF_OPERATIONS、6 切点、终态 DB、4 新 obs、段清单与段体）；批准 `approval.json` SHA `b19914e4…` 及全部字段实核；TF_ORIGIN 绑定批准/库存/源提交。
- **六切点/十六操作**：6/6 切点 `(slice, initial, final, new_advances)` 精确，新增 advance 序列 `[0,1,1,1,1,0]` 合计 4，参考 4，权威事务 10，归档 1，新参考 0；stdout 与对应切点原始字节全等，stderr 全空，外部纳秒墙钟与 GNU time exit 0 及 RSS（99836–111080 KiB）实核，六段墙钟 24.720/23.904/23.846/24.295/24.493/15.777 秒；16 行操作序列（observe2240；2241..2244 各 advance/confirmUnit/observe；packSegment/confirmArchive/reclaim2244）状态逐项精确。
- **停止132至终态2360源现场**：`live132_stopped` 所列 59 项摘要全通过（另 30 个支撑文件未列于其 SHA256SUMS，已记录，非阻断）；48 份原始 DELTA gzip 解压原 SHA 与 `inventory.json` 全等；库存 2359 文件/11 目录，`source` 相对仅 `integrated/authority/ledger.db` 变、`changed` 集合精确；终态库存原字节 SHA `9c6bc8b7…`、2360 文件/11 目录，实盘 `work132` 逐文件逐目录复算与终态库存全等；相对 stopped 差集精确为 14 新增、13 回收移除（units 2228..2240）、1 公共变化（DB）、2345 旧文件原样保持；`IN_PROGRESS`/`TAIL_IN_PROGRESS`/`TAIL_ORIGIN`/`inherited_FAILURE`/`RESUME_ORIGIN` marker 逐项保持，无预期外 TG/TF 终态残留；旧 8 包与 catalog 原样保持。
- **SQLite/持续守恒**：终态 DB 原字节 SHA `81aa9e4e…`、stopped DB `eac17096…`；临时只读副本 `pragma integrity_check=ok`；两库计数精确（终态 units2245/issued2244/obs2244/archives133/requests4620/publication1/base1/conflicts0；stopped 2241/2240/2239/132/4610/1/1/0）；旧库全部 7 表加 publication_base 的每一行均为终态超集；runs 终态 `(2244,2244,4620)` 与 stopped `(2240,2227,4610)` 精确；publication g=7 摘要 `0682…`、base g=6 `0d6d…` 保持；末 unit/末 archive/末请求 token 与 head `{2244, digest 6f36…, state fd632d…}` 精确。
- **原段与四新 unit**：段清单 SHA `6968f45d…`、gzip SHA `fad13aad…`、段体 28,748 B SHA `3e686e41…`、17 行/原始换行框架精确；从数据库 2227 锚（h=`d906…`, state=`4f45…`, manifest=`8a77…`）以 `Segment` 重放 plain 2228..2244，重得清单与末锚逐字段相等；13 个被回收旧 writer 原件与 plain 原字节一致；4 个新 obs 原件与归档/库存原字节一致，plain 2241..2244 与 stopped 原件一致。
- **真实观测绑定与微动作检查器**：对 2228..2244 全部 17 个 loose obs，规范 JSON 原字节、DB `issued`/`obs`/`units` 三向绑定逐项一致；以真实 `closure.configure` 产物调用 `m1.ports.check` 全部通过（合计 words 44145、ports 2181、links 100）；篡改 unit 与篡改 access 的两个负例（各自配新摘要）均被拒绝；无非预期 worker 调用。
- **独立只读重开**：对现场临时副本重新 `configure/check/reset`，`recover` 返回 `READY`，token/head 与 2244 精确相等，runs `(2244,2244,4620)` 即 D=U，`state` 相等且 spool 空，2244 行历史逐字节相等，`_obs_complete()` 真即 O(U)，requests 4620，publication g=7 保持；五类未授权动作（advance/confirmUnit/observe/packSegment/publish）全部以 `NO_ADVANCE_AUTHORIZATION`/`NO_PUBLICATION_AUTHORIZATION` 拒绝；零 advance worker 调用、零参考；副本与现场逐文件逐目录未变。
- **结论**：eb8ef9dd 六段实际执行与成功点、原段归档、现场保持及零冲突，独立复算全项成立。**D 成功后审 READY。**

## 二、新候选与真实 qualify 准入（M7-T-G）

- **候选身份**：`m7tg/continue2244.py` SHA `0b934ead5778346df56a04d1acda54917b28b3609c02ad0f01f86db6a0d1634b`、`PROTOCOL.md` SHA `d5317b1e4e67e29791e7e99a5c3962598c0edfb915522bbb50b83d0b088d55cf`，仓库与依赖树副本逐字节一致，且为提交 0f7f47cf 的精确 blob；`m7tg` 全部固定文件与 0f7f47cf blob 全等；依赖 `closure.py`、`resume.py` 与 M5 ledger SHA `a5e78b40…` 实核一致。
- **计划与预检**：实际调用候选 `plan` 输出与 `plan.json` 逐字节一致：12 拍 133..144 连续衔接，起点 `(2244,2244,4620)`、终点 `(2448,2448,5040)`，合计 204 实际 + 204 参考 + 420 事务 + 1 次发布（仅第144拍）；`verify_prereg.py` 以精确候选实跑输出与 `qualification.json` 逐字节一致；缺批准与旧批准两负例均退出 1 且 `NO_NEW_AUTHORIZATION`，未创建场/锁。
- **真实 qualify 证据**：`m7tg_qualify` SHA256SUMS 12/12 精确覆盖且全通过；`verify_qualify.py` 实跑输出与 `verified.json` 逐字节一致；实际结果 status `READY_2244_ZERO_ADVANCE_WAIT_D`、exit 0、外部墙钟 14.742541348 秒、RSS 96080 KiB、stderr 空、history 2244、requests 4620、leases 84、源与临时副本 2360 文件未变、new_advances=0、new_authority_transactions=0；五类负例均拒绝。
- **独立 qualify 复算**：D 在同一实际源/证据现场独立实际执行候选 `qualify`，退出 0、stderr 空、stdout 与已存 `logs/qualify.stdout` 逐字节一致，调用前后源 2360 文件库存全等且等于已提交终态库存——零变化、零事务、零参考。
- **候选实现审查**（针对 A 特别列项，静态守卫 20 项实核存在并已由真实 qualify/plan/负例侧证）：起点/终点/决策/范围/主机/前库存哈希绑定；逐拍边界与前 cut 全库存锁定；`TG_IN_PROGRESS.json`/`TG_FAILURE.json` 异常保全与新建 marker；旧原件包内读回精确保持与经 `packSegment/confirmArchive` 后回收；第144拍动态第九组发布核验 `prior==PRIOR`、末索引 `END`、`seals==9`、租约上限与磁盘/文件描述符资源门；7 表旧行保持；全历史复算与 17次 advance worker 调用计数；批准缺省拒绝且未越界操作。无新增签名/自签通道；批准仅作为可信操作者传输按 A 格式生成。
- **结论**：精确候选及实际只读 qualify 结果满足准入。**D 候选准入 READY。**

## 三、边界

本审计仅以只读/临时副本/只读 qualify 方式独立复算，未执行任何正向拍、未修改源或证据、未扩大窗口、未重算早期参考、未改冻结物理/观察/权威/归档、未清理旧 marker、未替换 M5；M5 仍为唯一正式权威。本次 D READY 是条件性正向授权自动生效所需的 D 义务；第133—144拍执行者需据真实提交哈希一次性生成批准并保存完整实际原始证据，D 对2448终点及第九组的独立后审与 A 对 D09 交付2的裁决另行进行，本审计不自签执行结果。科学 9a 有界、9b/10 与 I1/I2 未过；CI/部署暂停。

## 复算

    python3 -B science/D09_M7TG/audit_verify.py /root/chatgpt_asm \
      /root/chatgpt_asm/artifacts/D09_M7_TAIL_ADMISSION_PREREG \
      /tmp/d09_m7te_audit /tmp/asm_ext_host_tf2_20261217/work132 \
      > science/D09_M7TG/audit_verified.json
