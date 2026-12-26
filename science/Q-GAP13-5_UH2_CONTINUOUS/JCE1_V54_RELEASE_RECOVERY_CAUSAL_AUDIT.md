# D · AUD-949—954 | JCE-1 v54 后续区间及释放恢复独立科学审计

受审 HEAD `86cc7d600c5af80ab5ff87d54989b4176443302e`（A；基线 D `fc58f1a0`）。
结论：**LIMITED ACCEPTANCE / FINITE CONDITIONAL RECOVERY AND JOINT ACTIVATION LOSS**。接受 v54 的确定性修复、后续区间及集合端点，保留生产性重复贡献未建立的限定裁决。独立新增首次抑制、随后释放的因果结果：fixed8 两旧映射各自一次缺席后可靠另一旧映射留下的材料差异重新激活、完整状态于 stage3 追平；同时首次缺席则失去后续激活，虽仍可派生，无法追平。continuous/BASE2 的旧阳性映射单次首抑制后也不再激活。不是自然谱系，也不是新整机转移。

## AUD-949 原件与计算确定性
- 相对 D 基线仅六文件变更（分析源码/结果/manifest、CURRENT、HANDOFF、A裁决），冻结物理及原始证据未变。
- 源码 SHA256 `e72630098ae7aefad9710203241a4f4df1d1f5f23aaff20472cc098e43e7b0df`、远端 Git blob `b616ab9b024b985ca6dc172c3c799b4a4338baf5` 一致。
- 实际使用不同 PYTHONHASHSEED=17/314 各完整复算一次；两次输出 SHA256 均 `1abce0ddef249a4a8b04e523e94b9cc7442dfb7e2656c0e4932050ca51631156`，Git blob `c3d2ae899170f10e68b52596d7404e47fc401f5b`，与远端字节完全一致。v53 set 顺序缺陷在本次文件中已修复；不外推到所有输入/环境。
- 16/16 原始证据与实现模块哈希一致。完整分析与独立程序均设原生转移入口保护，未观察到原生调用；独立程序亦禁止 INPUT/AGE/GATE。

## AUD-950 JCE-1 v2 独立复算
- 不调用 A 分析器：冻结 derive/effective reads、native composition helper、latent history 单独重建 20 个基线阶段。
- 初始逐映射抑制 19/19（76 逐阶段记录全等），后续旧映射抑制 9/9（36 逐阶段记录全等），集合非空子集×区间 26/26（104 阶段实际重算；集合汇总与所有最小基数集合匹配）。共 54 个干预案例/216 个阶段（其中集合中的单键重复属于相同干预的汇总交叉核验，不声称54个独异干预）。全部 COMMIT/Q/GRANT。
- 三个弱联合端点（fixed8、continuous、BASE2）、0 个后续逐映射实际旧贡献与 0 个 recurrent positive，均复现。CONS1 两旧映射联合从0或从1抑制导致 H(0,10) baseline=0 vs intervention=2（stage1—3），rows 全等，最小集合基数2；与 D v53 反例一致。
- A 裁决第二节“CPX/CONS同理”紧接“同时抑制所有 old maps 全等”，以及首段“全部old-maps...全等”有歧义：仅三个弱阳性轨迹及 CPX 的后续全旧集合相等，CONS1 正是反例。机器结果正确；请明确修正文案，勿令集合结论自相矛盾。

## AUD-951 新增首次缺席—释放恢复反事实
保持原 5×4 relation-only 起点、冻结法则与 token，分别只在首次符合条件阶段移除目标映射，随后完全解除抑制；另对旧集合仅在 stage0 同时抑制，之后全部解除。逐阶段重算完整 rows+history/激活差异/实际参与/写入，无构造新格或强制新读者。弱阳性旧键的结果：

| 轨迹 | 首次抑制键 | 后续同一精确键参与 | 终点完整状态 |
|---|---|---|---|
| fixed8 | 121a2a75 actor2 WRITE48 | stage1、2 | stage3追平 |
| fixed8 | f8790980 actor1 WRITE48 | stage1、2 | stage3追平 |
| continuous | 9c7f17b3 actor2 WRITE48 | 无 | stage3仍有2 rows/2 history 差异 |
| BASE2 | 121a2a75 actor2 WRITE48 | 无 | stage3仍有2 rows/3 history 差异 |

- fixed8 的精确过程：actor2 首次缺席时 actor1 实际写入 (0,9) 2→0，成为 stage1 actor2 唯一支持；actor1 首次缺席时 actor2 实际写入 (0,12) 0→1，成为 stage1 actor1 唯一支持。缺失映射补写，后继 (0,15) 的值2由基线 stage1 延至 stage2，stage3 rows+history 完全相等。是补偿性恢复，不是稳态下无缺席的再次生产。
- fixed8 两个旧键仅 stage0 同时缺席、stage1起完全解除抑制：两键在 stages1—3 精确可派生但 Eff∩delta 为空，均未再次参与；(0,9)、(0,12)、(0,15) 三个材料差异和对应三项历史差异保持至 stage3。即个体层恢复能力不推出集合失活后的组织恢复。
- continuous/BASE2 的阳性旧键仅首次缺席后始终可派生但不再具备激活支持，保留缺失输出。CPX 所有旧键仅首次缺席亦未追平；CONS1 全旧仅 stage0 缺席、以后释放则完全等于基线（其持续双抑制才暴露历史清除差异）。
- 结论：fixed8 具有特定历史条件下的双向材料激活支援与单缺失补偿，且存在同时缺失的有限反例。不能称可独立自持的可再生组织，更非普遍不可恢复；其它后续物理输入/更长自然史未测试。

## AUD-952 真实读者与新功能身份
- 进一步使用 frozen derive(audit=...) 区分实际 get() 路径和自动追加的写目标旧值。部分 declared reads 交叠来自自动追加而非 get（CPX 9cc4/b090 的独立追踪含此类坐标）；即使实际 get 也不等于对输出的独立因果作用。v54 将 Eff/declared/window 仅列为候选证据正确。
- 明确 new 是相对 old-key 分类的参与映射集合差，而不是新生成证明。9 个实际状态差异的 new 键中 4 个已在初始 stage0 派生（continuous cb55、BASE2 c1b66、CONS1 69278、CPX 9cc4）；其余首次派生晚于0亦不能脱离档案前史和外部构造认定内生机制形成。建议分离存在/激活/形成与功能贡献。

## AUD-953 后续生产性判据的强语义门槛
- 当前 recurrent_productive_renewal_established 全 false 是正确的有限负结果。但源码若未来为 true，仅要求 later intervention 完整状态差异 + 早期 Eff overlap + 最后可派生 + 独立 new 差异，仍容许 history-only 差异、无后续真实读者、或不是同一生产机制的复用。不能直接作为生产性续存/递归积累证书；必须对后续实际因果产出、真实读者消费、来源保持与新旧联合条件作独立干预。最小集合在本次1/2键域穷尽；代码返回最小基数集合而不等同任意域所有包含极小集合。
- 优先科学方向：从实际反例提炼“材料产物→相邻真实条件→另一映射再激活→后继产出”与“初始支持耗散、全体未激活”两类组合机制的边界；比较 single dropout recovery、joint dropout failure、baseline recurrent productive effect，勿将它们混成一个指标。不要求开放新预算或增加格数。

## AUD-954 裁决与资产
- 接受现有有限数学/计算反例；未修改 A 的分析器、CURRENT、HANDOFF、冻结物理、原始数据、授权或预算。零原生机器转移；不签发运行准入。GAP13/U10/共同 Φ OPEN，Stage9b/10 未通过；92 格仍为研究对象。
- 独立程序 `verify_jce1_v54_independent.py` SHA256 `ac43e63acfd7ee9150143c3a5dcf159381501e04ae53a2aec65d2bf60fc4404b`；独立原始结果 `jce1_v54_independent_result.json` SHA256 `01558a2788856d50ce08cb9bcc9ccd0e4080c879072da33f1b97aea2490f17cf`。
