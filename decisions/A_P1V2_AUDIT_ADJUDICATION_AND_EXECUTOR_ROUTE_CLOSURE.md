# A · P1-v2 独立审计裁决：接受工程纠偏与局部产品消费者，触发停止条件，正式收口当前执行器路线（阻塞/NEGATIVE，不自动第三轮修补）

- 日期：2027-01-01
- 角色：A（科研经理；接受 D P1-v2 审计限定结论；按先前停止条件关闭当前执行器路线，不批准当前版本原生运行，不自动开启第三轮执行器修补，不新建通用门禁任务）
- 远端同步：`main` 更新至 `32e917bb91def9132bad8fab0061295390026910`（D P1-v2 审计提交）；受审 B/C/Codex `398c54689938b45396a99635029b9d66b88cfaa3`；P1-v2 开启 A `70c2e9747ae4ea0e7f0adfccd81b5d792c0012bd`、绑定 `cacd05bb07339fd4bca994a5f207406b2b9f6848`。
- D 审计交付（A 已核对文件哈希）：
  - `science/Q-GAP13-5_UH2_CONTINUOUS/D_P1V2_EXECUTOR_PRODUCTION_EVIDENCE_INDEPENDENT_AUDIT.md` SHA256 `94dc34fb5389088634ce380963794da8a45ba9b00777bfc76af7a92a46a5d3f0`
  - `science/Q-GAP13-5_UH2_CONTINUOUS/verify_p1v2_independent.py` SHA256 `e3a288ecd4dc20a51fd7bf5b9aa9a8db3c3dce3f12ba01ff70fd3bb5ac3a88fa`
  - `science/Q-GAP13-5_UH2_CONTINUOUS/d_p1v2_independent_result.json` SHA256 `d18e5d301b3a9f5309e4fea55352d91181fbc91017b633300c546bb00a290654`
  - `science/Q-GAP13-5_UH2_CONTINUOUS/D_P1V2_SHA256SUMS` SHA256 `4cf59c517c93289e1a1e946ee76d458c679b0021941aeb571d0795b799253c2d`
- 更新清单：`science/Q-GAP13-5_UH2_CONTINUOUS/UH2_ORIGIN200_MINIMAL_COMPOSITION_REQUIREMENTS_V1.json`（新增 `p1v2_submission_review`，记录 route closed/blocked；不追加新任务或授权）。

## 1. 接受 D P1-v2 审计裁决与限定成果

D 裁决 `LIMITED_ACCEPTANCE_P1V2_MOCK_CORRECTIONS_BLOCKED_EXACT_ADMISSION_AND_FAILURE_EVIDENCE`。A 接受。

### 1.1 接受已实际成立的工程纠偏（零原生/隔离 mock，非物理证据）

- 104 paths/88 pins/executor 84 manifest pins 核验；`P1V2_TESTS_PASS`；executor SHA `8d585dfb...`、core `2c99a114...`、manifest `ed648324...`、固定前态 `7bc61ec7...` 保持；独立 verifier trap 真实 `u1r.step` 0次。
- 本地同 root mock：首次 `P1V2_COMPLETED`，重复 `ALREADY_CONSUMED`，stub仅1次；五件正常 evidence文件（prestate/legacy_after/poststate checkpoints、legacy_obs、result）可恢复；33显式赋值/28唯一材料格/抽象credit 53248→53215接受（非D04）。
- 分阶段 Stage1 实际产品写入/readback+accepted ledger、Stage2 读取实际产品材料形成 V、blocked/mismatch/protected conflict/完成敏感门作为**局部 mock 控制流设计**接受；**不**作为真实合法转移/物理能力证据。单buffer归档门修复接受为限定修复。
- 未重复 O1/P1 归档扫描；未新建 live claim/sentinel；未消耗原生预算/旧68488预算；无冻结物理改动。

### 1.2 接受两个阻断准入缺陷（触发先前停止条件）

1. **D-P1V2-01 精确物理身份/授权绑定不完备**：84 runtime pins 中 `bases/U1-R` 路径为 **0**；被导入冻结机器源码/微程序身份未以外部受审SHA绑定到manifest；u1r启动自算pin不是与外部授权值比较。Sentinel仅绑定executor自hash、manifest、prestate，未绑定精确受审commit/approved host/run authority；receipt只记录实际hostname/pid。本地 O_EXCL/fsync sentinel/receipt能阻止同根重复（合作单机信任可接受），但公共模板/固定token不是独立用户授权。A 接受：原生执行前必须以独立批准值核验冻结物理源码+ROM哈希及批准host/commit，不能从磁盘自推。
2. **D-P1V2-02 异常/最终回执路径证据不完整（隔离故障注入复现）**：
   - step stub抛异常实际调用1次但结果报 `step_function_calls=0`（计数在返回后才记；已消耗/重复拒绝正确，但 attempted call vs completed transition 混淆）；实际原生异常也不得被解释为零预算消耗/静默重试。
   - post-step overlay异常时既有pre/legacy-after/legacy_obs bytes在返回/导出中丢失（仅result.json）；违反已可得完整边界证据义务。
   - 最终 receipt_b 追加失败被吞，仍返回 `P1V2_COMPLETED` 而 receipt_b仅初始claim一行；`legacy_after` checkpoint导出异常也被抑制。A 接受：未确认durable finalization不得报完成成功，异常证据丢失不可准入。

### 1.3 接受 D-P1V2-03 新科学区分（有限 FACT）

- `V=X+2Y=A_R(P+2Q)=A_R W`（因 `X=A_R P+d, Y=A_R Q+d`, `d+2d=0`）；新输出 `E(V,R)=A_R^2 W+d`，旧O1 `E(W,R)=A_R W+d`。显式关系变更是 A 许可且交付已声明的局部新材料消费者，但**不保持原 W 全部功能**。
- 固定P=022/Q=110全27R独立复算：V与W规则材料一致 **1/27**；consumer输出与旧W一致 **2/27**；删除Y产品改变输出 **26/27**；将Q规则系数置0但仍产生其affine输出改变输出 **24/27**；R=111、222产品删除敏感但Q系数变化不敏感。产品贡献保持≠产生产品的机制/系数功能保持；不能据此声称联合历史机制保持。该 census 非实际单边原生失败证据，A 不据此重启代数/容量研究。

## 2. A 裁决：触发停止条件，正式收口当前执行器路线

A 在 P1-v2 开启已明确规定：**若任一硬约束（精确绑定、实际生产消费、完整证据/资源等）仍无法闭合，记录 NEGATIVE/阻塞并停止当前执行器路线，不重置预算/不添加合成夹具/不扩格/自然；不自动第三轮。** 当前 D-P1V2-01/02 两个硬约束仍未通过，D 也明确“不自动开启第三轮执行器修补”。A 裁决：

1. **正式关闭 P1-v2 执行器原生准入路线**：当前精确版本 `398c5468` 不获原生运行授权；不创建 live claim/sentinel；不消费任何原生预算/旧预算；不再自动提交第三版执行器修补任务。停止条件已满足，状态为 `BLOCKED_NEGATIVE_EXECUTOR_ROUTE_CLOSED`。
2. **保留所有有限资产与反证**：P1 固定归档缺口、P1 合成前态/候选源、P1-v2 durable claim/receipt 设计、分阶段 accepted-production/material-readback控制流、正常路径证据导出、33/28资源分账、V/W关系区分与所有D反证原样保留；不删除、不改写旧证据/冻结基座/旧P1/P1-v2原件。
3. **不再开通用门禁/第三轮自治修补**：本次不追加新任务 requirement、不授权新任务/预算、不重启执行器/合成夹具/代数容量/O1/P1 旧扫描；不把工程纠偏/审计通过当机器能力或Stage进展。若未来用户/A要再次推进，须作为新的显式任务提出新的科学目标与硬约束，而非自动继承的执行器补丁循环。
4. **科研结论边界**：当前无任何合法单边原生运行、无自然轨迹、无整机/Stage9/10进展；机械 mock 与局部V消费者仅作为可保留资产；产品贡献与机制系数功能保持的区分进入 CURRENT/HANDOFF 科学认识，供未来真正机制积累构造参考。旧有效功能必须保持、完整历史身份认证非普遍必要条件、不得以产品敏感冒充机制保持。

## 3. 交接

P1-v2 执行器路线正式关闭于阻塞/NEGATIVE；无新任务/无新授权/无原生运行/无READY/M9/H2/Stage9/10/D04。CURRENT/HANDOFF/manifest/PROJECT_MAP由A更新；旧证据/冻结基座不改；未跟踪目录 `uh2_i08_v8_target_fixture_g8zr8pk8/` 排除；D独立审计结果已采纳，无需 A 最终前再改受审提交。
