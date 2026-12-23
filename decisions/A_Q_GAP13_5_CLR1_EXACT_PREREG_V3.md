# A · Q-GAP13-5 CLR-1 精确验证预注册 v3（AUD-172—178，21次与T8分开准入）

- 角色：A（科研经理）；基线 HEAD：`83056804fd64129aca342492c1266e8c9a2aa334`。
- 输入：最新独立审计 AUD-172—178（T5隔离实验静态通过、T2偏移边界需明确、T8执行器缺陷、建议21次小实验与T8分开准入）；[exact v3](../artifacts/U1_R_UNIFIED/latent_history_combination_v1/exact_validation_prereg.json)、[T8执行器](../artifacts/U1_R_UNIFIED/latent_history_combination_v1/t8_old_f_runner.py)、[种子构造](../artifacts/U1_R_UNIFIED/latent_history_combination_v1/build_exact_validation_prereg.py)、[RESULT](../artifacts/U1_R_UNIFIED/latent_history_combination_v1/RESULT.md)。
- 性质：修订预注册口径、分离准入与 T8 执行器；**CLR-1 源码/冻结核心/入口/GRANT 不变；零候选/legacy/旧域转移、零自然运行**。本轮仍不构成正式 D 文件或用户授权；实际执行需独立 D 准入和用户明确授权。

## 一、§58 五问

1. **为什么产生这一步**：审计确认 T5 隔离种子已支持 CLR-1 特有延迟写入的静态因果核验，T2 的 SHA48 静态计算可支持抵消实验；但 AUD-172 指出 legacy 第2拍 `history_after.cell0` 实际为1（我们字段命名时刻口径需显式），AUD-174—177 指出 T8 执行器混合 formation/G1、只存20样例、异常 continue、未核验 ROM。为避免 T8 缺陷阻塞小规模21次真实计算，需 v3 修正并拆成两个独立准入单元。
2. **继承什么**：CLR-1 v2 源码（SHA 6b4306a8…）、CLR1World/检查点隔离、7枚固定合法种子、U10 合法 69-offer 边界、Q-GAP13-2a 1040×12 旧域与归档、AUD-161—171 边界。
3. **解决什么新问题**：能否把 21 次小规模实验固化为独立可准入单元（AUD-172 时间字段正确、T5 结论仅限延迟写入/不称复用递归），同时把 T8 25,880 次旧域对照修成可独立准入的完整执行器（分 G1/formation、全量计数、失败保存证据、异常停、ROM核验）？
4. **成功增量**：exact v3 SHA `6e1d08504ad8d375604e8fcbf706bb197b028a99fe48712eec38de204994cb73`：T2 字段改为显式 `legacy_history_before_cell0=0`, `legacy_history_after_cell0=1`, `candidate_history_before=after=1`；新增 `scientific_scope`（T5 仅有限延迟写入）、`independent_admission_units` 分离 `small_validation_21`（T1—T7，21 calls，T8 不阻塞）与 `T8_old_f_25880`（独立 D）；T8 执行器增加 ROM 直接核验、按 law 分别计数、完整差异计数（不限于示例）、异常即停并写部分失败证据。
5. **失败/反证与停止**：任何静态预测字段不符、T5 legacy 也激活或 T2 delta/H 不符、T7 状态/事件不一致、T8 异常/旧功能损失未分账、成本超预注册预算即停止保留失败证据，不重跑/不调阈值/不改 GRANT/不改源码。小规模实验若通过只得到有限 21 次延迟写入/抵消/恢复/成本证据，不等于机制复用/重组/递归积累或自然；T8 结果也不单独归因 formation 差异给 CLR-1。

## 二、AUD-172—178 处置

| 编号 | 处置 |
|---|---|
| AUD-172 | 接受并修正：T2 JSON 字段按时刻显式命名。legacy step2 before cell0=0、delta包含cell0、after cell0=1；candidate before=after=1、delta不含cell0；gate写[1,0,0,1]。 |
| AUD-173 | 接受。exact v3 新增 scientific_scope：T5 阳性仅证明有限固定夹具中“潜伏保留→延迟激活→实际WRITE”，不证明产物后继复用/机制保持/重组/递归。 |
| AUD-174 | 接受。T8 对 G1 与 formation 分别保存 law_summaries；formation 旧臂为 formation_trial（含额外许可/128预留费用），明确不能单独归因 CLR-1；不把其差异混入 G1 统计。 |
| AUD-175 | 接受。T8 输出每 law 与 combined 完整计数：pairs、functional_diff_total、old_functional_loss_total、new_candidate_difference_total、alternate_path_only_total、history_only_diff_count、rows/accepted diff、production/reject 计数；样例另限20且清楚标 examples_saved。 |
| AUD-176 | 接受。T8 删除 continue；任意异常立即终止、写 FAILED 结果（含已用 replay/candidate/legacy calls、probe_pairs_completed、law counters、examples）后非零退出。 |
| AUD-177 | 接受。T8 运行前直接核验两固定 ROM SHA256 与冻结源码/归档/候选 SHA。 |
| AUD-178 | 接受为外部信任边界：一次性执行/授权真实性依赖 D 提交与用户授权外部核验，执行器行为只做文件绑定，不作密码学或自动授权承诺；仍需独立 D 准入+用户明确授权。 |

## 三、当前预注册与准入分离

- exact v3（schema `u1r-clr1-exact-validation-prereg-v3`）SHA：`6e1d08504ad8d375604e8fcbf706bb197b028a99fe48712eec38de204994cb73`；候选源码 SHA 保持 `6b4306a8…`。
- **小规模单元**：T1—T7，21 次候选/legacy转移（T1 2、T2 4、T3 2、T4 4、T5 4、T6 2、T7 3）；T8 不阻断。静态预测已在 exact JSON 中固定，零转移构造/编译已核。
- **T8 单元**：25,880 次（920 状态重放+1040×12×2探针），独立 `t8_old_f_runner.py`；修正后仍仅待 D 审查，不自动准入；不修改旧脚本/GRANT/物理。
- 本轮未执行任何真实转移、未调用 T8 runner、未运行 verify_single_engine；所有结果字段仍为静态预测。

## 四、下一步

1. 独立 D 可先单独审查并签发 `small_validation_21` 的执行准入（绑定 exact v3 SHA 与 21预算）；若有明确用户授权，再执行21次固定实验，取得或否定实际延迟写入/抵消/恢复结果。
2. T8 执行器单独经 D 审查其修正与25,880预算，另签准入；不因 T8 等待阻止小实验。
3. 未获 D 准入+用户明确授权前不执行；不继续无阻断静态修订/外围数学模型。冻结 U1/L567/I08、入口、GRANT、旧证据不变。
