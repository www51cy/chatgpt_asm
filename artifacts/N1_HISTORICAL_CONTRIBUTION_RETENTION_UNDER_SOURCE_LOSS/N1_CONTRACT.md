# N1 失源历史贡献保持与后继复用：契约与交付边界

- 任务：`N1_HISTORICAL_CONTRIBUTION_RETENTION_UNDER_SOURCE_LOSS_AND_SUCCESSOR_REUSE`
- 角色：B 数学 + C 机器/实验分析 + Codex 工件（`artifacts/N1_HISTORICAL_CONTRIBUTION_RETENTION_UNDER_SOURCE_LOSS/`）
- 输入基线：`main` `1a4a48bb4738844c46a3c80039dc7e8cfc110492`（A 授权绑定；开启 `24e556d9257d0c0a58c71e59c3093816ac863f1d`）
- 固定输入：冻结 `bases/U1-R/src/u1r/`、固定 M8 源码、D L1/L1/K1/D K1/M1–M8/F1/F2/G1/H1/J1 原件与归档；47 项文件 pins 精确 SHA256 核对（见 `n1_result.json:evidence_gate.pins`）。
- 运行边界：`natural_run=false`、`ready_to_run=false`、`new_whole_machine_candidate=false`、`native_step_calls=0`、`fixed_archive_replay_steps=0`；54 个合成合法夹具均为工程/合成、非自然历史/非自然可达。未调用 `u1r.step`/M8 candidate step；未改冻结基座/旧证据/A 专属文件；未触碰未跟踪目录 `uh2_i08_v8_target_fixture_g8zr8pk8/`。

## 交付文件

- `n1_retention_checker.py`：固定证据/真实归档门禁（修复 D-L1-04）、合成合法夹具、实际 R 计算、有序源→successor q=Z 形成、三种源消失模式、实际下游 production/feedback 材料写入、负控、来源/版本边界。
- `test_n1_retention.py`：断言测试，`python3 -I` 返回 `N1_TESTS_PASS`。
- `n1_result.json`：完整机器可读结果（严格 JSON，无 NaN/Infinity）。

## 核心契约结果

1. **D-L1-04 修复**：N1 实际入口对真实 `artifacts/U1_R_G1/world.jsonl.gz` 调用 `k1.check_archive`（gzip/logical SHA/320 unique records 通过）；临时仅保留首行的归档被拒绝（`first_row_only_archive_rejected=true`）；空证据根/无关替换/缺归档均拒绝。这是实际入口内嵌修复，不另开门禁轮。
2. **源消失历史聚合原型**：在合成合法冻结 `HistoryWorld` 对中，M8 纯 `runtime_operand` 内部实际计算形成 R=(2,0,0)/(1,0,0)，不传外部 expected_R、不存 R 材料；形成阶段要求恰好两个 signed source units，验证每个 source product 等于实际 R 下冻结 `eval_rule(p,R)`，按 base 顺序取有序 `x,y`，写 successor signed unit `q=x+2y` 到现有空白 span base24，更新 org markers；source units 局部 p/f/check/product 不变。
   - 源消失模式：release（删两 source unit span，仅留 successor）、hole（source product 置 HOLE）、replace（source product 置固定 `(0,0,0)` 对）；均不改 successor q。formation/release/downstream 均通过冻结 `World/HistoryWorld` 合法性与严格 checkpoint 往返。
   - 下游实际生产：用另一个合成合法状态对内部计算下游实际 R（R200 下游 `(0,0,1)`；R100 下游 `(0,1,0)`，不同于形成 R），对 release 后唯一 successor 执行 M8 式 production+feedback：product 三格实际写入材料（非 HOLE）、feedback 接受并写回 token/ack、识别仍为 `[24]`。
   - 54/54 夹具（R=(2,0,0) 固定 b 变 a 27；R=(1,0,0) 固定 a 变 b 27）：`distinct_q_historical=27`、`distinct_historical_downstream_product=27`、下游材料 product 三格 distinct27 且全部非 HOLE、feedback 接受；源在场 direct reader 与 q 一致 27/27；release/hole 后 direct reader 不可用 27/27；固定 replace 后 direct reader 仅 1 个常数 q（hist依赖丢失）而 successor 仍 27；移除 successor 后识别空、输出丢失；交换有序源仅 x=y 时同值，swap 改变 q 计数 26/27（每 R）。实际下游 R 与形成 R 不同仍保留 27 关系，显示 R 来源/窗口按状态内部计算而非侧块/外部参数。
3. **负控**：第三完整 product 通道 54/54 拒绝（`source_unit_count_not_two`）；篡改 source product 值相对实际 R 下 `eval_rule` 不符 54/54 拒绝（`source_product_rule_mismatch`）；对 R200/R100 各样本测试 26 个其他实际 R 状态对共 52 次，错实际 R 被接受 0；API 无 expected_R 参数、无 R 材料侧块。
4. **成本（抽象材料赋值计数，非 D04）**：形成 unit 9 赋值 + markers 全部 6 赋值 + 下游 production 4 赋值 + feedback 2 赋值 = **21 次/夹具**（含 6 marker 全赋值，修复 D-L1-03 的 37 非 39 计数问题）；source-release 反事实清除 24 格另记；direct reader 读6；每次 runtime_R 重算扫描184 材料/H 格，本原型每夹具形成+下游各一次=368，M8 未独立计价；D04/credit 未闭合，不能把21当已闭合成本。
5. **严格来源/版本边界（未完成完整认证）**：q=x+2y 只保留 27 聚合态，729 有序产品对有27原像/每q纤维27；要额外认证有序产品对至少还需3 trits=27状态，而 canonical7 布局仅余2格=9态；unit p/f/check/markers 被 signed recognition/feedback 占用，product 三格被下游 production 覆写，冻结 H 非免费存储，完整状态无事件日志/版本/来源凭据字段。因此 N1 交付的是**有界合成失源聚合保持与真实下游材料 production/feedback 原型 + 严格来源/版本不足界**，不是完整有序来源/生产版本/轨迹认证；完整认证需改变状态/关系语义或显式版本化存储并证明旧功能/资源/仲裁/成本，不自动扩92格/槽/标签。
6. **状态**：`N1_SYNTHETIC_SOURCE_LOSS_RETENTION_WITH_PROVENANCE_BOUNDARY_DELIVERED`；非科学最终验收、非自然可达、无 `READY_TO_RUN`，后续需 D 独立审计/A 裁决；若升级真实候选/原生运行须另交精确候选提交、合法完整前像、固定预算/停止条件并单独授权。
