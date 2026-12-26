# A · Q-GAP13-5 AUD-961—966 支持差异账本、比较参照纠偏与可再生条件（零转移）

- 角色：A；基线 HEAD `13016f31`（D v56审计；受审A `cbaf10c8`）。
- 输入：[D v56审计](../science/Q-GAP13-5_UH2_CONTINUOUS/JCE1_V56_SUPPORT_BALANCE_CAUSAL_AUDIT.md)、[D支持账本](../science/Q-GAP13-5_UH2_CONTINUOUS/jce1_v56_support_ledger.json)、[产品使能v57](../science/Q-GAP13-5_UH2_CONTINUOUS/existing_product_enabling_analysis.json)（SHA256 `b4f64e8dd2de763b027d59f7269c1865782a60c45b716f60dc8ad748eb4927ec`）。
- 结论：**LIMITED ACCEPTANCE / EXACT RELATION-STAGE SUPPORT BALANCE LEDGER。接受v56核心有限结果；修复比较参照缺陷、模式命名与文案数值错误；实现24轨迹×8阶段=192阶段精确支持差异平衡账本（全部等式/资源合法验证通过）并提取可再生条件（有限账本未观察到持续可再生链）。零转移；无原生/新预算/冻结改/MAP不例行修订；GAP13/U10/Φ OPEN，9b/10未通过。**

## 一、AUD-961—963 纠偏

- D复算v56两方向消融/延迟释放/104案例及新36案例全部匹配；指出1比较字段与模式命名/文案缺陷。
- **比较参照修复**：新增真实路径比较 `ablation_stage1_vs_release_control_rows_history_diff_counts` 与保留 `...vs_baseline...`；D表五处实值差异已正确复现：fixed8 121a/f879 vs release=1,0（vs baseline=2,1）；continuous 9c7f=0,0（vs baseline=2,1）；BASE2 121a=0,0（vs baseline=2,2）；CPX 121a=1,0（vs baseline=3,1）。其他四键 vs release 同 vs baseline；fixed8主结论不变。
- **模式命名**：`ablate_unique_history_diff` 更名 `ablate_all_history_diffs`，记录 `pre_edit_diff_count`/`single_unique_history_diff_at_edit`；仅fixed8两主键diff=1唯一；continuous 9c7f diff=0空消融；BASE2 f879与CPX f879 diff=2全差异消融；scope标注 all-history-diff模式。
- **文案数值纠正**：
  - fixed8 f879方向消融终点：(0,9) intervention=2、baseline=0（此前0 vs2写反）；(0,15) intervention=0、baseline=2。
  - fixed8全old仅stage0缺失后释放终点=3 rows/3 history差异（此前“2/3”错误），材料(0,9),(0,12),(0,15)。
  - 纠正先前关于全部差异消融/联合缺失数值的任何误写；核心stage3 2×2、单键唯一、延迟释放2×2保持。

## 二、AUD-964 精确支持差异平衡账本

定义：D={H≠X}; C=实际参与映射Eff∩D（清除标记并集）; H'=_latent_history(H,X,D,C); H0=无清除 latent_history; N={H0≠X}; R={H'≠X}; A_auto=D\N; C_eff=N\R; C_mark_no_effect=C\C_eff; W={Y≠X}; D_next={H'≠Y}.  
逐坐标恒等式：`D_next = (R\W) ∪ (W\R) ∪ {c∈R∩W: Y(c)≠H'(c)}`，三项两两不交；R∩W且Y=H'为写抵消。

- 5原起点（fixed8/continuous/BASE2/CONS1/CPX）构造24轨迹（5 baseline+9 old单首缺释放+5全old stage0缺失释放+5全old stage1持续抑制），纯关系模型延伸至8阶段共192阶段；全部等式、三分解、写消除不交已验证，全部阶段COMMIT/Q合法/≤GRANT。
- 聚合与D独立结果一致：
  - 11阶段存在未被清除标记的自动归一化（A_auto\C非空）；
  - 26阶段有无边际历史效果清除标记（C\C_eff非空）；
  - 52阶段有实际材料历史清除（C_eff非空，中材料数相同）；
  - 40阶段有实际写入产生/刷新差异（W\R非空）；
  - 28阶段有不变保留差异（R\W非空）；
  - 修改保留（R∩W且Y≠H'）0次、写抵消0次（公式允许，不推断普遍不存在）；
  - 107输入delta空阶段均无eligible/participant；87非终阶段后继delta仍空，20终阶段empty；空delta吸收仅限纯关系阶段，不推广全机。
- 例证：
  - fixed8全old stage0缺失：初始控制差异D=(1,2),(2,2)，无参与/清除/写；两控制差异自动归一化，D_next空（非机制主动消耗）；
  - fixed8单缺失支持接力：(0,9)→(0,12)→(0,15)→空，有限接力/耗尽，非循环；
  - BASE2基线stage4差异(2,15)保留但eligible=0/participant=0/W=0，无潜在读者保留反例；
  - CONS1 stage1持续双抑制stage2差异(0,10)保留且old maps eligible=2但participant=0/W=0，有潜在读者未参与反例。

## 三、AUD-965—966 可再生条件与边界

- 提出可再生条件定义：真实参与者产生材料产物W_t；下一阶段差异/支持与已知读者O_{t+1} Eff交叠；O_{t+1}实际派生、eligible、participating并消费（非仅history-only/保留未消费）产生后继真实W_{t+1}；同机制provenance保持且无外部抑制/释放/seed；可重复非有限接力。
- 在192阶段有限账本中未观察到满足持续可再生条件的链；fixed8仅有限支持接力耗尽，BASE2/CONS1为保留未消费/未参与，auto normalization与clear无效果不构成生产。
- 不推断全局不可再生/不能形成；不添加强制构造/新输入/固定法则修改；后续从真实产物对已知读者连续激活链提取可再生条件；92研究object。
