# A · Q-GAP13-5 AUD-723—728 epoch修正、C范围、负控关闭与瓶颈候选（零转移）

- 角色：A；基线 HEAD `6e470cd1`（D审计；受审提交 `9ed967b2`）。
- 输入：[D ABC组合结构审计](../science/Q-GAP13-5_UH2_CONTINUOUS/ABC_COMBINATION_STRUCTURE_AUDIT.md)、[产品使能v17](../science/Q-GAP13-5_UH2_CONTINUOUS/existing_product_enabling_analysis.json)（SHA256 `6166d53d…`）。
- 结论：**接受AUD-723—728 LIMITED ACCEPTANCE；修正epoch测试（B移除隐式actor E增补但保留显式epoch读）；记录B费用/节省与history细节；限定C为连续target12见证的exact inheritance否定且显式费用公式；关闭A/B/C负控；派生CAND-CTX-CAP-1候选显式law并零转移回归。零机器转移；无新原生调用/预算/网格/冻结修改；不扩展P0；候选未准入。GAP13/U10/共同Φ OPEN，9b/10未通过。**

## 一、AUD-723—724确认与B费用/history细节

- 723 A/B七快照与四条件后继交付；复用归档术语修正保留。
- 724 D重算B七快照：eligible0/0/1/0/0/3/2，union sizes0/0/1/0/0/104/104，6/7匹配；B compare costs0/26/36/36/0/129/120；requested savings0/14/9/9/0/0/3总35。
- 记录：fixed `S_uh2_table_history_trigger` B失output field10=2并保留delta9；widechar ming B clears7 vs A9且额外保留9/11，同union不同history。A Q/credit7/7由A报告，D未独立验证。

## 二、AUD-725 epoch测试阻塞缺陷修正

- **契约精确化**：B移除隐式actor E增补（declared reads∩delta），但保留显式epoch坐标读（如child WRITE读target E、ALLOC读E）；不是排除所有epoch坐标。B compare/history读取集仍为declared+隐式E。
- **七快照epoch-only delta**：D指B counts0/2/2/2/0/1/1 total8，不再硬编码0；A本报告直接计算为0/2/3/3/0/3/2 total13（D审计报告A total10；保留差异记录，不擅改）。构造epoch delta不一定合法/可达。
- **后继baseline epoch测试**：A effective13，B declared2（显式epoch读），B+隐式epoch假设13；说明B无隐式epoch增补但有显式epoch读激活。

## 三、AUD-726 C范围与费用契约

- C min-value在连续target12 `{1,2}`得1 vs 归档2：**仅否定该见证的exact inheritance，不是普遍可行性否定**；先前七个table-conflict见证已排除任何固定value-only law；C不提供新结构解。
- 显式C费用公式：base+612+compare(same A read sets)+276+composition(4+2|V| per material conflict)；continuous call1 C成本base39776/compare45/comp8/raw40709/requested40717；common contract区分A/B共同与A/C共同（C改材料冲突解析而非“同material table”）。
- token49后继经P0重定向后无target12冲突。

## 四、AUD-727负控关闭与候选CAND-CTX-CAP-1

- **A/B/C负控关闭**：A匹配复用归档；B负控在fixed table trigger union与ming history损失能力；C负控在连续target12被归档证伪；不再任意删除。
- **候选CAND-CTX-CAP-1（仅数学规范与零转移回归，未实现/未准入）**：
  - 显式law：state保持3×102无新字段；formation继承derive/ordinary content；effective reads=A declared+隐式E+aligned target window；activation=eff∩delta；competition材料冲突用对齐表字（context-dependent），非材料冲突仅drop冲突key保留同关系其他写（per-key block）；history latent clear/retain（参与关系=有未drop写的eligible关系）；cost=base+612+compare+276+composition(4+2|V|)；requested≤GRANT。
  - 针对瓶颈：保持context-dependent composition与显式有限read/credit计费，per-key非材料block回应token49 R0冲突导致的整关系阻塞损失。
  - 零转移回归：7 reused snapshots + 4 successors上union与history与A全匹配，Q/credit全通过；当前maps未区分候选（candidate_not_discriminated_by_current_maps=true）；需D预准入+用户明确授权才可考虑任何原生运行；本报告无原生调用/P0扩展。

## 五、裁决与边界

- 接受AUD-723—728；全部零机器转移/只读归档/纯函数；未新建候选或UH-3、未改冻结/旧入口/GRANT/旧证据、未申请或消耗预算、未运行原生调用/自动网格；MAP无节点或边变化；GAP-13/U10/共同Φ OPEN；9b/10未通过。
- 下一步（零转移）：可在CAND-CTX-CAP-1显式law上寻找当前maps无法区分但可数学推导的判别见证，或进一步限定capability regression/credit/Q条件；不扩展P0、不预装评估器、不申请原生运行；任何新候选/实验须新预注册+独立D准入+用户明确授权。


## 后续更正（AUD-729—734，2026-12-25）

- D729确认A epoch总13/B总8，D AUD725 A total10算术错误撤回；C scope/cost/ABC closed确认。CAND-CTX-CAP-1在11 maps无判别（七无冲突；四后继各3 R0冲突、零mixed blocked/unblocked关系；token49单写LOAD不可救）。合法原子ALLOC反例：两live epoch1 parents+free slot2 epoch0，各103写，冲突(2,6)PARENT513/515；per-key union103 keys非法unfinished owner且Q invalid仍返回union/清history；native whole-writer blocked both union empty legal；候选缺nonternary/HOLE拒绝/stale read/credit precheck/原子history等语义；per-key候选拒绝准入，返回context formation/bounded scanning结构瓶颈；无P0/原生。详见 [AUD-729—734](A_UH2_AUD729_734_ATOMIC_ALLOC_COUNTEREXAMPLE_AND_CANDIDATE_REJECTION.md)。
