# U1 未来状态闭包：Codex 有限工程计算校验 RUN

- 任务：U1 未来状态闭包（phase-state contract）的有界工程计算校验。
- 角色：Codex（有限工程计算；不改冻结物理，不做科学裁决）。
- 输入提交：`d4c8e95e559a95cd2dac9326ed7b5cba6ced66bf`（`A: accept independent audit and authorize bounded Codex engineering validation`）。
- 依据：`decisions/U1_FUTURE_STATE_CLOSURE.md` 第 27 节；`science/U1_FUTURE_STATE_CLOSURE_AUDIT.md` 第 2/3 节；`science/U1_PHASE_STATE_CONTRACT.json`；本目录 `HANDOFF.md`。
- 范围：仅本任务范围内的最小工程修复（`engineering/interfaces/incremental_checkpoint.py`）与 `engineering/interfaces/` 下新增/扩展的校验器与测试；证据归本目录。不更新 `CURRENT.md` / `HANDOFF.md`（属 A）。

## 环境与输入（冻结、固定）

| 项 | 值 |
|---|---|
| Python | 3.13.5（canonical verifier 强制精确版本） |
| 基座 profile | `U1/G14-J/historical-bootstrap-path-b` |
| 源码 pin | `510d1520f` |
| 冻结镜像清单 SHA256 | `4c1cdab79e213d7331be7784c9a98a5106ba4f49d90767918524dcb4aa4e5de3`（119/119 文件） |
| 冻结 Python 聚合 SHA256 | `830efee83826ff4c863e059dc9b9f17825054ea45bb47bb34dc5ba80c2494cd6`（91 文件） |
| 真实机器初始态 | `"0"*48`（BootstrapPool 默认 44 零程序） |
| 有界测试磁带 | `repeat("乙丙丁甲", 100)`（400 trit，合成固定输入；不作自然输入搜索/历史重放） |
| TTL 测试 | `ttl=20`，在 tick 20 触发 2 次 TTL 删除（见下） |

## 命令与结果

| # | 命令（在仓库根，PYTHONPATH 见各行） | 结果 | 证据 |
|---|---|---|---|
| 1 | `python3 tools/verify_g14j_e4i.py` | **PASS**：119/119 raw、91 Python、47 tests、五切点 `full_state_equal=True` | `baseline_verify.log` |
| 2 | 静态校验器（修复前）`PYTHONPATH=engineering/interfaces:engineering/observation:mathematics:bases/U1/G14J:bases/U1/G14J/source python3 engineering/interfaces/u1_phase_contract_validate.py --out …` | `status=CONDITIONAL_OPEN`，41 阶段、8 BLOCKER、**8 OPEN**（7 契约修订项 + `C9_delta` 缺口） | `contract_validation_prefix.json` |
| 3 | C9.delta 反例（修复前）`PYTHONPATH=engineering/interfaces python3 artifacts/U1_FUTURE_STATE_CLOSURE/negatives/replay_manifest_tamper_fixture.py` | **4/4 ACCEPTED**（run_id / 内部端点 / 行数 / 最终边界；文件 SHA 全有效，仅伪造 manifest 元数据） | `negatives/negatives_prefix.log` |
| 4 | 最小修复 `engineering/interfaces/incremental_checkpoint.py` | `replay_from_manifest` 增：manifest.run_id=checkpoint payload.run_id；逐段 CSV 实际端点/行数 vs manifest；重建终点=manifest.current_next_tick | diff（见下） |
| 5 | C9.delta 反例（修复后） | **4/4 REJECTED** | `negatives/negatives_postfix.log` |
| 6 | C9.restore/capture 边界 `PYTHONPATH=engineering/interfaces:bases/U1/G14J:bases/U1/G14J/source python3 artifacts/U1_FUTURE_STATE_CLOSURE/negatives/restore_capture_boundaries.py` | **PASS**：capture 矩阵（fresh=ACCEPTED，stepping/ran/空 run_id=REFUSED）；restore 失败-已变更（capacity 被写入、cursor 已推进、无回滚） | `negatives/restore_capture_boundaries.json` |
| 7 | 静态校验器（修复后） | `C9_delta_replay_checks_manifest_semantics` = **PASS**；`source_refs_identity` = OPEN（仅 `incremental_checkpoint.py` 的 pin 因授权修复而过期，需 C re-pin）；其余 7 契约修订项仍 OPEN | `contract_validation_postfix.json` |
| 8 | 有界真实机器 `PYTHONPATH=engineering/interfaces:engineering/observation:bases/U1/G14J:bases/U1/G14J/source python3 artifacts/U1_FUTURE_STATE_CLOSURE/tests/bounded_real_machine.py` | **5/5 PASS**，引擎步数 **1258 ≤ 10000**，每臂 ≤ 300 拍 | `bounded_real_machine.json` |
| 9 | 回归 `python3 -m unittest engineering.interfaces.test_incremental_checkpoint engineering.interfaces.test_u1_phase_contract_validate` | 15 tests **OK**（增量 7 + 契约 8） | 命令输出；并被 #1 全量覆盖 |

## §27 四步覆盖

| §27 步骤 | 覆盖 | 证据 |
|---|---|---|
| 1 基线/manifest/MRO/profile/Python/输入 + 现有测试 | ✅ | `baseline_verify.log`（MRO/镜像/五切点） |
| 2 最小静态校验器 + 41 项矩阵 + 8 BLOCKER 定向检查；如实报 OPEN 不强行变绿 | ✅ | `u1_phase_contract_validate.py`、`contract_validation_prefix/postfix.json`、`test_u1_phase_contract_validate.py` |
| 3 工程反例复现（C9.delta run_id/端点/rows/实际终点；C9.restore 失败-已变更；C9.capture ran/stepping 矩阵）+ 已复现缺口最小修复并回归 | ✅ | `negatives/*`、`engineering/interfaces/incremental_checkpoint.py`、`test_incremental_checkpoint.py::ManifestMetadataTamperTests` |
| 4 固定输入/配置真实 BootstrapPool 有界测试：非干扰、完整 checkpoint/增量、步边界可恢复、post_tick 拒绝、TTL 前后、续跑同态；≤1000 拍/臂、≤10000 步 | ✅ | `tests/bounded_real_machine.py`、`bounded_real_machine.json`（1258 步） |

## 有界真实机器结果（摘要）

- **非干扰**：控制组 vs `PhaseObserverMixin` 观察者，300 拍逐拍全状态相等；1500 次相位回调严格按五相序；无额外实例属性；RNG 状态逐拍相等（观察者未取随机、未改物理）。
- **checkpoint/续跑同态**：tick 300 捕获、fresh util 恢复后 100 拍逐拍全状态相等。
- **增量封存**：checkpoints `[0,40,80,120]`、段落 `[(0,40),(40,80),(80,120)]`；`replay_from_manifest` 与完整 checkpoint 逐字节等价；恢复态相等。
- **步边界/post_tick 拒绝**：相位钩子（含 `post_tick`）内 capture 全部 `REFUSED`，因引擎在 `step()` 的 `finally` 才清 `_stepping`——即 `post_tick` 相位不等于可检查点边界；`step()` 返回后的真实边界 capture 全部 `ACCEPTED`。
- **TTL 前后**：`ttl=20` 于 tick 20 删除 2 个节点；在 tick 10 捕获、恢复后 tick 20 的 `removed` 逐项相等。

## 8 BLOCKER 现状（工程 vs 契约）

- **C9.delta**：工程缺口已复现（修复前 4/4 被接受）→ 最小修复 → 修复后 4/4 拒绝；校验器 `C9_delta…` 由 OPEN 转 **PASS**。
- **C9.capture**：真实代码守卫正确（矩阵：只有 fresh/between-ticks 接受；stepping/ran/空 run_id 拒绝）；契约 JSON 守卫文字仍歧义 → **契约修订 OPEN**。
- **C9.restore**：真实为非原子、失败不回滚（已复现失败-已变更）；契约须声明「失败丢弃目标」→ **契约修订 OPEN**。
- **C0.init / C0.local / C6.write / C6.live_child / C8.seal**：静态校验器按 D 裁决如实报 **OPEN**（write_set 传递摘要、输入类需含 b、old max_nodes/len(nodes) 读、分析谓词非 FACT_STATIC 等）→ **契约修订 OPEN**，交 C。

即修复后 open_checks = 7 个契约修订项 + `source_refs_identity`（授权修复导致的过期 pin，需 C re-pin）。

## 结论与边界

- **结论（工程门禁，非科学裁决）**：§27 范围内有界工程校验完成。C9.delta 的 manifest 校验缺口已由反例复现、最小修复并回归；真实 BootstrapPool 的非干扰 / checkpoint / 增量封存 / 步边界 / TTL / restore-capture 边界全部通过。**不改变任何科学结论与阶梯**，Draft PR #1 不合并。
- **边界**：全部为 `ENGINEERING_FIXTURE`，固定初始态 `"0"*48` + 合成重复磁带；不搜索自然输入、不做自然历史重放或因果反事实；不改冻结 U1/L567 物理；restore 失败原子性仅测试并声明「丢弃目标」；Python 3.13.5 pinned。
- **遗留**：7 个契约修订项 + `incremental_checkpoint.py` 的 blob re-pin → 交 C 修订 JSON。D 需对本提交重审差异。

## 工程改动（最小）

| 文件 | 变更 | 新 git blob |
|---|---|---|
| `engineering/interfaces/incremental_checkpoint.py` | `replay_from_manifest` 增加 manifest↔file↔checkpoint 交叉校验；新增 `_segment_row_stats`（含 `csv.field_size_limit` 提升） | `3a8e6c2f850c342b61ef2056994c4187070d0080` |
| `engineering/interfaces/test_incremental_checkpoint.py` | 新增 `ManifestMetadataTamperTests`（run_id/内部端点/rows/最终边界 4 例） | — |
| `engineering/interfaces/u1_phase_contract_validate.py` | 新增静态校验器（只读契约，不改契约） | 新增 |
| `engineering/interfaces/test_u1_phase_contract_validate.py` | 校验器测试（结构性、8 blocker、契约 OPEN、C9.delta PASS、唯一 blob 偏移） | 新增 |

## 待办 / 下一角色

- C：修订契约 JSON 的 7 个 Open 项；re-pin `engineering/interfaces/incremental_checkpoint.py` 新 blob。
- D：对本 Codex 提交做独立审计（绑定精确 SHA）。
- A：更新 `CURRENT.md` / `HANDOFF.md` 并就 C 最小修订与 D 核验作裁决。
