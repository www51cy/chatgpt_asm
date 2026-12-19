# WN1 — 固定宽字符自然组织鉴别：Codex 零拍预注册（§55 step 1）

任务 ID **WN1**；角色 **Codex**；授权来源 A §55（提交 `518e612`）。
依赖链：**Codex 零拍预注册 → D 独立开工准入（`science/U1_WN1_PREFLIGHT.md`）→ Codex 一次自然计算 → C 解释（`science/U1_WN1_ORGANIZATION.md`）→ D 审计（`science/U1_WN1_AUDIT.md`）→ A 最终裁决**。

**本文件与 `input_tape.txt`、`run_wn1.py`、`permission_manifest.json` 及内容哈希 `PREREG.json` 构成预注册，先于任何机器拍提交。Step 1 不执行任何机器路径**（零 step / 零原生 fetch / 零恢复 / 零自然或反事实计算 / 零门前像或输入搜索）。§55 的预授权**仅在 D 对精确预注册 SHA 出具 READY_TO_RUN 且运行文件未变时**才使一次自然计算生效；否则 BLOCKED 返回 A。

## 1. 冻结物理（不改）

- 引擎：`BootstrapPool`（path-b historical candidate；`source_pin=510d1520f`），`input_law="historical"`，`reference=False`。
- 初态 `"0"*48`（零 48 格），初程序 `"0"*44`（零 44 程序），`capacity=3`，`ttl=20000`，`budget=60000`。
- 默认机制全部不变（`bootstrap._MECHANISMS`：scheduler=uid、seed=960096、mode=repair、arm=default3、gate_isa=simultaneous、release_on_full、completion_entry、local_next、relative_flow、normalize_operands、soft_failures、persistent、protection 等）。
- 一个创始者、一个独立实例；无人工材料 / pair、无恢复、无反事实、无候选物理、无附加 fetch、无 `run()`、无冒烟、无输入搜索。
- 预期 MRO（15 类，首 `asm_core.bootstrap.BootstrapPool`，末 `builtins.object`）与 `step_fn=asm_core._bootstrap.state.candidate_step` 在 `run_wn1.py` 中声明，D 静态核对，真实运行启动时**零拍再核**。

## 2. 输入（A 选定，不按结果筛选）

- 64 字原料：`天地玄黄宇宙洪荒日月盈昃辰宿列张寒来暑往秋收冬藏闰余成岁律吕调阳云腾致雨露结为霜金生丽水玉出昆冈剑号巨阙珠称夜光果珍李柰菜重芥姜`。
- 固定重复至 **恰好 60000 标量**（`(seq*938)[:60000]`），不插换段 / 标点 / 换行，不换字不筛选。`input_tape.txt` 无末尾换行。
- 实测（纯字符串计算，非机器）：**64 个不同 Unicode 标量、63 个不同有效输入类**，全部 24-bit。
- 有效类 `sigma(ch)=(int.from_bytes(utf8,"big") mod 2187, 8*len(utf8))`；冻结 `input_domain=f1e25d8575714d5eaf9da4e199d9763e36a8b5e3`、`law=e40f71a107e5f806671a332a9c101afcc499863c` 为权威，本地统计仅描述性。
- 输入 sha256(utf8) = `5878da354a3d0cc1c78ae19c5b3e281b474aff7c63e2eab971746e2f5a082804`。
- 原 4 字循环（乙丙丁甲）仅历史描述性对照，不重跑、不声称环境因果优劣。

## 3. 预算与停止（固定不可变常量）

| 项 | 值 |
|---|---|
| 唯一自然 run 上限（step 尝试） | 60000 |
| live 机会上限 | 180000（3 节点 × 60000） |
| 实际槽 | 另计 |
| 额外机器 step | 0 |

达到上限 / 无 live / 首次异常（`BaseException`）/ 证据关键断裂（连续性或合法域）**立即停**，不因阴性 / 阳性 / 出生数延长。§中不因本 step 1 消耗任何机器 step。

## 4. 运行入口（简单固定次数单入口，非通用平台）

`run_wn1.py` 顶层**只导入标准库**；引擎、原生 checkpoint、纯 decoder 全部**在真实路径内惰性导入**，只有 `real_main()` 在 D 准入后执行一次。

- **授权 ID + 绝对运行目录**：`AUTHZ_ID="WN1-NATURAL-ORG-2026-12"`，`RUN_DIR=/root/chatgpt_asm/artifacts/U1_FUTURE_STATE_CLOSURE/wn1/run`（绝对）。`assert_authorized_paths` 拒绝任何其它路径；`real_main` 拒绝任何 CLI 参数。
- **预注册绑定**：`verify_prereg_binding` 启动时重算 `input_tape.txt / PROTOCOL.md / run_wn1.py / permission_manifest.json` 的 sha256 与 `PREREG.json` 比对；任一不符 → `BlockedError`（BLOCKED，无 step）。
- **一次性外部启动标记**：`<run_dir>/<authz>.RUN_STARTED`，`O_CREAT|O_EXCL`；二次启动 / 重启 / 重置 / 删除均被拒（删除属 OS 级动作，在承诺之外，非沙箱）。
- **逐 step 持久账本**：每条 `{"ordinal":int,"tick":int}`，step **前**写、`flush`+`fsync`；ordinal 连续 1..N、tick=ordinal-1，非法即 `LedgerError`。
- **停止 / 异常日志**：`<authz>.STOP.json`、`<authz>.EXCEPTION.json`。
- **超限前拒绝**：`FixedRunHarness.run` 在调用任何 step **之前**检查 cap / 无 live / live 机会；超限不 step、账本不变。
- **异常处置**：捕获 `BaseException` 不继续；写异常与停止日志，保存**最后合法边界**（失败 tick 的 pre-step 边界快照）；池已 latch `_ran` 不可重试；异常状态不标合法。
- **零拍身份再核**：`verify_runtime_identity` 在一次性标记与首次 step **之前**核 119 镜像原字节、实际 MRO / `step_fn` / `profile_record` / tape sha；任一不符即停并交 BLOCKED。

## 5. 科学证据范围（真实运行，step 1 不产）

- 原生完整 92 格节点及执行字段的**逐拍边界**；真实 `trace/flow_events/soft_events/provenance/copy_checks/blocks/generic_writes/revivals/removed/validated/leases/events` 与 `reg_source` 变化按**新增后缀**保存。
- 逐拍大小受限**无损**方案：首拍与每次变化存改变格（`mem_delta`）+ 每拍 `mem_fp`，可据初态 checkpoint + 增量重建；不重复累计巨量全历史。
- 门阶段前像 / 实际取指原字若只能从边界推导，标 **DERIVED**（`effective_execution.gate_fields`）或 **UNKNOWN**，**禁止称 DIRECT**。
- 逐拍即时核验预算 / 原生后缀 / 合法域。
- 初态、每次出生后边界、终态原生 checkpoint（`capture_checkpoint`，零 step 消耗；无法认证恢复切点记 OPEN，不实际恢复）。
- 完整原生终点账本、调用日志、输入、SHA256、固定复算入口、RESULT；单文件/卷 ≤100MB。

## 6. 候选选择（预注册，不强行阳性）

最早完整自然事务中有实际保护或其他已明确真实功能消费者的**旧角色**；后继不同角色候选按首次形成 tick / UID / 地址稳定排序。若无可分离旧新角色或合法因果切点，记 **NOT_IDENTIFIABLE / NOT_REACHED**，不换输入、不扫谱系。不以同类 pair 再生、材料值保持、单次出生、时间先后充当因果。

## 7. 诚实边界（保持 OPEN）

- 本 harness 只管控经其入口的调用，**不是**任意外部程序 / OS 篡改的沙箱；可信执行者 + 固定目录边界。
- 非干扰、真实阶段捕获、实际恢复、异常机器侧部分副作用封存——本轮**不能靠模拟验收**，保持 OPEN。
- 旧 OPEN 不因路线切换消失。
- 门禁专项已 FAIL 结项：**不**复用未验收通用 `effective_execution_gate` / `budget_gate`；**不**做门前像搜索。

## 8. 复算（纯；无引擎）

```bash
cd /root/chatgpt_asm/artifacts/U1_FUTURE_STATE_CLOSURE/wn1
python3 -m unittest test_wn1_harness -v        # 17 OK，纯模拟，不加载 engine
python3 -c "import run_wn1 as w, json; print(json.dumps(w.static_source_identity(), ensure_ascii=False, indent=2))"
python3 -c "import run_wn1 as w; p=w.verify_prereg_binding(); print('prereg binding OK', p['task'])"
```

## 9. 预注册内容哈希

`PREREG.json` 冻结 `input_tape / protocol / runner / manifest` 四文件的 sha256，并绑定 `task / authz_id / run_dir`。预注册后不得改运行代码 / 初态 / 协议；改动返回 A，D 的 READY_TO_RUN 只对精确预注册 SHA 有效。
