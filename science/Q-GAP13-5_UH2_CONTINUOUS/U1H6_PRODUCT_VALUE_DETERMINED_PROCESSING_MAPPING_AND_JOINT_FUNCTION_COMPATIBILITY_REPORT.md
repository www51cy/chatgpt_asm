# U1H6 材料值决定加工映射与联合函数兼容：执行报告

- 任务 ID：`U1H6_PRODUCT_VALUE_DETERMINED_PROCESSING_MAPPING_AND_JOINT_FUNCTION_COMPATIBILITY`
- 角色：B/C/Codex（执行与证据提交；待 D 独立审计、A 裁决）
- 输入基座：`9c74e4cd052588cbb79ad747be29e139ccc33d51`
- 预注册（先单独提交并推送，之后才有任何 U1H6 机器转移）：`a53351fb1b7578cdd6ed35d7d3625b335392c50f`
- 冻结基座：`bases/U1-R/` 未改；固定原档 `artifacts/U1_R_G1/world.jsonl.gz` 未改（SHA256 `4b938e583df5334783964badc241ccb0b234dada79842f7012c4936964fab04c`）；未触碰 `uh2_i08_v8_target_fixture_g8zr8pk8/`。
- 执行类型：固定已提交合法输入上的有限工程计算；**非自然原始开局/非自然/非合成/非旧代数重跑/无预算或 READY 声明**。

## 1. 预注册与原始证据

预注册文件（均在 `a53351fb` 提交）：
- 契约：`artifacts/U1H6_PRODUCT_VALUE_DETERMINED_PROCESSING_MAPPING_AND_JOINT_FUNCTION_COMPATIBILITY/U1H6_PREREGISTRATION.md`（SHA256 `cf3dd6f6107304e85895bea5234503ea414c242e208cbd866205eee40f05db3e`）
- 独立候选：`.../candidate/candidate_mav1.py`（SHA256 `8f91f1096c69bfdcd1b92bc3ef94a19864f28e3b4f9c9db344dae226383d9cdf`）
- runner：`.../u1h6_runner.py`（SHA256 `7f9dbeb41ac2475fcd6c603845754a0b70c0d8d1af463e25b25188c407b479a0`）
- pins：`.../u1h6_pins.json`（SHA256 `4d2d0546c5526244f9e236ed5f4ed9d88c187d6d0b4797811d9eed4d8b8d50c2`）
- runner 执行前以 `U1H6_PREREG_COMMIT=a53351fb...` 运行，fail-closed 核验：提交存在、四预注册文件相对该提交无差异、G1/7 个冻结源文件/契约/候选/runner 的声明哈希逐一相等（`pins_ok=true`）。

固定矩阵仅复用已提交 G1 `idx=288`（tick 4449，compat，segment `000000075617-000000075888`）一个固定合法起点（不新增样本点），3 臂 × 4 步 = **12 转移**，tick 4450–4453：
- `baseline_current`（冻结 `u1r.step`）
- `candidate_mav_actual`（`U1-R-MAV-1`，actual 模式）
- `candidate_mav_variant0`（同构建模，源材料值反事实 `(v+1)%3`）

运行后未修改契约/候选/runner/判据/参数；未扩窗、未隐藏重跑；仅一次执行并生成：
- `u1h6_result.json`（SHA256 `c96ff40f05ccb9e2c40cfd1cb75f14adbc82ff1e5276b22b72651490092521e6`）
- `u1h6_events.jsonl.gz`（SHA256 `e4425b89bc796d44e944d4ce399b7fe651339bd8a4dd44bb27be42c896c841f8`）

## 2. 实际执行结果（FACT）

runner 打印与结果 JSON：`status=U1H6_PREREGISTERED_MATRIX_NO_POSITIVE_CHAIN`，`errors=[]`，`transitions=12`，`all_baseline_identity_ok=true`，`positive_chain_openings=[]`。baseline 臂紧随 4 条 G1 记录在 tick/before/after/status/accepted/offered/relation_changes/pre_rel/activation/conflict/cost 上逐字段一致。

### 2.1 tick 4450（step 0）实际值语义（FACT）

- 冻结一阶（与 baseline 相同）：3 条旧 WRITE 被接受——`(0,52)`、`(0,56)` 写 `(2,9)=0`，`(1,56)` 写 `(1,27)=2`。原 `X_0[1,27]=0`，被一阶改为2；普通材料字段 `[1,27]` 是真实产物结构值。
- 一阶未接受但已 offered 的 `READ@64/68/72` 原来读取 `[1,27]=0`（候选源字段确为 offered reads 中的材料字段）。
- **actual 臂**：源值2选择 `P0=2`；映射后三条 READ 消费源 `[1,27]=2`，目标读绝对字段 `[1,11]`（材料偏移2）值0，写 `(1,R0)=(1,4)=0`。最终接受 `3旧+3新`，无冲突拒绝；`rows[1][4]` 从2变0；额外成本 `30 = 3×(1+9)`，总成本 `29295 = 29265 + 30`。
- **variant0 臂**：源值反事实为0，选择 `P0=0`；三条 READ 消费源 `[1,27]=0`，目标读 `[1,9]`（材料偏移0）值2，写 `(1,4)=2`。最终接受同样 `3旧+3新`，无冲突拒绝；该步最终 rows 与 baseline 相同（`R0=2`）；额外成本30，总成本29295。
- 两臂 `pre_rel/history/delta/active/first_pass_accepted` 相同；源值2 vs0、目标地址2 vs0、目标读、writes、最终 `rows[1][4]` 0 vs2 均不同；旧一阶关系与旧 writes 在两臂均保留；目标读写值来自选中的普通材料值，非 accepted 名单/同值写/成本/digest 假象。
- 通用冲突：候选采用对称全写入者冲突（冲突字段的旧/新写入者全部拒绝，无固定旧优先）；本步无冲突拒绝；纯函数自检旧/新冲突写不同值时两者都被拒绝（`both_writers_rejected=true, no_old_priority=true`）。

### 2.2 同一历史后续（FACT）

- actual 与 variant 各自 4 步 `before` 链连续、均 `COMMIT`；step 1/2/3 两臂均有非空 writes 的被接受生产（accepted 数 4/8/7），`relation_changes` 因值差继续不同（例如 step 1 实际 `[1,2]:18→47`，变体另含 `[1,4]:2→1`；step 2 实际 `[0,4]:0→2,[1,4]:0→2,[1,56]:2→0`，变体 `[1,4]:1→2,[1,56]:2→1`）。step 0 的 `R0` 差延续到 step1（实际 `R0_1=0`，变体 `R0_1=1`）。
- step 3（tick4453）出现第二个映射：源 `[1,56]` 实际值2，actual 写 `(1,4)=2`，variant 写 `(1,4)=1`；但该步已处两臂历史分歧后，且为窗口末步。

## 3. 预注册判据逐项（按原样记录，无后改）

| 判据 | runner 结果 | 细节 |
|---|---|---|
| C1 真实消费材料值 | **false** | runner 实现 bug：内存中 `source_field` 为列表 `[1,27]`，offered reads 字段为元组 `(1,27)`，直接 `==` 得 false；`c1_details` 的其他实质子项全部 true（材料字段、一阶改变、消费值=rows1值=selected、accepted、目标读选地址、writes非空）。账本/静态测试独立确认 offered 确实读 `[1,27]=0` 且映射消费/写出正确。 |
| C2 值依赖有效后果 | **true** | step0/step3 均有最终 rows 实际差分（step0 `[1,4]:2→0` 实际 vs 变体2）及源值/目标读/writes 不同；实际 vs baseline 也有 `[1,4]` 差（2→0），变体 step0 rows 等于 baseline。 |
| C3 通用规则下旧关系保持 | **false** | step0/1/2 通过；step3 失败仅因预注册要求“所有映射步骤 `first_pass_accepted` 等于 baseline 同 tick”，而 step3 已在状态分歧后；step3 的旧关系包含、旧 writes 保持、无冲突拒绝子项仍 true。对称规则自检通过。 |
| C4 材料值反事实 | **false** | step0 通过（同前像/历史/差分/旧关系；源值2 vs0、目标、writes、rows 不同）；step3 失败因预注册要求所有映射步骤两臂 `pre_rel/history/delta/first_pass_accepted` 相同，而 step3 是分歧后的后续步骤。 |
| C5 连续后继 | **false** | step0 通过（后续 step1/2/3 两臂 `COMMIT`、before 链连续、writes>0）；step3 失败仅因它是窗口最后一步，无 later 步。 |

**结论（B/C/Codex，有限）**：正式预注册矩阵结果为**阴性/无阳性链**（`positive_chain_count=0`）。但原始账本显示，在固定 step0（tick4450）上，材料值 `2 vs 0` 确实通过真实消费的源字段与选定 `P0` 地址改变了目标读、写入值和最终有效状态 `R0`（0 vs2），旧一阶接受关系在两臂均保留且产生旧写值，且后续历史连续并继续分叉。正式阴性来自：①runner C1 的 list/tuple 比较实现错误；②预注册把 C3/C4/C5 的“映射步骤”条件误施加到状态已分歧/窗口末尾的 step3，导致合取过宽。按规则未运行后修改 runner/判据/结果、未重跑；这是本轮控制缺陷，需原样交 D 审计与 A 裁决是否另开更正任务，不能把局部观察改称预注册阳性。

## 4. 成本与边界

- 成本显式分账：baseline 每步29265；actual/variant 在映射步（step0、step3）总成本为 `29295 = baseline 29265 + 额外30`（`mav_extra_cost=30=3×(1+9)`），非映射步（step1/2）额外0、总成本与 baseline 同步为29265。格式化为 `cost = base_cost + history_fixed_cost + compare_cost + mav_extra_cost`，静态测试逐事件核对通过。
- 边界：仅12次固定合法状态/固定 tape 的工程转移；不证明自然原始开局、自然谱系、M9/H2、Stage9/10、D04，也不构成自然计算或自然选择。不扩 U1H5 样本、不重复其 SEAL 链、不调 RT-1、不修执行器门禁。未验证 A/D 审计通过；当前状态为提交后待 D 独立审计与 A 裁决。

## 5. 提交文件与复算入口

- 预注册提交 `a53351fb1b7578cdd6ed35d7d3625b335392c50f`（先于执行）：契约、候选、runner、pins。
- 结果提交（本提交，后于执行）：`u1h6_result.json`、`u1h6_events.jsonl.gz`、`test_u1h6.py`、本报告、数学说明 `mathematics/U1H6_PRODUCT_VALUE_DETERMINED_PROCESSING_MAPPING_AND_JOINT_FUNCTION_COMPATIBILITY.md`。
- 静态复算：`python3 -I artifacts/U1H6_PRODUCT_VALUE_DETERMINED_PROCESSING_MAPPING_AND_JOINT_FUNCTION_COMPATIBILITY/test_u1h6.py`（10项通过；只读账本/结果/pins/G1，不执行机器转移）。预注册 runner 若复算需保持 `U1H6_PREREG_COMMIT=a53351fb...` 且注意不得作为新机器转移重复启动；本次仅一次运行。
