# ASM 科研总路线与实验追踪

更新：2026-12-07。唯一当前科研管理页面；长期原则见 [CHARTER](CHARTER.md)，执行协议见 [AGENTS](AGENTS.md)。本页更新当前认识而非累积逐轮日志，旧版由 Git 保留。当前工作在 [Draft PR #1](https://github.com/www51cy/chatgpt_asm/pull/1) 的 engineering/e1-e2-u1-matrix-contract 分支，main 未合并。不可把默认分支误认为最新科研现场。

## 当前工程任务：L567/D222/G1-C4 冻结基座源码入库与独立验证

- **来源核验**：对上传的 `L567_E2J_remote_bundle_v3.zip` 实测 SHA256 为 `bad7a1a19921a6e9a6c375e495a8512d5bf911543b8fe6b8c0aa80692705d700`，ZIP CRC 通过。压缩包实际含 33 个文件及 4 个目录条目。[包内清单](bases/L567/D222/G1-C4/SHA256SUMS) 32/32、[冻结源码清单](bases/L567/D222/G1-C4/FROZEN.sha256) 18/18 通过。更早的 D225 恢复原包核验属于[历史记录](artifacts/E2B_L567/REPORT.md)。
- **独立复算**：Python 3.13.5 在新解压目录运行，D220-E0-04、D220-E1-04、D220-E2-10、D222-E0-05、D222-E1-11 全部通过。候选公式、参考公式、历史记录及启用 CSV 观察的运行一致；生成的 [verification.json](bases/L567/D222/G1-C4/results/verification.json) 与批准包结果逐字节一致。五世界合计每套 7977 拍，观察输出 24277 行。
- **自动测试**：8/8 通过。D220-E0-04 在拍游标 281、282、566、567、568 恢复后逐拍比较完整状态，覆盖出生及 TTL 移除边界。另在游标 568 写入 JSON 文件、重新读取并恢复，全状态一致。恢复由 `checkpoint_l567.py` 直接提供，现有 `profiles.py` 仍拒绝经注册表调度 L567 检查点。
- **远端验收**：工程分支[导入提交 `9047f069ad9e6ece62a7f61ec0b976ca26de8ab4`](https://github.com/www51cy/chatgpt_asm/commit/9047f069ad9e6ece62a7f61ec0b976ca26de8ab4) 的 33 个镜像文件逐一读回，SHA256 全部与批准包一致。[L567 专属 Actions](https://github.com/www51cy/chatgpt_asm/actions/runs/47826028340/job/146652468114) 在干净 checkout 通过两份清单、五世界复算和 8 项测试，[Draft PR 检查](https://github.com/www51cy/chatgpt_asm/actions/runs/47826041822) 也已通过。该工程验证限于精确 profile 和历史五世界，未产生新的科学阶段证据。

## 1. 北极星与科研方法
固定元法则、持续输入与资源，规则等于内容；机器内生形成、保持、复用、重组有效加工机制，改变后继生成条件，最终开放进化。工程主动构造真实机器；科学在冻结物理下独立验证；数学从真实计算中提取、证明、反证并反馈工程。先机器，后谱系。外部科研能力增长不等于机器内部机制积累。冻结是控制变量，不是正确性保证。

## 2. 全局科学坐标
|阶梯|能力|当前证据状态|
|---|---|---|
|1|历史内容形成|已有历史证据|
|2|历史进入加工|已有历史证据|
|3|内生加工机制形成|已有历史证据|
|4|跨代遗传|已有历史证据|
|5|功能参与后继形成|已有历史证据|
|6|多机制联合加工|已有历史证据|
|7|历史改变生成机会|局部反事实支持|
|8|生产性复用与因果闭合|已有局部证据，尚须在同一自然链闭合|
|9|持续递归机制积累|9a 自然生产独立复算通过、有限因果贡献支持；旧直接材料连续保持证据纠偏；9b 完整生产性机制积累未通过|
|10|开放进化|北极星，未通过|

前八级不是同一台机器同一谱系的整体验收，不跨基座拼接；第九级不要求无限运行，但须实际见证连续生产性积累而非重复或替换。

## 3. 核心科学认识及证据边界
历史材料尚未重新取得的条目标为 REPORTED；NL54-R为本轮实际独立复算与新增因果实验，其他记录按各自证据边界继承。
|来源|应继承的认识|边界与证据入口|
|---|---|---|
|CEG2|已有加工功能参与后继执行机制形成|REPORTED；原始因果程序待迁入核验|
|L567/D225|自然生产与继续生产具有历史见证|REPORTED；完整源码与实验待核验|
|RC15/RC16|跨代程序保持、历史功能与复制路径|REPORTED；不得等同于持续积累|
|NL52/NL53/NL71|133出生自然重放一致；27条实际读写连接、源出生值连续保持0/27；NL71七格程序产物、49次值保持读取但有同值重写；P11联合非加性、P59整格与单次读值作用分离|[NL54-R 实测报告](artifacts/NL54R/REPORT.md)；未重跑全部历史消融，不等于递归积累|
|E5-S5|观察历史可候选外置并无损重组|[报告](artifacts/E5S5/REPORT.md)；T3 65000拍，非全输入证明，原始CSV未全镜像|
|E5-S6|已消费历史与有效关系可分离|[报告](artifacts/E5S6/REPORT.md)；pair_only=False，双游标及联合适配未验证|
|E5-S7|validated/leases 改变门写及遗传材料|[报告](artifacts/E5S7/REPORT.md)；失活关系删除仅限所测后缀|
|E5-S8|当前语义等价不等于未来演化等价；潜在材料可自然激活|[报告](artifacts/E5S8/REPORT.md)；双向材料替换支持关系形成时间中介，不等于新拓扑|
|E5-S9|旧关系经遗传、自然激活到新关系，新关系再次影响门写|[报告](artifacts/E5S9/REPORT.md)；三次出生，160000拍末无节点；关系接力阳性，新增生产性积累未证。第二次relay复算超时|

E5-S9关键事实：自然门写39011使PC6的SEAL成为NEXT；40719执行语义替换复现选定关系形成时间及写入数量，反向不完全恢复。关系形成42366对61556；撤销门写材料效果两组均53387。诊断干预不算自然演化。原始数据：[activation](artifacts/E5S9/result.json)、[relay](artifacts/E5S9/relay.json)、[run](artifacts/E5S9/run.log)。

## 4. 机器、工程、数学现状
- U1：独立冻结 G14-J historical-bootstrap-path-b，source pin 510d1520f；[119项原始文件](bases/U1/G14J)及[SHA256](bases/U1/G14J_mirror.sha256)已镜像。92格=48状态+44程序，11条四格指令；真实继承链、资源及执行顺序见[源码审计](engineering/audits/U1_E1_SOURCE_AUDIT.md)。不能推广到全部U1变体。
- L567：独立冻结，仍为优先自然研究基座。D222/G1-C4 已导入批准的 v3 镜像并通过本地独立运行验证，远端验收见上文。见上文「当前工程任务」。U1 的 NL54 是既有自然见证的专项审计。
- E1—E5：状态矩阵、Unicode输入、事件、运行关系、真实阶段观察、JSON/CSV检查点及矩阵数学原型。见[工程](engineering/README.md)、[接口](engineering/interfaces/README.md)、[数学程序](mathematics/matrix_ops.py)、[E4-I日志](artifacts/E4I/selfcontained_replay.log)。历史运行39项测试+五断点通过；163项复算文件身份核验记录见[清单](artifacts/E4I/verified_git_blobs.tsv)。真正远端干净克隆仍未执行。
- E5-S4：[报告](artifacts/E5S4/REPORT.md)，65000拍恢复通过，但重复完整历史存储291.54 MB，未解决增长。
- E5-S5/S6：分别验证外置观察历史、已消费历史；联合适配、真实进程终止/断电恢复、整体资源有界性未验收。
- 数学：状态投影的充分条件为投影与真实转移可交换；必须保留未来可能被激活的潜在材料。当前语义等价不是未来等价。不能以局部试验充当全域证明；因果接力不是生产性积累。

## 5. 当前科学主线：NL54-R2，有效历史贡献的因果中介闭合
**NL54-R本轮独立自然重放与专项因果实验完成，工程/科学坐标仍分账。** [实测报告及完整归档SHA](artifacts/NL54R/REPORT.md)。历史NL54 exit_hold另有源码，采用NL54-R系列避免名称冲突。
- 3.1M自然拍37/40/56出生，133次身份/时间/程序哈希一致；27条源值连续保持0/27但真实读写一致，NL71 131/49/0（地址命中/无改值/无重新写入）。16组诊断续算；P11联合非加性及首拍地址1→0；NL71整格90消融终止、首次READ90输出替换无出生变化。
- 批准NL54-R2，研究P11出生地址1经过真实状态律与门/ISA首分歧、后续读取与产物形成的因果中介；NL71在固定自然输入下区分数据读取通道与取指/控制通道，作为程序材料对照。保留同起点无编辑及诊断分支标签，不以恢复整机状态的平凡等价冒充中介证明。
- 只接受同一自然链新有效关系形成、旧贡献保持并参与后继生产的真实证据。若路径分歧无法匹配则诚实记账；同值重写不是功能失效，出生数量和地址接力不是积累。停止已灭绝谱系延长、续带筛选、局部延寿与阈值搜索。
- 本轮原始三包已取得，完整本地归档见报告；远端源码与原始账本尚未完整镜像。L567优先自然研究基座的身份不变；其源码级专项仍独立待核验，不跨基座拼接。

## 6. 独立工程与数学支线
|任务|状态|验收/停止条件|
|---|---|---|
|E4-I|本地39项测试与五断点历史通过；远端CI工作流已提交，实际Actions运行待确认|在GitHub Actions核验 [verify_g14j_e4i.py](tools/verify_g14j_e4i.py)；必须在真实干净checkout执行并留存日志|
|S5/S6联合归档|待验收|真实机器联合外置、归档与检查点事务绑定、重组一致、故障注入；不得损失证据|
|E6有效状态数学|继续|源码依赖、投影条件、潜在功能与可达性；不能先假设所有历史可删除|
|E7工程科研闭环|待完成|统一真实运行入口、非干扰观察、可复算科学证据|
|远端自动验证|工作流已建立；G14-J精确profile CI首次干净checkout通过|[engineering-verify.yml](.github/workflows/engineering-verify.yml)；Python 3.13.5；精确G14-J门禁|

支线按需要并行，不再无限期阻塞自然主线。只有影响关键证据可信度的工程缺陷才阻断对应科学验收。

## 7. 淘汰路线与纠偏
停止T3灭绝后无依据延长及地址73—75局部调参；不以单纯延寿、出生数、保护参数搜索代替根因研究。历史PGL阈值路线淘汰（REPORTED，原始证据待入库）。若出现新的可追溯因果事实，可重新开启；必须说明为何缩短北极星距离。候选工程独立于冻结基座，不直接覆盖。

## 8. 最新裁决与继承入口
下一次“执行科研经理裁决”从第5节NL54-R2开始；首先核验本轮归档与检查点、实际因果链和阶段语义。原始材料缺口已解除，不重复3.1M拍自然基线（除非为独立取证必要）。每轮以实际源码、运行、账本与数学事实更新此页。当前原始U1及L567冻结、科学第9阶段未通过、工程归档独立复算部分通过，远端全源码和逐条账本镜像/远端干净克隆待完成。完整包与SHA见[本轮报告](artifacts/NL54R/REPORT.md)；旧CURRENT由Git保留，不将过时阻塞作为新事实。

## 10. E2 工程独立运行能力（2026-12-07）
本轮只推进现有工程，不改冻结机器，不重复实现已存在CSV/矩阵/检查点模块。源码审查确认：E1–E5-S已有G14-J限定的只读92格矩阵、输入/事件/runtime/relations/ledger导出、五阶段观察、流式CSV、统一转移流、JSON/CSV检查点及增量重建；39/39测试和五切点历史结果来自已记录本地证据，不能泛化到所有U1/L567。
新增 `.github/workflows/engineering-verify.yml`：PR、main/engineering分支push、手动触发；Python 3.13.5；运行 `python tools/verify_g14j_e4i.py`，该入口校验119项G14-J冻结镜像、工程/观察/GF(3)测试与五个CSV恢复切点。新增/更新工具与工程README记录准确范围。首次CI尝试在Ubuntu 26.04因runner未提供Python 3.13.5失败；已据日志改为Ubuntu 24.04。随后干净checkout的Actions run #8成功：119/119冻结文件哈希、39/39测试、五个CSV切点连续/恢复全状态一致。仅验收G14-J精确profile。
本轮尚未形成跨基座通用机器run入口，也未实现L567 adapter。L567源码和直接依赖未迁入，不能用G14-J替代。下一步必须取得并核验L567准确冻结包，分别实现profile adapter，再建立显式拒绝未知/不匹配profile的统一CLI；另完成真实Actions运行、增量日志中断恢复和大账本压力测试。L567历史归档候选文件名：ASM_L567_mainline_recovery_D225v10_complete_v1(1).zip，需收到文件后验证名称、哈希和内容。

## 11. E2-B L567 独立运行（本轮）
[实测报告](artifacts/E2B_L567/REPORT.md)。原始包已取得，294/294哈希通过；五个历史世界双公式完整复算一致；18项冻结源码及五条输入独立提取，本地独立入口与CSV观察验证5/5，7977拍/每套、24277矩阵行。上一轮缺包阻塞解除。完整本地专项包 ASM_E2B_L567_independent_partial_v1.zip，SHA256见报告。尚未迁入远端源码/输入、未实现直接检查点恢复与共享双基座入口、L567 CI未运行。下一轮优先复用现有U1接口实现L567显式适配并验证出生/TTL断点、远端独立复算。保持科学第9阶段未通过，NL54-R2仍为U1科研任务，L567优先自然研究地位不变。

## 12. E2-C 显式双基座profile登记（部分完成）
新增 `engineering/profiles/registry.py` 与测试。登记精确L567/D222/G1-C4可运行profile；U1/G14-J目前仅登记为verify-only，防止把CI验证器误当自然运行入口。未知profile、跨基座回退及L567检查点请求明确拒绝。L567本地profile注册测试4/4通过，五世界原始双公式/CSV复验5/5仍通过。
本轮本地包 ASM_E2C_dual_profile_registry_partial_v1.zip，SHA256 7b47d4fa867d3cac047bf2aebd3ab6b5ff49ed3982b1ffba5c947384c4faaba2。此为部分工程产物，不代表共享状态矩阵、双基座统一CLI或L567 checkpoint已经实现。直接恢复仍待开发；L567源码/fixtures尚未完整远端镜像，L567 CI未通过/未运行。下一步为L567严格断点恢复、U1真正run adapter和共用矩阵导出后，再做双profile CI。

## 13. E2-D L567检查点恢复（本地限域验收）
[实测报告](artifacts/E2D_L567/REPORT.md)。新增L567专属JSON检查点适配器，绑定profile、冻结源码manifest、Pool类/MRO、step函数、输入带SHA、tick游标、全部pool属性、12个Node槽位、RNG状态。D220-E0-04在281/282/566/567/568五个断点（首出生前/后、首次TTL移除前/后）恢复后逐拍全状态与不中断运行完全一致，均至tick cursor 1745自然终止，4出生/9移除。8/8测试通过；另有TTL-only探针4断点通过。冻结VM未修改。
本地包 ASM_E2D_L567_checkpoint_restore_partial_v1.zip，297KiB，SHA256 512af97177641946665c9fd025be12c0f7c8febe37683745efee24a79ca9d999。当前仅精确L567/D222/G1-C4、同源同输入、completed-tick边界；未支持其他L567变体/U1/跨版本迁移。报告已远端登记，但L567完整源码/fixtures与适配器未完整远端镜像，L567 CI未运行，共享双基座CLI未完成。下一步：镜像实际独立运行包及检查点适配器，建立真实远端L567 CI，再实现U1真实运行adapter和共享调度CLI。工程进度不改变科学第9阶段状态。

## 14. E2-E：真实U1运行适配器与双基座CI扩展（2026-12-07，部分完成）
新增 `engineering/adapters/u1_g14j.py`：实际导入冻结镜像 `bases/U1/G14J/source/asm_core/bootstrap.py` 的 `BootstrapPool`，提供显式G14-J profile、48 trit初态、Unicode输入带、capacity/TTL/input_law/reference配置，逐拍step并导出memory/execution/input/events CSV及result/manifest JSON。它不是仅调用verify脚本的假运行入口。新增两个运行测试，并把adapter/profile测试加入 `tools/verify_g14j_e4i.py` 的远端CI门禁；profile registry现将U1精确profile标为run，checkpoint仍明确未验收。
本轮L567 E2B/E2D工作目录复核：`python3.13 -S verify.py` 五个历史世界全部PASS，8/8 profile+checkpoint测试PASS；证据仅为本地限域。L567原始18个冻结源码文件、fixtures和checkpoint适配器目前未完整远端镜像；远端CI无法据当前仓库独立复算L567，不宣称通过。当前GitHub工具可写UTF-8文件/对象，但本轮没有将本地zip/目录二进制直接导入仓库的通道，因此明确保留镜像缺口，不伪造源码文件。
U1新增真实run adapter及CI扩展已提交，最新CI run #29（commit 8c328c6e9d4625c172136f207bab5212ad64e39f）已创建但仍pending/未返回job结论，故不计通过。需待实际workflow结果；若失败按日志修复。当前U1 runner源码远端可追溯至119项冻结镜像，L567仍仅本地。
下一步E2-E继续：确认U1 adapter CI真实通过；补U1专属checkpoint能力并实测（不可沿用 verify-only 误标）；将L567冻结源码、fixture、runner、checkpoint适配器镜像并做逐文件哈希核验；添加L567专属CI；之后才可批准共享双基座CLI。统一矩阵列契约不意味着统一转移函数。工程建设不改变科学第九阶段未通过。

## 15. E2-F：U1真实运行与检查点CI进展（2026-12-07）
E2-E上一轮U1真实运行适配器扩展已由GitHub Actions #31实测成功（commit a0ee90166961274657d205c6d6bb6c535f55aa4f），因此更正第14节中“等待验收”的状态：U1 G14-J真实运行adapter及profile测试已在干净checkout门禁通过。
新增 `engineering/adapters/u1_checkpoint.py`：在既有通用检查点模块之上增加精确G14-J profile与冻结源manifest SHA绑定，包装完整pool/Node/RNG/input cursor检查点；restore重建精确BootstrapPool并拒绝profile/source/tamper/input不匹配。新增连续运行逐拍全状态对照和篡改拒绝测试。Profile registry将U1/G14-J标记checkpoint=true，但只适用于此精确profile，不是通用U1。
E2-F CI run #39（commit 493293505af8195f726ea8d1bad9b971cca673f3）已触发，结果待定；在取得Actions成功前，U1检查点只记为代码已提交、远端验收待定。L567的D222/G1-C4冻结源码/fixtures/runner/checkpoint适配器仍未完整镜像到远端，L567 CI未建成；本轮不得以U1的通过替代L567验收。
下一步：先核验run #39结果及逐拍恢复测试；若失败按日志修复。然后完成L567精确包的最小必要源码、fixtures、runner、checkpoint与SHA清单远端镜像，添加独立L567 CI。若无法将原始材料安全、逐字节地镜像，保持阻塞并明确列出需补的准确材料，不以二手摘要或重建代码代替。双基座统一CLI仍暂缓。

## 16. E2-F U1检查点独立审查加严（2026-12-07）
复核U1冻结源码的profile_record，确认source_pin=510d1520f及profile标识与wrapper约束相符。发现初版测试比较的全状态投影仍是手工子集，已加严：测试现在对两条运行分支每个tick调用同一精确源码检查点捕获器，比较完整规范化payload（Pool所有受支持字段、Node、关系/账本、RNG、配置、输入游标、MRO及step身份），而非仅比较人工挑选的状态字段。篡改拒绝测试保留。
CI #39已取消，#41仍pending。随后在包含加严检查点测试的提交a2f6bb06a8a9af4c6c2c8b11f760f21f514594ac上，Actions run #45干净checkout成功：47项unittest通过，119/119冻结文件哈希通过，五个CSV检查点切点full_state_equal均为True。日志中最终摘要仍错误写39 tests，已在提交9ca042bc7fce59354694d6396e44f600e0fdbc49修正为47；该纯摘要修正提交尚待新CI运行。故U1精确profile的完整状态检查点验收现通过。U1其他profile仍不覆盖。L567远端镜像和CI未完成。下一步处理L567远端材料镜像。

## 17. E2-G U1检查点远端验收完成（2026-12-07）
Actions run #45（commit a2f6bb06a8a9af4c6c2c8b11f760f21f514594ac）已在干净checkout通过。实际日志：47项unittest全部OK；冻结镜像119/119、Python源码91项聚合SHA通过；五个CSV切点（0、1、24260、24271、40001）全部full_state_equal=True，其中覆盖自然出生前后与后续续跑。新增U1 checkpoint测试逐拍比较完整规范化checkpoint payload，profile/source/tamper/input及恢复连续性均在测试覆盖中。注意工具末尾原打印摘要仍写39 tests，与实际Ran 47 tests矛盾；已单独修正摘要文字为47（commit 9ca042bc7fce59354694d6396e44f600e0fdbc49），该纯文字修正尚待CI重跑，不影响run #45实际47项测试成功的事实。
U1 G14-J精确profile的真实运行及检查点能力可记远端通过；不得推广到所有U1配置。L567完整源码/fixtures/runner/checkpoint仍未远端镜像，L567 CI未完成。E2工程整体未结项。

## 18. E2-H：L567材料复核、重放及镜像阻塞（2026-12-07）
本轮从当前工作容器实际读取 `/mnt/data/ASM_E2B_L567_v1`，不再把材料描述为缺失。重跑 `python3.13 -S verify.py`：五个世界D220-E0-04、D220-E1-04、D220-E2-10、D222-E0-05、D222-E1-11全部PASS；ticks分别1745/1417/1417/1699/1699，出生4/3/3/3/3，dual_formula/historical/observer均True。另重跑profile与checkpoint unittest 8/8 PASS，覆盖出生及TTL断点恢复、输入不匹配、拍内拒绝、篡改拒绝。
完整性审计发现包内 `SHA256SUMS` 对 `run_l567.py` 的旧哈希失配；实际文件哈希为 `9e5724bea828406198af9a41e54113235b19eda4cb64da00fb7e98afc8372bc7`。已更新该条目，之后全部SHA256清单通过；E2C三文件清单原已通过。重新打包 `L567_E2H_remote_bundle.zip`，327KiB，ZIP CRC通过，SHA256 `bac2a262568b1c54a3f3d7fb725228ff19f1b629410bf9b4525ea15b591ca15c`。本轮该包包含18项冻结Python源、D213_G1、五世界fixtures、runner、checkpoint、测试、协议及清单。
远端GitHub完整材料镜像仍未完成，L567 CI未建立。当前GitHub写入接口可创建UTF-8文本和Git blobs，但本轮没有将本地327KiB二进制bundle可靠导入仓库的文件传输接口；因此没有虚报镜像或CI通过。下一步需要通过支持二进制/附件导入的正式GitHub上传路径将此确切bundle或逐文件内容放入仓库，再校验远端blob哈希、添加L567独立CI并干净checkout复算。U1 G14-J run #45已成功（47测试，119/119冻结文件，五个检查点）；只限该profile。工程第二项整体仍未结项，双基座CLI暂缓。科学第9阶段不变，NL54-R2主线不被工程支线取代。

## 19. E2-I：L567远端包交付前审查发现缺陷并修复（2026-12-07）
对上一轮上传的 `L567_E2H_remote_bundle.zip` 实际解压重放，发现原包存在交付缺陷：
1. `SHA256SUMS` 引用了三个不存在的 `results/*` 文件，故完整包校验不能全绿；
2. `verify.py` 末尾写入 `results/verification.json`，但未先创建results目录，干净解压环境会在五世界都已计算并打印PASS后以FileNotFoundError退出；
3. 包含不必要的 `__pycache__/*.pyc`。
已在本地修复verify.py（启动先mkdir results）、移除pycache、重新执行五世界重放和8项unittest，全部通过；生成results/verification.json、run.log、tests.log并重建SHA256SUMS，全部27项文件校验通过；ZIP CRC通过。新包 `L567_E2H_remote_bundle_v2.zip` 350KiB，SHA256 `38bef8eab067b6e11ca89d73cb0cff10fdf9b9206c9a6aba7383aad993b541fa`。原v1包撤销，不再作为远端镜像输入。
重要：这次修复证明先前的“本地五世界PASS”不能等同于干净解压后verify命令正常退出；现在v2修正了可复现入口。但远端GitHub源码/fixture镜像与L567 Actions仍未完成。需以v2作为唯一正式材料，导入后校验远端逐文件哈希并CI复算。E2-I不结项，双基座统一CLI暂缓。科学第9阶段未升级。

## 20. E2-J：L567正式镜像包v3复核（2026-12-07）
重新对v2 ZIP实际解压审计，发现v2仍包含未纳入SHA清单的 `__pycache__/*.pyc`（与此前“已删除缓存”的文字不符）。虽不影响源文件校验和运行，但不符合最小可复算归档原则。已从v2重新构建v3，彻底移除所有pycache；保留37个文件。干净解压后 `sha256sum -c SHA256SUMS` 全部通过，`python3.13 -S verify.py` 五世界PASS，8项unittest PASS，ZIP CRC PASS。v3 SHA256 `bad7a1a19921a6e9a6c375e495a8512d5bf911543b8fe6b8c0aa80692705d700`。v3取代v2成为唯一后续镜像候选。
本轮不能通过当前可用GitHub文件写入接口上传本地二进制ZIP；接口只接受文本/BASE64字符串，而执行环境之间没有可将本地二进制内容直接流入GitHub blob的安全传输动作。因此没有创建伪造的远端ZIP或宣称远端镜像成功。L567远端镜像、Actions CI仍待完成。下一步需用户/平台提供GitHub binary upload或release asset上传能力，或授权通过支持source_file_ref的仓库文件传输集成；获得实际传输能力后上传v3、核验远端字节SHA256、再建L567 CI。U1 G14-J仍按run #45限域通过。工程E2整体不结项，科学第9阶段不变。

## 21. 冻结基座目录规范与权威源码定位（2026-12-07）
本轮修订 `bases/README.md` 与 `bases/U1/README.md`，明确权威源码边界：
- U1唯一权威源码：`bases/U1/G14J/source/asm_core/`；入口 `bootstrap.py`；冻结清单 `bases/U1/G14J_mirror.sha256`；source pin `510d1520f`。不得搬迁/复制到engineering。
- U1适配器：`engineering/adapters/u1_g14j.py`、`engineering/adapters/u1_checkpoint.py`，只调用冻结源码，不是源码。
- L567唯一批准目标：`bases/L567/D222/G1-C4/`；其中 `frozen/asm_vm/` 与 `frozen/D213_G1.py` 是物理源码，其余runner、fixtures、tests、results是精确profile可复算封装。保留原包相对布局，避免无必要改写。
- L567当前仍未远端镜像；v3 bundle SHA256 `bad7a1a19921a6e9a6c375e495a8512d5bf911543b8fe6b8c0aa80692705d700` 是批准的唯一镜像输入。不能把目标路径写成已存在路径。

此目录规范只解决“源码在哪里/哪些是适配器/哪些是实验材料”的认知混淆，不宣称L567上传或CI完成。U1目录不迁移，L567不另造第二份源码。双基座物理独立、工程接口共享。

## 22. E2-K：L567远端镜像落点与完整材料验收契约（2026-12-07）
实际打开 `/mnt/data/L567_E2J_remote_bundle_v3.zip` 并列出ZIP中央目录：37项；包含18项冻结源码（`frozen/D213_G1.py`及`frozen/asm_vm/*`）、`fixtures/worlds.json`（772,336 bytes）、runner/checkpoint/profile/verify、两组测试、协议、报告、结果及SHA清单。来源包SHA256仍为 `bad7a1a19921a6e9a6c375e495a8512d5bf911543b8fe6b8c0aa80692705d700`。
已在GitHub创建 `bases/L567/D222/G1-C4/README.md`，明确目标位置、完整文件清单类别和远端验收命令；该README是落点说明，不是源码镜像。没有创建伪造的frozen/fixtures占位内容，也没有把L567标为已上传。
当前连接虽有Git blob/tree写入能力，但本轮执行环境无法把容器中的本地ZIP成员字节直接传入GitHub blob API；GitHub fetch也明确不支持二进制下载/上传桥接。特别是772KB worlds.json不能遗漏。故源码与fixture尚未逐字节导入，L567远端CI暂不创建，避免一个必然失败或空跑的CI被误报为验收。U1 G14-J保持原有远端验收状态。下一步需要可用的文件引用/二进制上传桥接，将v3 ZIP解包后37项逐文件写入该目录，再做远端SHA核验和干净checkout CI。

## 23. E2-L：L567本地材料复核与当时的上传边界（历史记录，2026-12-07）
本轮重新从实际解压目录 `/mnt/data/L567_E2J_v3` 执行，不依赖旧报告：
- `sha256sum -c SHA256SUMS`：31/31文件OK（含772,336字节 `fixtures/worlds.json`）。
- `python3.13 -S verify.py`：五世界PASS；D220-E0-04 1745拍/4出生，D220-E1-04 1417拍/3出生，D220-E2-10 1417拍/3出生，D222-E0-05 1699拍/3出生，D222-E1-11 1699拍/3出生；dual_formula、historical、observer均True。
- `python3.13 -S -m unittest test_profiles test_checkpoint_l567`：8/8 PASS。
GitHub远端当前仅有 `bases/L567/D222/G1-C4/README.md` 镜像说明，未上传31项源码/fixture。已确认可用GitHub `create_blob` 支持UTF-8或base64文本，但当前会话没有从容器文件路径向该工具传递文件字节的桥接；不能将本地目录内容直接注入函数调用。772KB worlds.json尤其不能遗漏。故本轮不制造部分源码目录或占位fixture，不建立空跑CI，不宣布远端镜像完成。下一步需要启用文件引用/上传桥接（或用户将v3 ZIP作为当前会话附件上传，使其成为可传递文件对象），然后将31项按原相对路径写入 `bases/L567/D222/G1-C4/`，逐文件远端SHA核验后再建立CI。U1 G14-J远端验收状态不变；E2工程未结项，科学第9阶段不变。
