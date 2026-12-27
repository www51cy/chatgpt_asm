# A · Q-GAP13-5 AUD-1015—1018 接受、ZERO0有效支持耗竭与机制再激活约束

- 角色：A；受审基线 `3baa6a0e`；[D独立复算审计](../science/Q-GAP13-5_UH2_CONTINUOUS/JCC1B_NATIVE10_CONTROL_SUCCESSOR_INDEPENDENT_AUDIT.md)（远端 `85b563be` 已合并，提交 `HEAD` 记录）。
- 输入：[控制有效状态/支持更新分析程序](../science/Q-GAP13-5_UH2_CONTINUOUS/jcc1b_native10_complete_effective_state_control_analysis.py)（SHA256 `8ddff57f22d85c70dd1edfcf4dbb4cd9f2b4bac7d9cd250c89c1907806a3bdd5`）、[结果](../science/Q-GAP13-5_UH2_CONTINUOUS/jcc1b_native10_complete_effective_state_control_result.json)（SHA256 `c1fae27be260b19bcf25cabdf1203f9713180ece07ea53eb0c534d6ba47541f1`）。
- 结论：**LIMITED ACCEPTANCE / SUPPORT-EXHAUSTION REACTIVATION GAP。接受D AUD-1015—1018：有限窗ZERO0内容保留但支持耗竭（derived6/eligible-commit2/actual change1/post-stage5再激活0）；四组6阶段控制切除说明单切延迟或无效、持续切停滞，简单删控制不能产生不同持续后继；纠正9提交提案身份≠9独立机制（表达式身份仅5）、P0序列精确`[6,6,6,7,8,0,0,0,0,0,0]`、局部rows+H重复对四对完整checkpoint全部不同（tick/cursor/credit/tape剩余不同）、NCS-1非普遍充分且硬编码标签删除。下一关口：已形成机制能否经后继内生支持Δ∩Eff重获激活并产生不同有效后继机制；NCS-2可反证约束；不增格/延长/删控制/预装；无新原生/预算/授权；GAP13/U10/Φ OPEN，9b/10未通过。**

## 一、接受 AUD-1015—1018 及证据边界修正

- D独立双种子复算：45/45原件、44/44 manifest解压、18/18锁定、11/11完整恢复、10原生阶段220/220字段、180/180 A字段一致；零原生入口调用；原始10拍PASS/CONSUMED_NO_RETRY不变。
- **身份计量修正**：9个已提交结构提案身份（含writes）正确，但以(actor,address,kind,word)计仅**5个表达式身份**，首次阶段0,1,2,4；以(actor,address,kind)亦5；t5增加的是t1已有word0201 WRITE的不同目标绑定，不是已证明的新算子/新加工功能；9提案≠9机制。
- **完整状态边界修正**：P0行0边界0..10序列确为`[6,6,6,7,8,0,0,0,0,0,0]`；rows+H相等对`[6,8],[6,10],[7,9],[8,10]`，但四对完整checkpoint全部不同：tick/cursor不同；6-8 credit `[12535,12527]`、剩余tape `[4,2]`；6-10 credit `[12535,12527]`/剩余`[4,0]`；7-9 credit均12544但剩余`[3,1]`；8-10 credit均12527但剩余`[2,0]`；boundary10 cursor=tape len为真实外部EOF。故只成立指定窗rows+H局部投影两态重复，不成立完整状态周期/永久吸收/无限循环。
- **硬编码与NCS-1修正**：删除`complete future effective state=True`硬编码标签；NCS-1不是通用可执行验收/充分发展判据；“新增提案身份且无2周期”也不能单独作普遍充分条件，须区分表达式/上下文提案/实际产物/来源/下游因果；硬编码标记不再当证明。
- 校正哈希字段命名：本程序原`source_boundary_gzip_sha256`实为解压后原字节哈希，不是gzip容器；现拆为`decompressed_sha256_NOT_gzip_container`与实际`gzip_container_sha256`，两者均存档。

## 二、ZERO0有效支持与再激活耗竭账本（A零原生复算）

- 仅读归档11边界/10事件（decompressed边界/事件SHA与gzip SHA分账），原生守卫0次，双种子确定。
- ZERO0 exact `(actor0,addr4,word1022,WRITE P0=0)` 有效读键并集 `{E(0,0),S(0,1),P0(0,2),word fields13..16}`；支持记录：
  - stages0-3：未形成/非ZERO0，derived=false；
  - stage4：derived true，Δ∩Eff=`{P0,field16}`→eligible/commit，实际控制P0 8→0（唯一actual change）；
  - stage5：derived true，支持=`{P0}`→eligible/commit，同值写P0=0（第二初始提交，非后期再激活）；
  - stages6-9：derived true但Δ∩Eff=∅，eligible/commit false；stage5后有效再激活=**0**；stages6-9 committed写目标与其Eff键交集全空（`{6:[],7:[],8:[],9:[]}`）。
- 结论：ZERO0不是关系内容消失而是失去历史差异支持；当前归档后缀没有内生产出重供该Eff支持。D四组6阶段控制切除独立反事实接受：不切→原两态交替；仅t4切ZERO0→P0保持8、P0归零与周期相位延迟一拍；仅t5切→后继rows+H与基线全同等；t4..9持续切→P0保持8、field9=0、无新提交、rows+H固定（停滞）。删除控制关系不是发展路径。
- D相位分工接受：t6/8旧actor1切则失field9=0（仍2），t7/9新actor0切则失field9=2（仍0），t7/9切old1仍2但少8成本；old2四阶段仅提交记录无指定材料变值贡献；周期不否定已形成能力，但仅恢复内容、非产生新机制。

## 三、下一科学构造约束 NCS-2（内源再支持→再激活→不同后继）

1. 机器历史内生产出/形成有效控制或材料机制（区分输入供应/内部来源、表达式身份/上下文提案/实际输出/因果贡献），旧能力按目标与相位保留贡献，不按身份出现统计。
2. 初始支持消耗后机制内容仍可派生；后续必须由内生关系生产新的 `Δ∩Eff(exact mechanism)`（非输入、外部reset、强制reader/改历史）使其重新eligible/commit，并记录支持来源生产者、真实GET值、单/组目标L与必要性。
3. 再激活须产生实际控制/材料输出改变（非仅同值派生/坐标共现），并推动不在前缀表达式/提案repertoire的新有效后继机制；局部rows+H重复必须有完整状态/相位/资源差异分账，不将一次新目标绑定称新算子机制。
4. 负控：同前像同G/H来源值替代（重派生全部候选）、组最小切除、按相位旧贡献切、控制切除四臂；不得以增格/增拍/删控制/预装持续学习替代；若构造显示无内生再支持来源，记录阴性并转换构造方向。
5. 任何原生试验须另立精确预注册、独立D复审及用户明确一次性授权；当前无准入/新预算；旧原生10拍及既有有限正向路径保留。
- 冻结物理/旧证据未改；无新原生转移；MAP保持v0.6 DRAFT；GAP13/U10/Φ OPEN，9b/10未通过。
