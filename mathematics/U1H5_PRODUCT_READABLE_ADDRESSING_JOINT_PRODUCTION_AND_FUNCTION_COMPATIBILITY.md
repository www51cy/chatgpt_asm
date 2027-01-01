# U1H5 产物材料真实读取、后继生产效应与共享资源兼容：预注册固定输入有界分析

- 角色：B形式/结构 + C/Codex源码/独立候选/固定输入有界工程计算
- 预注册提交：`15a80e83c4f24d8882c27ea2ffd4562640763719`（先于任何U1H5机器转移；契约SHA `c1fabc01…`、候选 `b54e7ff5…`、runner `3bd737d8…`）
- 固定运行结果：`u1h5_result.json`（SHA `47e26948…`），18完整事件 `u1h5_events.jsonl.gz`（SHA `8c001ce9…`）；固定2起点×3臂×3拍，未重跑/扩展/改契约。
- 边界：仅固定G1合法起点工程证据；无自然原始开局/自然/Stage9/10；冻结U1-R/旧证据/A文件未改；新增第二轮成本为抽象附加，不是完整物理成本精化。

## 1. 问题与独立候选 `U1-R-RT-1`

U1H4 D审计确认：WPC-1中同一R0值分别写材料与P0，材料本身未被后继读取；356拍旧READ/LOAD因冲突被拒，旧功能未保持；control0零增量仍改变竞争拓扑（296拒绝五条）。U1H5须使**实际产物材料被后继合法关系真实读取**并改变后继加工/生产后果，同时旧有效关系保持/联合接受。

独立候选 `U1-R-RT-1`（`candidate/candidate_rt1.py`，只读冻结 `u1r`）唯一组合规则：
1. 第一轮与冻结G1完全相同：物理准备→pre_rel X→frozen offered→历史delta激活→eligible→原子冲突/Q，得 A1/rows1/status1/cost1。旧accepted优先固定。
2. 若第一轮COMMIT且改变材料字段 `W_t={(j,k):9<=k<101, rows1[j][k]!=X[j][k]}`，构造第二轮读视图：actual `R_read=rows1`；withheld 仅将 `W_t` 字段恢复为 `X` 值（保留第一轮非材料/材料最终写状态于基态，只撤回第二轮产物材料可见性）。
3. 在原active槽/windows上用冻结 `derive(R_read)` 得第二轮offered；跳过与A1同 `(actor,address)`；候选r2须 `writes`非空且至少一个材料read（9<=k<101）在 `R_read` 与X不同（实际读取产物材料）。
4. 与A1写值冲突的r2拒绝（旧优先）；新候选彼此同字段异值按whole-writer冲突拒绝；通过新候选与A1并集写 `result=patch(X,union)`；若 `legal` 失败则拒绝全部新候选保留A1结果。最终accepted=A1∪accepted2；旧A1始终保留。
5. 成本：`cost1`同冻结；`rt_extra_cost=sum(1+len(r.reads) for r in S2_offered)`；总cost=cost1+extra；超GRANT报错；event显式记录`rt_extra_cost/rt_status/rt_second_pass_details`。

## 2. 预注册判据与固定矩阵

固定起点2个G1合法记录（image+cursor/tape）：idx257（tick2242 compat seg38081 cursor2 rem6）、idx288（tick4449 compat seg75617 cursor1 rem7）；三臂：baseline_current、candidate_readthrough_actual、candidate_readthrough_material_withheld；各3拍，总18转移。判据：
- baseline 3拍与G1归档idx+1..idx+3字段逐项一致；pins/schema/legal/ledger完整；
- C1 actual第二轮accepted含真实材料读取字段(X→产物不同)；C2同拍actual vs withheld产生可区分accepted/write/material/firstfill/seal/state后果；C3每拍actual第一轮accepted=baseline当拍accepted且final accepted包含第一轮；C4 withheld保留baseline rows/accepted且第二轮accepted为空、材料读差异0；C5读取拍之后预注册窗内存在实际accepted非空写入。

## 3. 固定结果与独立科学判读

预注册runner固定输出：`status=U1H5_PREREGISTERED_PRODUCT_READABLE_CHAIN_POSITIVE`；baseline identity 2×3=6/6与归档一致；pins通过；18/18事件；positive opening=[288]，opening257 `pre_registered_positive_chain=False`。但独立静态检验（`test_u1h5.py`）揭示：

### 3.1 Opening257（真实产物材料读取与后继状态后果；字面C3失败）
- tick2244第一步A1：既有的READ@48/64/72/76、LOAD@84（写R0=0）与WRITE@56/80写child `[1,9]`2→0（旧生产，与baseline/withheld同值）；W_t={(1,9)}。
- 第二轮实际：SEAL@88 在 `R_read=rows1` 上读取材料 `(1,9)=0`（diff read `(1,9):2→0`），真实满足候选；accepted2 SEAL写 `[1,1]=2`(S)、`[1,101]=2244`(BORN)，无冲突；最终accepted含A1+SEAL；actual后态child S2/BORN2244，seal `[1]`；cost20804 vs baseline20612（extra192）。
- Withheld：同起点/输入/A1，只在第二轮读视图把 `(1,9)` 恢复为2；无diffmaterial read，无accepted2；最终rows/accepted与baseline逐拍相同；C4成立。
- C2成立：actual vs withheld在tick2244状态差异 `[1,1]:1→2, [1,101]:0→2244`，seal不同，accepted不同（7 vs8? actual8, withheld7）。
- tick2245 continuation：actual child live，第一轮accepted13（act0原READ/WRITE/LOAD 7条 + child act1 READ/LOAD/NEXT0 5条等），relation_changes `[0,4]0→2,[1,2]0→1`；withheld/baseline仍child pending，baseline expected SEAL@88与act0 7条；旧act0 READ/WRITE/LOAD全部保留，SEAL功能已于2244第二轮执行（因此2245不重复SEAL）；无冲突拒绝旧关系。
- C3字面失败仅出现在step2：预注册要求每拍第一轮accepted集合等于baseline when same state? baseline step2 state未seal，actual state因2244已seal而不同；actual first_pass accepted 13 vs baseline8。step0/1均C3成立；withheld全程C3/C4等于baseline。故按字面预注册合取，opening257不判正；但从语义上它含有**真实产物材料读取→后继SEAL状态/时机效应→后继child参与生产→旧actor0生产继续/无冲突拒绝**的局部因果链；C3谓词未考虑合法状态提前分歧后的continuation（该缺陷由预注册写出，本轮不改/不重跑）。

### 3.2 Opening288（预注册positive标签但无有效生产后果）
- tick4450第一步A1：actor0 WRITE@52/56写child `[2,9]=0`；actor1 WRITE@56写自身 `[1,27]=2`；旧生产同baseline/withheld；W_t包含 `(1,27)`与`(2,9)`。
- 第二轮actual：READ@64/68/72读取 `[1,27]=2`（diff read `(1,27):0→2`），writes `[1,4]=2`(R0)；三条均接受；与A1无冲突；cost29406 vs baseline29265（extra141）。
- 但 baseline/withheld在tick4450第一步后 R0已经为2（`[0,2,0]`），三条READ写R0=2为**同值写**：actual vs withheld在3拍中所有 `after` digest相同、state_diffs为空、firstfill/seal/relation_changes相同；仅step0 accepted列表多三条READs（accepted_equal=False），step1/2 accepted也相同。故C2中“accepted差异”是**无状态/材料/生产后果的同值接受**，不满足“后继有效生产后果”；预注册runner仅检查accepted_equal即判positive是判据实现过宽。
- 因此固定runner `positive opening288`不可作为U1H5实质生产阳性；独立静态interpretation必须记录该弱点，待D/A裁决。

## 4. 形式结论与边界

- 固定18事件真实证明：
  1. 在固定G1合法起点idx257，RT-1第二轮SEAL确实读取第一轮写入的材料 `(1,9)=0`，并对后继状态/时机产生真实新生产后果（更早seal child，未冲突拒绝旧第一轮关系）；withheld材料反事实退回baseline rows/accepted；fix continuation旧actor0生产继续+child新关系。
  2. 但在预注册字面C3下opening257不判阳性；预注册正标签opening288仅同值accept无状态后果。故本轮**未能按严格预注册合取得到无争议的“材料真实读取→后继有效生产后果＋旧功能保持”闭环**；同时得到更真实的局部材料读取因果与判据结构反例（C2须排除同值accept，C3须基于同状态/因果分账而非跨状态全等）。
- 候选用显式附加成本；未精化真实物理成本；不改冻结U1-R/旧证据；无自然/Stage。
- 可证伪预测：
  1. 若撤回 `(1,9)` 产物材料于第二轮读视图（withheld），idx257 tick2244 SEAL应消失且后续保持baseline pending/2245seal；已实测匹配。
  2. 若idx257第二轮实际SEAL读值不是0（如2），则不会满足diff_reads/SEAL不提前seal；预测状态回到baseline。
  3. 若要求C2有效生产后果，必须要求非P0/R0或状态/材料/首填/后继accepted生产差异；opening288在全部这些量上与withheld相同，应判C2失败，预测其不能作为实质阳性。
  4. 若在状态提前分歧后要求旧功能保持，应按同拍旧关系子集/冲突拒绝记录/旧功能实际执行账本，而非强制全集与baseline相同；idx257旧actor0 READ/WRITE/LOAD仍在，SEAL在提前拍执行。
  5. 若未来在idx257延长拍数/其他固定起点预注册，可预测child live后更多新关系/生产，但须新预注册/授权，不能由本3拍窗外推Stage或长期积累。

## 5. 结论

U1H5预注册固定18转移真实新增了**同一轮内实际产物材料被后继SEAL读取并改变后继状态时机**的局部因果证据（opening257，C1/C2/C4/C5成立、withheld材料反事实匹配），且无冲突拒绝旧第一轮关系、后继child参与。但固定runner的正标签来自opening288的同值accept伪阳性，而opening257因字面C3（跨提前分歧状态的逐拍baseline全等）未判positive。故科学上应报告**真实局部材料读取因果存在，但严格预注册C1–C5闭环未成立/判据需纠正**，不称完整联合功能保持或Stage；待D独立审计与A裁决。全部结果/ledger/预注册提交/实现细节可独立复算，本轮不重跑/不扩窗/不改契约。
