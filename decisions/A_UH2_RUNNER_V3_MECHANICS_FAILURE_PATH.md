# A · UH-2长程运行器v3：导入路径修复与无原生失败回路预检

- 日期2026-12-27；继承 main `2edbc51c81789ce2514dc39605df08d460a2a4b3`。S01不变；无其他代理，无新原生转移/step/预算或授权；冻结原件、根、物理不改。
- 裁决：**ZERO-NATIVE RUNNER MECHANICS PREFLIGHT LIMITED FIX — IMPORT PATH AND POST-CLAIM FAILURE RECEIPT ROUTE REPAIRED; SYNTHETIC FAKE-STEP FAILURE EXERCISED REAL CLAIM→BEGIN→ATTEMPT→FAILURE-RECEIPT PATH WITHOUT NATIVE CALL / NO NATIVE ADMISSION**。

## 一、修复与新增预检

v2 runner存在两处工程隐患：
1. `run_authorized` 用 `__import__('uh2_segment_archive')` 导入同目录模块，但未把脚本目录加入 `sys.path`；实际授权执行会在claim后导入失败，且无失败回执。
2. `begin`/远端 `begin` 位于异常处理之外；claim创建后若archive初始化失败，不保留失败回执。

v3 [uh2_origin200_long_runner.py](../science/Q-GAP13-5_UH2_CONTINUOUS/uh2_origin200_long_runner.py)（SHA256 `7acb5d1c2855fb9380ae7e774beed1668741c1d28c4845184e0313a557930a65`）：
- 顶部将 `HERE` 插入 `sys.path`，实际可导入既有 `uh2_segment_archive.py`；不另建并行归档接口。
- 将 `archive_mod`/`begin`/远端`begin` 与完整循环纳入统一异常处理：claim创建后任何初始化或循环失败均尝试只创建失败回执后停止，reserve/cap/audit均不重试。
- `run_authorized(args, step_fn=None)` 默认使用冻结 `uh.step_uh2`；仅有测试harness可传入假step函数以验证失败路径，CLI不暴露注入入口。
- v3程序仍保持固定68488预算、128段拍、D/user精确绑定、本地/远端双重O_EXCL claim、attempt先持久化、原始event/boundary先存后语义校验、caps/storage/disk检查与create-only结果。

## 二、无原生预检结果

预检程序：[verify_uh2_origin200_long_runner.py](../science/Q-GAP13-5_UH2_CONTINUOUS/verify_uh2_origin200_long_runner.py)，SHA256 `68943c26c3e4d1adc96e40f91057584a0e08a218da88e4ff502eddee7afa50ea`。
v3结果：[uh2_origin200_long_runner_v3_preflight_result.json](../science/Q-GAP13-5_UH2_CONTINUOUS/uh2_origin200_long_runner_v3_preflight_result.json)，SHA256 `964a5e44f1445874dc11b6d7d499a2af4057af64bbafb13f3c3ded09f1cd41d0`；双 `PYTHONHASHSEED` 17/314逐字节一致；v2旧结果保留。

1. 静态 `--preflight-only`：18冻结锁、原根、68488无ABSENT词带、预算/段/caps/storage检查通过，原生调用0。
2. 原有11项拒绝/绑定/claim/cap负控通过；临时valid-shaped D+user仅 `--validate-authority-only` 返回valid=true，不execute、不建claim。
3. **新增真实失败回路harness（零原生）**：
   - 临时目录中构造绑定v3 runner/root/archive接口/预算/caps的valid-shaped D+user及临时路径；
   - 调用 `run_authorized`，注入仅抛 `RuntimeError('FAKE_STEP_NO_NATIVE_FOR_HARNESS')` 的 `step_fn`（不调用 u1r native）；
   - 实际验证：本地/远端两个claim均创建；本地/远端archive identity及root boundary均创建；循环在调用前已持久化 `attempt_00001.json`；fake step调用恰1次；无 `event_00001` 产生；最终失败回执只创建并记录 `state=FAILED, attempt_count=1, completed=0`；全程原生调用0。
   - 该harness验证真实gating/claim/初始化/attempt-before-call/异常回执机制，不产生机器事件、不是合法UH2科学证据、不计原生拍数，也不进入仓库claim/结果。

## 三、边界与下一步

- 仍未以有效授权执行真实原生 `step_uh2`；未证明68488拍完整成功回路、真实事件大小/caps、耗时/成本、远端实际主机/挂载/网络/跨宿主唯一claim、真实中断前缀审计。fake-step harness只验证失败侧路径，不是机器运行证据。
- 无新机器能力/科学阶梯增量；真实出生0覆盖、自主合法连接、旧新贡献共同保持、递归积累与开放演化仍未证；S01/GAP13/U10/共同Φ OPEN，9b/10未通过。
- 实际D回执、用户新一次性68488授权、真实宿主与远端容量仍缺；旧授权已消耗不重试。独立D应审查v3 runner精确SHA、导入/失败路径修复、harness与全部原合同，再决定是否给准入；无D+用户授权保持零原生。

## 可复算命令

```sh
PYTHONHASHSEED=17 python -B science/Q-GAP13-5_UH2_CONTINUOUS/verify_uh2_origin200_long_runner.py
PYTHONHASHSEED=314 python -B science/Q-GAP13-5_UH2_CONTINUOUS/verify_uh2_origin200_long_runner.py
```
