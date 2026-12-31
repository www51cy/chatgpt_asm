# C · UH2 R19 补全验证报告：完整显式归档重跑与 384 旧值域动态执行

- 日期：2026-12-31
- 角色：C（零原生补全验证；不新增候选、不改已审计 R19 源码/结果；等待 D 独立核验与 A 裁决）
- 任务：执行 A R19 裁决的 `R19_COMPLETION_FULL_DYNAMIC_REPLAY_AND_384_OLD_DOMAIN`。
- 输入提交：`585471874056fd4da2fb03f06e20fb5436e1352c`
- 状态：**R19_COMPLETION_ZERO_NATIVE_SUBMITTED_FOR_D_VERIFICATION**
- 未修改冻结 `bases/U1-R`、原始 68,488 拍证据、旧资产、CURRENT/HANDOFF/manifest；未修改已审计 R19 四个文件；无自然运行/READY；`native_calls=[]`。

## 1. 交付与哈希

- 补全程序：`science/Q-GAP13-5_UH2_CONTINUOUS/c_uh2_r19_completion_full_dynamic.py`
  - SHA256：`8fb83678a5e892535c7b1fbcbf84c226d6e4c0231fbcd0181873cff6f87bd698`
- 补全结果：`science/Q-GAP13-5_UH2_CONTINUOUS/c_uh2_r19_completion_full_dynamic_result.json`
  - SHA256：`1ab97f88a3b58bedfc575e6641a9f9a12b29dafec475ec15fdef0560ae2920d5`
  - 1,816,334 bytes；`native_calls=[]`。
- 绑定校验：已审计 R19 程序 `ae92cdd157f53df83c4bb3263ad9a16cd5333b54b461d295099f24e542b29ea0`、R19 结果 `faa92e90782a386a1f95b800a66b6a119181cf717a7645c6e20498d19ade2b67`、R18/R12/R9 core/D R9 哈希在脚本启动时逐一校验且未改。
- 程序给每个 worker 显式传入 `--archive /root/uh2_origin200_run_20261228_03/archive`，无默认路径回退。

## 2. 完整 R19 程序显式归档重跑

- 命令（由补全程序子进程执行）：
  `python3 science/Q-GAP13-5_UH2_CONTINUOUS/c_uh2_r19_independent_roles_material_exchange.py --archive /root/uh2_origin200_run_20261228_03/archive --workers 5 --out <补全临时重放输出>`
- 退出码 **0**，stderr 0 bytes，stdout 3,370 bytes；重放输出写入独立临时路径，未覆盖审计结果。
- 重放输出 1,239,149 bytes，SHA256 **`faa92e90782a386a1f95b800a66b6a119181cf717a7645c6e20498d19ade2b67`**，与已审计 R19 结果**逐字节一致**（`byte_identical=true`），无候选源码修改。

## 3. 完整 384 合法旧值域动态执行

域定义：沿用 R19 相同结构网格与候选法则，不增谓词/角色/窗口/材料次数；对每个源词/位置结构的**两个合法旧值**分别枚举（第一合法旧值 192 + 第二合法旧值 192 = 384）；第一旧值子集与已审计 R19 `_grid_configs` 结构逐项一致（`first_old_matches_audited_grid=true`）。所有配置为合成隔离合法控制，非自然历史/all legal states。

每个配置单次 worker 完整执行 baseline+causal（显式 archive，strict `World/HistoryWorld`，`native_calls=[]`）：

| 指标 | 384 全部 | 第一旧值 192 | 第二旧值 192 |
|---|---:|---:|---:|
| baseline total | 384 | 192 | 192 |
| baseline valid_exchange / legal_out | **384 / 384** | 192 / 192 | 192 / 192 |
| baseline 下游目标值实际改变（strong） | **248** | 124 | 124 |
| causal contexts | **384** | 192 | 192 |
| 精确移除 writer：key changed | **384/384** | 192 | 192 |
| 精确移除 writer：原 reader 缺失 | **384/384** | 192 | 192 |
| 精确移除 writer：下游目标值改变 | **248/384** | 124 | 124 |
| writer removal 合法 | 384/384 | 192 | 192 |
| X-only 恢复原 reader / 合法 | **384/384** | 192 | 192 |
| H-only 恢复原 reader | **0/384** | 0 | 0 |
| 输出替换/阻断合法测试 | **1152/1152**（384×3） | 576 | 576 |
| 输出替换/阻断改变 reader 状态 | **1152/1152** | 576 | 576 |
| 输出替换/阻断改变下游目标值 | **744/1152** | 372 | 372 |
| 孔阻断使 reader 缺失 | **384/384** | 192 | 192 |
| 精确移除 reader：下游目标值改变 | **248/384** | 124 | 124 |
| reader removal 合法 | 384/384 | 192 | 192 |

- 384 域结果与已审计 R19 第一旧值子集摘要交叉核对全部一致：`prior_first_old_summary_match` 8/8 true（total/valid/strong/contexts/writer removal reader absent/X-only/H-only/target value changed）。
- 两个旧值子集各项计数完全对称；此前遗漏的 192 个第二旧值配置全部动态有效，扩展结果与第一旧值子集同率（强下游改变 124/192 每个子集；全体 248/384）。
- 仍保留原有边界：全 384 域中 136/384 强下游目标值未改变（仅 reader 接受写但写值等于旧值）；这是固定隔离控制的结构域，不代表全部合法状态；无自然来源/自主机制/递归积累证据。

## 4. 结论

已按 A 授权完成限定补全：R19 完整程序在显式归档下重跑并**逐字节复现**已审计结果；此前遗漏的第二合法旧值 192 配置已与第一旧值 192 一起完成动态 baseline/causal 验证，完整 384 域全部有效且各项结果与先前第一旧值摘要一致；`native_calls=[]`，未改审计源码/结果或冻结物理/原始证据。本报告仅补全既有定义域与复算，不构成新候选、R19 全量科学接受或准入，也不授权 R20。等待 D 独立核验，再由 A 决定 R19 是否升级为完整限定接受及是否开启门控 R20。
