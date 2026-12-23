# A · Q-GAP13-5 CLR-1 精确有限验证预注册（AUD-161—165 纳入，零执行）

- 角色：A（科研经理）；基线 HEAD：`471a6b14a85203b545218961526a7087a111c5c9`。
- 输入：最新独立审计（CLR-1 v2 限定接受、批准进入精确实验预注册、实际执行须待精确预注册与用户授权；AUD-161—165）；[CLR-1 结果](../artifacts/U1_R_UNIFIED/latent_history_combination_v1/RESULT.md)、[精确预注册](../artifacts/U1_R_UNIFIED/latent_history_combination_v1/exact_validation_prereg.json)、[种子/预注册构造脚本](../artifacts/U1_R_UNIFIED/latent_history_combination_v1/build_exact_validation_prereg.py)、候选源码 `bases/U1-R/src/u1r/combination_v1.py`。
- 性质：**固定精确合法种子、预算、对照与验收条件；不修改候选源码（仍 SHA 6b4306a8…）、不改冻结核心/入口/GRANT/旧证据；零候选转移、零 U1-R 转移、零自然运行**。本文件与 exact JSON 不是 D 签批或用户授权，执行仍被禁止。

## 一、§58 五问

1. **为什么产生这一步**：审计确认 CLR-1 v2 源码/身份/账本静态修正可限定接受，但指出继续 v3 静态修订会回到空转；应把 AUD-161—165 直接落入精确种子、预算、对照与机器验收条件，进入计算/反证阶段。
2. **继承什么**：CLR-1 `CLR1World`/候选入口与独立检查点（`U1-R-G1-CLR1/v1`）、决策账本与同谱系源码；冻结 U1-R 物理/92格/三槽/GRANT；U10 合法 69-offer 边界状态模板；Q-GAP13-2a 固定 1040×12 旧 K/Y/D 域与 `verify_single_engine.py` 旧能力验收资产；§159/§178/§180/R5B 的生产贡献判据。
3. **解决什么新问题**：在固定精确种子和 22 次新转移预算内，实际计算能否回答：CLR-1 是否产生 legacy 同种子/同输入不能产生的有效加工结果？是否以旧功能损失为代价？新条件是否参与后继加工，而非仅保留更多差异？并一次性处理同值读清、物理再生成、观察/恢复与 U10 资源边界疑问。
4. **成功增量**：生成并固定 `exact_validation_prereg.json`（SHA `083583ce19fb5283bbe1f62191077a747cd0160c30280b082335be19b18d14c1`）及六个合法 `CLR1World` 种子：`S_free`、`S_latent_filler`、`S_same_value_read`、`S_write_regen`、`S_delayed_load_probe`、`S_u10_69offer`；固定 T1—T8 对照、预算 22 次新候选/legacy 调用、预期成本/状态字段、全局 stop conditions 与观察/恢复/旧 F 分账口径。零步构造校验通过、转移调用 0。
5. **失败/反证与停止**：任何精确预测字段不符/旧 F 损失未分账/观察或恢复不等价/非法后继/跨入口类型接受，立即失败停用保留证据，不调阈值、不重跑、不扩预算、不改 GRANT 或冻结核心；若所有固定臂只出现潜伏 H 差异而无 legacy 不可产生的后继生产结果，按 NEGATIVE/功能边界记录，不把 accepted 数或差异数升格为能力。

## 二、AUD-161—165 的直接验收处理

| 编号 | 直接纳入 exact prereg 的处理 |
|---|---|
| AUD-161 | 不使用低初始信用或测试 GRANT override；继承 U10 的 3-LIVE/69-offer 合法种子 `S_u10_69offer`（unified、三槽 live E1/2/3 S2、92格0、tape=(0,)、tick0）。按 CLR-1 静态公式该种子 `base=45920, compare=483, latent=276, requested=charged=47291 <=53248`，预期 `COMMIT`，credit `5957`；legacy `47015`/`6233`。因此该 U10 种在固定 GRANT 下**并不触发 CLR-1 CREDIT_REJECT**；拒绝路径不由本种子宣称，且禁止改 GRANT 或加测试物理分支；若 D 另给合法超额种子须另行精确预注册。 |
| AUD-162 | 旧 F 验收分开报告“有效旧 K/Y/D 保持”与“已声明 +276 成本变化”；不要求成本字段与 legacy 逐项相同；由资源拒绝造成的真实旧能力损失必须单列，不能以声明成本差或摘要相等掩盖。T8 固定冻结 `verify_single_engine.py` + Q-GAP13-2a 1040×12 旧域（执行后报）。 |
| AUD-163 | T3 使用 `S_same_value_read`：预期 READ accepted、`writes={field4:R0=0}` 同值、`base.relation_changes=[]`，但 `H` 从 cell0=1 清到 0，完整 `CLR1World` 状态发生变化；必须记录 `H before/after`、`latent_cleared` 与 `accepted_noop_write_keys`，不能把基础矩阵无变化当无完整状态影响。 |
| AUD-164 | T7 不再比较 `advance_latent` 事件（其不生成事件）；改为：observed(`step_latent`) 与 unobserved(`advance_latent`) 比较完整后继 `CLR1World` digest/状态/credit 必须相同；另做 tick0 候选 checkpoint 恢复后有观察续算路径与不中断有观察路径的逐拍事件+状态等价比对。 |
| AUD-165 | 明确任何 accepted/写/潜伏差异计数本身不是成功；只有固定同种子/同输入下，候选产生 legacy 不能产生的**后继基础/生产结果**，且该结果继续进入后续加工（§159/§178/§180/R5B 口径）才可作为有限能力阳性候选；否则 T1/T5 记 NEGATIVE/边界。 |

## 三、精确种子与静态预期摘要

- 六个种子身份/完整 rows/history/tape/cursor/credit 均写入 `exact_validation_prereg.json`；构造脚本只做合法/检查点校验，零转移。
- `S_latent_filler`（T1/T2）：无 offered 关系；候选预期保留 cell0 潜伏差（history=1 vs X=0），legacy 清为 0；候选 cost 18136、credit 35112，legacy cost 17860、credit 35388，双方 COMMIT；只是保留边界，**不是能力成功**。
- `S_same_value_read`（T3）：预期 offered/accepted READ，无基础变化、同值写输入记录、H 清除；候选 cost 18145/credit 35103，legacy 17869/credit 35379。
- `S_write_regen`（T4）：step1 WRITE 通过 P0 delta 写内容 cell0=2；候选/legacy 基础变化相同、cost 分别 18145/17869；step2 的 delta 是否包含新 cell0 取决于下一拍 INPUT/AGE/GATE 与生命周期是否保留，按实际结果判定，不预设有无条件再生成。
- `S_delayed_load_probe`（T5）：固定两拍程序词 WRITE→LOAD 对照；比较完整事件/状态与后继生产，不以 accepted 差直接判能力。
- `S_u10_69offer`（T6）：见 AUD-161；固定 69 offer、compare 483、无 accepted/基础变化，双方预期 COMMIT，cost 47291/47015。

## 四、预算、停止与下一步

- **固定新转移预算 22 次**（候选/legacy/观察/恢复臂，见 JSON transition_budget），一次运行，不重跑、不调阈值、不扩 GRANT/拍数；旧 F 固定回归套件另按既有测试预算执行并记录。
- 全局停止：源码/种子 SHA 或 checkpoint 不符；非法后继/跨入口类型接受；任一静态预测字段不符；旧 F 功能损失未分账；以潜伏数/accepted-only/未执行静态推理宣称成功；任何未授权转移/预算增加/重跑/GRANT override。
- 本轮未执行任何候选/legacy/旧 F 转移；仅零步生成精确预注册并做脚本编译/构造校验。
- 下一步：独立 D 审查该精确预注册及是否签发绑定 `exact_validation_prereg.json` SHA 的执行准入；用户明确授权后按固定 22 次预算实际执行并报告；D 未准入/用户未授权前不执行。
