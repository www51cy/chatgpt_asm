# WN1 v2 — 固定宽字符自然组织鉴别：观测/证据层预注册修订（§56 step 1）

任务 ID **WN1**；角色 **Codex**；授权来源 A §56（提交 `0323c06`）— **只**授权对 §55 原预注册做一次零机器拍修订，用于闭合 D 在 `science/U1_WN1_PREFLIGHT.md`（远端 `b90bbeb`，审计 HEAD `a490e68`）标出的五个开工阻断；**不**新增任何自然运行许可。

依赖链：**Codex 零拍预注册修订（本件）→ D 对新精确预注册 SHA 复核并（才）出 READY_TO_RUN（`science/U1_WN1_PREFLIGHT_V2.json`）→ Codex 一次自然计算 → C 解释 → D 审计 → A 最终裁决**。

**Step 1 不执行任何机器路径**：零 step / 零原生 fetch / 零恢复 / 零自然或反事实计算 / 零门前像或输入搜索 / 零引擎导入。§55 的预授权**仅在 D 对精确 v2 预注册 SHA 出具 READY_TO_RUN 且全部固定文件未变时**才使一次自然计算生效；否则 BLOCKED 返回 A。

## 0. 与 §55 (wn1/) 的关系 — 只改观测层，不改物理

- `wn1/`（v1，提交 `a490e68`）**原样保留，不运行**。本 `wn1_v2/` 是**修订候选**，不是并列第二预注册；一旦 D 准入，被准入的只是 v2 这一份。
- **授权 ID 不变**：`AUTHZ_ID="WN1-NATURAL-ORG-2026-12"`。新代码目录**不是**新的一次运行许可，也不改写历史账。
- **绝对运行目录不变**：`RUN_DIR=artifacts/U1_FUTURE_STATE_CLOSURE/wn1/run`（原目录）。一次性标记落在原目录，身份与原 §55 预注册一致。
- **输入磁带按原路径/哈希引用，不复制、不替换**：`artifacts/U1_FUTURE_STATE_CLOSURE/wn1/input_tape.txt`，sha256(utf8)=`5878da354a3d0cc1c78ae19c5b3e281b474aff7c63e2eab971746e2f5a082804`，60000 标量、无末尾换行。v2 不持有第二份磁带。

## 1. 冻结物理（与 §55 逐字一致，不改）

- 引擎：`BootstrapPool`（path-b historical candidate；`source_pin=510d1520f`），`input_law="historical"`，`reference=False`。
- 初态 `"0"*48`，初程序 `"0"*44`，`capacity=3`，`ttl=20000`，`budget=60000`。
- 默认机制全部不变（`bootstrap._MECHANISMS`：scheduler=uid、seed=960096、mode=repair、arm=default3、gate_isa=simultaneous、release_on_full、completion_entry、local_next、relative_flow、normalize_operands、soft_failures、persistent、protection 等）。
- 一个创始者、一个独立实例；无人工材料 / pair、无恢复、无反事实、无候选物理、无附加 fetch、无 `run()`、无冒烟、无输入搜索。
- 预期 MRO（15 类，首 `asm_core.bootstrap.BootstrapPool`，末 `builtins.object`）与 `step_fn=asm_core._bootstrap.state.candidate_step` 的**完整声明**见 `SOURCE_IDENTITY.json`；D 静态核对，真实运行启动时**零拍再核**。v2 的 MRO 声明与 v1 相同（原物理不变）。

## 2. 输入（同 §55，不复制）

同 §0 末条：引用原 `wn1/input_tape.txt`。64 字原料、`(seq*938)[:60000]`、无分隔/标点/换行、不换字不筛选；64 个不同标量、63 个不同有效类、全 24-bit。有效类 `sigma(ch)` 与冻结 `input_domain/law` 仍为权威，本地统计仅描述性（见 `SOURCE_IDENTITY.json.tape`）。

## 3. 预算与停止（固定常量，不变）

| 项 | 值 |
|---|---|
| 唯一自然 run 上限（step 尝试） | 60000 |
| live 机会上限 | 180000（3 × 60000） |
| 实际槽 | 另计（本 harness 不改） |
| 额外机器 step | 0 |

达到上限 / 无 live / 首次异常（`BaseException`）/ 证据关键断裂（`EVIDENCE_BREAKAGE`）**立即停**，不因阴性/阳性/出生数延长。§56 **不消耗**任何机器 step。

## 4. D 五个开工阻断的 v2 修订（本修订的全部实质）

D 对 v1 的 BLOCKED 列出五项（见 `science/U1_WN1_PREFLIGHT.md`）。v2 **只改观测/证据层与启动顺序**，逐项闭合如下；物理、输入、授权、预算不动。

### (1) 关系序列化恒为 null → 改为类型感知的关系行
v1 的 `_EvidenceWriter` 只接受 `list`；原生 `validated` 是 `set`、`leases` 是 `dict`，于是每一条新关系序列化为 `null`。v2 改用已被接受的只读
`engineering/interfaces/state_runtime.capture_relation_rows`，它按**真实状态类型**读出并发出带类型的关系行：
`ancestry / child_pointer / validated_copy / program_lease / register_source`。
- 逐拍写出关系**增删增量**（`op=add/remove`，以整行去重），使创建与失效都可见；完整关系态另由原生 checkpoint 承载。
- `blocks`（实际阻断）是原生 `list` 流，与关系“存在性”分开保存，二者不互替。

### (2) 逐拍守卫不再信任自报计数 → fail-closed
v2 每拍**重核**而非采信自报：92 格合法域、live/pending 约束、UID 与实际槽唯一性（`trace/flow/copy` 后缀唯一性，`reuse` 是标量计数器、**不**由事件计数再推）、事件 key/arity/tick、原生后缀单调性、cursor、容量/尝试上限。
缺失必需流 = `EvidenceBreakage`（**绝不**静默 `None`），且 **raise 而非仅声明**。

### (3) 出生 checkpoint + 有界分段
v2 使用已被接受的 `engineering/interfaces/incremental_checkpoint.IncrementalCheckpointWriter`（首拍全量 checkpoint + 区间全量 checkpoint + 无损 SHA 绑定增量段），并额外在**每个出生 tick 写显式全量原生 checkpoint**（同一 tick 的全部出生绑到同一边界 + 全部出生键，见 `birth_index.jsonl`），再加显式终态全量 checkpoint。每个产出文件登记 size + sha256，强制单文件/卷 ≤ 100 MiB。

### (4) 首次异常守卫 → 保存而非丢弃
任何异常：保存**最后合法边界**、异常后部分节点、全量原生关系、cursor、失败 tick/ordinal，标记 `PARTIAL`；**绝不**对被 `_ran` latch 的池调用正常 capture；首因不被后续覆盖（first-reason-wins）；退出非零。

### (5) 启动 / 身份顺序
v2 **先**验证 D gate 报告（`READY_TO_RUN`，且 `audited_commit` 是 HEAD 祖先）、以及每个固定文件的 **raw sha256 + git blob sha** 绑定，**之后**才做任何引擎构建或可覆写日志；随后校验合法运行目录；随后取 `O_EXCL` 一次性标记（任何构建前拒绝二次启动）；随后复检 119 镜像；随后零拍构建引擎并复核 MRO / `step_fn` / `profile_record` / tape。预算与 ordinal/tick 严格 `int`（拒 `bool`）。

## 5. 运行入口（单入口、固定次数，非通用平台）

`run_wn1.py` 顶层**只导入标准库**；引擎、原生 checkpoint、纯 decoder 全部**惰性导入**，只有 `real_main()` 在 D 准入后执行一次。启动顺序严格为：
1. `assert_authorized_paths(RUN_DIR)` — 拒任何非冻结绝对目录；
2. `verify_prereg_binding(PREREG_PATH)` — 重算五个被绑定文件的 sha256 与 `PREREG.json` 比对，任一不符 → `BlockedError`；
3. 载入并 `verify_gate_report` — verdict=`READY_TO_RUN`、`audited_commit` 为 HEAD 祖先、文件集精确、raw+blob 非空且相符、固定文件工作树干净；
4. 只读校验输入磁带（长度 + sha 不变）；
5. `makedirs` 后取 `O_EXCL` 一次性标记（已存在即拒，早于任何构建）；
6. 复检 119 镜像（原字节）；
7. `bind_real_engine` + `BootstrapPool(...)` + `verify_runtime_identity`（零 step）；
8. `RunDriver.execute()` 单次自然运行。

- **一次性外部启动标记**：`<RUN_DIR>/<authz>.RUN_STARTED`，`O_CREAT|O_EXCL`；二次启动/重启/重置/删除均被拒（删除属 OS 级动作，在承诺之外，非沙箱）。
- **逐 step 持久账本**：每条 `{"ordinal":int,"tick":int}`，step **前**写、`flush`+`fsync`；ordinal 连续 1..N、tick=ordinal-1、类型严格 `int`（`bool` 拒），非法即 `LedgerError`。
- **停止 / 异常日志**：`<authz>.STOP.json`（首因锁定）、`<authz>.EXCEPTION.json`、`<authz>.PARTIAL.json`（异常后证据）。
- **零拍身份再核**：`verify_runtime_identity` 在一次性标记与首 step **之前**核 119 镜像原字节、实际 MRO / `step_fn` / `profile_record` / tape sha；任一不符即停并交 BLOCKED。

## 6. 科学证据范围（真实运行，step 1 不产）

- 逐拍完整 92 格节点及执行字段（节点 CSV，`ROTATE_TICKS` 分段轮转）。
- 原生 `events/trace/flow_events/soft_events/provenance/copy_checks/blocks/generic_writes/revivals/removed/validated/leases/reg_source` 的变化按**新增后缀/类型感知增量**保存（关系用 §4(1)）。
- 逐拍预算/原生后缀/合法域即时核验（§4(2)）。
- 首拍、每次出生后边界（§4(3) `birth_index.jsonl`）、终态原生 checkpoint；无损增量 store 可 `replay_from_manifest` 复原终边界（`next_tick`）。
- 门阶段前像 / 实际取指原字若只能从边界推导，标 **DERIVED** 或 **UNKNOWN**，**禁止称 DIRECT**。
- 完整原生终点账本、调用日志、输入、SHA256、固定复算入口、RESULT；单文件/卷 ≤ 100 MiB。

## 7. 候选选择（预注册，不强行阳性，同 §55）

最早完整自然事务中有实际保护或其他已明确真实功能消费者的**旧角色**；后继不同角色候选按首次形成 tick / UID / 地址稳定排序。若无可分离旧新角色或合法因果切点，记 **NOT_IDENTIFIABLE / NOT_REACHED**，不换输入、不扫谱系。不以同类 pair 再生、材料值保持、单次出生、时间先后充当因果。

## 8. 诚实边界（保持 OPEN）

- 本 harness 只管控经其入口的调用，**不是**任意外部程序 / OS 篡改的沙箱；可信执行者 + 固定目录边界。
- 非干扰、真实阶段捕获、实际恢复、异常机器侧部分副作用封存——**不能靠模拟验收**，保持 OPEN；模拟测试只证明**控制/证据层**逻辑，不证明引擎行为。
- 旧 OPEN 不因路线切换消失。
- 门禁专项已 FAIL 结项：**不**复用未验收通用 `effective_execution_gate` / `budget_gate`；**不**做门前像搜索。
- **step 1 零机器拍**：不构建引擎、不 step、不 fetch、不恢复、不搜索输入或门前像。

## 9. 复算（纯；无引擎，零机器拍）

```bash
cd /root/chatgpt_asm/artifacts/U1_FUTURE_STATE_CLOSURE/wn1_v2
python3 -m unittest test_wn1_v2 -v                 # 38 OK，纯模拟，不加载 engine
python3 -c "import run_wn1 as w, json; print(json.dumps(w.static_source_identity(), ensure_ascii=False, indent=2))"
python3 -c "import run_wn1 as w; p=w.verify_prereg_binding(); print('prereg binding OK', p['task'])"
python3 -c "import run_wn1 as w; print(w.mirror_identity()); print(w.tape_identity())"
sha256sum -c SHA256SUMS                            # 本目录全部产出与记录一致
```

## 10. 预注册内容哈希

`PREREG.json` 冻结**五个**不可变文件的 sha256：`input_tape`（引用原 `wn1/input_tape.txt`）、`protocol`（本件）、`runner`（`run_wn1.py`）、`manifest`（`permission_manifest.json`）、`source_identity`（`SOURCE_IDENTITY.json`），并绑定 `task / authz_id / run_dir`。**不含 `PREREG.json` 自哈希**（避免自指）。预注册后不得改运行代码 / 初态 / 协议 / 清单 / 身份；改动返回 A，D 的 READY_TO_RUN 只对精确 v2 预注册 SHA 有效。D 事后在**后续提交**写 `science/U1_WN1_PREFLIGHT_V2.json`，绑定 `PREREG.json` 本身与全部固定文件的 raw+git-blob，避免自指。
