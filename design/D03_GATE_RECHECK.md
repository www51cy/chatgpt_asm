# A｜G2/G5 收据身份反证与定向纠偏

> **历史状态注记（2026-12-22）** 本页保留其形成时的设计/审查记录；文中出现的 `Draft PR #1`、`CI暂停`、`未冻结`、`待D`、`未授权自然运行` 等均为当时状态。当前状态与任务以 [CURRENT](../CURRENT.md) 和 [design/README](README.md) 为准。

2026-12-15；A，固定输入 1793dcd7f6f9b22aa8edf3b0bc93123ea76036a2；Draft PR #1。D05 不扩展，0新机器单元、restore、fetch；CI暂停。非独立D审计。

## 实际执行
Bridge39 doctor PASS；同HEAD的FILES_VERIFIED缓存535/535逐文件长度、SHA256、Git Blob重验无差异。node design/verify_d03.js .（15项）与原 node design/verify_d03_revision.js .（19项）输出逐字节一致。node design/d04_word_static.js 与 verified_d04_word.json 的 static 对象相同：7375位置，最长路径[13,13,1424,142,3979,453,47]，ISA回边12；C=243上界2166405/W3985408，最小余量14409。固定日志引擎268a448263b85f8d73541653824f50b371a14f4360fbbb8992aa24319a408cc0。仅既有静态复算，非独立成本/存活/Q证明。

## 新事实
旧有限T3-R夹具 monitor 混用收据ID与角色证明字符串于 used 集合，且每轮清空。实际提取旧函数运行：
|夹具|旧函数|修正后|
|---|---|---|
|只有A真实收据，无B|OPEN，0轮|OPEN，0轮|
|A收据ID为 role:B:B1:cell-B1，无B真实收据|PASS，1轮|OPEN，0轮|
|正常第一轮|PASS，1轮|PASS，1轮|
|第二轮重用第一轮A收据ID|PASS，2轮|OPEN，1轮|
|正常独立收据两轮|PASS，2轮|PASS，2轮|

收据身份指同一证书窗口内原始事实的唯一键，非事务局部编号。D05原unit/ordinal及运行身份是未来绑定依据。两例为合成证书反证，不是自然物理故障，不推翻T3-R条件定义。旧源SHA256 989922dc29c5ee0d171ba8bed841839cff693238f8e5599ba60691585ed79627，旧结果固定于输入HEAD。

## 最小修正
分离全窗口 usedReceipts 与每轮 consumed；角色键结构化三元组序列化，仅已检查的消费收据可写入后者。原19项加2项共21项实际通过，原15项保持。新源SHA256 bf5a6763060c7e586a2430b1b3fefbda97de0d654f2aef2d26c0031eb75eaa72，实际输出SHA256 9034d6e2e5ac61cc2807f04e4e06e0084afabb8152461e49139ded97d8cb2d06。复算 node design/verify_d03_revision.js . 与 verified_d03_revision.json 比较。仍是给定证书的有限夹具，真实事实认证待实现。

## 裁决
G2/G5 OPEN，D按修订后Blob复审；G3 OPEN，静态复算不代替全读写闭包、成本精化、临时活跃状态及合法初态Q归纳。G1/G4/G6原义务不变。不扩展归档或重复小段实验。不改物理、引擎、历史、科学关口、CI及自然授权。D09未批准。9a有界，9b/10未过。
