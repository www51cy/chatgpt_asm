# 执行报告｜M7-T-G 实际 2244 只读资格验证（2026-12-17）

## 一句结论

在 `d282-run` 上以精确候选 `continue2244.py`（SHA `0b934ead…`）对真实 2360 文件 2244 终点源执行一次 `qualify`：退出 0，外部墙钟 14.742541348 秒，GNU time 0:14.74、RSS 96080 KiB；真实打开只读 `recover` 校验完整 2244 历史、4620 请求、84 租约与旧发布，五类未授权动作全部拒绝，零新 advance、零新事务、零新参考，源与临时副本均保持 2360 文件未变。D 独立成功后审与候选准入另议，本报告不自签。

## 身份与输入

- 主机 `d282-run`，machine-id `e801c4db80a644fda3962a0280812f08`，boot-id `9afa5472-9280-40fc-a5e6-5f1911aebac8`，Linux 7.0.14-24-pve，Python 3.13.5，Node v26.13.0。
- 候选 `continue2244.py` SHA `0b934ead5778346df56a04d1acda54917b28b3609c02ad0f01f86db6a0d1634b`，`PROTOCOL.md` SHA `d5317b1e4e67e29791e7e99a5c3962598c0edfb915522bbb50b83d0b088d55cf`（与仓库 `../m7tg/` 致）。
- 源：`/tmp/asm_ext_host_tf2_20261217/work132`，2360 文件/11 目录，库存原字节 SHA `9c6bc8b719b01aba21cf75e83d4fdc04cdcbbf0200fdeb10019831f86c5daeb2`；源 DB `81aa9e4ecf69121fc76828f884d5ee9b41fbc0ab5f8d9ec504526c75c70356e0`；cut5 `b086ff19…`；证据 `../live132_tf2` 终态检查 `cc3b31bf…`。

## 实际输出

- 状态 `READY_2244_ZERO_ADVANCE_WAIT_D`；token `{u:2244, a:2244, v:4620, locked:false, unit:6f36b002…, archive:6968f45d…}`；head `{index:2244, digest:6f36b002d8c1b2bc9ab95f73e89c9fb2c840842461ae02354036da1a19c87d44, state:fd632d960a7a57e0393f355051e03533d47b3d7963cfcb1d27630f02e8b3ea70}`。
- `history_rows=2244`、`requests=4620`、`leases=84`、`source_and_copy_files=2360`、`new_advances=0`、`new_authority_transactions=0`。
- 负例：`advance/confirmUnit/observe/packSegment → NO_ADVANCE_AUTHORIZATION`，`publish → NO_PUBLICATION_AUTHORIZATION`。
- 源与临时副本均未变化；stderr 为空；exit 0。

## 证据与复算

- `logs/` 存实际主机快照、stdout/stderr、GNU time/RSS、外部纳秒墙钟；`state/source_check.json` 存资格前置身份；`run_qualify.py`/`verify_qualify.py` 与 `verified.json` 为调用与独立复算。

      python3 -B verify_qualify.py . > checked.json
      cmp checked.json verified.json
      sha256sum -c SHA256SUMS

## 边界

只记录 A 条件授权下的只读资格验证。D 成功运行后审、新候选准入及其 READY 提交另行进行；本目录不含批准、不启动正向运行。M5 唯一正式权威；9a 有界，9b/10 与 I1/I2 未过；未扩展窗口、未重算参考、未修改冻结物理/观察/权威/归档；CI/部署暂停。
