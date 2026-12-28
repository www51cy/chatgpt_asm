# A · UH2 v8 目标宿主传输结果独立冷回读与限定审计

日期：2026-12-28；角色 A（既有 v8 工程作者的增量回读审查，**非独立 D 正式准入**）。精确受审 main `62f7c7e7eec43265e5650b31c0035ac2ff592b55`，继承 `56c8c1edba084122dcf68a37cf0cf7a71a9e5f85`。结论 **TARGET_TRANSPORT_INDEPENDENT_READBACK_LIMITED_PASS / BLOCKED_NOT_ADMITTED**。

## 1. 远端与发布链实证

main 相对56c8c1ed仅前进一提交、五路径（CURRENT/HANDOFF、A裁决、两结果JSON），没有修改runner、物理、归档接口或准入草案。受审自动工程检查 run 52200753216 completed/success。通过独立连接器按精确提交重新取回三份原件并实算 SHA256：裁决 `3b60e670e74a8d0e1fcb4891a364eba9d6dc5dab998be122b5b4d9671b66e16f`；目标输出 `06e70cf40714628fe850fe7616df6cde3f9738b6950526ece52452bdcceec452`；原回读 `390f8729d89bf014a1ba73df1f89d35c3efbf80ac04fc2f53316d2d1bcd97272`，两份结果和A裁决内的绑定完全一致。

目标 test ref `test/uh2-i08-d282-v8-20261227-01` 实际 tip `48b55b1f3b90a0d4fd53757a281a6d0d68ae84db`。初始 UNARMED `a19dd066fb592fa9f32c71a9943d2e2b233baff8`；逐对比较六个精确提交，均 ahead=1、behind=0；三次STAGED分别新增该段 19/17/9 个内容对象、其manifest，及STATE变更；三次 PUBLISHED **只修改STATE**，先前对象未改。分别取七个 STATE 原始字节、三份 STAGED 与 final manifest 原件，验证全部 canonical、前序锚/段编号/边界与提交关系。3个manifest在STAGED及最终tip Git blob及字节一致。

## 2. 冷重建、科学语义与历史来源

实际按最终测试分支提交下载全部45个内容对象（含三段全部分块）和三份manifest，另下载三份STAGED manifest、七份STATE及主分支三份报告：共61件，逐件本地重新计算 Git blob SHA1 与远端返回的 blob 一致，并记录 SHA256。只用下载的对象，在新隔离目录根据 I08 filebytes 规则（gzip原样/其他解压）恢复45个归档文件。每一分块SHA、长度、内容SHA、manifest SHA、封段锚、源宿主逐件账本完全一致；**45/45、28,378 B、10拍、3段、470字段**。

冻结 `uh2_segment_archive.audit` 实际从目标 fixture 根按外部 count/head 复算，10/10 closed、470字段、tail=None、终点检查点一致。再消费历史 JCC1b 已归档的十个真实 event/boundary，逐拍比较 attempt JSON、event JSON、原始解压后完整checkpoint、verified的其余字段并分别校验 event hash；十次均一致。目标回放重新编码 gzip 及 JSON，不是原历史编码字节（40个逐拍原始编码文件全部与历史编码不同；初始根gzip相同），不可将新回放作为新增自然历史，亦不把报告中的 local/cold 字节一致误解为与历史原件编码一致。

禁止原生整机入口的 guard 全程生效，独立验证只在冻结观察器 verify_event 内调用 INPUT/AGE/GATE各30次，native_calls=0；真实全局claim未建。目标端点数据与发布链是本窗口直接核验的事实；**d282宿主身份、运行命令、源宿主trace和本地文件实际比较事实来自其报告，本窗口不是d282，不能独立证明该宿主物理身份/全生命周期或回溯其原生调用。** 在本隔离工作区真正执行的冷回读/语义复算则独立成立。源目标端点测试不重复运行，测试ref不更改。

[审计复算程序](../science/Q-GAP13-5_UH2_CONTINUOUS/verify_v8_target_transport_readback.py) SHA256 `ba241fafb212acba0e70a363b4fe2094aa04690de422f0380941a91f8ca73680`；[完整审计原件](../science/Q-GAP13-5_UH2_CONTINUOUS/a_uh2_v8_target_independent_cold_audit.json) SHA256 `95aedc865a9e3eecbdf2d780abcff284f85d9e4be44a64452f3c71c651952d82`。复算使用原件的 input_retrievals 记录按 refs/path 下载至其 local 相对布局（download目录对应 v8_target_audit），将 input_retrievals 写为 retrievals.json，精确恢复冻结源码及JCC1b旧原件，执行 `python -B verify_v8_target_transport_readback.py <download> <fresh-restored>`；不得调用新原生运行。

## 3. 最终准入审查及明确剩余项

- 独立核对主分支15冻结锁、5工程锁及runner/两验证器（共23项）Git blob与本地SHA256匹配；本机 --preflight-only 原始根 tick/cursor=0、词带68488、native_admitted=false。准入草案仍 DRAFT_NOT_AUTHORIZED_NO_RUN，runner、host_identity、D receipt、user authorization、run_claim 均null。
- **目标端点有限验收关闭**，不再开发或重复验收同类10拍发布方案。必要的生产接合未完成：`Publisher` 仍仅test ref，`run_authorized` 默认无native callback，CLI没有生产publisher_factory；不得仅删除NATIVE_BLOCKER或以fixture成功替代正式接合。独立D应审查真正生产候选，而不是给这个fixture签假准入。
- **具体容量边界**：v8 storage账本同时计本地原件、冷恢复副本、Git scratch；每拍四件文件CAP合计90,112 B。68488拍单份逐拍文件最大合计6,171,590,656 B；双份12,343,181,312 B，较总上限9,546,563,584 B已超2,796,617,728 B（尚未纳入根、封段、目录、Git scratch及1MiB回执预留）。因此该 cap 是安全停止约束，不是全预算总能完成的保证；不把最坏上界冒充真实自然输出或证明服务端配额不足。536段预计1072次状态提交（另初始ref），目标端点没有全量吞吐/配额/峰值数据；Git subprocess 内部增长目前只能事后扫描，仍需真实宿主容量方案及明确失败边界。若保留全程双本地副本/同步冷发布，须明确两份与 scratch 共同额度、真实端点可用性与留存；若要改本地完整归档+逐段远端锚+延后全量发布，须科研经理/委方明确裁决，不能把先前未批准提案直接作为已执行方案。
- 本结论没有授权自然运行、消费预算或批准跨宿主；独立D正式准入、新一次性用户68488授权仍未取得。**保持 BLOCKED_NOT_ADMITTED**。不再重复小样本测试，不循环通用门禁；下一动作仅为完成指定单宿主最终真实生产接合及明确容量/终止证据义务，然后交独立D。GAP13/U10/共同Φ OPEN，Stage9b/10未通过。
