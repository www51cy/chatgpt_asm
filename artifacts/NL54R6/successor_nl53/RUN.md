# NL54-R6 固定后继观察 UID42→43

角色 Codex。输入及审批锚点 `fcf37529a300fd60919ae779bdf594326a930cbe`。固定原始 NL53 输入、冻结 U1 DriftProbe、620113–636499（含）。工程分支及 Draft PR #1。原机没有物理修改，未做反事实、筛输入、重放历史前缀或推进至 636500。 [经理裁决](../HANDOFF.md)

## 恢复及实测验收

可访问的 Git 树、附件、Releases 和 Actions artifacts 未提供 NL53 后继原始账本或已验收完整 NL53 切点，故继承已有 material20 完整切点。归档及继承清单校验通过。现有接口直接恢复到异带实例按合同报 `ValueError: target profile/configuration does not match checkpoint`。

原生 `DriftProbe`、17 个非 object MRO 类和实际 `asm_core.state:candidate_step` 保持。原始输入生成器得 1,100,000 字符，SHA256 为 `777dfffa79812b71d419925c114fb75c33447bc8a561dc178e8cb218ec3e40e3`。两带已消费的 620113 字符前缀完全一致。恢复前切点投影与既有长程账本末拍一致，copy_checks 全消费且 `pair_only=false`。冻结一步语义依据游标取带；预算参与初始化或 `run()`，本窗口使用 `step(t)`。注册来源、节点槽、调度、派生器状态、待生子、验证和租约及全部归档原生历史均保留。只在派生检查点中显式重绑定原始 NL53 输入、输入 SHA256 缓存、预算和对应的 envelope/profile 元数据，再以既有 `restore_checkpoint` 验证。两种带身份下的检查点不同，原始切点保持原样。此前未在恢复投影中保存的累积历史不宣称与 NL53 未经恢复的全历史相同。 [重绑定证据](preflight.json) · [原接口诊断](direct-restore.log)

实际观察 16,387 拍。同起点无观察控制逐拍比较全部原生字段和节点槽，双方终态全状态 SHA256 与归档增量重建一致。636499 产生 UID42→43、gen33，原始 NL53 源码预期的 6 条产物记录亦一致。此次实际程序 SHA256 为 `6df96962f44772130e6d42e596bdd3bf183ee38bf200544bb245e92c8e5bbb1e`。历史报告记载曾比对程序指纹，但当前没有独立原始 `nl53_uid42_continuation_seals.csv` 中的 UID43 哈希，**该指纹门禁未验收**。此次哈希只代表本次计算。 [计算日志](observe.log) · [结果](result.json)

## 观察到的组织与边界

- UID42 出生程序为全 2。620288 门写改地址 48 从 2 到 1。620290 首次执行非 JUMP，PC0 原始字 `1222`，原始及有效解码均为 HALT(5,8)。620320 门写地址 65 后从 HALT 状态复活。记录支持实际表达受门写重构，尚不足以判定功能替换或继承。
- 626638 ALLOC UID43，累计 1717 次成功子写覆盖全部 92 格。636431 首次满填时仍 pending，636499 在 PC10 成功 SEAL，之后才进入活状态。逐拍引用在事务边内。
- UID42→43 有 255 次程序写检查，232 条原生 `actual_read=true`。首次验证由 631126 PC3 READ75=0 到 631129 PC6 同址 WRITE75 形成。该地址出生时为 2，之后门写先后把其改为 1、0，最后改值在 628705。631166 首次记录保护拒写，UID42 地址 48 保持 0，候选门值为 2。共 55 条阻止记录，终态配对租约含 44 个地址。上一 UID41→42 事务没有激活配对租约，此处观察到了不同的实际保护组织。
- 出生结构、自然门写、真实读取和租约激活可追溯。旧角色的跨周期保留及其对新角色形成和独立生产贡献仍未识别，不扩窗、不追加反事实。交 C 解释和 D 审查。 [机器可读事务边](transaction_edges.jsonl) · [事务摘要](transaction_summary.json)

## 封存与复核

原始卷 `nl53_observation.tar.zst` 含 98,322 行六阶段状态、20,984 行原生日志增量、16,387 条 UID42 实际 ISA 槽、755 条转移记录及 9 个全检查点和 9 个增量分片。干净解包逐文件字节对比通过，两次离线提取及末态重建一致。没有再次运行机器作为解包复核的一部分。 [原始卷](nl53_observation.tar.zst) · [核验日志](verification.log) · [SHA256SUMS](SHA256SUMS)

离线复核从仓库根目录运行。应将卷解至独立空目录，并提供尚不存在的提取输出目录。取得历史原始 SEAL 表后可通过 `--seals` 直接对比，不需要再运行机器。

```bash
tar --zstd -xf artifacts/NL54R6/successor_nl53/nl53_observation.tar.zst -C "$unpacked"
python3.13 -B -S artifacts/NL54R6/successor_nl53/extract.py "$unpacked/nl53" "$derived"
```
