# U1整体未来状态闭包与可达性：D复审完成，B第二次最小修订

- 管理基线HEAD：bacce761032e045a0d33d089c5c791951c7cd7dd
- 当前角色：B数学研究
- B第二次修订输入HEAD：bacce761032e045a0d33d089c5c791951c7cd7dd
- B受修订文件：[U1_FUTURE_STATE_CLOSURE_REACHABILITY.md](../../mathematics/U1_FUTURE_STATE_CLOSURE_REACHABILITY.md)
- D本轮差异审计：[U1_FUTURE_STATE_CLOSURE_AUDIT.md](../../science/U1_FUTURE_STATE_CLOSURE_AUDIT.md)，D审计提交 c72642d2cd015532904e62987058f3f3a8e083a9，文件blob a39b962c15e90849dff410ee069afbf8eb4442a7
- B第一轮修订：05f14fef5821496cbc7d1c4a9847dbd69aa132e6，文件blob 0d482aa1d6994a7bbff4bb3f87faefdb2e4fefe9
- 冻结对象：G14-J BootstrapPool / historical-bootstrap-path-b / source pin 510d1520f
- 分支：engineering/e1-e2-u1-matrix-contract

## 1. D第一轮修订差异审计裁决

D绑定B第一轮修订提交及文件blob，追加审计并保留原报告。结论：R1状态分类条件通过但活动观察字段未穷尽；R2门批量/ISA主序列正确但ValidatedCopyLeases消费时点错误；R3不通过，前缀封闭W不保证后继残余语言仍为W；R4条件通过，ptr非负来自G14-J可达不变量且_fetch_code有lease副作用；R5通过；R6限域通过。D给出最小Mealy反例，并推荐按残余语言索引的等价族。详见D审计新增章节。

## 2. B第二次最小修订（当前唯一任务）

B只修改数学文件，不推倒重来，必须完成四项：

1. **R3**：采用残余语言索引等价族。对语言L定义~_L；消费a后转为左残余 a^{-1}L={v:av∈L}，证明 X~_L X' => F_a(X)~_{a^{-1}L}F_a(X')，并处理首步定义、输出、拒绝/终止。或给出更强且明确的shift-closure前提；不得再声称前缀封闭本身足够。固定tape按输入位置更新残余语言；Σ*才保持同一语言。明确无限运行观察语义。
2. **R2**：ValidatedCopyLeases在每个UID的下层单UIDISA/Trace调用返回后立即消费当时新增的copy_checks[checked:]并推进checked；完整UID扫描结束后才做CyclicConstructionPool满填快照。不得把源码嵌套写成全扫描后统一消费。
3. **R4**：ptr≥0标为G14-J可达不变量而非Pool WRITE显式守卫；说明Python负索引的外部注入边界。把_fetch_code定义为实际ISA槽取指结果，纳入lease扩张及重复取指副作用。
4. **R1**：列出alloc_band/full_seen/full_snapshots及D指出的活动观察字段；定义指定输出Y是否含SEAL/full snapshot及其他账本。若不穷尽，收窄完整字段契约声称，不得把未知字段默认归为纯历史。

R6保持现有严格边界，不扩展实验。B开始执行前必须重新读取分支最新HEAD；不得沿用本交接创建前的历史锚点。成果中记录实际读取的精确输入HEAD、文件blob、本轮差异、冻结profile和未做机器运行/反事实/重放。A裁决锚点为 bacce761032e045a0d33d089c5c791951c7cd7dd。不得修改U1/L567物理。

## 3. B提交后的D第二轮差异复审

D仅审上述R1–R4第二轮修订，绑定新提交及文件blob；核对R3证明、R2真实嵌套调用、R4指令取指副作用、R1输出字段范围。D追加审计，不覆盖既有章节。D不运行机器、反事实或历史重放。

D复审通过后A最终验收。C暂不调度。

## 4. 全局边界

北极星：固定元法则、持续输入与资源，规则等于内容，机器内生形成/保持/复用/重组有效机制并改变后继生成条件，最终开放进化。当前科学坐标保持第8阶局部生产因果证据；第9阶递归机制积累未通过；第10阶开放进化未证。U1 G14-J冻结，L567独立冻结/归档，Draft PR #1不合并。