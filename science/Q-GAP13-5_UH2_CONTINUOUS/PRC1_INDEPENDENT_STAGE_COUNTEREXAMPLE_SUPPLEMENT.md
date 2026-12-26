# D · PRC-1 / CPX-1 独立阶段复算与历史反例补充审计

- 日期：2026-12-26；精确受审提交：`486347a0fe50deeb4743b77d5c6a1985f217885a`；前一 CPX D 审计：`2b83638cfce939034d2b801b4851f3221f981899`。执行期间 main 已增加 D 审计 `fc8a3da04c483de170c375231c2ece614d21478a`（[已有 PRC 审计](PRC1_PERSISTENT_REUSE_AUDIT.md)），其结论与本轮指标复核一致。本文件不覆盖已有审计，额外交付独立冻结关系阶段/抽象费用/移除重演、延迟焦点材料输出恢复及合法历史误清负控。
- 裁决：**LIMITED ACCEPTANCE（CPX-1有限构造与复算通过；PRC-1宽泛持久复用判据及分析器全域语义暂不接受）**。明确两项可复现错误：PRC actor2 顶层检查 false；冲突拒绝关系误清历史差异。零新增机器转移，未修改 A 裁决、冻结物理、原始账本或运行预算。
- 独立零转移复算：[程序](verify_prc1_independent.py) · [结果](prc1_independent_result.json)。固定受审提交下运行 `python -B science/Q-GAP13-5_UH2_CONTINUOUS/verify_prc1_independent.py`。程序 SHA256 `419943f8808c5500af3cd3f80046036046f5936dbe8d43b7afb4beebff1fbe4a`，结果 SHA256 `fcfa8acfef22dca2bb988631b1cc26ad06a059d3060d0d43e566e70b197f279c`。

## 补充核验 1 版本、原件与完整分析复算：PASS

开始复算时 main 与受审 SHA compare=identical；该 A 提交仅更改 CURRENT、HANDOFF、裁决、分析 .py/.json 与清单六项，无 bases/ 变更。读取根入口与当前 S01、A/D 裁决及原件，隔离目录从受审 Git Blob 恢复分析程序及 8 个直接输入、8 个登记源码模块（16/16 内容 SHA256）、两个 ROM 原件（Git Blob 5776cf95…、a3bce08e…匹配冻结源码），补取实际调用的 bounded_finite_closure.py（Git Blob 2c79059183b3af6b383e410d1f003be04f9ba349）。两项产品清单 SHA256 匹配：程序 85502978c75369401cc724001141ad60571ea8504516ca86bb9a26672ad2c516，JSON 845c28a2b4782cfd9eb1722fd50d8951a8539cb046524038ac819023c662fd37。实际运行完整 v50，RC=0，重生 JSON 逐字节等于远端，SHA256 同上。Python profile 钩子检查 u1r.step/advance/evolve/prepare/physical 等整机入口为零调用；纯模型并非新原生运行。完整复算 stdout 含补充核验3的 false，不能以 RC=0 或字节复现替代科学通过。

## 补充核验 2 CPX 冻结关系阶段独立复算：PASS_LIMITED

不用 v50 的 relation_stage_model；从 fixed8 S_uh2_rule_chain call0 原 pre_rel/history 按公开 CPX patch 重建，调用冻结 derive、UH2 有效读定义、UB1 纯准备/组合、Q 守卫及 latent history；不运行 INPUT/AGE/GATE 或 step。5/5 阶段全比对（derived、support、参与、写入、delta、cleared、Q、控制等），5/5 受控移除各8字段匹配。独立抽象费用 40712/40713/40714/40714/40714，均 COMMIT/Q 合法、无冲突；delta 7/2/2/1/0、participants 3/4/3/2/0、changed writes 2/2/1/0/0。该费用是冻结抽象计费公式复算，不是 D04 物理微动作完整精化。

LOAD stage1 移除后，stage2 R0=2 但 parent field12=1；从同一干预后继再按纯阶段推演，stage3 实际 field12 1→2，stage4 值2且仍有2参与者、delta(0,12)，不同于原 stage4 局部静息。这加强了“焦点输出延迟一阶段恢复”证据，不证明全端点或未来等价；非原生预算。父写分支单独移除仍有原 stage2 value2。完整链条不可由相邻移除直接推定整体永久损失。CPX 仍是外部 patch 的有限构造，不是自然形成/出生/递归积累。

## 补充核验 3 PRC actor2 计数/门检：FAIL（须修正）

v50 `checked_metrics.CPX_actor2_changed_value2_steps` 实际数的是 value2 WRITE **参与**阶段2、3，共2；独立核对实际材料改值只发生在阶段2（1→2），阶段3 同值2→2。顶层 stdout `PRC1_CPX_actor2_control_mutated_after_step1` 检查 count==1，实际 false；程序正常退出，JSON 仍写出。不能称所有验收通过。应分开 value2_participant_steps=2 / actual_value2_changed_steps=1 再检各自，不能简单将断言 1 改2。actor1 精确映射可用0..4共5、参与0..3共4、材料改值0，支持区分可用性和实际消费/输出。参与/匹配输出仍不是独立因果必要性证书。

## 补充核验 4 冻结历史语义反证：FAIL（全域等价阻断）

v50 `relation_stage_model` 在 COMMIT 后以 eligible（分析程序约第264行）清历史；冻结 `unified_history_v2.py` 用 committed（约第210行）。PRC 文字写 participating，故实现并非全域精化。独立合法负控：fixed8原 pre_rel，将槽0材料9..16设为 20002001，H=X 仅H[0,9]=H[0,13]=1；Q 合法、抽象费用40713、COMMIT。两 LOAD 对 R0(0,4) 提供2和0并同时 eligible，非材料竞争拒绝；仅两个 WRITE 真正提交。eligible 清 {(0,9),(0,13)}；冻结 committed 清 {(0,9)}，保留 (0,13)。模型 H'[0,13]=2，冻结 H'[0,13]=1。直接捕获并调用原 v50 的 relation_stage_model，对该负控实测 status=COMMIT、blocked_keys=[[0,4]]、cleared=[[0,9],[0,13]]、history_0_13=2（零机器入口）。非仅静态担忧；错误可能抹消未来实际可消费条件。CPX 5阶段及5移除无该差异，有限结论不推翻；不能将本负控解释为新的机器自然反证或改冻结物理。纠偏分析器为 committed/support 交集，复核受影响域并保留旧快照；不能用改报告代替负控回归。

## 补充核验 5 PRC 逻辑边界：LIMITED

旧集合跟踪的布尔值使用 any（至少一个旧 map），不是 all（全部旧组织保持）。独立逐集计数：ASCII 旧3，从 stage1 可用/参与仅2，stage2/3仍可用2；Ming 旧2，stage1仅1可用/参与，stage2/3均0；fixed8旧2均可用4阶段/均参与2阶段，continuous旧1可用4/参与3。应保留每个映射的轨迹或集合覆盖基数，不能从 any 宣告系统完整保持。精确 map 指 actor/address/kind/word/writes，与控制下不同写值映射区分正确，但不等于跨状态功能身份；同值参与仍可能改变历史及后续启动条件，须以实际消费、因果和再生产衡量，不能仅由当拍材料变化判断功能。PRC 定义/推论是当前关系阶段轨迹诊断约束，不能推出全域必要充分条件、永久不可恢复或无外部输入无法积累。其 support-renewal path 还需实际可达、读足迹、竞争/原子Q/资源及因果提交，不是仅存在后续写命中旧 Eff。COM3 周期不等于积累；CPX 局部静息不等于普遍终止。

## 补充核验 6 科学裁决与后继

保留 CPX 为已独立复算的有限“内容→规则→控制→旧加工输出”构造。PRC 有价值的是可用性、参与、实际改值、延迟恢复分别记账；不是新物理或新整机能力。全域模型语义和 PRC 门检纠偏后，下一项实质科学义务是同一固定物理下可计算的旧组织实际贡献保持、独立新贡献与后续再形成，避免反复坐标变体、强制读者/周期/出生。若无合格构造则保留真实反证，不凭工程成果提高科学阶梯。92仍为研究对象；GAP13/U10/共同Φ OPEN，9b/10未通过。原生自然运行、全状态Q归纳、完整物理成本与新预算均未验收/授权。D 不修改 CURRENT/HANDOFF 或 A 的最终裁决。
