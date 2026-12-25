# A · Q-GAP13-5 AUD-717—722复用归档验证、B全例与epoch测试、七快照比较及结构C（零转移）

- 角色：A；基线 HEAD `7a22602a`（D审计；受审提交 `67cd8595`）。
- 输入：[D可执行依赖结构审计](../science/Q-GAP13-5_UH2_CONTINUOUS/EXECUTABLE_DEPENDENCY_STRUCTURE_AUDIT.md)、[产品使能v16](../science/Q-GAP13-5_UH2_CONTINUOUS/existing_product_enabling_analysis.json)（SHA256 `4fadef53…`）。
- 结论：**接受AUD-717—722 LIMITED ACCEPTANCE；将“held-out”改为复用既有归档验证；记录D719 counts/union匹配；按D720明确B契约（激活排除epoch/compare与history含epoch）并测试epoch-only delta，补齐B四例history/credit/Q；按D721比较七快照A/B并构造超越激活消融的结构C。零机器转移；无新原生调用/预算/网格/候选/冻结修改；不扩展P0；GAP13/U10/共同Φ OPEN，9b/10未通过。**

## 一、AUD-717—719修正

- **717**：前序映射与scope修正保留。
- **718复用归档验证**：改称`reused_archive_validation`：7个调用均来自既有已研究归档，复用现有`relation_stage_model`（pre_rel/history_before），不是盲held-out，也不是独立新统一理论。
- **719匹配**：eligible counts `0/2/1/0/0/3/2`；union write counts `0/1/1/0/0/104/104`；union pair total210；raw committed writes匹配7/7；无拒绝冲突。非独立derive/物理复放。

## 二、AUD-720 B契约、epoch-only与全四例

- **契约明确**：B激活=declared reads∩delta，排除actor E；B compare/history读取集=declared reads+actor E（与compare cost 247/247/246/246一致）。
- **epoch-only delta测试**：delta仅`{(0,0),(1,0),(2,0)}`；A effective eligible=13（所有nonempty关系）；B declared-only=0；B declared+epoch假设=13。证明B无隐藏epoch激活，同时compare含epoch。
- **B全四例**：conditional eligible11/8/8/11；unions `[P0=5,13=1]`/`[]`/`[]`/`[P0=4,12=1]`；requested40911/40911/40910/40910；四例rows legal、credit admitted；history successor与A在baseline与history-normalized两例不同（field13写差异），另两例相同；条件关系阶段非完整转移。

## 三、AUD-721七快照A/B比较、SC修正与结构C

- **七原始快照A/B**：A全匹配归档；B raw committed匹配6/7、history_after匹配5/7、Q/credit7/7；能力损失2例（fixed `S_uh2_table_history_trigger` union+history；widechar unicode history）；compare/requested费用损失分别记录；epoch-only汇总A effective可激活、B declared-only=0。
- **SC修正**：
  - SC-1 declared_support_normalized改为空（baseline declared `{2}`，normalized declared `[]`，effective normalized `{15}`）。
  - SC-2改用移除对立LOAD后冗余同值提供者：移除`(0,0)`或`(0,24)`任一后R0=2均保持；证明matching union pair非因果归因。
  - SC-3区分实际产出与未来复用：continuous actual output无新locus/target；fixed future reuse未观测不是sufficient productivity反例。
  - SC-4/5保持bounded accepted。
- **结构C（超越激活消融，基于实际瓶颈）**：`C_min_value_material_conflict_resolution`：相同A effective读域/非材料冲突blocking，但材料冲突取最小值而非对齐表字。实际continuous target12冲突A表结果2 vs C最小值1；C被归档observed target12=2证伪；token49后继经P0重定向后无target12冲突（token49 successor lookup null）；资源compare cost同A。C为结构替代非当前法，由实际continuous材料冲突瓶颈证明其针对性；不扩展P0、无原生调用。

## 四、裁决与边界

- 接受AUD-717—722；全部零机器转移/只读归档/纯函数；未新建候选或UH-3、未改冻结/旧入口/GRANT/旧证据、未申请或消耗预算、未运行原生调用/自动网格；MAP无节点或边变化；GAP-13/U10/共同Φ OPEN；9b/10未通过。
- 下一步（零转移）：可在复用归档验证与A/B/C结构比较上继续细化可证伪预测或检验结构C在更多既有冲突快照的失败/边界，但不扩展P0、不预装依赖评估器、不拼接外部历史；任何新候选/实验须新预注册+独立D准入+用户明确授权。


## 后续更正（AUD-723—728，2026-12-25）

- B费用/节省与history细节记录；epoch测试修正：B移除隐式E但保留显式epoch读（七快照B0/2/2/2/0/1/1 total8；A直接计算13，D报10）；后继A13/B2/B+E13；C仅否定连续target12 exact inheritance非普遍 viability且显式费用公式；ABC负控关闭；候选CAND-CTX-CAP-1显式law及7+4零转移回归与A一致、当前maps未区分、未准入。详见 [AUD-723—728](A_UH2_AUD723_728_EPOCH_FIX_C_SCOPE_AND_CANDIDATE.md)。
