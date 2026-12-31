# F2 基础任务交付规范：继承等价 E1/E2/E3、ALLOC 调度语义与 fail-closed 验证

- 日期：2026-12-31
- 角色：B 数学 + Codex fail-closed 有限形式检查/负控；无机器候选、无自然运行、无 READY
- 输入提交：`1105516b022180d58ae820130ebd62cfab1e40ce`
- 状态：F2 数学/形式化成果完成；机器构造保持暂停；待独立 D 审计/A 裁决

## 1. 交付物
- 数学：`mathematics/F2_INHERITANCE_EQUIVALENCE_E1_E2_E3_ALLOCATION_AND_HISTORY_RIGHT_CONGRUENCE.md`
- 规范：本文件
- Checker：`f2_formal_checker.py`
- 结果：`f2_formal_result.json`
- 测试：`test_f2_formal_checker.py`（`F2_FORMAL_TESTS_PASS`）
- 科学报告：`science/Q-GAP13-5_UH2_CONTINUOUS/F2_INHERITANCE_EQUIVALENCE_FOUNDATION_REPORT.md`

## 2. 覆盖要求
1. E1 精确继承定义/投影/观察/资源/历史及 ALLOC 不可变、Aut(T) 条件、全槽等变不可能证明；
2. E2 材料关系同构能力继承含主体/槽/调度映射、能力保持与不保留、往返/恢复、E2≠E1；
3. E3 实际加工功能/因果行为等价含环境/输入/干预/读者/资源、E1⇒E3、E2静态⇏E3、E3⇏E1；
4. ALLOC/调度 E2/E3 显式参数映射与原始E1差异；
5. 历史未来相关右同余、有限索引条件、511例曾出现1、精确历史身份鸽巢限定、可信认证分开；
6. 多源 L1敏感/L2切片单射/L3联合可恢复/L4因果贡献，x+y 729/27/27，线性秩/维数界，有损贡献;
7. 资源 Q=1,112,065、packed tape 21/1286/20567、3^552≥875bit及未计字段、下界/上界区分；
8. 共同成本/共享计算不强制叠加、不拒绝旧合法转移、D04边界；
9. fail-closed checker硬校验可信D8 gzip/逻辑SHA、精确计数/域/唯一/布尔，D三负控+新增负控全拒，模型与证据门分账；
10. F1 A4/F1-6/F1-7更正合同。

## 3. 边界
不实现新机器候选/不宣称统一物理律已在冻结U1-R实现；无自然运行/READY/Stage9/10；不自动M9/不重复M8固定夹具；固定域结论不外推一般不可能。
