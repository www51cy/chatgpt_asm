# E6-GATE-FIX — RESULT（Codex，§54）

**状态：READY（纯软件，可审）。** 零机器 step/fetch/恢复/自然运行。
READY 仅表示无授权偏离且纯软件交付可审，**非科学 PASS**；动态机器类证据列 OPEN。
保留旧 E6 全部原证据、脚本、报告原样；旧 runner **未再运行**。交 D。

预注册提交：`4aa28fc`（PROTOCOL + 三源码文件，先于判定日志）。
绑定：旧 E6 HEAD `52f99af`、D 审计 `00f3e06`、A §54 `e13a055`。

## 1. 本轮做了什么（针对 D 反例）

| 新增文件 | SHA256 | 作用 |
|---|---|---|
| `engineering/interfaces/effective_execution_gate.py` | `4a006477…` | 严格准入检查器 v2（纯） |
| `engineering/interfaces/budget_gate.py` | `48b7bd12…` | 跨进程持久前置预算账本（纯） |
| `engineering/interfaces/test_effective_execution_gate.py` | `deae23cc…` | 39 例纯回归测试 |

旧文件（`effective_execution.py`/`effective_execution_checker.py`/`run_effective_execution.py`）
**未改**；仅以 import 复用纯 decoder。

## 2. 判定日志（纯单测，零引擎）

`unit_test.log`：**Ran 39 tests … OK**（exit 0，`engineering/interfaces` 下运行）。
分组：StrictChecker 24 例、BudgetGate 12 例、NoEngine 2 例、+ 旧包/独立各若干。

D 反例逐条转为回归，均 **FAIL 或 OPEN**（**无假 PASS**）：

- 空包+空合同 `validate_run({},{})` → **FAIL** `NO_SCOPE`+`EMPTY_CONTRACT`（不再 PASS）。
- 空 expected / 非 64-hex pins → **FAIL** `EMPTY_CONTRACT`/`IDENTITY_CONTRACT_UNBOUND`。
- 非法字 `9999` → **FAIL** `ILLEGAL_WORD`；raw≠eff → **FAIL** `RAW_EFFECTIVE_INCONSISTENT`。
- 虚构 DIRECT（无 `direct_source`）→ **OPEN** `FABRICATED_DIRECT`；`reconstructed` 冒 DIRECT → **FAIL** `DERIVED_AS_DIRECT`。
- 重复槽 → **FAIL** `SCHEMA_INVALID_OR_DUPLICATE_KEY`。
- 未触发缺 `outcome` → **OPEN**（§53 漏洞已闭）；伪造 outcome / 触发却 NO_TRIGGER → **FAIL** `FORGED_OUTCOME`。
- 缺前像字段 → **OPEN**；前像不符 → **FAIL** `HASH_MISMATCH`；机会数不符 → **FAIL**。
- 缺 attempts → **OPEN**；`total_steps`≠attempts → **FAIL** `COUNT_INCONSISTENT`；超预算 → **FAIL**。
- 释放 PASS 无 release 证据 → **OPEN**；**有 release 证据时 0 触发也不降级**（动态释放独立于门触发，已修 D 指出的混淆）。
- 0 触发却声称门序 PASS → **OPEN**；scope 要求 stream 而缺 → **OPEN**；缺 scope → **FAIL** `NO_SCOPE`。

一个**完整合成正例**（`synthetic_positive`，非实测机器证据）→ **PASS**，证明"完整 PASS 才准入"不是不可满足。

## 3. 对真实旧 E6 包：FAIL（`strict_check_old_e6.json`）

严格检查器跑真实 `effective_execution/evidence.json`（纯读 JSON，零引擎）：

```
status = FAIL   admit = false   findings = 38
NO_SCOPE ×1, IDENTITY_CONTRACT_UNBOUND ×1, FABRICATED_DIRECT ×17,
REQUIRED_OBSERVATION_ABSENT ×17 (gate 缺 outcome), BUDGET_ABSENT ×1, ATTEMPTS_ABSENT ×1
old_bundle_summary: top-level scope=False, top-level identity=False,
  attempts=False, gate_records_without_outcome=17, slots_direct_without_source=17
```

即：旧包**不会被**新门禁放行为 PASS；未通过删条件转绿（条件全保留）。

## 4. 前置预算账本（纯模拟，临时目录，未调引擎）

12 例全部 OK：

- 上限内预留 OK；**超限在计费前拒绝**且账本不变（reject-before-exceed）。
- 按**臂名**聚合跨**实例**的单臂上限；未知臂拒绝；fetch 上限独立。
- **跨进程持久**：新实例读同目录续计；**删 state 重置被拒**（manifest 在、state 缺 → 拒绝）。
- **并发**：30 线程并发预留，成功数恰为上限，总数不超（flock 互斥）。
- **中断即计费**：reserve 后不 mark，费用持久。
- 损坏 state / 孤儿 state / manifest 指纹不符 → 立即 `BudgetStateError`。

**边界（诚实）**：仅管控经本接口的调用，**不是**任意外部程序沙箱；删除整个账本
目录（含 manifest）是 OS 级动作，在承诺之外——账本防"删 state 重置计数"，非全量删授权。

## 5. 无引擎证明

`NoEngineTests`：(a) 三文件源码无 `import/from asm_core|bases|_bootstrap`；
(b) 运行本套件后 `sys.modules` 不含 `asm_core*`/`bases*`。本任务**零** engine step/fetch。

## 6. 保留 OPEN（本轮不能靠模拟验收 → 未来准入义务）

以下**不**用纯软件/模拟声称已解决，保持 **OPEN**，转未来机器 runner 准入义务：

- 非干扰（观察配对全未来有效状态、原生输出等价）。
- 真实阶段捕获、实际起终 checkpoint 与全拍增量恢复。
- 异常机器侧**部分副作用封存**与最后合法边界（`BaseException` 路径）。
- 未来机器 runner 须经独立审查证明**实际入口受本预算账本管控**，才获新运行授权。

旧 runner 作为历史证据不可再运行；本纯软件修复**不**宣称解决全部动态问题。

## 7. 复算

```bash
export PYTHONPATH=engineering/interfaces
cd engineering/interfaces
python3 -m unittest test_effective_execution_gate -v          # 纯，无引擎，39 OK
python3 -c "import effective_execution_gate as eg, json; \
  print(json.dumps(eg.validate_old_e6_evidence(\
  '../../artifacts/U1_FUTURE_STATE_CLOSURE/effective_execution/evidence.json'), default=str))"
```

## 8. 边界

未改冻结物理/基座/旧数据/旧 E6 证据/脚本/报告；未动 CURRENT/HANDOFF；
未合并 PR；旧 E6 剩余预算不结转、旧 `--run` 不再执行。交 D 独立纯软件审查。
