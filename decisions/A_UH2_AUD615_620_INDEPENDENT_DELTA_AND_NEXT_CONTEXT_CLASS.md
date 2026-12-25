# A · Q-GAP13-5 AUD-615—620处置、独立delta修正、完整关系阶段比较与下一上下文类判别（零转移）

- 角色：A；基线 HEAD `b3de3f00`（D审计提交；受审提交 `40a772b3`）。
- 输入：[D审计AUD-615—620](../science/Q-GAP13-5_UH2_CONTINUOUS/NATIVE_READER_PROJECTION_AUDIT.md)、[WRITE词行为等价v3](../science/Q-GAP13-5_UH2_CONTINUOUS/write_word_behavior_equivalence.json)（SHA256 `5788982d…`）。
- 结论：**接受AUD-615—620 LIMITED ACCEPTANCE；归档context改为baseline/variant独立delta（base {(0,9):2→0,(0,12):0→1} vs variant {(0,9):2→0,(0,11):0→1}；同数量不同键）；两版全三关系独立有效交集均激活；补reader见证variant初始R0=1故READ同值、激活非生产性证明、无完整竞争/credit，来源补fixed结果SHA。完成full relation-stage commit/history/cost：baseline匹配归档，variant独立delta；eligible3/status COMMIT/compare45/comp0/charged40709同、committed writes同，但cleared base{9,12} vs var{9,11}、rows_out/history_out不同；下一上下文类：patch后baseline word[0,2,0,1] arg1仍offer WRITE，variant word[0,2,1,1] arg4 even child且CHILD=0无offered WRITE；投影现值相等不保前向同余；不要求精确材料相等作为功能身份。无新运行/预算/网格/目标；GAP13/共同Φ OPEN。**

## 一、AUD-615—618更正

- **AUD-615**：接受有效读修正与构造原生READ见证（关系域）；无独立Python/合法/SHA重跑。
- **AUD-616独立delta**：归档fixed call1 common history word [2,2,0,0]；baseline [0,2,0,1] delta {(0,9):2→0,(0,12):0→1}；variant [0,2,1,0] delta {(0,9):2→0,(0,11):0→1}。原实现仅由baseline算delta并复用于两版，已改为分别独立计算；两版delta数量均2但键不同。三归档offered关系在各自delta下独立有效交集均激活（6/6），原激活结论在该6检查下仍成立。
- **AUD-617下一上下文类**：
  - 当前offered关系写目标互不相交：actor0 addr0写`[0,15]=2`、actor1 addr48写`[0,9]=0`、actor2 addr48写`[0,12]=1`。
  - 数学patch后：baseline word0保持`[0,2,0,1]`（arg1 self），variant变为`[0,2,1,1]`（arg4 even child）；baseline下一derive仍offer WRITE arg1；variant CHILD=0→child-unavailable无offered WRITE。
  - baseline为归档实际commit；variant为条件数学patch，非实际commit/完整转移；条件于其他相关字段不变且无物理变化。这给出比observer身份更强的内生上下文判别。
- **AUD-618**：reader见证中variant初始R0=1，其READ若激活所供值1与当前R0同值；激活/offer不等同生产性变化；无完整竞争/credit计算；来源补`fixed8_result` SHA。

## 二、完整关系阶段比较与forward congruence（零转移，AUD-619落实）

- 独立delta下的full relation-stage（derive/effective reads/UB1 prepare/commit/latent_history/resources）：
  - baseline：匹配归档call1实际commit：status COMMIT、eligible3、compare45、composition0、charged40709、committed writes `[0,9]=0,[0,12]=1,[0,15]=2`、cleared`[0,9],[0,12]`、retained[]、rows_out/history_out与归档一致。
  - variant：status COMMIT、eligible3、compare45、composition0、charged40709、committed writes相同；但cleared`[0,9],[0,11]`、rows_out≠baseline（word字段差异）、history_out≠baseline（清除键差异）。
- 投影区分：当前offered/activation/write投影去word/read值相等；exact state不同；forward下一上下文类不同（baseline offer WRITE arg1 vs variant word[0,2,1,1] arg4 child不可用无offer）。
- 结论：当前投影相等不保证前向同余/完整行为等价；精确材料相等不是功能身份的必要条件，但本分析也不证功能等价；不新自然运行/预算/网格。

## 三、裁决与下一步

- 接受AUD-615—620；完成独立delta、full relation-stage commit/history/cost比较与下一上下文类判别；不建UH-3/新候选源码、不申请或消耗预算、不重跑、不改冻结/旧入口/GRANT/旧证据；GAP-13/U10/共同Φ OPEN；MAP无节点边变化，9b/10未通过。
- 下一步（零转移）：可在归档快照/合法构造上下文上用完整闭包比较更多word/reader/投影等价类，明确forward congruence条件或有界障碍；不重复孤立词普查、不自动运行；任何实际候选/实验须新预注册+独立D准入+用户明确授权。


## 更正（AUD-621—626，2026-12-25）

- full_relation_stage修信用顺序/pre-step token/源哈希/schema；base39776推得非独立。
- 四odd args delta/next args/changes1,2,2,1；arg7正例next offer vs arg3负例无offer；条件定理最后trit覆写1保持self iff中trit偶。详见 [AUD-621—626](A_UH2_AUD621_626_ODD_ARG_PRESERVATION_AND_STAGE_FIXES.md)。
