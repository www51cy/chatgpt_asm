# §62 SELF-WRITE-COMBINE — D 独立工程准入审计

角色 D；2026-12-09；受审精确提交 074e4fd8b7fcdd5482c9a79dd48831ad04396fc9；继承 Codex 开工基线 ad799659d4cedf72ea8b42e77ede7926dfd27a88；Draft PR #1 open/draft。依据 AGENTS、README、CHARTER、CURRENT §62 和 artifacts/U1_FUTURE_STATE_CLOSURE/HANDOFF.md。结论 **BLOCKED — NOT READY_FOR_COMPARISON**。不得启用 68488 次条件性自然 step；不自动安排第二版。此为工程授权反证，不是候选自然生产失败。

## 1. 真实独立核验与范围
- Git compare ad799659..074e4fd：1 commit，11 added files，均在候选或本任务证据范围，冻结基座、旧基线、CURRENT/HANDOFF 无改动（FACT: commit diff）。
- 直接读取受审候选 engineering/candidates/u1_self_write_combine.py（blob fc53066683d7bb9d451eaf3549fd18b1547d50fc）、test_self_write_combine_pool.py（blob 7a612ca5e54cf3f2bcdfa1060f145fca11ad98ea）、纯原语、RESULT.md、verify_candidate.py、evidence/verify_candidate.json、CI summary；对照冻结 MRO 的 local_flow.py、dataflow_leases.py、cyclic_construction.py、validated_copy_leases.py、verify_transfer.py、combined_trial.py、pool.py、isa.py 及其余继承层。候选独立类/profile、仅 raw7 目标选择、非目标委托及观察账本不回读，在源码层成立；实际全域状态等价未证。
- 本轮独立 Python 纯数学枚举全部 3^4=81 个合法原始词；唯一 (op=2,raw_arg=7) 为 0221；其余 80 词不满足目标谓词。对 (x,r) 九个三态组合重算，结果行（x=0,1,2）为 [0,1,2]、[1,2,0]、[2,0,1]；固定一输入另一输入为置换、两方向单位差分均 1 mod3，连续三次固定 r 返回 x。三种输出每种恰对应三组输入，故二元联合信息不可逆，不能从组合结果反推出两源，更不能推出功能积累。纯数学 PASS，不是引擎复算。
- GitHub Actions push 48302299626、PR 48302323801 的 job/step API 均 success：冻结 G14-J 五切点及原 register-jump、L567 五世界、UID41 replay。实际远端 CI 未包含新的 self-write-combine 21 项测试；后者是 Codex 本地镜像日志 REPORTED，不冒充本轮独立执行。无需为此新建通用 CI 平台。

## 2. 阻断一：明确的真实 fetch 次数不保持（FACT: 源码确定性反例）
HANDOFF 要求“保持非目标路径及原生真实fetch次数/租约副作用”。取一合法 live 节点，pc=5, ptr=60, reg=2，原始字0221，旧值1，default repair / relative_flow / local_next / normalize_operands / soft_failures / !pair_only。
原生 BootstrapPool 的实际路径：
1. bases/U1/G14J/source/asm_core/_bootstrap/local_flow.py:24–31 在识别 op2 后委托前调用 _fetch_code 一次；
2. verify_transfer.py:9–20 TraceCombined.observe 在 yield uid 前调用一次；
3. pool.py:124–138 Pool 执行真实取指再调用一次，然后 161–200 写入 reg。
CombinedPool 只特判 op0，CyclicConstructionPool 在本配置不特判 op2，DataflowLeasePool 在 !pair_only 委托，ValidatedCopyLeases._fetch_code（24–27）更新活跃租约集合。故原生有效写槽真实 fetch 次数=3。候选 u1_self_write_combine.py 的 _instr_loop 在合法 raw7 分支直接调用 self._fetch_code 一次，然后 _combine_self_write 手工重放，不经过上述三层取指；次数=1。候选 RESULT §2 也明示 1 vs 3，§5 却声称次数一致。
集合并幂等意味着相同活跃租约可具有相同终态；F(set union once)=F(set union thrice)，不能反证次数差异。强制 write_value 返回 reg 的配对测试比较节点与共享账本，未计数 fetch，故可全部 PASS 而实际 fetch 次数仍不一致。不能以一个逻辑执行槽等于一次真实 fetch 代替已明确的授权要求。此确定性差异足以 BLOCKED；尚无证据证明此差异本身导致自然生产退化，不声称物理损害或偷改结果。

## 3. 阻断二：合法非目标自写别名测试缺口
test_self_write_combine_pool.py: InheritedDispatchTests.test_other_write_aliases_unchanged 以 ('0201','0203','0205') 声称覆盖 raw arg 1/3/5。独立枚举合法四三态词证实正确原始词分别为 0201、0210、0212；0203 与 0205 含非法 trit。原生 isa.decode_code 只检查长度并进行 3*cell+cell 算术，因此非法词可被算成相同 arg，归一化后测试通过也不证明合法词 fixture 已执行。静态80词选择正确，实际两个合法别名动态覆盖 OPEN；不能声称“无未覆盖项”。此为证据域错误，不推断这两个合法词实际必失败。

## 4. 预算、来源、科学取证边界
独立按受审测试循环及 verify_candidate.py 代码重计一次完整执行的计划调用：直接单槽 32+9=41 <=128；完整 step 36+24=60 <=64。既有 CI 回归单列。此为静态路径计数（正常执行各一次），不是实际跨进程累计账本；没有独立确认重跑/失败尝试次数，不签发实际预算 PASS，也不宣称超额。
候选真实写点源码记录 old、entry_reg、reg_source、value、目标、pc、tick；保留原生 provenance/copy_checks，writer==recipient 不新增 validated。组合账本对自然生产的完整采集及同一材料后继消费还未发生；手工复现来源和共享账本的广义正确性仍 OPEN。
受审目录存在 RESULT.md、algebra_result.json、evidence、verify_candidate.py；未见绑定本候选的自然运行协议/适配 runner。§60 register_relative_jump 目录已有 comparator_prereg.json、run_comparison.py、runs、input 及比较报告，可继承而非重建；本轮没有完整核验其原始基线账本、原包、全 tape、输入散列和合法起终检查点，亦未认证候选四文件/119冻结件原字节 SHA256（CI 报告限定）。在确定性授权违背已成立后，停止扩大核验范围；这些项目 OPEN，不额外制造失败或全域 PASS。
本轮 D 零新增机器 step、零 fetch、零恢复、零自然比较、零反事实；没有独立运行候选测试或完整 Python 引擎。仅真实远端源码/差异/Actions 核对与本地纯数学计算。

## 5. 审计结果分账与交接
- PASS（限定）：受审变更范围、原生隔离的静态设计、81 合法词目标判别、9 GF(3) 局部代数；既有 CI 回归状态。
- FAIL：原生真实 fetch 次数保持的明确授权条件。
- FAIL（覆盖声明）：两个合法旧自写别名动态测试未覆盖；不能将非法材料等价算术当合法 fixture。
- OPEN：真实累计预算、候选独立动态复算、自然协议/原料/基线完整身份、自然关系与组合材料后继消费者、旧功能保持及新功能形成。
科学坐标继承 CURRENT：第8阶局部阳性、第9a有限证据、第9b未通过、第10未证；§62 仅局部工程资产，未有新的自然科学证据。保留候选、代数、已通过旧 CI 与 §60 负证据；不否定组合方向，不升级冻结 U1，不以软件授权差异当自然失败。按 HANDOFF 工程不符即 BLOCKED 返 A，条件性自然预算未启用；A 下一执行，不擅自修补、不自动安排补跑、不修改 CURRENT/HANDOFF、不合并 PR。