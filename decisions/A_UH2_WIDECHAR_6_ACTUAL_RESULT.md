# A · Q-GAP13-5 UH-2宽字符实验固定6次实际结果（PASS_UH2_WIDECHAR_6）

- 角色：A；执行基线 HEAD `8d9946da`（含D准入 `UH2_WIDECHAR_D_ADMISSION.json` 与用户明确授权 `USER_AUTHORIZATION_UH2_WIDECHAR_V1.json`）。
- 准入/授权：D审计提交 `bb7fdb1b374b647704bc6c5be286922026fccf9d`、D准入文件提交 `ed9aaaedb4ced2b0e4c399011a12204216c6f71f`、用户授权提交 `8d9946da`；绑定源码`1802885a…`、预注册`8887fc4b…`、runner`04378f85…`、helper`5d1ffe4d…`。
- 一次性保护：runner在首调前 `O_EXCL` 创建并fsync `UH2_WIDECHAR_ONE_SHOT_CLAIM.json` SHA `1497873d…`（`one_shot_consumed=true`、no-retry），核对全部哈希后**恰执行一次**；结果 [widechar_validation_6_result.json](../artifacts/U1_R_UNIFIED/unified_history_v2/widechar_validation_6_result.json) SHA `c60295eb9dca0259b551db91afb7aca5d3cd33e71159835cd3f0f0092956c831`，`PASS_UH2_WIDECHAR_6`，6/6事件COMMIT、6 distinct after、逐字段符合预注册。最终状态 [UH2_WIDECHAR_EXECUTION_FINAL_STATUS.json](../artifacts/U1_R_UNIFIED/unified_history_v2/UH2_WIDECHAR_EXECUTION_FINAL_STATUS.json)。

## 实际观测

- `S_wide_absent_control`：候选/legacy均offered0、committed0、无变化；cost候选27352/credit25896、legacy27076/26172。
- `S_wide_ascii_A`：token 'A'经冻结输入律后，候选/legacy均offered `[ALLOC,LOAD,LOAD]`（地址12/24/36），accepted3；实际变化`A.R0 2→1、A.CHILD 0→515、slot1 E 0→1/S 0→1/PARENT 0→513`；候选cost29529/credit23719，legacy29251/23997。
- `S_wide_unicode_ming`：token '明'经输入律后，候选/legacy均offered `[ALLOC,WRITE]`（地址24/36），accepted2；实际变化`A.CHILD、A.cell1 1→2、slot1分配字段`；候选29523/23725、legacy29243/24005。
- 总实际费用候选86404、legacy85570、差834；两臂关系/材料结果保持预注册一致，候选与legacy历史保持/成本差异按候选律记录，属继承输入律兼容与有界潜伏历史保持验证。

## 边界

- 仅验证固定内部最小单元格配置下宽字符内容能改变关系组织和实际加工；ABSENT vs 非ABSENT同时改变输入工作及触及活跃行，非单变量物理干预；非新关系处理能力/下游功能消费/共同Φ/自然形成/9b10证明。
- 新6次预算已消耗，禁止重跑；UH2前8/连续8已耗禁重跑；不建UH3/US2/UB2/CB2、不改冻结U1-R/旧入口/GRANT/旧证据；独立事后D审计待；MAP保持DRAFT无节点边变化。
