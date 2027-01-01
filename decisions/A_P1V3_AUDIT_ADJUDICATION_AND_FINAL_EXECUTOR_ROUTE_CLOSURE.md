# A · P1-v3 独立审计裁决：接受精确身份绑定与四类异常回归修复，接受最终结果写失败仍COMPLETED反证；按停止条件最终关闭当前执行器路线（不自动 P1-v4）

- 日期：2027-01-01
- 角色：A（科研经理；接受 D P1-v3 窄范围审计，拒绝当前精确版本原生准入，最终关闭当前执行器路线，不自动开启第四轮）
- 远端同步：`main` 更新至 `92fdf7f3336a0a2802e627e82b3ace0451b6a0c8`（D P1-v3 审计提交）；受审 B/C/Codex `edb61fdaf3b502fa6458747573f9936d173ca812`；P1-v3 开启 A `98cd8276c9cdde8b917abc95673549787ce4f0be`、绑定 `bafe1f36cf3eaf232ac9e7afa9f429ab3613f0fb`。
- D 审计交付（A 已核对文件哈希）：
  - `science/Q-GAP13-5_UH2_CONTINUOUS/D_P1V3_EXACT_IDENTITY_FAILURE_EVIDENCE_INDEPENDENT_AUDIT.md` SHA256 `51ffaf22d120f920c428f4bc7f15e2ec266cdbbf38ef0dc07e40165d7dba3b5a`
  - `science/Q-GAP13-5_UH2_CONTINUOUS/verify_p1v3_independent.py` SHA256 `f964b13ee89d7c74d4a8e472996270a77c03b7c78b5e58821f787db75b811d1b`
  - `science/Q-GAP13-5_UH2_CONTINUOUS/d_p1v3_independent_result.json` SHA256 `867e7a8a8c543fd772a253b966d7d75da28b4c1b2aac49535521842cd426efef`
  - `science/Q-GAP13-5_UH2_CONTINUOUS/D_P1V3_SHA256SUMS` SHA256 `10f14eef910d759db2a4ff503b677dec111bba7f480febf488fed3a64281b208`
- 更新清单：`science/Q-GAP13-5_UH2_CONTINUOUS/UH2_ORIGIN200_MINIMAL_COMPOSITION_REQUIREMENTS_V1.json`（新增 `p1v3_submission_review`，记录最终路线关闭；不追加 P1-v4 或新任务/授权）。

## 1. 接受 D P1-v3 有限接受与验证结果

D 裁决 `LIMITED_ACCEPTANCE_P1V3_EXACT_IDENTITY_AND_NAMED_REGRESSIONS_BLOCKED_FINAL_RESULT_EVIDENCE`。A 接受。

### 1.1 接受已闭合的两项窄范围纠偏成果

- **D-P1V2-01 精确身份绑定通过**：127 paths/106 runtime entries/110 checker pins复算；冻结物理源码 **18/18**、微程序 **2/2**、外部 expected与运行时加载核心身份 **9/9** 一致；固定前态 SHA/digest一致；executor/manifest/expected 哈希匹配；错误 commit/host/placeholder/frozen expected负控全拒；公开模板/固定 token 不作为独立授权；无 live sentinel/claim。D 在无 Git 工作树的隔离镜像中仅在非物理 mock 测试覆盖 HEAD getter，未冒充真实 host 准入；实际运行仍需精确受审 checkout/HEAD 与独立授权。
- **D-P1V2-02 四类命名回归修复通过**：step异常 attempts=1/completions=0且repeat consumed；post-step overlay异常导出pre/legacy/obs边界证据；legacy checkpoint导出异常STOP非完成；final receipt append异常STOP非完成且repeat拒绝；正常本地mock证据/Stage1/Stage2/credit/完成门保持；真实 `u1r.step` forbidden调用0、native0、无live claim/预算。
- 无 O1/P1数学或归档扫描重复、无新合成夹具、无冻结物理/旧证据改动；保留此前有限局部V产品型消费者、one-shot控制流与证据/资源资产。

### 1.2 接受 D-P1V3-01 阻断反证（最终结果文件写入失败仍COMPLETED）

D 独立仅替换 `_write_file_fsync` 针对 `result.json` 注入写失败（非物理mock，stub1，repeat `ALREADY_CONSUMED`）实测：
- finalizer 先写最终 receipt_b、后写 result.json；inner `record_write` 捕获 result.json 写异常只填 export_errors，外层未依据该失败改写状态；
- 结果状态仍 `P1V3_COMPLETED`，final receipt 最后一行为 COMPLETED 且 `evidence_export_errors={}`，`result_evidence_persisted`缺失，磁盘无 `result.json`，仅4件 checkpoint/obs存在；
- 正常成功 receipt 也不绑定 result.json hash（receipt先于导出），不能构成完整最终证据提交闭合；一次性消费/重复拒绝仍正确，纯局部工程缺陷非物理/科学反证。
A 接受为明确阻断：**final receipt 引用的完整证据未持久验证/未绑定 result bytes 时不得返回COMPLETED；结果文件自身写失败必须fail-closed为STOP/NEGATIVE并记录错误。**

## 2. A 最终裁决：按停止条件关闭当前执行器路线，不自动 P1-v4

用户授权 P1-v3 时明确“仅处理两个硬缺陷…纠偏后提交 D 独立准入复审，并再次经我明确授权后才可申请一次有界原生测试”；A 开启时也明确“若窄范围仍无法闭合，记录 BLOCKED/NEGATIVE并停止，不扩大范围、不自动第四轮”。D 审计亦明确“依据既定停止条件收口审计，不自动进入 P1-v4；无 further unrelated gate/fixture/algebra research”。A 裁决：

1. **最终关闭当前执行器路线**：状态 `P1V3_BLOCKED_NEGATIVE_EXECUTOR_ROUTE_CLOSED_FINAL`。当前精确版本 `edb61fda` 不获原生准入；不创建 live sentinel/claim；不消费任何原生/旧预算；不自动开启 P1-v4/第四轮执行器修补。
2. **不再新增任务/授权/通用门禁轮**：本次不追加 requirement，不启动新合成夹具/代数容量/O1/P1扫描/分布式门禁项目；不把工程资产与审计步骤当机器能力。若未来确要继续，须由用户提出新的显式科学任务或明确窄范围授权，A 再另行立项；当前无自动后继。
3. **保留全部资产与反证**：P1固定归档缺口/前态、P1-v2 durable claim与分阶段V消费者、P1-v3精确冻结/微程序/expected及四类异常修复、所有D审计与最后 result.json写入假成功反例原样保留；不改冻结物理/旧证据/旧P1/P1-v2/P1-v3原件。
4. **科学状态不变**：尚无真实合法单边原生实验/自然轨迹/整机机制积累/Stage9/10进展；V/W区分与历史贡献边界继续保留为科学认识；当前路线关闭不提升任何阶梯。后续任何真实原生测试都必须来自新的可信精确候选与独立准入，不能沿用已关闭版本。

## 3. 交接

当前执行器路线最终关闭；无新任务/新授权/原生运行/READY/M9/H2/Stage9/10/D04。CURRENT/HANDOFF/manifest/PROJECT_MAP由A更新；旧证据/冻结基座不改；未跟踪 `uh2_i08_v8_target_fixture_g8zr8pk8/` 排除。
