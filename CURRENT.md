# 当前科研与工程现场
更新：2026-12-07；main仍为v0.1；工程E1—E5-S原型位于待审PR分支。

## 北极星与科学坐标
北极星：固定元法则与持续输入/资源下，内生形成、保留、复用、重组有效加工机制并改变后继生成条件，最终开放进化。
科学第九阶“持续递归机制积累”未通过；第十阶“开放演化”未通过。历史存在多条限域证据，但不能跨基座拼接成一条连续自然谱系。

## 工程与自然研究基座分账
- **U1来源路径：** 本轮工程计算与数学来源审查对象。已核验G14-J/M6c16-A `historical-bootstrap-path-b` 的96个共同源码文件及具体配置；这不是对所有历史U1变体的统一声明。
- **L567：** NorthStar Recovery Pack v4（2026-11-30）中的最新科研经理裁决仍将L567列为优先自然研究基座并保持冻结。本轮U1工程审查不替换L567，也不跨基座合并证据。
- **候选工程：** 独立设计、测试和冻结；不改原始基座。

## E1：实际计算结构恢复
- 单元92 trit：48状态 + 44程序；11条4-trit指令。
- 48状态布局：3×14-trit section + 3 selector + 3 rule。
- Node状态：UID/parent/gen/mem/born/live/PC/ptr/reg/child/halt/fault。
- 另有global与动态历史：容量、TTL、输入与游标、nextid、validated、leases、reg_source、scheduler及事件/账本。
- G14-J T3实际配置、继承链、有效门写语义及单拍顺序见 `engineering/audits/U1_E1_SOURCE_AUDIT.md`。
- 96源文件哈希核验通过；G14-V2-R verify通过；T3 160,000拍基线重放实际PASS。
- M6c16-A相对状态包只覆盖48格内容子律数学，不等于完整ISA机器复算。

## E2：CSV/矩阵原型
- `engineering/interfaces/state_matrix.py`：只读92格内存矩阵、Node执行状态、Unicode输入行和事件行。
- 矩阵为 `n_nodes × 92`，按UID标识行；pending None用 `\N`，不等于0。
- 15项矩阵/CSV单元测试通过。
- G14-J T3双实例观察非干扰测试24,271拍通过，首个BIRTH在24,270拍；观察器未改变已比较的物理/动态状态及最终账本。
- 160,000字符输入CSV流式往返通过，SHA256与原始T3输入一致。
- `engineering/observation/phase_observer.py`已为G14-J实际MRO提供五个真实阶段钩子；矩阵接口五阶段白名单已与真实hook统一。

## E3：全局状态与动态关系导出
- 新增 `state_runtime.py` 及 `runtime.csv`、`relations.csv`、`ledger.csv`。
- G14-J T3边界快照：48条runtime、41条relation、61,643条ledger记录（9,550,225字节）；非空JSON均成功解析。
- 配对运行的runtime/relations/ledger导出逐行一致；重复导出不改变机器状态。
- 未分类运行时字段或不可无损序列化的账本值会失败关闭，不静默丢弃。

## E4：检查点与断点续算
- JSON检查点实现：`engineering/interfaces/checkpoint.py`，版本化JSON、SHA256、严格校验pool类/MRO/step函数/profile/Node/RNG，并保留Counter及受支持的defaultdict语义。已有G14-J长续算证据：tick 24,270检查点恢复后继续至159,999；检查点31,760,176字节，SHA256 `b50610d99e28327c0c0c80f73622e457ce5f35a435a832fb53b2fe70580df5cd`。
- CSV完整检查点实现：`engineering/checkpoints/g14j/checkpoint.py`，五个断点0、1、24,260、24,271、40,001独立恢复，2,112拍续算，5/5通过；73个Pool字段、12个Node slots、typed histories及RNG等比较通过。
- 两种实现是独立验证路径，不混称为同一序列化格式；CSV是当前统一数据交换/检查点方向，JSON实现保留为既有工程证据。
- 两种检查点均仅限所检查G14-J路径，不推广到所有U1/L567变体。

## E5：真实阶段观察原型
- `engineering/observation/phase_observer.py`在真实G14-J MRO上设置post_state_law、post_ttl、post_gate、post_ISA、post_tick五个钩子；sink存于外部WeakKeyDictionary，不增加Pool实例字段。
- 两台同输入实例各运行24,271拍；每拍比较Node slots和关键动态关系，终端比较全部Pool字段、RNG、step函数及事件。121,355次阶段回调顺序正确，观察组与对照组一致。
- tick 24,269 post_tick及tick 24,270五阶段快照重新生成，与四份归档CSV逐行多重集一致；首次BIRTH在24,270。
- 另做完整160,000拍T3阶段运行：800,000次回调；实际捕获tick106门写（UID0地址76，0→1，fault节点在ISA前复活）及tick64,270 TTL删除UID1。events/copy_writes/removed三项SHA256与冻结T3基线一致。
- 门写/TTL窗口18份原始CSV逐文件提交，远端SHA256 18/18通过。E5阶段观察原型在该路径通过。

## E5-S：流式、统一转移与增量检查点
- `engineering/interfaces/streaming.py`：追加式逐行CSV写入，schema/header校验，不覆盖已有文件。
- `engineering/interfaces/transitions.py`：统一memory/execution/runtime/relations状态帧及typed transition；None填充/清除与GF(3) trit-to-trit差分分离；事件只输出新增后缀。
- `engineering/interfaces/incremental_checkpoint.py`：初始全量checkpoint与不超过配置间隔的检查点；中间增量按JSON Pointer分段流式保存；SHA256与before-value校验；可重建并恢复继续。
- G14-J T3 tick106真实门写窗口转移CSV通过：地址76 0→1，fault 1→0，PC 11→0。
- G14-J T3 80拍增量检查点测试通过：25拍最大间隔，完整重建一致，恢复后继续40拍逐拍一致。
- 当前总测试39/39通过（含原E1—E5、矩阵数学和新增E5-S测试）；详细证据见 `engineering/observation/E5S_STREAMING_TRANSITIONS_REPORT.md`。
- 限制：增量写入器目前fresh-run，不支持未完成open segment原地续写；大账本/长时间内存压力及其他MRO覆盖未完成。

## 当前任务
E1—E5-S目前仅在已检查的G14-J `historical-bootstrap-path-b`范围有对应实现，不代表所有U1/L567变体。
E4-I冻结源码119项已镜像；163项复算输入Git Blob一致，独立目录39项+五断点通过。直接联网clone尚未验证。E5-S4长历史测试通过，发现全历史重复保存的资源瓶颈；下一步研究有效状态与观察归档分离。PR保持Draft，main不改；NL54尚未恢复。

## 科学任务
NL54保留：P10—P16连续自然组织变化及因果贡献复核。NL54尚未执行新的动力学实验；本轮160,000拍是既有G14-J T3基线复算，不是NL54结果。

## 依赖与材料边界
本轮已上传NorthStar、M6c16-A、G14-H、G14-V2-R等包。若下一阶段转入L567源码级研究，需要完整读取 `ASM_L567_mainline_recovery_D225v10_complete_v1(1).zip`；当前仅在NorthStar审查文件中见到其名称与摘要，尚未在本轮上传并复核。


## 远端同步状态（2026-12-07）
- E3/E4原始CSV当前8/25项逐文件镜像在`artifacts/E3E4/raw/`；准确SHA256和字节数见`artifacts/E3E4/RAW_ARTIFACTS.sha256`，明确区分REMOTE/LOCAL ONLY。
- E5出生窗口四份原始阶段CSV及门写/TTL窗口18份原始CSV均已逐文件提交；远端SHA256分别4/4和18/18通过。
- E4-I冻结源码119项已镜像，独立目录复算通过；联网clone及E3/E4全部历史CSV镜像仍未完成。
- E5-S代码与测试已推送至待审分支；main未改，PR保持Draft；本轮没有合并。

## E5-S4（2026-12-07）
- 65,000拍真实G14-J T3长历史；60,000拍已提交检查点恢复后续算5,000拍，最终checkpoint SHA256一致；从0重建四段增量亦一致。
- 总存储291,537,842字节、进程峰值RSS1,185,288 KiB；原型未解决历史增长。
- 24,000→25,000及60,000→65,000两组诊断清空trace/uid_before/uid_after/copy_writes旧前缀；共6,000拍节点和关键动态关系一致、其余终态字段及新日志后缀一致。第一组跨出生，第二组跨TTL删除；非普遍证明。
- 源码访问账本266项，详见 `artifacts/E5S4/REPORT.md`；长历史完整生成数据本地保存，远端程序、摘要及原始访问账本可复算。科学坐标仍为第九阶段，冻结物理不变。

## E5-S5（2026-12-07）
- G14-J T3 65,000拍配对计算，四类观察账本每1,000拍外置，65段CSV；60,000拍精简检查点磁盘恢复，续算5,000拍一致。完整历史重组后检查点SHA256一致；篡改拒绝。
- 65,000拍检查点44,126,472→4,094,073字节；外置历史48,339,342字节，仍保留全部数据。四类账本缓冲有界，不等于整体有效状态已有限化。详见 `artifacts/E5S5/REPORT.md`。
- 下一步E5-S6：检查点与归档manifest绑定、已提交边界恢复；再对copy_checks/provenance消费前缀建立源码及反事实证据。冻结基座不变，科学第九阶段未突破，NL54暂缓。原始65段CSV及精简检查点尚未镜像，远端程序和清单可复算。

## E5-S6（2026-12-07）
- G14-J T3, pair_only=False: 65,000 paired ticks; copy_checks/provenance consumed prefixes archived in 65 segments; 948 records each, peak 83 each. At 60,000 committed checkpoint restored and 5,000 ticks continued, full joined checkpoint hash equal.
- Checkpoint and archive manifest binding, orphan ignored and two tamper tests pass. No real process-kill/power-loss fault injection. Cache input_tape_sha256 initialized symmetrically to correct initial hash mismatch. Four S5 observation fields not drained simultaneously; joint adapter untested. Frozen physics unchanged, science stage 9 unchanged. Next: causal tests of validated/leases, then combined archive transaction. See artifacts/E5S6/REPORT.md.

## E5-S7（2026-12-07）
- T3 65,000 baseline; first actual blocked gate at tick20359 UID0 address74 0→1. Remove validated(0,1) or lease cell74 at identical pre-tick state; both diverge immediately; sham matches nodes across 12,000 ticks. Two births at unchanged times24270/31720; program differences CF1 addresses74/75, CF2 address74 in both births. Terminal relation sets identical, no new organization proof.
- Retired pair(0,1) removed at completed24264; 40,736 ticks to65000 no node/event divergence or reactivation. Not universal pruning proof. Frozen119 files unchanged. Next trace executed inherited instruction and downstream relation formation; S5/S6 joint adapter still untested. Science stage9 unchanged. See artifacts/E5S7/REPORT.md.

## E5-S8（2026-12-07）
- G14-J T3 S7 four arms extended to65000; three births unchanged, inherited PC6 raw SEAL args2/3/5. UID3 gate39011 addr73 1→0 makes NEXT; actual normalized NEXT at39017/40719 args3/0/3. First child-write40723 differs source0→69,target72→81,value2→1 in CF1.
- Fourth relation(3,4) forms42366 control/CF2/sham vs61556 CF1; UID3 writes36 vs149. Reciprocal UID3 two-cell swap at completed38388 reproduces/rescues both outcomes. No fourth birth or new relation topology. Science stage9 still open. Frozen119 files unchanged. Full result.json retained locally in independent archive; summary and mediation raw output mirrored; see artifacts/E5S8/REPORT.md. S5/S6 integration remains outstanding.

## E5-S9（2026-12-07）
- T3 seven-arm activation result reproduced exactly in eleven-arm run; natural gate material-effect cancellation tick39011 removes 19190-tick difference (both53387/2999 writes); fetch override tick40719 alone reproduces dual-tick selected outcomes, tick39017 alone does not. Control increment61556/149, CF1 reset40752/5, asymmetric rather than full rescue. Diagnostic interventions, not natural evolution.
- R2=(3,4) genuinely blocks later gates at42552 addr69 control and61565 addr66 CF1. Relation/cell deletion immediate node divergence; sham per-tick nodes/events unchanged. Eight arms to completed80716, all three births. Control/CF1/no-override duplicate to160000: three births, zero remaining nodes. Relation relay positive, productive recursive accumulation not established. Relay second repeat timed out; first complete result retained. 119 frozen files verified before/after expanded run. All selected raw result files and programs mirrored; no full per-tick ledger. Stop extinct T3 extension; return to productive natural NL52/NL53 chain causal qualification, and separately close S5/S6 joint archive and E4-I remote clean checkout. Stage9 open; no frozen physics changes. See artifacts/E5S9/REPORT.md.
