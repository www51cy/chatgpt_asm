# D §46 原生全机组织生命周期独立定向审计（2026-12-09）
状态 CONDITIONAL / OPEN，非全项验收。开工 HEAD d4a0f01697e346a8682e58935795b0aa11058b1c；受审交付 400bd80acd042dfd7823b03618f895f1e99219cc；预注册 e8c3697e394f32ba758f3cd6fd29f3c225860c2d；原证据树 02ed7c380bebcf29f4864d8dbbb5ff2b1b0a3b07。读取 AGENTS/README/CHARTER/CURRENT/HANDOFF。零机器拍、零恢复、零反事实、零扩窗。仅静态独立解析。
## PASS 限域实核
- organization_lifecycle/PROTOCOL.md blob dd8c3b1bc9155b8fc03dc15ee4d40b31baa5b61c、run_organization_lifecycle.py 50db9c683f605f0d40968d54c8e1ebd46494a29c 与预注册逐项 blob 相同。调用前计数；终点结构 next_tick31587,last_completed31586；仅 UID3 pending parent2 born18669，92格空位恰31/68/87，live=false。非完整合法切点散列认证。
- ledger_ticks d8903858695876cb0297519f87dea0e37e8c6766：11586连续拍20001..31586及调用序号1..11586。ledger_nodes 8845ba599a946fe7e40d22b3670098fd6973dab8：31302条唯一(t,uid)，UID3首次填孔26901，28440首次3孔且以后稳定。终点与紧凑表一致。
- ledger_events f8c4cb35784721006c09b0adda01bf66a211f26a 与终点 checkpoint blob c39d2d32b8320946790bde821671409c39b1fab3：实际读取45.6M字符JSON，解码原生 tagged dict/list/tuple，按 tick>=20001 筛选并递归排序对象键后逐条结构比较：trace4566/flow3149/soft1053/provenance213/copy_checks213/generic_writes765/revivals160/events0/removed2/selfwrites_all424/blocks0/seal_band0 全相等（10545条非空记录）；非字节SHA认证。trace+flow 7715唯一槽。逐拍增量总量吻合。复活UID1=54 UID2=106。移除28132 UID1、31586 UID2。
- gate_candidates d9d132824fb89113fcbe7e74fe7efcabc73b65d2：19718唯一键，逐拍post-live键全集加两TTL移除键恰一致；18951未触发/517 changed/248 same/2 TTL。以已存摘要的首8字节、次8字节、次8字节使用精确BigInt取模27/92/3，逐项匹配触发、原生地址/值/旧值/changed/摘要，0失配，765原生键唯一。仅摘要一致，非48格前像重建。
- UID2 trace op2 arg0 child3且无同拍soft筛488子写，覆盖89地址；首26901 ptr0，末31352 ptr64。202条程序区候选逐条匹配原生provenance的tick/writer/recipient/ptr/new=reg；286内容区候选完整守卫尚OPEN。地址31/68/87 trace ptr 1/2/2，flow入口3/6/6，筛选子写0/0/0；RESULT“从未访问”错误，不能作为根因。
- 980 SEAL全有同(tick,uid)soft；1053 soft非全SEAL。ALLOC UID1 2056、UID2 88；28132以后0 ALLOC；无新ALLOC/BIRTH/RECLAIM事件。拒绝/复用逐次守卫仍OPEN。
- 213 copy_checks actual_read均false，来源READ异址自写6，LOAD异址子写194，同址子写8，同址自写5；0新validated/leases、0 blocks记录，终点仍两历史关系。未证明保护缺失是生产失败必要原因。
## CONDITIONAL / OPEN
脚本 I3 仅检查 gws[0]/blks[0]，未强制唯一或检查非pre-live的额外记录；I4 未检查多flow，实际账本唯一性事后通过。I5 在无事件时平凡成立且仅识别tuple；I6 使用 >= TTL 而非严格等时，实测两删除拍与报告出生+TTL吻合但完整源码守卫未审。异常仅 partial_nodes，不保证当拍原生副作用后缀；异常后仍尝试 terminal capture，合法性不能预设。配置和所有必需账本缺行即时门禁未完整验收。leases差分未记录删除，alloc_band排序后按长度截取不能证明完整更新。完整48格门前像未存，node ledger只有内容摘要，非92格全版本；无固定间隔增量checkpoint，协议也未实现该要求。16外SHA、3内SHA、119源/tape独立原字节、原新s20001完整等价、起点至终点合法恢复认证、完整守卫、C旧统计406/262及67/43均OPEN；不以JSON结构冒充SHA。旧遗留维持OPEN。未运行任何机器。
## 科学边界
固定轨迹后继重新表达和材料构造有直接账本支持；未见新验证组织或完成出生。终点无live是本窗口停止事实；普适吸收性须源码证明，不等于全部状态静止或全输入不育。没有第9阶递归积累证据，不升级阶梯；不建议三孔修补或延窗。A负责下一步裁决。仅提交本D报告，不动CURRENT/HANDOFF/物理/原证据。
