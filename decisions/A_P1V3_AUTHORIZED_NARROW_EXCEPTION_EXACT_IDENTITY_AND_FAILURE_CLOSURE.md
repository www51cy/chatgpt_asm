# A · 用户明确授权的 P1-v3 零原生最小纠偏：仅精确冻结物理/受审版本身份绑定与异常证据/最终回执 fail-closed

- 日期：2027-01-01
- 角色：A（科研经理；依据用户明确授权，开启 P1-v3 窄范围零原生纠偏）
- 输入基线：`main` `db4d5679f69d52bdb6762094ad8c545042c2a96d`（P1-v2 路线关闭裁决）；前序 D P1-v2 审计 `32e917bb91def9132bad8fab0061295390026910`，受审 `398c54689938b45396a99635029b9d66b88cfaa3`。
- 用户授权原文：> “我明确授权 A 开启并执行 P1-v3 零原生最小纠偏，仅处理 D-P1V2-01 精确冻结物理/受审版本身份绑定和 D-P1V2-02 异常证据/最终回执 fail-closed 两个硬缺陷；不授权任何原生 u1r.step、自然运行、真实 sentinel/claim 创建或预算消费；不新增合成夹具，不重复 O1/P1 数学或归档扫描，不新建通用门禁平台；纠偏后提交 D 独立准入复审，并再次经我明确授权后才可申请一次有界原生测试。”
- 更新清单：`science/Q-GAP13-5_UH2_CONTINUOUS/UH2_ORIGIN200_MINIMAL_COMPOSITION_REQUIREMENTS_V1.json`（新增 P1-v3 窄范围 requirement；不改变既有 P1-v2 关闭记录）。

## 1. 授权边界（严格限定）

1. **仅两个硬缺陷**：
   - **D-P1V2-01 精确冻结物理/受审版本身份绑定**：执行器依赖 manifest 必须纳入冻结 U1-R 物理源码与微程序/ROM 文件精确 SHA，并以独立预注册期望值核验（不能只信 `u1r` 自身启动自算 pin）；sentinel/授权模板必须绑定独立批准值：受审提交/当前 HEAD、批准 host、批准 authority/run id、冻结期望清单 SHA 等；缺失/占位/不符均在 step 前 fail-closed。实际 `u1r._LOADED_CORE_PINS` 须与外部预注册 expected 对比一致。
   - **D-P1V2-02 异常证据/最终回执 fail-closed**：step 调用前记录 attempted；异常时结果正确区分 attempted=1/completed=0；post-step 异常必须保留并导出已有 prestate/legacy_after/legacy_obs/ledger 等边界 bytes；legacy checkpoint 导出异常不得静默吞掉；最终 receipt_b 持久追加失败必须返回 fail-closed STOP，绝不能仍返回 COMPLETED/成功假象；任何失败/异常/STOP 均保留 consumed claim 与可得证据/回执，不重试。
2. **禁止**：不授权任何 `u1r.step` 真实调用/自然运行/旧68488预算/新预算/真实 live sentinel 或 claim 创建/真实消耗；不新增合成夹具（复用固定 P1 前态与既有文件）；不重复 O1/P1 数学、代数/容量、原 P1/P1-v2 归档扫描；不建通用分布式/门禁平台；不改冻结基座/旧证据/旧 P1/P1-v2 原件/A 其他文件。
3. **允许**：零原生代码/文档/测试与隔离非物理 stub/mock 故障注入（明确非物理执行，真实 `u1r.step` 禁用且计数为0）；生成新版本 P1-v3 独立目录/文件、新 manifest/expected/sentinel模板（占位未授权，不创建 live root/sentinel）。纠偏交付后提交 D 独立准入复审；只有 D 通过且用户再次明确授权后，才可申请一次有界原生测试；本任务不签发 READY。

## 2. P1-v3 交付要求

1. **精确身份绑定**：新 manifest 包含全部既有 runtime pins + `bases/U1-R/src/u1r/*.py` 冻结机器源文件 + `D04_MICROPROGRAM_CONTRACT.json`/`D04_SHA48_MICROPROGRAM.json` + 冻结 expected pins 清单；执行器单次已校验 buffer 核验所有 entries，并专门核对 `u1r._LOADED_CORE_PINS` 与外部 expected 一致。Sentinel 模板/读取校验绑定 frozen expected SHA、manifest SHA、候选 executor SHA、prestate SHA、独立 `approved_reviewed_commit`（须与当前受审 git HEAD 一致）、`approved_host`（须与实际 host 一致）、`approved_authority`（非占位独立授权标识）；任何字段缺失/占位/不符 fail before step。模板仅占位，不创建 live sentinel/claim。
2. **异常证据/回执 fail-closed**：实现并故障注入测试：
   - step attempted 计数器在调用前置1；异常返回 status STOP_LEGACY_EXCEPTION，attempted1/completed0，prestate+result evidence写出，consumed/repeat ALREADY；
   - post-step overlay异常保留 pre_bytes/legacy_after/legacy_obs bytes并导出 evidence（不能只剩result.json），状态 STOP_UNEXPECTED_EXCEPTION，attempted/completed step各1，consumed/repeat ALREADY；
   - legacy_after checkpoint导出异常不得抑制，导致非COMPLETED STOP（如 STOP_EVIDENCE_EXPORT_FAIL）；
   - 最终 receipt_b 追加失败返回 STOP_FINAL_RECEIPT_FAIL（非COMPLETED，receipt_b仅初始claim但consumed/repeat ALREADY），且结果/可得证据仍可审计；
   - 正常路径保持：durable claim/receipt、Stage1 accepted production写材料/ledger、Stage2实际读取产品材料、V产品型关系、完整checkpoints/evidence、credit扣减、完成门；P1-v2 已通过控制流不回归。
3. **测试/交付**：仅零原生隔离 mock/故障注入；真实 `u1r.step` monkeypatch forbidden 计数0；`native_step_calls=0`、`ready_to_run=false`、无 live sentinel/claim；提供新目录文件、contract/math/report、result/test；不重复原 P1/P1-v2 归档/数学扫描。提交推送后 D 独立准入复审，待用户再次明确授权原生测试。

## 3. 停止条件

- 若无法在上述窄范围内闭合精确冻结/受审/authority 绑定与异常/最终回执 fail-closed，记录 BLOCKED/NEGATIVE并停止，不扩大范围、不创建 live sentinel/运行、不自动第四轮；旧资产保留。
- 无自然运行/M9/H2/READY/Stage9/10/D04；公开模板/固定 token 不是独立用户授权；拥有底层存储写权限整体回滚不在代码可防范围，需外部授权/收据保管边界声明。
