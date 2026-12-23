# A · Q-GAP13-5 CLR-1 精确验证预注册 v2（AUD-166—171，零执行）

- 角色：A（科研经理）；基线 HEAD：`ff289eb0bf66679fa063ea4af1396fef72b5534f`。
- 输入：最新独立审计 AUD-166—171（限定接受实验辨识力不足、当前22次执行准入暂不签发）；[v2 精确预注册](../artifacts/U1_R_UNIFIED/latent_history_combination_v1/exact_validation_prereg.json)、[种子/预注册构造脚本](../artifacts/U1_R_UNIFIED/latent_history_combination_v1/build_exact_validation_prereg.py)、[T8 执行器](../artifacts/U1_R_UNIFIED/latent_history_combination_v1/t8_old_f_runner.py)、[CLR-1 结果](../artifacts/U1_R_UNIFIED/latent_history_combination_v1/RESULT.md)、候选源码 `bases/U1-R/src/u1r/combination_v1.py`（SHA 6b4306a8… 不变）。
- 性质：**只修订有限实验预注册/执行条件与验收辨识力；不修改候选物理/冻结核心/入口/GRANT/旧证据**；零候选转移、零 legacy/旧域转移、零自然运行。D 未重签、用户未授权前不执行。

## 一、§58 五问

1. **为什么产生这一步**：审计确认上一版精确预注册的预算与原则正确，但 T5 的 `S_delayed_load_probe` 中 LOAD 已可由程序词变化触发，不能隔离 CLR-1 潜伏保留的独立贡献（AUD-166）；T1/T2 重复且 T2 无抵消轨迹（AUD-167/168）；T7 仅从 tick0 恢复不能覆盖已形成潜伏历史（AUD-169）；T8 缺完整调用预算与候选/legacy 执行器（AUD-170）；ROM 身份未直接绑定（AUD-171）。当前 D 不签 22 次准入，需修正实验辨识力。
2. **继承什么**：CLR-1 v2 源码与 CLR1World/检查点隔离（不改）；既有合法种子 S_free/S_latent_filler/S_same_value_read/S_write_regen/S_u10_69offer；U10 合法 69-offer 边界；Q-GAP13-2a 固定 1040 状态×12 探针资产及固定归档 G1/formation；AUD-161—165 已定验收边界。
3. **解决什么新问题**：在固定同种子/同输入的有限实验中，能否使 CLR-1 的保留差异成为某个关系激活/接受的**必要条件**（排除词差、控制差、其他槽变化可激活同一关系的情况），并实际产生 legacy 不能产生的 base 写入结果？同时给出真实的差异抵消、动态潜伏历史恢复和完整旧 F 对照预算。
4. **成功增量**：v2 预注册 SHA `00a52bee78e1d40b66fcdfcae85d8f26838297218cac9034a6e2085ede0940f4`，固定 ROM SHA、T1—T8、21 次新候选/legacy 转移预算、T8 独立 25,880 次固定执行预算；新增：
   - `S_isolated_latent_write`（AUD-166）：tick1 两 WRITE 冲突全拒，只有 CLR-1 保留 A cell0=1；tick2 B 达 TTL 释放，只改变 A 不读取的 B 字段并移除冲突；A 的 word/P0/R0/control 不变；静态预测候选仅因保留的 A cell0 delta 接受 WRITE 并写 A cell0 0→2，legacy 无 accepted/无 base 变化。
   - `S_cancel_probe`（AUD-168）：静态 SHA48 模式使 tick1 gate 不写、WRITE 写 cell1=2；tick2 gate 写 cell0=1，与候选保留 H=1 相等导致 cell0 从候选 delta 消失（无 accepted clear），legacy 仍有 cell0 delta。
   - T7 从 T5 tick1 后真实潜伏历史状态保存/恢复 CLR1World 检查点并续算第2拍，与不中断 observed 路径逐事件/状态比较；unobserved 只比完整状态/credit。
   - T8 执行器 `t8_old_f_runner.py` 固定 G1 320 + formation 600 重放=920，1040×12×2=24,960，总计 25,880 次；按 K/Y/D 功能与声明 +276 成本/credit 分账；未运行。
   - T6 U10 合法种子在 CLR-1 静态 requested/charged=47,291≤53,248，预期 COMMIT（credit 5,957；legacy 47,015/6,233）；不降初始信用、不改 GRANT、不宣称拒绝路径。
5. **失败/反证与停止**：任何静态预测不符、非法后继/跨入口、T5 legacy 也能激活同一关系（辨识力失败）、T2 抵消不成立、T7 恢复后续拍不等价、T8 旧功能损失/异常、成本账本不符，立即失败停用并保留证据；不调阈值、不重跑、不扩预算、不改 GRANT。若 T5 固定结果与预测不符但候选/legacy差异仍存在，仍按预注册失败处理，不挑选复跑。无论结果不将差异数量/accepted-only升格为机制保持或自然。

## 二、AUD-166—171 处置

| 编号 | 处置 |
|---|---|
| AUD-166 | 接受。废弃 `S_delayed_load_probe` 作为 T5；新增隔离种子 `S_isolated_latent_write`，tick2 A 的窗口词/P0/R0/控制不变，B TTL 变化字段不被 A 读取，A 读取集合中唯一 delta 来自候选保留的 A cell0；静态预测 legacy 无 accepted，候选接受 WRITE 并产生 base A cell0 0→2。 |
| AUD-167 | 接受。删除 T1/T2 重复的一拍实验；T1 为 `S_latent_filler` 单拍保留；T2 为独立 `S_cancel_probe` 两拍。预算从22调整为21次新候选/legacy调用（T8另计25,880）。 |
| AUD-168 | 接受。`S_cancel_probe` 固定真实抵消轨迹：第2拍 gate 写 cell0=1 与候选 H 相等使 cell0 delta 消失；记录 gate、delta、H 变化，不把 material relation change []当无完整变化。 |
| AUD-169 | 接受。T7 不再从 tick0 恢复；使用 T5 tick1 后真实潜伏状态（tick40000，候选 H A cell0=1）保存候选检查点，恢复后执行1拍 step_latent并对 T5 不中断第2拍逐事件/完整状态比较；另做2拍 `advance_latent` 不观察路径 vs observed reference 的逐拍完整状态/credit比较（不比较无观察事件）。 |
| AUD-170 | 接受。新增 `t8_old_f_runner.py`，固定 920+24,960=25,880 调用的 1040×12 候选/legacy对照执行器与身份/准入检查；输出 K_old/Y_old/D_old差异、历史-only差异、cost delta直方图；未执行。`verify_single_engine.py` 仍作为独立冻结旧入口套件，待D后实际运行，不预先宣称。 |
| AUD-171 | 接受。`exact_validation_prereg.json` 直接包含并核验两固定 ROM SHA256。 |

## 三、零步状态与边界

- 构造脚本核验冻结 7 源码、2 ROM、候选源码 SHA `6b4306a8…`，构造 7 枚合法种子（含 free/cancel/isolated/U10）并验证候选 CLR1World checkpoint roundtrip；转移调用 **0**。
- 候选源码未改（CLR-1 基础物理保持）；所有静态预测均未实际执行验证；旧F、观察配对、恢复续拍、原始空白开局、能力/自然/阶段9b/10均未通过。
- 下一步：独立 D 审查 v2 精确预注册及 T8 执行器，决定是否签发绑定 exact SHA 的执行准入；用户明确授权后再按 21+25880 预算执行。未获准入/授权不执行。
