# A · Q-GAP13-5 AUD-955—960 历史窗口激活、延迟释放与支持三条件组合（零转移）

- 角色：A；基线 HEAD `3a551e96`（D v55 audit；受审 `992ae9d5`）。
- 输入：[D v55审计](../science/Q-GAP13-5_UH2_CONTINUOUS/JCE1_V55_HISTORY_WINDOW_CAUSAL_AUDIT.md)、[产品使能v56](../science/Q-GAP13-5_UH2_CONTINUOUS/existing_product_enabling_analysis.json)（SHA256 `69727d4d66c658a2736f70e021a2c0445e38727c3bc62a16bcea913b89e4f56c`）。
- 结论：**LIMITED ACCEPTANCE / FINITE HISTORY-WINDOW ACTIVATION AND SUPPORT-TRIPLE COMPOSITION。接受v55回归；修正范围：后续区间零旧贡献仅逐映射，不推广集合（CONS1持续双抑制为history-only集合例外）。新增两方向H-only消融（fixed8唯一H-X差异(0,9)或(0,12)，sham/release stage3追平，消融后X/derived maps相同、delta空、target不eligible/不参与、终点2 rows/2 history差异，目标与(0,15)停留0）；延迟释放stage0&1抑制（delta counts2/1/0/0，stage2释放仍2×2差异）；stage1-only负控全5 states所有键4阶段相等。拆分actual get current-value diff vs history-only同值overlap（CPX 121a stage2 (0,12)与b090 stage1 (2,10)示例）；recovery stage只在once释放定义。记录有效支持生产/消费/保持三条件组合及有限蕴含，非全局定理；recurrent productive仍全负。零转移；无原生/新预算/冻结改/MAP不例行修订；GAP13/U10/Φ OPEN，9b/10未通过。**

## 一、AUD-955—956 确定性与范围

- 两次重跑JSON同SHA `69727d4d66c658a2736f70e021a2c0445e38727c3bc62a16bcea913b89e4f56c`（PYTHONHASHSEED独立同Hash）；旧v55快照保留git。
- 撤回“所有5轨迹后续区间零差异”的集合泛化：该结论只对逐映射old抑制成立；集合层CONS1持续双抑制产生history-only H(0,10)差异（rows相等）；fixed8全old stage0释放保留2/3差异。Machine summary separates per-map and set-level.

## 二、AUD-957 两方向历史窗口必要性

fixed8每old键首缺后stage1释放边界：
- 121a(actor2)缺席：actor1写(0,9)2→0；唯一H-X差异(0,9)（H2 vs X0）。
- f879(actor1)缺席：actor2写(0,12)0→1；唯一H-X差异(0,12)（H0 vs X1）。
- H-only消融：仅在该边界将唯一H差异坐标以X值覆盖（X/材料/控制/token/tick不改；H编辑Q合法），sham在H==X坐标覆盖（无变化），release保留原H。
  - release与sham stage3完整rows/history追平baseline；消融后stage3仍有2 rows/2 history差异：目标(0,12)/(0,9)及downstream(0,15)值0 vs baseline1/2（121a方向）；或目标(0,9)0 vs2及(0,15)0 vs2（f879方向）。
  - 消融stage1两目标exact map仍可派生，全部derived map keys digest与release一致，但有效delta为空、target不eligible也不参与；sham/release target stage1参与并追平。
- 机制身份：Eff额外四格窗口(0,9..12)∩历史差异激活，不是直接get产物值、不是old_only读取；X保留材料但H差异消失即恢复失败，材料共存不足。因delta整体清空不能仅归因唯一目标清除；路径特定抑制另证。

## 三、AUD-958 补偿时间窗口

- fixed8抑制stage0&1后stage2释放（不改H/X）：delta count stages0-3=2,1,0,0；stage1仍受另一映射支持但被抑制；stage2/3目标不再eligible/参与；终点2 rows/2 history差异同H-only消融；两方向一致。
- 负控：仅stage1抑制目标（stage0正常）→全5 states所有old键4阶段rows/history与baseline完全相等（`negative_control_suppress_stage1_only_all_equal_states`含5 states）。
- 结论：存在有限“一次补偿机会”；错过首作与紧邻补偿后，即使map可派生也不保证后再参与；不推广永久失活或强制输入。

## 四、AUD-959 真实get与current/history-only区分

- 新增统计：`consumer_actual_get_current_value_diff_coords`（actual get坐标且rows/current value不同）与`consumer_actual_get_history_only_overlap_coords`（actual get坐标但只有history差异、当前X值相同）；同理old_only拆分。
- CPX例子复现：old 121a抑制后stage2 actor2addr48读取(0,12)为history-only同值overlap；new b090抑制后stage1 actor2addr0读取(2,10)为history-only同值（baseline=intervention=0），另有current-value diff坐标来自(2,4)/auto old-target区分。actual get仅候选路径，非独立输出因果证书。
- `recovery_stage_after_release`仅`once=True`实际释放时计算，持续抑制调用返回None；语义明确。

## 五、AUD-960 支持三条件组合与边界

- 局部定义：delta_t={c:H_t≠X_t}；derived availability D(X_t)；effective support production Eff(O)∩delta_t≠∅；support consumption需participation（eligible+Q+credit）并区分actual-get current diff/history-window overlap/old_only/realized material output；retention/renewal需后续t'再次Eff∩delta≠∅。
- 有限蕴含（非global theorem）：
  1. derived alone不推出参与/输出；
  2. participation需support+Q/credit；直接get当前产物既不必要也不充分于history-window激活；
  3. history-only差异无current row change/后续实际消费不构成productive output；
  4. 后续独立产出需后续stage的support production/retention；fixed8单缺失可由另一map补偿，但联合缺失/错过补偿期使delta空从而失活；
  5. fixed8 H-only消融显示该窗口support必要；不证明全局唯一路径或一般机制。
- 观测向量覆盖fixed8单缺失补偿、联合stage0缺失失败、延迟释放错窗、H-only消融、continuous/BASE2无再参与、CPX初作/无recurrent、CONS1集合history-only。
- 所有实验均为纯关系阶段数学反事实；Q/GRANT合法；无新构造格/强制输入/自然运行；冻结物理/旧证据不改；MAP保持v0.6 DRAFT；GAP13/U10/Φ OPEN，9b/10未通过。
