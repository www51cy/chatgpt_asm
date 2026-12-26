# D · AUD-955—960 | JCE-1 v55 历史窗口激活因果审计

受审 HEAD `992ae9d5eebd9f3151b264592845c05a3eaf72bd`，A 基于 D `1104ddce`。
**LIMITED ACCEPTANCE / BIDIRECTIONAL HISTORY-WINDOW ACTIVATION AND FINITE RECOVERY WINDOW**。接受 v55 继承 v54 反例、释放恢复/get 分解与语义限定。独立新增 fixed8 两方向历史差异必要性实验和延迟释放反例：相互激活来自冻结 effective-read 对齐四格窗口与历史差异的交集，而非对另一映射产物的直接 get；保持当前材料/派生映射完全等同，仅消除唯一跨映射历史差异即阻断恢复。首次与第一个补偿阶段均错过，之后释放也不恢复。未建立生产性重复贡献或自然组合机制形成。

## AUD-955 原件和确定性
- 相对 D 基线仅6文件变化（分析源码、结果、manifest、CURRENT、HANDOFF、A裁决），冻结物理、原件未改。
- 源码 SHA256 `2744cc8181d3056fb3b83bda7a8fb47fecdf1ba6e299289d402b5122a81e30ab`、Git blob `16f28893209be4b231032bd92c6d422ffe0831a5` 与远端一致。
- PYTHONHASHSEED=17 与314 两次完整复算，原样 JSON SHA256 均 `31740f0a050d6aca46d9ec8cc9764c20e997bd571e0f995cbe7daebe51e483c8`、Git blob `e2dfe52bc12eb9b69c474f461d4a6c30660369a6` 与远端匹配。16/16 已绑定的输入/实现依赖哈希一致。
- 完整分析及独立程序保护未观察到原生整机转移入口；独立程序亦禁止 INPUT/AGE/GATE。无原生运行/预算消耗。

## AUD-956 JCE-1 v55 独立核验
- 不调用 A relation_stage_model/compose_subset，用冻结 derive、_effective_reads、native composition、latent history 重建5条起点、20基线阶段。
- 19 初始映射抑制×4=76、9后续旧映射抑制×4=36完整阶段记录（新增 target derived/participating、actual get/old_only 字段全部逐项对照）；26集合抑制×4=104阶段重算、汇总及最小集合精确匹配；9旧映射首次缺失释放与5全旧释放×4=56阶段重算、汇总精确匹配。合计68案例、272阶段，不将集合中的重复单键计独立实验；全部 COMMIT/Q/GRANT。
- 复现 fixed8 两个单缺失 stage3完整追平、双缺失不追平；continuous/BASE2 单缺失不恢复；CPX全旧不追平，CONS1全旧仅stage0缺失释放返回全等。
- CONS1从stage1持续双抑制 H(0,10) history-only 例外正确保留；A 已修正过去的集合全等概括。仍提醒 A 裁决第四节“所有5轨迹后续区间零差异”仅适用于**逐映射**，不能推广到集合。
- 9 actual-new 键中4个已在 stage0派生复现；old/new 仅相对参与映射的集合分类，非形成证书。强语义门槛写入 scope，current recurrent 全负正确。

## AUD-957 新实验：两方向历史窗口必要性
- 固定既有 fixed8 起点、token、法则。分别仅抑制 actor2 或 actor1 的首次 stage0 参与，保留另一映射真实产物；在 stage1 恢复边界，冻结 derive 和 delta 给出被抑制映射的**唯一**支持：

| 首次缺席目标 | 另一映射实际产物 | H→X 差异 | 支持类别 |
|---|---|---|---|
| actor2 WRITE48 (121a…) | actor1 (0,9) | 2→0 | Eff 额外四格窗口；非 get、非 old_only |
| actor1 WRITE48 (f879…) | actor2 (0,12) | 0→1 | Eff 额外四格窗口；非 get、非 old_only |

- 两方向均实施 **H-only** 消融：仅在恢复边界以当前 X 值覆盖上述唯一 H 差异（H、X 均 Q合法），不改变任何 X 材料/控制、token、tick 或派生映射。不执行物理相位；此为数学反事实，并非机器自由演化或允许的原始自然历史。
- 两个目标映射均从 eligible/participating 变为不 eligible，而精确映射和全部 derived offers 完全相等；整个关系输入 delta 现为空。保持原 H 的释放对照与已等值缺失目标位置的 sham 覆盖均保持补偿（stage3完整等同基线）；消融后两方向至 stage3均保持2 rows/2 history 差异：未补做的目标 (0,12) 或(0,9)，以及 downstream (0,15) 仍为0（基线2）。反事实证明跨历史差异对该次条件激活及共同下游恢复必要。因整个 delta 清空，不能仅归因于唯一目标的清除或此路径是唯一生产路线；另见路径特定抑制。
- 直接科学身份：两个目标位于 parent 对齐四格窗口 (0,9..12)，固定 Eff 法则使每个材料写目标的整窗口作为激活依赖。因此互相支援是“实际材料写入→历史差异→固定窗口激活→另一写入”，**不是产物数值直接作为另一个映射的 get 输入**，更不是自主形成一个新的读取机制。当前状态保留该材料值而擦除历史差异，恢复失败，证明仅有材料共存不足以解释该组织作用。

## AUD-958 新实验：补偿激活具有时间窗口
- 仅 stage0 缺席，stage1释放：两个单缺失均参与 stage1/2、stage3追平（已有证据）。
- 分别对该同一目标仅抑制 stage0 和 stage1，stage2完全释放（不修改 H、X）：stage1仍有另一映射留下的支持，stage2时 delta 已空，两映射都不再 eligible，在 stage3 均留下2 rows/2 history 差异，目标与 (0,15) 未恢复。两方向结果与 H-only 消融终点一致。负控：仅抑制基线 stage1 的同一目标，四阶段全部 rows/history 相等。
- 这是实际计算的有限“一次补偿机会”及支持耗散反例：错过首次作用和紧随的补偿机会，即使机制可派生，也不能保证后来重新参与。不是所有环境中永久失活；不构造新输入以强制恢复。

## AUD-959 真实读者口径仍需保持区分
- v55 对 get vs old_only 的分解可复现；但统计用的是 rows_diff ∪ history_diff。derive 中的 get 读 X，不直接读 H，存在坐标交叠却实际读值相同的情况。独立分离初始19映射干预的实际 get overlap：2个映射案例存在 H-only 同值 get（CPX 121a 抑制后 stage2 下一读者 (2,48) 读(0,12) baseline=intervention=2；CPX b090 抑制后 stage1 下一读者(2,0) 读(2,10) baseline=intervention=0）。这不是读取了变化的当前值，历史变化可以另通过激活条件起作用。建议输出 current-value difference 与 history-only overlap 两栏。
- 现有 actual-get 边界文字已正确限定非因果证明；本轮不推翻该统计。建议未来将 `recovery_stage_after_release` 仅用于实际 release，因为目前持续抑制调用也计算此字段；本域释放汇总正确，不视为当前证据阻断。
- 不得把 fixed8 的窗口支援称为机器内生形成的新规则：这是冻结元法则可在既有材料/历史条件下实现的一类组合作用证据。下一步从有效支持生产、支持消费与保持三个条件建立组合数学；要求能有后继独立产出，不以回归补偿代替重复能力。

## AUD-960 裁决与资产
- 接受 v55 有限反例与回归，新增2个历史窗口边消融、sham、2方向延期释放及后续单缺失负控。所有新增计算为纯关系阶段数学反事实，Q/GRANT 合法；无自然运行授权、无新格/冻结规则修改、无原始证据变动。GAP13/U10/共同 Φ OPEN；Stage9b/10未通过。
- 独立程序 `verify_jce1_v55_independent.py` SHA256 `d246eb7ec6a5de52ec372d3876771a3cc3247000cabb9857c74c24585256a81c`；独立结果 `jce1_v55_independent_result.json` SHA256 `139aa7fb507b76dbfbaaddccb8a87fd534cae393d44be8f8e20857bc5970f891`。
