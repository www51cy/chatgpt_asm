# U1未来状态闭包：Codex有限工程计算校验

当前唯一执行角色：Codex。实际开工重读最新HEAD、AGENTS、README、CHARTER、CURRENT、本HANDOFF、A裁决第27节。审计锚点 541a1ad6591bb2437cf125a15ebc8c7c278393f0，blob b461b5b4b3024411a6868ea3f457a552f06375e8；C JSON/MD blobs 540d26adc22730faba85efb8f0add9a303de30a8 / 5b98cf51e3aef51040d9b5c31e9966b9e4546aaa；B数学blob 3dc4d4a0f744e0e2f595786840d995700f20a969。

[A正式批准的完整协议及验收条件](../../decisions/U1_FUTURE_STATE_CLOSURE.md) 第27节；[D独立审计](../../science/U1_FUTURE_STATE_CLOSURE_AUDIT.md) 最后章节；[C契约](../../science/U1_PHASE_STATE_CONTRACT.json)。

依次执行：基线及现有测试；最小静态校验/41项审计矩阵；8个BLOCKER工程反例（尤其manifest实际端点/run_id/rows、capture/restore失败边界），允许仅对已复现的manifest工程缺口最小修复并回归；真实固定historical/candidate BootstrapPool有限非干扰、完整checkpoint/增量、TTL删除恢复测试。每臂≤1000拍、合计≤10000步；结构fixture单列，不搜索自然输入、不做自然历史重放或因果反事实、不修改冻结U1/L567。不擅改B/C权威成果，不提前宣称全闭包。restore失败原子性只测试与声明丢弃目标。代码/测试复用engineering，证据归artifacts/U1_FUTURE_STATE_CLOSURE/（RUN.md、命令/结果、覆盖、原始证据、SHA256SUMS）。提交并回读，A再决定C最小修订和D核验。Codex不更新CURRENT/HANDOFF。

数学限定验收，C契约条件准入，不是完整自动证明输入。第8阶局部因果保持，第9阶未通过，第10阶未证。Draft PR #1不合并。
