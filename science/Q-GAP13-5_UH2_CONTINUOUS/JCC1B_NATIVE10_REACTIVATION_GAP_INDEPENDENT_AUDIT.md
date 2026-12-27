# D-method · AUD-1019—1022 再激活缺口与生产性复用必要条件

- 受审 main HEAD `1f65630a1b5065764ffa3d20f60de8b421c15d2a`；继承 D `85b563bed8a194b10d2a412da3cbe72a17c6c7bb`。领先1提交、落后0；增量5文件，仅 CURRENT/HANDOFF、A裁决和旧分析程序/结果。冻结物理、旧原始10拍与已消耗授权不变。
- **LIMITED_ACCEPTANCE_REACTIVATION_GAP / PRODUCTIVE_RESET_PRECONDITION / NO_NATIVE_ADMISSION**。接受 A 对1015—1018的纠偏和有限窗口的支持耗竭；NCS-2仅为下一构造约束，须补足输出变值必要条件与来源因果。无新原生能力。
- 同一执行者独立方法审计，非第三方签批；完整原件恢复、只读关系派生、有限集合代数；不构造假World、不执行原生入口、不延长输入、不修改冻结物理、不改A原件/CURRENT/HANDOFF、不增预算。

## AUD-1019 修订与继承核验
[A裁决](../../decisions/A_UH2_AUD1015_1018_CONTROL_REACTIVATION_GAP.md)。新版 A 源码/JSON SHA256 与裁决一致（分别 `8ddff57f22d85c70dd1edfcf4dbb4cd9f2b4bac7d9cd250c89c1907806a3bdd5`、`c1fae27be260b19bcf25cabdf1203f9713180ece07ea53eb0c534d6ba47541f1`；blob `313862ce163aab2b3533fb1fa96baaee4f357546`、`0da8922d9317148ee8976936cdfe8c58df156761`）。seed17/314实跑A均逐字节与远端JSON相同。独立程序复核45/45原件、44/44 manifest、18/18冻结锁、11/11检查点完整恢复、42个压缩/解压哈希、55对完整边界比较、690次只读窗口派生、70个原生阶段字段（全pre/H/H'/delta/offer/activated/activation）、100个A新增支持账本字段。双种子D结果逐字节一致、0原生入口。前D四臂24阶段结果以精确SHA继承（本轮不冒称重新计算）。
- 9提交提案、5表达式、P0序列、4个rows+H重复对但0全检查点相等、真实EOF等均通过。A已删除旧硬编码complete_future_effective_state=True并校正gzip哈希命名；现有 finite negative 受接受。
- ZERO0 exact (actor0, addr4, word1022, P0:0) 确实六次派生/两次资格并提交/一次实际变值/后四阶段零再激活。phase6..9实际已提交写目标均不命中其有效读集合。A接受旧D反事实结论且未宣布Stage9/10。

## AUD-1020 新增实际来源与供给图
真实三条支持边逐条绑定上一原生阶段的relation_changes及唯一匹配提交者：t3 NEXT0将P0 7→8、t3 WRITE将field16 0→2，进入t4 ZERO0资格；t4 ZERO0使P0 8→0，形成t5的自支持差异。t5自身可再提交，但P0早已归零，同值写不产生新的该控制输出。t6..9仅field9变化，已读支持耗竭。
- **比只检查已提交关系更强**：对t6..9 14个真实offer（含4个未激活ZERO0）全部读取、目标和当前值普查；另10个非self offer无任何写目标与 exact Eff={E,S,P0,fields13..16}相交；4个self offer只写当前已为0的P0；14/14没有支持坐标变值提案。故不仅提交失败，而且在这两个实测材料前像下无已派生的非self供给者。非此有限输入/前像之外的可达性证明。
- 对每个真实phase6..9的全offer取所有子集（8、16、8、16，共48；不假定这些子集合法激活）。独立坐标集合合成：唯一可能的多值目标field9={0,2}，冻结表0201索引1得2；其他写field12=1、P0=0均同值。48/48输出rows属于原两种rows且所有ZERO0支持坐标不变。实测提交子集与实际下一个rows相同。限定在这两种材料与固定派生前像/无外部物理变化；不把rows闭包当完整未来状态闭包，不声称可无限合法运行，也不将数学子集枚举当原生转移。单纯改变激活选择在此已派生供给范围内不能开辟后续支持。

## AUD-1021 新必要条件：再支持不等于有用的控制再次形成
冻结 relations.py 规定 exact ZERO0 仅写 P0=0。若已合法提交且该写实现，则实际P0变化当且仅当 **G[P0]≠0**。对92个合法P0值作数学域枚举：0时无变值，1..91时可变零。故在当前两相位 P0=0，恢复 Δ∩Eff 甚至强行令其具备资格，仍不能使该机制本身产出不同的控制值；必须先有内生的独立机制/过程使P0再次非零，并满足来源、资格、提交和下游消费的因果条件。冻结 composition 对非材料多值冲突整关系拒绝，数学枚举91种非零竞争值：同一P0上ZERO0的0值提案与另一非零提案同时参与则冲突拒绝，不能同拍既置非零又让ZERO0完成控制变值。需有先后组织（不预装固定循环）；其他有效机制可具有不同输出规律，不把P0视为所有机制的普遍模型。
- 对NCS-2建议增加“输出目标存在可由内生生产形成的有效变化空间/前置条件→源支持→实际消费→后继功能必要性”，而非仅恢复Δ。用正确epoch/驻留身份绑定机制，区分同值提交、历史消耗、实际产品和功能。不能把特定ZERO0重激活/新地址或表达式必然当作北极星的一般必要条件；可存在其他有效组合的内生生产性复用。目标应是机器内生组织的生产性发展。
- A通用化残留问题（均不改变当前有限阴性）：(i) `zero0_derived_exact` 实际只判 locus+kind，不判word/writes，op3引出1002、1012、1022三种ZERO0词，当前原件 exact 全部匹配1022；(ii) `complete_future_state_period_after_stage5_proved` 对任意全状态重复对置True，未筛stage5后或证明未来周期；当前没有对，False正确；(iii) `second_initial_commit_same_control_stage5` 实际取全部首提交之后提交，未判stage5和同值；`zero0_future_self_reactivation_observed` 仅由后期eligible/commit，未判内源生产者；其他历史来源/表达式证明布尔亦为窗口标签而非通用证书。建议只作描述性字段，后续不得直接用于通用原生准入。历史A原件不擅改。

## AUD-1022 全局裁决建议
新科研事实：实际两相位全部offer的写范围对有效支持闭合；即使仅调整资格集合也无法突破该局部材料约束；对于当前控制关系，支持恢复之外还有独立的输出变值前置条件。此前材料→控制→材料、新旧相位生产的有限正证保持，不是新自然运行。GAP13/U10/Φ仍OPEN、9b/10未通过。下一轮以既有最小单元和真实读写构造“历史内生产出的关系提供另一机制实际可改变的目标条件，并被真实后继消费”的可反证组合；先验证非self供给者及变化前置、来源值和组切、旧贡献，再讨论明确预注册和单次用户授权。不要为了让ZERO0活跃而置入外部reset或预设更新周期，不增格/延拍替代组合研究；不批准原生运行。

## 可复算证据
- [独立程序](verify_jcc1b_native10_reactivation_gap_independent.py) SHA256 `ef4e429e9980f5e0e41410c1602bd09537a7ef854ca44d748f880413fc5cc448`。
- [结果JSON](jcc1b_native10_reactivation_gap_independent_result.json) SHA256 `2c0f04581a0d8684d0cbb75a9ebf87ec7470e36e506bba8ca2d4936ecae2de82`，含实际支持来源、全部offer、48个限定子集和92+91个数学域情况；无需新原始运行。
- 执行 `PYTHONHASHSEED=17 python -B science/Q-GAP13-5_UH2_CONTINUOUS/verify_jcc1b_native10_reactivation_gap_independent.py`（seed314同字节）。
