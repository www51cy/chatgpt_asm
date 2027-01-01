# U1H4 固定输入有界工程预注册契约

- 任务：`U1H4_PRODUCT_DRIVEN_SUCCESSOR_PROCESSING_RELATION_FORMATION_AND_INHERITANCE_COMPOSITION`
- 角色：B 形式/结构分析 + C/Codex 源码、独立候选版本与固定输入有界工程计算
- 输入基线：`main` `25bd1c0c76d365bc1d227ce5296f075a03d324bb`（A U1H4 开启 `554ca32a27fc6257e8e97a4f15f907bc12e9f768`/绑定 `25bd1c0c...`）
- 本契约在候选实现与任何工程计算之前写入并提交（由本提交时间/内容固定）；执行后不得搜索、调参、扩窗、重跑或改写预注册范围。

## 1. 固定输入与源码 pins

- 固定 G1 归档：`artifacts/U1_R_G1/world.jsonl.gz` SHA256 `4b938e583df5334783964badc241ccb0b234dada79842f7012c4936964fab04c`（320条固定工程历史记录；不新运行自然段）。
- 固定冻结 U1-R 源码只读 pins（SHA256）：
  - `bases/U1-R/src/u1r/state.py` `aa20dec2b941997ad3fd67b4aa14b88fe9a32c3e08f2a459c3900dd8a221e1c9`
  - `bases/U1-R/src/u1r/relations.py` `431f3f6e51f93496fbaab65633b286a5345ba695ee580feb408c70097df24eeb`
  - `bases/U1-R/src/u1r/transition.py` `fde052e5802c4b6ae91d1b385fe8557b4ab693182412fafac5348d9cd0f28a05`
  - `bases/U1-R/src/u1r/physics.py` `2814b5ae1523ec64feb053beef6c67d6b6bf9040f8ecdeda04dab9e5d999c1ca`
  - `bases/U1-R/src/u1r/resources.py` `64ea91b41c8c6b044f673a1301c47c1e373817f52363d9bd6e211f550929ce59`
  - `bases/U1-R/src/u1r/observe.py` `ff3adbdb87454ca6c39cc388e3f7b37060b46d4fd0b736d73531a17118d377f4`
  - `bases/U1-R/src/u1r/__init__.py` `c359377aab7371acfc99ce37dd5cdca28d90ddfbf7d38600a543c7679633b686`
- 固定起点（8个 G1块首记录 image，均为 after tick 状态、cursor=1、剩余固定 tape token=7）：
  1. idx8, tick40881, profile unified, segment `000000694961-000000695232`
  2. idx240, tick353, profile compat, segment `000000005985-000000006256`
  3. idx256, tick2241, profile compat, segment `000000038081-000000038352`
  4. idx264, tick2241, profile unified, segment `000000038081-000000038352`
  5. idx272, tick4417, profile compat, segment `000000075073-000000075344`
  6. idx288, tick4449, profile compat, segment `000000075617-000000075888`
  7. idx296, tick4449, profile unified, segment `000000075617-000000075888`
  8. idx304, tick4497, profile compat, segment `000000076433-000000076704`
- 每个固定起点独立从该归档记录的 `image` 恢复完整 `HistoryWorld`（含 base rows/tick/tape/cursor/credit/history），外部输入只使用该记录固定 tape 剩余 token；不修改 rows/tape、不新合成起点、不拼接不同起点。

## 2. 预注册版本与有界计算矩阵

三个处理臂，同一固定起点/外部输入，各运行 **3 个连续拍**，8起点×3臂×3拍 = 72次工程转移，一次运行全部报告，不做逐起点挑参/扩窗/重试：

1. `baseline_current`：冻结当前 `u1r.evolve_history`（G1原律，无任何改动）。用于验证固定起点恢复与归档后续 idx+1..idx+3 的记录逐拍/逐态/事件一致（可复算身份对照），并确认当前物理在3拍内可表达/实际发生的链。
2. `candidate_actual`（独立候选版本 `U1-R-WPC-1`: write-product-address-coupling-v1，代码只放 `artifacts/U1H4.../candidate/candidate_wpc1.py`，绝不修改 `bases/U1-R`）：
   - 继承完全相同 canonical state、physics INPUT/AGE/GATE、G1 history delta activation、rel derive/reads/writes、compose/conflict/Q、resources、observer；
   - **唯一增量规则**：对每个 accepted `WRITE`（op=2）关系，在其原写 `(target, M+p)=v` 之外，额外提出对 actor 自身地址寄存器 `P0` 的写 `(actor, P0) = (原 P0 + v) mod 92`；保留原 material write/reads/word/kind/cost 与所有其他关系语义；
   - 若同一 actor 多个 WRITE 关系/其他关系对 P0 提出冲突写入，沿用冻结 `_compose_derived` 的 whole-writer 冲突拒绝规则（冲突字段的所有 writer 被拒绝）；无新增字段/opcode/槽/格/标签/专用目标/扫描/公式选择器。
3. `candidate_control0`（匹配反事实/撤回产物供址贡献）：与 `candidate_actual` 完全相同的候选模块、起点、输入、材料写、激活/compose/资源/其他语义，但 WRITE 对 P0 的增量贡献值固定为 `0`（即 `(P0+0)%92`，等价不改变 P0）；只撤回“产物值进入后继供址”的因果贡献，保留合法前像/输入/产品材料本身，用于区分供值/供址/资格/消费因果。

预注册臂/矩阵在运行前固定；本任务不新增第四臂、不替换起点、不延长拍数。所有72转移的完整事件/状态/候选状态哈希/接受关系/写入/激活原因/资源成本均输出存档，包括失败/拒绝臂。

## 3. 评估标准（在运行前固定）

对每个预注册起点/臂/拍报告：
- `baseline` 身份：恢复起点合法且3拍结果与G1归档 `idx+1..idx+3` 的 after/事件（其中历史/事件字段存在）逐项比较；
- 候选 `actual` vs `control0` 差异：P0 轨迹、接受关系集合/写入/reads、material/state/credit 变化；
- 判定“产物驱动后继加工关系形成与旧生产共存”的预注册有限链标准（全部满足才记阳性实例，任一不满足不称阳性）：
  1. `candidate_actual` 中某拍 t 有至少一个 accepted `WRITE` 写入普通材料值 `v∈{0,1,2}`，且该值使 actor 的 P0 在 t 后与 `candidate_control0` 不同（供址贡献非空）；
  2. 在 t+1 或 t+2（3拍窗内），`candidate_actual` 与 `candidate_control0` 在同一合法起点/输入/同其他 physics 下，出现**不同的接受关系结果/地址选择/生产写入或材料 state 变化**（不是仅 P0 寄存器差异），即产物供址实际被后继关系消费并产生不同有效生产后果；需记录具体字段/值/关系；
  3. 旧生产保持：至少一条不依赖新 P0 耦合的既有 accepted relation（或同拍既有 material写入/旧产物）在 actual 与 control0 中同样发生（同 actor/address/kind/write 值），或其产物在后续被合法读取/保持并被记录；不以父体继续存活/运行替代；
  4. 同一连续合法历史/同起点，所有拍 `legal`/完整检查点/质量守恒/资源不超限；`baseline`/actual/control0 差异可由候选唯一规则和预注册控制解释；
  5. 若 `candidate_actual` 中出现后继续生成（3拍内至少一个后继 accepted relation/write/relationship change 在差异后发生），记录为延续证据；否则只报告所观察有限链，不推断长期/Stage。
- 若8起点×3臂×3拍全部无预注册链阳性：记录 `NO_POSITIVE_CHAIN_IN_PREREGISTERED_MATRIX`，并给出实际观察/精确合法状态与失效边/最小通用物理缺口，不扩窗/不加专用条件/不重跑搜索。
- 任何阳性只属固定输入有界工程证据，不称自然/Stage9/10/新整机；旧证据/冻结基座/A文件不改；untrusted `uh2_i08_v8_target_fixture_g8zr8pk8/` 不触碰。

## 4. 交付

- `artifacts/U1H4_PRODUCT_DRIVEN_SUCCESSOR_PROCESSING_RELATION_FORMATION_AND_INHERITANCE_COMPOSITION/`：`U1H4_CONTRACT.md`、`candidate/candidate_wpc1.py`、`u1h4_runner.py`、`u1h4_result.json`、`test_u1h4.py`；
- `mathematics/U1H4_PRODUCT_DRIVEN_SUCCESSOR_PROCESSING_RELATION_FORMATION_AND_INHERITANCE_COMPOSITION.md`
- `science/Q-GAP13-5_UH2_CONTINUOUS/U1H4_PRODUCT_DRIVEN_SUCCESSOR_PROCESSING_RELATION_FORMATION_AND_INHERITANCE_COMPOSITION_REPORT.md`
- D 独立审计、A 最终裁决；若需超出此预注册范围，停回 A。

## 5. 执行实现更正记录（矩阵不变）
- 初次执行后自检发现：(a) 预注册文本中 `relations.py` SHA256 手工转写少2字符，runner 内置期望也因此误写；实际冻结文件 SHA 为 `431f3f6e51f93496fbaab65633b286a5345ba695ee580feb408c70097df24eeb`，已按实际文件更正；未修改任何冻结源码。
- (b) baseline 与归档比较将 Python tuple 与归档 JSON list 直接 `==` 造成伪不等（after/before/status 均同）；现仅对比较双方做 JSON 规范化（tuple/list 同构），不改任何事件或归档字段。
- 以上为 pin 转写/比较实现纠错；8起点×3臂×3拍矩阵、候选唯一规则、控制臂与5项阳性标准均未改变，更正后按同矩阵重跑一次并报告最终结果；初始误报不作为科学结果。
- (c) 候选初版 derive 对空写关系错误返回 None，而冻结 derive 会返回带空 writes 的 offered Rel，导致 offered/cost/credit 额外偏差；已修正为与冻结语义一致（仅保留 WRITE 额外 P0 写这一唯一 delta），并在同预注册矩阵重跑一次；初始偏差不作为结果。
