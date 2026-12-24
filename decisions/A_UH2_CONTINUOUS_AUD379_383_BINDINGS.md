# A · Q-GAP13-5 连续内生实验 AUD-379—383 修复与依赖绑定（零执行）

- 角色：A；基线 HEAD `ce6b57b3a0ca27a9821192d27cfc39ae5d606a99`。
- 结论：接受连续实验方向与单逻辑变量对照限定；补齐旧执行器依赖SHA绑定、修正cell2→cell3文字口径、明确控制变量同步当前/历史状态；未执行机器转移、未生成D/用户凭证或一次性claim。

## 实际修改

1. **AUD-381依赖绑定**：新执行器现硬编码动态加载的旧汇总脚本路径 `run_uh2_validation_after_admission.py` 与固定SHA256 `5d1ffe4dd76c40730e11492d767f3524697fb34425b44e6a0294cec76a53e84a`，在加载前校验；一次性claim与结果JSON同时记录 `base_runner_sha256`。
2. **AUD-383口径统一**：构造脚本注释与`continuous_prereg.json`的`claim`/`control_note`统一为第1拍改表槽`A.cell2`、第2拍目标`A.cell3`冲突链；数组断言仍为cell2(field11)与cell3(field12)。
3. **AUD-380对照精确描述**：主实验与对照唯一逻辑供值变量为`C.R0`（2 vs0）；`rows`与`history_rows`的C.R0都从相同base+干预同步生成，故是两个存储位置同步变化，不是一个完整机器状态位置只变一格。文字已改为“单一逻辑供值变量对照（同步保持历史基线）”。
4. **AUD-382边界保留**：本地O_EXCL/fsync与存在即拒保护不变；未声称跨宿主全局防重或强制中断逐拍事务恢复。

## 新版本精确身份

- 预注册 `continuous_prereg.json` 新SHA256：`8af5928e0224cc18b5f35378a014dba5b4d5b02dea0acf7366a1e8cb313cdfef`（物理、种子数组、预算8未改，仅文字修正；UH-2源码仍`1802885a…`）。
- 新执行器 `run_uh2_continuous_after_admission.py` 新SHA256：`d7f4b569c6f1bf6a15aca1f2843d7558a203e7652afe32703a16f6b520451b60`；其显式绑定helper runner SHA `5d1ffe4d…`。
- 已验证：py_compile通过；helper SHA检查与全部8个预测compare_summary零转移一致性通过；无凭证usage refusal exit=1且**未生成**`UH2_CONTINUOUS_ONE_SHOT_CLAIM.json`。

## 下一步

独立D审查并提交绑定新 prereg `8af5928e…` 与新 runner `d7f4b569…` 的连续实验准入，再由用户针对新8次预算明确一次性授权；之后执行一次（runner内部已自创建持久claim并fsync）。A不自转D凭证、不自造用户授权；不重跑已消耗前8次、不建UH-3、不改冻结/旧入口/GRANT/旧证据；MAP保持DRAFT无节点边变化，9b/10未通过。
