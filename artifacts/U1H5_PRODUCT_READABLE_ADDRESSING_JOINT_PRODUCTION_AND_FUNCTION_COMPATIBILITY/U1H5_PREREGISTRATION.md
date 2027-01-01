# U1H5 预注册（执行前单独提交）

- 任务：`U1H5_PRODUCT_READABLE_ADDRESSING_JOINT_PRODUCTION_AND_FUNCTION_COMPATIBILITY`
- 角色：B形式/结构分析 + C/Codex 源码/独立候选/固定输入有界工程计算
- 输入基线：`main` `cc094d0d1adb243198973c208f9d5f9906b1dd7a`（A U1H5 开启 `a4bdbff5b1c30c8f7933eef4627d4de44fe43f5a`/绑定 `cc094d0d...`）
- **本预注册文件与候选/runner 先于任何 U1H5 机器转移提交；执行结果/ledger/报告在后续提交归档。** 执行后不得改本契约/候选/runner/判据，不得重跑、扩窗、调参或隐藏尝试；任何错误/负结果按原样记录并停回 A。

## 1. 固定输入与 pins（执行前 fail-closed）

- 固定 G1 归档：`artifacts/U1_R_G1/world.jsonl.gz` SHA256 `4b938e583df5334783964badc241ccb0b234dada79842f7012c4936964fab04c`（320条固定记录；只读）。
- 固定冻结 U1-R 源码 SHA256：
  - `state.py` `aa20dec2b941997ad3fd67b4aa14b88fe9a32c3e08f2a459c3900dd8a221e1c9`
  - `relations.py` `431f3f6e51f93496fbaab65633b286a5345ba695ee580feb408c70097df24eeb`
  - `transition.py` `fde052e5802c4b6ae91d1b385fe8557b4ab693182412fafac5348d9cd0f28a05`
  - `physics.py` `2814b5ae1523ec64feb053beef6c67d6b6bf9040f8ecdeda04dab9e5d999c1ca`
  - `resources.py` `64ea91b41d8c6b044f673a1301c47c1e373817f52363d9bd6e211f550929ce59`
  - `observe.py` `ff3adbdb87454ca6c39cc388e3f7b37060b46d4fd0b736d73531a17118d377f4`
  - `__init__.py` `c359377aab7371acfc99ce37dd5cdca28d90ddfbf7d38600a543c7679633b686`
- 预注册代码 pin：
  - `candidate/candidate_rt1.py` SHA256 `b54e7ff567aeacd0f281b74b724adae04da55f754d85668df8e8f81bf0c0609f`
  - `u1h5_runner.py` SHA256 `3bd737d82050aef9b5cb699acdaf1acea0c3a7228d58fa1deafd48af35a4d4ea`
- runner 在任何 transition 前验证以上 pins/起点合法性/tape 剩余长度，不匹配即退出，不做任何机器转移。

## 2. 固定起点、臂与预算

- 固定起点（均从 G1归档记录 `image` 恢复完整合法 HistoryWorld，外部输入只用该记录既有固定 tape 剩余 token；不改 rows/tape、不新合成）：
  1. **idx257**：tick2242，profile compat，segment `000000038081-000000038352`，cursor2，tape长度8（剩余6）。
  2. **idx288**：tick4449，profile compat，segment `000000075617-000000075888`，cursor1，tape长度8（剩余7）。
- 三臂，每起点每臂固定3步，共 **2×3×3=18** 次工程转移，一次运行全部归档，不搜索/不延长/不重试：
  1. `baseline_current`：冻结当前 `u1r.step`（G1原律）。
  2. `candidate_readthrough_actual`：独立候选 `U1-R-RT-1` 实际模式。
  3. `candidate_readthrough_material_withheld`：同一候选、同起点/输入/第一/旧关系，仅将第一拍第一轮 accepted WRITE 改变的材料字段在第二读视图中恢复为 pre_rel X，撤回真实产物材料的可见性（匹配材料反事实；不是令任何公式增量=0）。

## 3. 独立候选 `U1-R-RT-1` 唯一组合规则（执行前固定）

1. **第一轮**与冻结 G1 完全相同：物理 INPUT/AGE/GATE → pre_rel X → frozen derive offered → 历史 delta 与 reads/actorE 激活判定 → eligible → `_compose_derived` 原子冲突/Q → accepted1/rows1/status1 与 cost1（同冻结成本规则）。
2. **第二轮（仅当 status1=COMMIT 且第一轮 accepted 写入改变了至少一个材料字段 W_t = {(j,k): M<=k<BORN, rows1[j][k]!=X[j][k]}）**：
   - 实际模式读视图 `R_read=rows1`；withheld 模式仅把 W_t 材料字段改回 X 得 `R_read`（保留第一轮其他寄存器/状态/非材料写；最终基态仍保留第一轮全部真实写入 rows1）。
   - 用冻结 `rel.derive(R_read, j,k,t,occ,active)` 在原 active 槽/原 profile windows 上重新派生第二轮 offered `S2`；
   - 跳过与第一轮 accepted 同 `(actor,address)` 的关系（旧关系优先固定，不替换）；
   - 第二轮候选关系 r2 须满足：`r2.writes` 非空，且其 reads 中至少一个材料字段 `(j,k)`（M<=k<BORN）在 `R_read` 的值与 X 不同（即真实读取了第一轮产物材料）；记录 `diff_material_reads`（字段、X 值、读视图值）；
   - 与第一轮旧关系写入值冲突的 r2 拒绝（旧关系优先）；新关系彼此同字段异值冲突按冻结 whole-writer 冲突规则拒绝所有新 writer；通过者与第一轮 accepted 取并集写 `result=patch(X,union)`；若 `legal(result,t)` 失败则拒绝全部新关系保留第一轮结果；
   - 最终 accepted = 第一轮 accepted ∪ 第二轮 accepted（按 actor/address 排序）；旧第一轮关系始终保留。
3. **成本**：第一轮 cost1 同冻结；第二轮显式附加 `rt_extra_cost = sum(1+len(r.reads) for r in S2_offered)`；总 cost=cost1+rt_extra_cost；超出 GRANT 则报错/记录，不静默免费。信用按总 cost 扣减；更细机器成本未证明，明确列为抽象工程成本。
4. 无新增字段/格/槽/opcode/标签/专用地址/目标/覆盖扫描/公式旁路；不修改冻结 `bases/U1-R/`、旧证据、A文件；候选只放本轮独立模块。

## 4. 预注册判据与验收

- **身份/基线**：每个起点 baseline 3拍与 G1归档 idx+1..idx+3 的 `tick,before,after,status,accepted,offered,relation_changes,pre_rel,activation,conflict,cost` 逐项一致（JSON规范化）；18转移枚举完整无缺重、合法状态、守恒/首填/冲突可独立复算。
- **阳性链标准（同一完整历史/预注册窗内全部成立）**：
  - C1 **真实产物材料读取**：`candidate_readthrough_actual` 某拍 t 的第二轮 accepted 关系 r2 非空且其 `diff_material_reads` 含至少一个由第一轮 accepted WRITE 改变的材料字段（读取视图值 ≠ X 值）；记录 actor/address/kind/read字段X值→产物值/writes。
  - C2 **后继有效生产后果**：同拍 t actual vs withheld 因该产物读取产生可区分 accepted/写入/材料/首填/seal/状态变化（非仅cost/credit；记录具体差异）。
  - C3 **旧有效关系保持**：每拍 actual 的第一轮 accepted 与 baseline 当拍 accepted 完全相同（同 actor/address/kind/writes），actual 最终 accepted 包含全部第一轮 accepted；old production 真实发生未被冲突拒绝；withheld 第一轮与 baseline accepted 同。
  - C4 **匹配材料反事实**：withheld 臂保留同起点/输入/旧 accepted/第一轮写入，最终 rows 与 accepted 与 baseline 当拍相同，withheld 第二轮 accepted 为空且 `R_read` 材料相对 X 差异计数为0；旧生产/produced材料在最终状态中保持。只撤回第二轮产物材料可见性。
  - C5 **后继继续生产/消费**：在读取拍 t 之后预注册窗内（t+1/t+2）存在实际 accepted 关系且含非空写入（记录tick/accepted/writes/relation_changes/firstfill）；若差异在末拍无后继步则 C5不满足、不判阳性。
- **失败/停止**：若2起点×3臂×3拍无全部C1–C5阳性，记录 `U1H5_PREREGISTERED_MATRIX_NO_POSITIVE_CHAIN` 并给实际观察/精确合法状态/读写/冲突/资源/生命周期缺口与最小通用候选；不重跑/不扩窗/不改候选/不改判据。若执行异常，原样归档 `U1H5_EXECUTION_ERROR_REPORTED_AS_IS` 并停回A，不自动重试。
- 阳性仅指固定输入有界工程证据，不称自然谱系/全局/Stage9/10；无新自然原始开局/自然运行/云/执行器门禁/合成替代。

## 5. 交付（执行后提交）

- `u1h5_result.json`、`u1h5_events.jsonl.gz`（18完整事件）、`test_u1h5.py`（静态核验，不重跑机器）、数学文与科学报告；记录实际预注册提交SHA（runner环境变量在预注册提交后设置）。
- D独立审计、A最终裁决；执行后不得修改本预注册/候选/runner。
