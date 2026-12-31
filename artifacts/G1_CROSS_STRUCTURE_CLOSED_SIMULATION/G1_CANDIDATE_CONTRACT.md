# G1 合同：跨结构 Capsule/Priority 组合构造与闭合动态模拟验证

- 日期：2026-12-31
- 角色：B 数学 + C/Codex 具体构造/原型/fail-closed 验证
- 输入提交：`b398c5fd55351f84e02ae1c4c24f3c395917a44f`
- 状态：G1 零新自然运行具体结构/调度组合原型；待独立 D 审计/A 裁决；**非 M9 整机准入、非新组织机制能力增长、无 READY/Stage9/10**
- 候选：`g1_candidate.py` SHA256 `42c937f4096bef836e902ac096ebe4d1b20cc3aaa81ab6c70c7448bc319df0e5`
- Checker：`g1_checker.py` SHA256 `c5fc7dde4bf57d8a6fdd50de631985a95b860f711c97866fa169ab23dcdd34fe`
- 测试：`test_g1_candidate.py` SHA256 `e49f971ebd362575d2f4de62038c6b9064e66248a5c556e545a02a764ac250da`（`G1_TESTS_PASS`）
- 结果：`g1_formal_result.json` SHA256 `0a9f1a75fbd18ebf807a7a66d102b2cb833d51525f4bca3d088b34d95cbc8c1e`

## 1. 具体跨结构构造
- 旧结构：3槽行 ×102字段（9控制+92材料+1 tail）与冻结 `HistoryWorld`。
- 新结构：`G1World` = 3个独立 **capsule**（每 capsule `(control9, material92, tail1)`）+ 3个历史 capsule + profile/tick/tape/cursor/credit + **显式 `priority` 置换(3)**。调度优先级不是隐式常数，而是完整状态字段/检查点内容。
- 映射 `encode_ρ(old, priority=ρ)`：旧逻辑槽 i 存入 capsule 标签 `ρ[i]`，同时把 PARENT/CHILD handle 旧槽引用重命名为新 capsule 标签；history 同映射。decode 反向恢复旧行/handle 并通过冻结 `HistoryWorld` 合法性校验。对任意ρ∈S3，`decode(encode_ρ(s))=s`。
- 新步 `G1World.step`：按当前 priority 解码旧有序视图，执行冻结 `u1r.step/advance_state` 一次，再以同一 priority 编码回 capsule 结构；返回新状态与该冻结观察（解码后的旧槽索引视图，故 actor/address/生产/首填/credit/资源/历史意义保持）。**如实声明：原型每步内部调用冻结旧转移；这是结构/调度重表达与闭合模拟，不是新自然动力学、不是M9新组织机制。**

## 2. 闭合动态模拟关系 R_ρ
- 定义 `R_ρ = { (encode_ρ(s), s) : s∈D_frozen合法状态 }`。
- **符号定理**：对任意合法 s、任意 priority ρ、任意外部合法 token 串：
  1. `decode(encode_ρ(s))=s`（双射/往返）；
  2. `step(encode_ρ(s)) = encode_ρ(T(s))` 且观察输出 `O_new=O_old(T(s))`（含拒绝/EOF/资源/credit/H/生命周期/首填/生产）；
  3. 归纳：若 `(g,s)∈R_ρ`，任意合法动作后 `(g',s')∈R_ρ`；空/拒绝/异常（EOFError/ValueError）旧新同抛；检查点恢复后仍∈R_ρ。因此任意长度序列闭合，非仅单步规范初始。
- E1/E2/E3归属：
  - ρ=恒等且投影为 decode：E1 精确旧后继（raw struct capsules仍重排但投影等同）；
  - ρ非恒等：旧槽绝对标签/调度顺序改变，原始E1逐字段槽身份不成立（符合D F2冻结S3仅恒等自同构），但 R_ρ 是显式映射的 E2同构能力继承 + E3全轨迹/观察/因果等价（decode exact）；不声称全槽等变，调度优先级随映射显式变换。
- 反例边界：不将R_ρ用于声称新的加工/形成能力；调度映射只保旧功能，不是新能力。D F2-02单步反例（旧T(q)=1、新L首步投影相等但第二步失配）被闭合动态模拟校验明确拒绝（checker `closed_dynamic_simulation_rejects=True`）。

## 3. 有限复核与 fail-closed 证据门
- 对全部320个认证归档前像 ×全部6个S3 priority：1920个映射转移：decode旧digest 1920/1920相等、观察1920/1920相等、record True/False 1920/1920相等、检查点恢复1920/1920相等；另前2窗口×6 priority链式96步闭合；EOF旧新同拒；均在固定归档状态上零新自然运行。
- F2证据门纠正：
  - 内部实际计算并比较 D M8 gzip 字节 SHA `ad6584ac…` + 逻辑SHA `9bc2877f…`；绑定 D F1 gzip `81a639…`/逻辑 `a44f823…`、D F2 gzip `f322149…`/逻辑 `cee051e…`；
  - 精确复合键唯一性：marker `(cell,old_value,supply)` 12条/6cell×2供给且同cell旧值一致供给不同；weighted `(units,source_base,cell,before,after)` 30条/5组各6；
  - 负控6项实际执行并被拒：gzip header bit翻转、删12marker、删1替换、改权重source_base、重复marker、重复weighted；
  - 非法gzip主流程返回结构化 `G1_FORMAL_CHECKS_FAIL` JSON，CLI非零退出码(2)；false/missing checks fail closed；模型/证据门分账。

## 4. 边界与 92 格结构科学结论
- **已验证**：在不改变旧3槽×92材料内容、不改变冻结旧转移/资源语义下，可将状态重表达为按capsule分组的显式调度结构；任意priority可通过显式 `R_ρ` 闭合模拟旧全部转移/观察/credit/H/恢复/拒绝；因此“改变存储/调度组合结构”本身不必破坏旧有效加工能力，只要给出显式映射与优先级/资源状态并证明闭合模拟。**这不需要预设调整92格数量**。
- **未验证**：没有实现任何新组织形成/功能增益/递归积累；仅结构/调度重表达；不证明新机器能力增长，不构成M9准入、不是自然运行；不声称R_ρ自动扩展到任意新候选内部状态，若加入新状态须重新证闭合模拟；成本/D04未精化；capsule划分本身改变字节表示但未改变旧资源credit语义，新增存储/调度成本未计费，仅结构演示。
- 若后续新构造需要调整92格，必须另行给出闭合动态模拟/能力保持或严格 impossibility，不以本轮重表达代替。
