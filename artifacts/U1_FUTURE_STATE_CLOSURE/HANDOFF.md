# U1整体未来状态闭包与可达性：B最小修订 → D差异复审

- 最新裁决输入HEAD：`87b277ce68d1b0eaf892f3b093bc685907b48992`
- 当前执行角色：B数学研究
- 后续角色：D独立审计（只审B修订差异）
- 分支：`engineering/e1-e2-u1-matrix-contract`
- 冻结对象：G14-J `BootstrapPool` / `historical-bootstrap-path-b` / source pin `510d1520f`
- A裁决：[U1_FUTURE_STATE_CLOSURE.md](../../decisions/U1_FUTURE_STATE_CLOSURE.md)
- B受修订文件：[U1_FUTURE_STATE_CLOSURE_REACHABILITY.md](../../mathematics/U1_FUTURE_STATE_CLOSURE_REACHABILITY.md)
- D审计：[U1_FUTURE_STATE_CLOSURE_AUDIT.md](../../science/U1_FUTURE_STATE_CLOSURE_AUDIT.md)
- C依赖图：[U1_FUTURE_DEPENDENCY_MAP.md](../../science/U1_FUTURE_DEPENDENCY_MAP.md)
- C源码复核：[U1_FUTURE_DEPENDENCY_REVIEW.md](../../science/U1_FUTURE_DEPENDENCY_REVIEW.md)

## 1. D已完成独立审计

D绑定B提交`70679a8b596806a1b7656757aed6c1da0cd0f745`及文件blob`197ca75ff7177e1c0f0d06a246900dbedaab3fb3`；报告记录审计HEAD`34d38f1a6308c6b1abe5d72dc4ba4b7e3a9482c3`。D实际读取C报告与冻结G14-J关键源码并给出MRO；未运行机器、重放、反事实或修改物理，未重新运行96文件SHA清单。

结论：数学框架方向正确，定理3.3/4.2等一般充分定理在条件下成立；严格验收暂缓。需修正：
1. 定义2.1补G14-J逐字段状态契约及运行API/输出元数据分类；
2. 定义2.2明确状态律→TTL→批量门/复活→ISA逐UID→关系消费→拍末快照；
3. 定义3.4固定共同全局输入语言并纳入拒绝/终止行为，修复共同允许后缀交集域的反例；
4. 定义5.1精确写父写子执行守卫，并与谱系身份条件分开；
5. 定理6.1/6.2/6.4标为条件充分模板，不称当前U1结构不可达；
6. 不在未证明转移同余前宣称具体相对状态压缩安全。

源码允许出生后父代WRITE(child)，但无自然UID43后继账本证明其实际参与生产。详见D报告。

## 2. B当前任务：最小修订，不推倒重来

仅修改`mathematics/U1_FUTURE_STATE_CLOSURE_REACHABILITY.md`：
- 定义2.1：逐字段列出G14-J状态；区分动力学状态、运行API/检查点协议状态、谱系/输出元数据、观察/审计记录。明确完整tick边界和拍内恢复范围。正确分类`_next_tick`、`_ran`、`_stepping`、`founders`、`parent_map`、`events/provenance/trace/generic_writes`及实例配置/输入身份。
- 定义2.2：按状态律→TTL→批量门/复活及runnable队列→ISA逐UID扫描→关系消费→拍末满填快照重述；说明Pool._step事件回填被当前FairPool._step覆盖。
- 定义3.4：固定共同全局环境输入语言W（或要求允许输入语言相同），把拒绝/终止行为纳入输出契约，再证明右不变性；区分有限H与无限后缀等价。
- 定义5.1：明确父ISA槽前批量门/复活完成后的状态，精确写0≤ptr<92、reg∈{0,1,2}、有效取指/归一化、child∈nodes、decode.op=WRITE(child)；分开Pool执行守卫与child.parent=p谱系身份条件。
- 定理6.1/6.2/6.4：标为条件充分证书模板；没有真实X0、具体K/不变量及完整阶段归纳证明，不声称当前U1结构不可达。
- 补parent_map/gen输出契约/API状态限制；不构造未经证明的相对状态商。

B须记录精确输入HEAD、差异、前提与边界。禁止机器运行、反事实、历史重放、地址/谱系搜索、物理或L567修改。

## 3. D后续差异复审

B提交后，D只审修订差异并回读原报告，检查六项落实、右不变性证明、真实阶段顺序和字段分类；更新`science/U1_FUTURE_STATE_CLOSURE_AUDIT.md`，追加绑定新提交的修订审计，保留旧审计。D不新增机器运行或实验。D复审后由A最终验收。C暂不调度。

## 4. 边界

适用范围仅冻结G14-J BootstrapPool实际MRO/source pin 510d1520f，不推广Probe或其他profile。第8阶局部生产因果阳性保持，第9阶持续递归机制积累未通过，第10阶开放进化未证。U1冻结，L567独立冻结/归档，Draft PR #1不合并。未知消费者保持OPEN，不得把未知当无依赖。
