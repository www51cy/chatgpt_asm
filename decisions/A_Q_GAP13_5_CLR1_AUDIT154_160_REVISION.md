# A · Q-GAP13-5 CLR-1 审计 AUD-154—160 边界修订与有限验收协议

- 角色：A（科研经理）；修订基线 HEAD：`983db647cc0b014acb0c8e19e0ecdd91bb66f141`。
- 输入：最新独立审计 AUD-154—160（CLR-1 源码/规律静态复审与限定接受）；[CLR-1 结果](../artifacts/U1_R_UNIFIED/latent_history_combination_v1/RESULT.md)、[预注册 v2](../artifacts/U1_R_UNIFIED/latent_history_combination_v1/candidate_prereg.json)、[有限验收协议](../artifacts/U1_R_UNIFIED/latent_history_combination_v1/finite_validation_prereg.json)、源码 `bases/U1-R/src/u1r/combination_v1.py`。
- 边界：修订候选源码边界与验收协议；冻结 7 源码/2 ROM、`u1r.step`、GRANT 与旧证据不变；**零候选转移/U1-R 转移/自然运行**；D 未准入、用户未授权前不执行。

## 一、§58 五问

1. **为什么产生这一步**：审计确认 CLR-1 实际修改了跨拍历史律并进入物理候选方向，但指出 v1 命题有三处不成立的强度：未消费差可能因 X 回到 H 而消失；一个基线不保存完整中间历史；accepted read 不等于有效功能消费，新写 delta 也受下一拍物理影响。工程上发现 CREDIT_REJECT 账本口径不清、CLR1 检查点恢复仍返回普通 HistoryWorld、入口身份可混淆。必须把发现直接转化为源码边界与有限机器验收条件，而不是继续用文档替代实际验证。
2. **继承什么**：CLR-1 已构造的同一 U1-R 状态行/92格/三槽/物理/derive/并集/Q/GRANT/观察基础；`CLR1World` 与独立检查点方向；既有零步两合法种子；D 尚未准入的边界。保留原 `u1r.step` 不替换。
3. **解决什么新问题**：在保留候选规律的同时，能否用静态合法身份隔离与明确账本口径把“physical read-clear/潜伏保留边界/条件性再生成/请求成本 vs 实扣成本”实现为可审计源码，并给出不依赖差异计数的有限实际机器验收协议，明确 legacy 不能完成的具体任务结果才可称成功？
4. **成功增量**：修订源码 `combination_v1.py`：引入 `CLR1World` 包装与入口/检查点类型隔离（`U1-R-G1-CLR1/v1`），候选入口拒绝普通 HistoryWorld、旧入口拒绝 CLR1World；事件明确 `latent_cleared`/`accepted_noop_write_keys` 与读清≠功能消费边界；新增 `requested_cost/charged_cost/成本分项/compare_cost_charged/uncharged_requested_cost` 账本分栏并写清 CREDIT_REJECT 规则；`law_spec` 与文档明确 AUD-154—160 限制；生成 `finite_validation_prereg.json` 固定 T1—T7 验收协议（执行前仍须另立精确种子+预算预注册）。零步构造再次验证合法种子、候选 checkpoint roundtrip 与 raw HistoryWorld 拒绝、调用0。
5. **失败/反证与停止**：若 D 审出 CLR1World/检查点/源码边界仍违反固定元法则、账本或旧 F 条件，则不授予执行准入；若未来固定种子执行显示仅保留差异计数变化、无 legacy 不可完成的具体任务结果，按 NEGATIVE/边界结项；若旧 F 损失、观察/恢复不等价、非法后继或成本不符，停止候选保留证据，不调参/不重跑/不改冻结核心。不把保留材料当机制保持/递归积累/自然或阶段9b/10。

## 二、AUD-154—160 独立处置

| 编号 | 处置 |
|---|---|
| AUD-154 | 接受。修订科学命题：CLR-1 只保留 H 基线直至消费/生命周期重置/当前 X 回到 H；不是严格“未消费永远保持”。 |
| AUD-155 | 接受。仅保留每格一个历史基线，不保留完整中间加工序列；丢失历史是否有功能意义必须由冻结消费者验收判断。 |
| AUD-156 | 接受。明确分开物理 read、关系 accepted、latent 清理与有效功能消费；事件新增 accepted_noop_write_keys 和 read-clear 边界，源码仍只实现物理读清，不冒称功能消费。 |
| AUD-157 | 接受。P3 修正为条件性：新写进入下一拍 delta 取决于下一拍 INPUT/AGE/GATE 与生命周期是否保留；不再作无条件整机定理。 |
| AUD-158 | 接受并修复。事件分栏 requested/charged/四项成本/compare_cost_charged；正常路径三者一致，CREDIT_REJECT 实际扣除 base+fixed+latent 且不扣 compare，记录 uncharged；276 仍为抽象包络，拒绝成本/完整 D04 精化 OPEN。 |
| AUD-159 | 接受并修复。`CLR1World` 包装 + 独立 `U1-R-G1-CLR1/v1` 检查点；恢复返回 CLR1World；候选入口要求 CLR1World，旧入口要求 HistoryWorld，不能跨入口静默提交；零步测试验证 raw HistoryWorld 被候选 checkpoint 拒绝。 |
| AUD-160 | 接受。历史保持暂不称机制保持/复用/重组/递归积累；只在有限验收协议 T1—T7 通过并按旧 F 分账后再谈有限能力。 |

## 三、当前候选身份与未执行边界

- 候选模块 SHA 当前为 `6b4306a8b3297bad335e204a4c8f136bee9ee592dd06345f3fd7b542bfcfec18`（以最新 `candidate_prereg.json` 与构造脚本核验为准）；预注册 schema 升至 `u1r-clr1-candidate-prereg-v2`。
- 零步构造输出：free_seed 候选 digest `5f6ba952…`，active_latent_seed 候选 digest `255e5a1b…`；候选 checkpoint roundtrip 精确、与 legacy checkpoint 不同；**候选转移调用0、自然运行未启动**。
- 有限验收协议 `U1R-CLR-1 T1—T7` 已固定（延迟激活/差异抵消/同值读清/材料再生成/旧 F 保持/观察与恢复后续拍/资源成本）；明确要求固定精确种子、预算与预期，仅差异数量增加不算成功，legacy 不能完成的真实加工结果才可作为能力阳性候选；当前尚未固定执行种子/未运行。
- 未执行任何旧 F 回归、Q-GAP13-2a 1040×12 探针、观察配对、恢复后逐步等价或原始空白开局；均标待 D 准入后验收。

## 四、下一步

1. 独立 D 复审更新后的 `combination_v1.py`、`candidate_prereg.json`、`finite_validation_prereg.json` 与原则一致性；决定是否允许提交精确有限种子+budget执行预注册。
2. D 准入和用户明确授权前禁止运行候选转移/旧入口/自然运行；本文件不构成执行授权。
3. 停止 RM 系列修补和外围数学模型；冻结 U1/L567/I08、公开入口、GRANT、旧证据不变。
