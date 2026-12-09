# WN1 — RESULT（Codex，§55 step 1）

**状态：READY（零机器拍预注册，可交 D 预审）。** 本轮**未执行任何机器路径**：零 step、零原生 fetch、零恢复、零自然/反事实计算、零门前像或输入搜索。
READY 仅表示预注册无授权偏离、纯软件与静态交付可审，**非科学 PASS、非计算授权生效**。
§55 的一次自然计算授权**仅在 D 对精确预注册 SHA 出具 READY_TO_RUN 且运行文件未变后**才生效；否则 BLOCKED 返回 A。

绑定：A §55 `518e612`；本预注册开工 HEAD `518e612`。

## 1. 交付

| 文件 | 作用 |
|---|---|
| `PROTOCOL.md` | 预注册协议（冻结物理、输入、预算、入口、证据、候选规则、边界） |
| `input_tape.txt` | 64 字 × 重复至恰好 60000 标量，无换行；sha256(utf8)=`5878da35…` |
| `run_wn1.py` | 单入口固定次数 harness（标记/账本/预算/停止/异常；引擎惰性导入） |
| `permission_manifest.json` | 固定许可清单（允许/禁止/停止条件/诚实边界） |
| `PREREG.json` | 四文件内容哈希 + task/authz/run_dir 绑定（启动再核，改即 BLOCKED） |
| `SOURCE_IDENTITY.json` | 纯静态源身份：119 镜像原字节 + 声明 MRO/step_fn/profile + tape 统计 |
| `test_wn1_harness.py` | 18 例纯模拟测试（不加载引擎） |
| `unit_test.log` | `Ran 18 tests … OK`（纯，`asm_core` 未加载） |

## 2. 纯模拟判定（零引擎，可复算）

`unit_test.log`：**Ran 18 tests … OK**（`wn1/` 下运行）。覆盖 D 要求的纯模拟项：

- **重复启动**被拒：`O_CREAT|O_EXCL` 标记二次启动 → `AlreadyStarted`。
- **超限前拒绝**：cap=3 时 step 仅调用 `[0,1,2]`，第 4 次不 step、账本不变。
- **中断计费不续**：t=2 异常 → 账本记 1..3、写 EXCEPTION/STOP、re-raise、重启被拒。
- **非法计数**被拒：ordinal 跳号、tick≠ordinal-1 → `LedgerError`。
- **缺状态**被拒：有记录再开放账本 → `LedgerError`；缺 PREREG → `BlockedError`。
- **路径拒绝**：非冻结绝对目录、相对路径 → `BlockedError`。
- **静态身份**：119 镜像 present=119/absent=[]/mismatch=[]；tape 60000/64/63/24-bit/sha 对。
- **无引擎**：AST 顶层无 `asm_core`/`bases` 导入；运行套件后 `sys.modules` 无引擎模块。

## 3. 真实运行入口（列 OPEN，待 D 准入后才执行）

`real_main()` 顺序：拒绝任何参数 → `assert_authorized_paths` → `verify_prereg_binding`（内容哈希不符即 BLOCKED）→ 惰性建 `BootstrapPool` 并 `verify_runtime_identity`（119 镜像 / 实际 MRO / step_fn / profile / tape，任一不符 **BLOCKED 且零 step**）→ 一次性标记 `O_EXCL` → 逐 step `ordinal+tick` 账本 → 原生 checkpoint（初/每次出生/终态）→ 逐拍证据（节点字段 + 原生后缀 + DERIVED 门字段）→ 停止/异常日志 → 终点账本 / RESULT。

本 step 1 **未调用** `real_main`、`bind_real_engine`、`BootstrapPool`、`capture_checkpoint` 或任何 step/fetch。

## 4. 保持 OPEN（本轮不能靠模拟验收，转未来准入义务）

- 非干扰、真实阶段捕获、实际起终/出生后 checkpoint 增量恢复、异常机器侧部分副作用封存——**OPEN**。
- 真实运行日志/账本/终态证据未产生（未授权执行）；D 准入前不存在任何机器证据。
- 门禁专项已 FAIL 结项：**不**复用通用 checker/budget_gate；**不**做门前像搜索。
- 旧 OPEN 不因路线切换消失。

## 5. 复算（纯；无引擎）

```bash
cd /root/chatgpt_asm/artifacts/U1_FUTURE_STATE_CLOSURE/wn1
python3 -m unittest test_wn1_harness -v                 # 18 OK，纯模拟
python3 -c "import run_wn1 as w, json; print(json.dumps(w.static_source_identity(), ensure_ascii=False, indent=2))"
python3 -c "import run_wn1 as w; print('prereg', w.verify_prereg_binding()['task'])"
```

## 6. 边界

未改冻结物理 / 旧数据 / 旧 E6 证据 / 脚本 / 报告；未动 CURRENT/HANDOFF；未合并 PR；未 push。下一步唯一角色 **D**：对精确预注册 SHA 独立预审，出 `science/U1_WN1_PREFLIGHT.md`，判 READY_TO_RUN 或 BLOCKED。D 准入前禁止任何 Codex 机器计算。
