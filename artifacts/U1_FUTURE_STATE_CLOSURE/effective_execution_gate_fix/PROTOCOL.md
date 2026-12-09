# E6-GATE-FIX — Codex 纯软件门禁纠偏（预注册）

任务 ID：**E6-GATE-FIX**（CURRENT/decisions §54）。角色 Codex。
授权来源：A §54（`e13a055`）"唯一当前角色 Codex：一次有限、可反证的纯软件纠偏"，
紧随 D 审计（`00f3e06`，`science/U1_EFFECTIVE_EXECUTION_AUDIT.md`）。

**本文件与测试合同（`test_effective_execution_gate.py` 的断言集）及实现源码在真实
运行判定日志之前提交，回读后 `--log` 才允许捕获。** 旧 E6 全部原证据、脚本、报告
原样保留、不再运行。

## 0. 目标与非目标

- 目标：阻止**缺证据**与**超授权**进入未来计算——把 D 逐条列出的检查器/预算反例
  变成可执行回归，并给出可机读的严格准入判据与可跨进程持久的前置预算账本。
- 非目标：不重跑 E6；不修 13 拍示例；不新增物理；不搜索 seed/门前像/输入；不新增
  自然/反事实运行。旧 E6 `--run`/冒烟/取指**禁止再执行**，剩余预算不结转。

## 1. 零机器拍边界（本任务硬约束）

- **零** engine step、**零** 原生 fetch、**零** 恢复、**零** 自然/反事实计算、**零**
  输入或门前像搜索。
- 允许：纯单测 / 静态证据验证**可实际执行**（Python 进程内、无引擎）。
- 交付源码不得 `import asm_core` / `from asm_core` / `import bases` / `_bootstrap`；
  测试断言运行本套件后 `sys.modules` 不含引擎模块（`NoEngineTests`）。

## 2. 绑定的受审身份（源码身份）

| 项 | 值 |
|---|---|
| 旧 E6 交付 HEAD（受审，原样保留） | `52f99af162f65e551bb106976a9156b4d7b5455e` |
| D 审计提交 | `00f3e06dccf89099ffa108246dd905351fb379e0` |
| A §54 授权提交 | `e13a055b529debe5b0f9251ea1441647ebf704e`（本预注册开工 HEAD） |
| 旧纯 decoder | `engineering/interfaces/effective_execution.py`（不改，仅 import） |
| 旧 §53 检查器 / runner | 保留原样，**不修改、不运行** |

本任务**新建**独立版本接口（不改旧文件）：

- `engineering/interfaces/effective_execution_gate.py`（严格准入检查器 v2）
- `engineering/interfaces/budget_gate.py`（跨进程持久前置预算账本）
- `engineering/interfaces/test_effective_execution_gate.py`（纯回归测试，固定合同）

## 3. 固定测试合同（断言集，先冻结后运行）

### 3.1 严格检查器（`effective_execution_gate.validate_run`）

按具体**作用域**（`scope = {claim, requires}`）声明必需证据；`admit` 仅 `status==PASS`。
`NOT_REACHED / CONDITIONAL / OPEN` **都不是全 PASS**。

必须 FAIL/OPEN（D 反例 → 回归）：

| D 反例 | 断言 | 期望状态/code |
|---|---|---|
| `validate_run({}, {})` 通过 | 空包 + 空合同 | FAIL `NO_SCOPE`+`EMPTY_CONTRACT` |
| 调用者常量自证 | 空 expected / pins 非 64-hex | FAIL `EMPTY_CONTRACT`/`IDENTITY_CONTRACT_UNBOUND` |
| 非法字 | raw_word=9999 | FAIL `ILLEGAL_WORD` |
| raw≠eff | effective_arg 不符 decode | FAIL `RAW_EFFECTIVE_INCONSISTENT` |
| 虚构 DIRECT | DIRECT 无 `direct_source` | OPEN `FABRICATED_DIRECT` |
| 派生冒 DIRECT | `reconstructed=True` 却 DIRECT | FAIL `DERIVED_AS_DIRECT` |
| 重复槽 | 同 (run_id,arm,tick,uid) | FAIL `SCHEMA_INVALID_OR_DUPLICATE_KEY` |
| 缺 gate outcome（未触发） | 删 outcome | OPEN `REQUIRED_OBSERVATION_ABSENT` |
| 伪造 outcome | 未触发却 CHANGED | FAIL `FORGED_OUTCOME` |
| 触发却 NO_TRIGGER | trigger 真、outcome=NO_TRIGGER | FAIL `FORGED_OUTCOME` |
| 缺 gate 前像字段 | 删 digest | OPEN `REQUIRED_OBSERVATION_ABSENT` |
| 前像不符 | digest 错 | FAIL `HASH_MISMATCH` |
| 机会数不符 | declared≠records | FAIL `OPPORTUNITY_COUNT_MISMATCH` |
| 缺 attempts | 删 attempts | OPEN `ATTEMPTS_ABSENT` |
| 计数不一致 | total_steps≠attempts | FAIL `COUNT_INCONSISTENT` |
| 超预算 | fetches=999 | FAIL `BUDGET_OR_CURSOR_VIOLATION` |
| 无证据声称释放 PASS | release PASS 无 release 证据 | OPEN `CLAIM_WITHOUT_EVIDENCE` |
| 0 触发却声称门序 PASS | gate_order PASS、0 触发 | OPEN `CLAIM_WITHOUT_EVIDENCE` |
| 缺 stream（scope 要求） | requires.streams=True、空 streams | OPEN `REQUIRED_OBSERVATION_ABSENT` |

**动态释放独立于门触发**：释放 PASS 仅凭 release 证据判定，**不**由触发数推断；
有 release 证据时即便 0 触发也不应被降级（`test_release_pass_independent_of_trigger_count`）。

**一个完整合成正例 → PASS**（明确标注 synthetic，非实测机器证据）：
`_positive_bundle()` 提供 scope+identity pins+合法槽+完整未触发 gate 记录（含
`outcome=NO_TRIGGER`）+budgets+attempts。

**真实旧 E6 包 → FAIL/OPEN**：`validate_old_e6_evidence(evidence.json)` 读真实 JSON，
实测 `status=FAIL`：`NO_SCOPE`、`IDENTITY_CONTRACT_UNBOUND`、17× `FABRICATED_DIRECT`、
17× `REQUIRED_OBSERVATION_ABSENT`（gate 缺 outcome）、`BUDGET_ABSENT`、`ATTEMPTS_ABSENT`。

### 3.2 前置预算账本（`budget_gate.BudgetGate`）

固定 authz_id + manifest（`total_cap/per_arm_cap/fetch_cap`）。纯模拟（临时目录，
不调引擎）验证：

- 上限内预留 OK；**超限在计费前拒绝**且账本不变（`test_reject_before_exceed_does_not_charge`）。
- 按**臂名**聚合跨**实例**的单臂上限；未知臂拒绝。
- fetch 上限独立计。
- **跨进程持久**：新实例读同目录续计，不能靠删 state 重置（manifest 在→state 缺→拒绝）。
- **并发互斥**：多线程并发预留，成功数恰为上限，总数不超。
- **中断即计费**：reserve 后不 mark，费用持久。
- **损坏/孤儿/授权不符**：state 损坏、state 无 manifest、manifest 指纹不同 → 立即拒绝。

**诚实边界**：仅管控经本接口的调用，**不是**任意外部程序的沙箱；删除整个账本目录
（含 manifest）是 OS 级动作，在承诺之外——账本防的是"删 state 重置计数"，非全量删除授权。
未来机器 runner 须经独立审查证明实际入口受控，才获新运行授权。

## 4. 验收映射（§54 → 本包）

| §54 要求 | 本包取数 |
|---|---|
| 严格 schema/合法域/raw→eff | §3.1 illegal/inconsistent/wrong-digest 回归 |
| 字段级 DIRECT/DERIVED/UNKNOWN | §3.1 fabricated/reconstructed/UNKNOWN 回归 |
| 唯一键/门机会完整性/必需字段/合法 outcome | §3.1 duplicate/opportunity/missing-outcome/forged |
| 动态释放独立于门触发 | §3.1 release 两条回归 |
| 预算必需字段 + 尝试逐项对账 | §3.1 attempts/count/over-budget |
| 空包/空合同/非法字/缺源/重复/缺 gate 字段/伪 outcome/虚构 DIRECT/缺 stream/计数不符/未达声称 PASS 一律 FAIL 或 OPEN | §3.1 全覆盖 |
| 总验收仅完整 PASS；NOT_REACHED/CONDITIONAL/OPEN 非全 PASS | `admit()` + rollup |
| 对真实旧 E6 包返回 FAIL/OPEN，不删必要条件转绿 | §3.1 old-bundle 实测 FAIL |
| 跨进程持久/并发互斥/计费/拒绝 | §3.2 全部 |
| 纯模拟验证、不调引擎 | `NoEngineTests` + 全套件零引擎 |

## 5. 保留 OPEN（本轮不能靠模拟验收，转未来准入义务）

- 非干扰、真实阶段捕获、实际恢复、异常机器侧部分副作用封存——**保持 OPEN**；
  对动态机器 runner 的准入义务单列，不声称纯软件修复已解决全部动态问题。
- 观察配对全未来有效状态/原生输出等价、起终 checkpoint 增量恢复——OPEN。

## 6. 产物

- 代码/测试：上述三文件（新建，不改旧）。
- 工程：本 `PROTOCOL.md`；运行后 `RESULT.md`、`unit_test.log`、
  `strict_check_old_e6.json`、`SHA256SUMS`、复算命令。
- 状态：READY 仅表示无授权偏离且纯软件交付可审，缺项列 OPEN；**非科学 PASS**。

## 7. 复算

```bash
export PYTHONPATH=engineering/interfaces
cd engineering/interfaces
python3 -m unittest test_effective_execution_gate -v     # 纯，无引擎
python3 -c "import effective_execution_gate as eg, json; \
  print(json.dumps(eg.validate_old_e6_evidence('../../artifacts/U1_FUTURE_STATE_CLOSURE/effective_execution/evidence.json'), default=str))"
```
