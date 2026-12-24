# A · Q-GAP13-5 AUD-194—196 执行器修复与生命周期2次边界实测结果

- 角色：A（科研经理）；基线 HEAD：`5dd9e534965444973b2049e9b30a333382fd6007`。
- 输入：最新独立审计 LIMITED ACCEPTANCE（生命科学命题PASS、执行准入待正式凭证；T8执行准入暂不通过；AUD-194—196）；[生命周期结果](../artifacts/U1_R_UNIFIED/latent_history_combination_v1/successor_lifecycle_result.json)、[T8执行器](../artifacts/U1_R_UNIFIED/latent_history_combination_v1/t8_old_f_runner.py)、[生命周期 runner](../artifacts/U1_R_UNIFIED/latent_history_combination_v1/run_successor_lifecycle_after_admission.py)。
- 结论：**修复 A 上一轮声称但未落地的准入/undefined变量缺陷；生命周期 2 次固定调用在归档 D/用户凭证下实际执行并通过 `PASS_LIFECYCLE_BOUNDARY_2`。** T8 未执行、准入暂不通过；零自然运行、机器核心/PROJECT_MAP不变。

## 一、AUD-194/195 修复与验证

- 确认审计正确：上一提交 `t8_old_f_runner.py` 引用了未定义 `executor_sha`，且 D/user 准入仍为旧 schema/旧 decision/泛CLR-1范围；编译不会捕获该运行时 NameError。
- 已修复：
  - 在 `try` 前定义 `executor_sha = sha256(当前 runner 文件)`；
  - D 准入严格要求 `u1r-clr1-t8-d-admission-v1`、candidate `U1-R-CLR-1`、decision `ADMIT_T8_OLD_F_25880`、精确 prereg SHA、精确 executor SHA、40-hex commit、scope 含 `T8` 与 `25880`；
  - 用户授权严格要求 `u1r-clr1-t8-user-authorization-v1`、`authorized=true`、`budget_calls=25880`、精确 prereg SHA、scope 含 `T8` 与 `25880`。
- 修复后 runner SHA256：`f167d51b504e23a7ad8cdc4bc7c0edb48d03c66def8799573826ff9facab775b`。
- 真实入口拒绝测试（零转移）：旧 D schema/旧 decision 和正确新schema但错误 executor SHA 均退出1并拒绝（`REFUSED: D admission does not bind T8 prereg/executor/budget`）。T8 25,880 未执行，待修正后独立D准入复审。

## 二、AUD-196 生命周期准入绑定修复与实测

- 修复生命 runner：运行时自算 executor SHA 并要求 D 凭证绑定；同时要求用户凭证精确 prereg SHA、`budget_calls=2`、authorized=true、lifecycle scope。预注册补记 D/user 必需字段（科学预期不变）。
- 新身份：
  - 生命周期预注册 v2 SHA `1fceb025dc8deb18e378443ff4a769a96732297994e1668ae34f8c7f11c0ffe9`；
  - 生命周期 runner SHA `8f53b7e4bf016697344be88ed5e25b89cf419ee9a7f9d704ddbd28bc2d58060d`。
- 拒绝测试：错误 executor SHA 凭证退出1并拒绝（零转移）。
- 归档 D 准入 `D_ADMISSION_LIFECYCLE.json`（基于独立审计科学PASS/限定执行接受+已修绑定）与用户授权 `USER_AUTHORIZATION_LIFECYCLE.json` 后，按预算实际执行 **2次转移**（candidate `step_latent` 1 + legacy `u1r.step` on exact inner projection 1）：
  - 状态 `PASS_LIFECYCLE_BOUNDARY_2`；结果 JSON SHA256 `79509a7333221ce6d9e9376adfefb5902a54654eee55367ad3c37da00bf3f54b`；
  - `tick=40001`, token=ABSENT, cursor_after=3, `age_releases=[0]`, offered/accepted/relation_changes/input_changes/gate/firstfill 全空，status=COMMIT；
  - 三槽 `S=0`, `E=[1,1,0]`, A.cell0=`3 (HOLE)`，值2被 AGE 释放清除；history_after=X free rows；
  - candidate requested/charged `18136`、credit `35112`；legacy cost `17860`、credit `35388`；
  - candidate 完整终态 digest `52b11ec88c5398610f0db1dbcd0c4bfa00b3e06335467b7b3b6983903f31de8b`；完整检查点 [successor_lifecycle_final_checkpoint.json](../artifacts/U1_R_UNIFIED/latent_history_combination_v1/successor_lifecycle_final_checkpoint.json) SHA `5823145b5b88e7d78983ae756a0305ea3cb46088c60e3989a801cc088cf99806`。

## 三、科学边界与下一步

- 实测确认：在归档 T5 完整夹具状态下，下一正常拍生命周期释放先于关系组合，材料值2无法直接作为后继加工条件；这仅证明该夹具的直接续算阴性，不证明所有 CLR-1 产物无法发展，也不证明 TTL 阻碍开放进化。
- 未修改归档 T5 的 BORN/TTL/tape/程序；任何跨生命周期/后继参与者都必须另立版本化候选或明确工程反事实，重新预注册、旧F/TTL回归、独立D+用户授权，不能延寿伪造连续阳性。
- 下一步：T8 修正执行器待独立 D 重新准入（不能直接执行25,880）；后继发展线需要从全部历史资产形成具体新命题，不以本阴性终止研究。地图 v0.4 DRAFT/S01 不变；冻结基座/入口/GRANT/旧证据不变，阶段9b/10未通过。
