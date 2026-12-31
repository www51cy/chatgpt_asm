# G1 研究报告：Capsule/Priority 跨结构组合的闭合动态模拟与 fail-closed 证据门

- 日期：2026-12-31
- 角色：B 数学 + C/Codex 具体结构/调度原型与验证；无自然运行/READY/Stage9/10
- 输入提交：`b398c5fd55351f84e02ae1c4c24f3c395917a44f`
- 任务：`G1_CROSS_STRUCTURE_COMPOSITION_CONSTRUCTION_AND_CLOSED_DYNAMIC_SIMULATION`
- 状态：**G1_FORMAL_CHECKS_PASS / G1_TESTS_PASS；有限能力保持结构原型，非M9整机、非新组织机制；待D/A**
- 交付：
  - 合同 `artifacts/G1_CROSS_STRUCTURE_CLOSED_SIMULATION/G1_CANDIDATE_CONTRACT.md`
  - 数学 `mathematics/G1_CLOSED_DYNAMIC_SIMULATION_CAPSULE_PRIORITY_COMPOSITION.md`
  - 原型 `g1_candidate.py` SHA256 `42c937f4096bef836e902ac096ebe4d1b20cc3aaa81ab6c70c7448bc319df0e5`
  - Checker `g1_checker.py` SHA256 `c5fc7dde4bf57d8a6fdd50de631985a95b860f711c97866fa169ab23dcdd34fe`
  - 测试 `test_g1_candidate.py` SHA256 `e49f971ebd362575d2f4de62038c6b9064e66248a5c556e545a02a764ac250da`
  - 结果 `g1_formal_result.json` SHA256 `0a9f1a75fbd18ebf807a7a66d102b2cb833d51525f4bca3d088b34d95cbc8c1e`

## 1. 具体构造
- 新结构：3个独立 subject capsule，每 capsule `(control9, material92, tail1)`；另3历史 capsule；profile/tick/tape/cursor/credit；**显式 priority 置换**在完整状态与检查点中。
- 映射 `E_ρ`：旧槽 i→capsule标签ρ(i)，PARENT/CHILD句柄槽同步重命名；`D`逆映射经冻结合法性校验。
- 新步：解码旧有序视图→执行冻结 `u1r.step/advance_state` 一次→同priority重编码；观察为旧观察映射视图。原型每步内部调用冻结旧转移，非新自然动力学；无新组织机制/功能增益。

## 2. 闭合动态模拟（数学校验）
- 定义 `R_ρ = {(E_ρ(s), s): s合法}`；证明 `L(E_ρ(s))=E_ρ(T(s))`、`D(E_ρ(s))=s`；对任意合法动作串/拒绝/EOF/检查点恢复闭合归纳保持，观察/accepted生产/首填/credit/tape/H/资源与旧一致。
- ρ=id 投影给出E1精确旧后继；ρ≠id 对应显式E2槽/调度同构能力继承与E3全过程观察等价；不声称全槽等变或原始槽身份一致。E1下冻结S3仅恒等自同构结论保持。
- D F2-02单步投影反例：单步等式成立但两步投影失配，闭合动态模拟检查明确拒绝。

## 3. 有限复核与 fail-closed 检查（FACT）
`python3 -I .../g1_checker.py` 输出 `G1_FORMAL_CHECKS_PASS`，退出码0；`test_g1_candidate.py` 输出 `G1_TESTS_PASS`。
- 固定归档320前像×6优先级=1920映射转移：decode digest、观察、checkpoint恢复、record True/False 均1920/1920相等；前2窗×6优先级96链式步闭合；EOF旧新同拒。
- 证据门实际内部计算并比对 D M8 gzip SHA `ad6584ac…`+逻辑SHA `9bc2877f…`，绑定 D F1 gzip `81a639…`/逻辑 `a44f823…`、D F2 gzip `f322149…`/逻辑 `cee051e…`，三原件均过。
- 精确复合键唯一性：marker12条6cell×2供给、weighted30条5组各6；D负控6项实际执行且拒绝：gzip header bit翻转、删12marker、删1替换、改权重source_base、重复marker、重复weighted；非法gzip路径返回结构化FAIL而非崩溃；CLI失败非零退出；模型/证据门分账。
- 修复F2缺陷：原来未比gzip原字节、重复语义可绕过、非法gzip崩溃、负控未实际执行、abstract比较错误、未绑D F1/F2均处理。

## 4. 科学结论与边界
- **可检验结论**：在保持旧3槽×92材料内容与冻结转移/资源语义下，显式capsule分组+priority调度参数+映射`R_ρ`可使全部6种槽优先级都闭合模拟旧全部合法转移/观察/credit/H/恢复/拒绝；因此改变存储/调度组合结构本身不必破坏旧有效加工能力，也不需要预设调整92格数量；这是可复算的结构继承原型/依据。
- **严格边界**：本原型只是能力保持的结构与调度重表达，**没有实现新组织形成、新功能类型、递归积累或机器能力增长**；不构成M9整机候选/自然运行/READY/Stage9/10；新增存储/调度成本未计费，D04未闭合；若新增内部状态/新规则，必须重新证明闭合动态模拟；不能把本结果当作未来新构造自动合格或92格永不需调整。
- 不自动M9/扩格/加槽/自然运行；待独立D审计/A裁决。
