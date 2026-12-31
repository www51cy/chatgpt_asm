# P1-v2 一次性执行权、实际生产消费与证据闭合的零原生纠偏

- 任务：`P1V2_SINGLE_LEGAL_EDGE_ONE_SHOT_EXECUTOR_AND_ACCEPTED_PRODUCTION_CONSUMER_CORRECTION`
- 角色：B（数学/有限控制流与证据界）；输入基线 `cacd05bb07339fd4bca994a5f207406b2b9f6848`
- 工件：`artifacts/P1V2_SINGLE_LEGAL_EDGE_EXECUTOR_CORRECTION/`（`p1v2_executor_core.py` SHA256 `2c99a114...`、`p1v2_executor.py` SHA256 `8d585dfb...`、`p1v2_pin_manifest.json` SHA256 `ed648324...`、`p1v2_claim_sentinel_template.json` SHA256 `1a03a6f5...`、`p1v2_result.json` SHA256 `316cdb78...`、`test_p1v2_correction.py`）；84 manifest pins + 4 P1-v2 pins=88 pins核对。
- 证据等级：FACT（零原生控制流/mock、来源/代码/前态哈希）；所有 mock 结果标 `MOCK_STUB_NOT_PHYSICS_CONTROL_ONLY`，非物理转移或自然证据。

## 1. 三个 D P1 阻断的对应修正

### 1.1 D-P1-01：持久化消耗前 claim

不变量：任何原生 step 之前必须存在唯一未消耗 sentinel；消耗动作先于验证/step 且持久化，任何失败/异常/STOP/成功均不再可执行；重复/篡改/损坏/删除不可绕过为新的未消耗状态。

- 固定前态 sentinel 模板（`UNCONSUMED`）绑定 package_id、executor 源码 SHA、pin manifest SHA、prestate SHA；executor 读取自身源码 SHA 与 sentinel 字段比对，防止候选源/前态/清单替换。
- 执行序列：认证令牌检查 → sentinel 存在/合法/UNCONSUMED 检查 → 检查 receipt_a/receipt_b 不存在 → `O_CREAT|O_EXCL` 写 `receipt_a.json`（+fsync）与 `receipt_b.jsonl`（+fsync）→ 原子写临时新 sentinel 并 `os.replace` 为 `CONSUMED`（+fsync 文件/目录）→ 之后才做 pin/prestate 验证与 step 调用。
- 若 sentinel 已 CONSUMED 或 receipt 存在 → 结构化 `ALREADY_CONSUMED/CLAIM_FAIL_CLOSED`，step前返回；若 sentinel 删除/损坏/字段不符 → `SENTINEL_INVALID_OR_MISSING`，step前拒绝；若 pin manifest 校验失败或 step 异常、STOP → 已消耗 receipt/sentinel保留，无重试。
- 候选入口自身用单次字节 buffer 验证 pin manifest（SHA固定 `ed648...`）与全部84文件，并单次读取 prestate bytes、核SHA后直接用同一 bytes `HistoryWorld.restore`（不从路径二次读取）。
- 信任边界：删除/损坏/伪造 sentinel 或双 receipt 由测试验证 fail-closed 不执行；额外抵抗拥有底层存储写权限者整体回滚替换不在本数学不变量内，需外部不可回滚授权（A/用户授权/receipt保管）；预注册明确 live sentinel 由 A/用户授权后一次性放置，不随仓库提交。

### 1.2 D-P1-02：显式阶段生产/消费（新产品型关系）

原 O1 系数型 `W=P+2Q` 在写产品前由系数算，未读实际生产产物。P1-v2 显式声明改用**产品型关系**
\[
V = X_{\text{actual}} + 2 Y_{\text{actual}} \pmod 3
\]
其中 \(X_{\text{actual}},Y_{\text{actual}}\) 是 Stage1 当前边 accepted production 实际写入产品格并经材料 readback 的三元向量；明确 \(V\ne W\) 原定义，不冒充 O1 结果。

- Stage1（仅当单位 signed/ready/规则仍P/Q）：对 oldP(base0)、q(base12) 执行当前边生产，写 product三格（expected=eval_rule(rule,R)）与 token0，随后从实际材料 readback；独立 expected 再与 readback 比对作为 feedback，写 token1/ack。每个源记录 accepted-production ledger（base/source/rule/input R/read window/product cells/readback/writes/digest）。不再只写公式后自比。
- Stage2：读取材料实际 product 三格，先验证每源 readback 与 Stage1 ledger 一致（不一致拒 `stage2_material_ledger_mismatch`）；用实际读取的 \(X_{\text{actual}},Y_{\text{actual}}\) 计算 V，写 signed consumer unit p=(1,V)/f/check 与全部6 markers，再对 consumer 执行生产/feedback 实际材料写入并记录 consumer read/ledger。
- 负控：block q production → `STOP_MISSING_Q_ACCEPTED_PRODUCTION`（无 q accepted ledger，Stage2不进行）；改变实际 q 产品材料 → ledger mismatch `STOP_STAGE2_READ_OR_LEDGER`；q去除对照 `V_q0=X_actual`，要求 `eval_rule((1,V),R) != eval_rule((1,V_q0),R)`，否则 `STOP_NEGATIVE_Q_INSENSITIVE`/完成门失败。固定前态 mock R=(2,0,2) 下 X=102,Y=202,V=200，consumer输出100≠q去除011，敏感成立。
- 旧P单元的产品X保持旧规则输出（在归档R∈{211,222,210}时另检查X匹配102/202/202、Y匹配001/121/022；不重建H/tick）。完成条件不删除旧P功能；新增q通过实际产品Y进入V。

### 1.3 D-P1-03：完整证据、完成门与资源

- COMPLETED 门要求同时满足：完整状态合法、post checkpoint restore digest一致、旧 accepted fields 保持、row0/2 scope不变、protected material保持、recognized final=[0,12,blank]、q敏感、归档R适用时匹配、credit>=0。任何一项失败→STOP，不 COMPLETED。
- 失败/异常/STOP 亦写入 evidence目录：prestate checkpoint完整bytes、legacy_after checkpoint bytes（若可用）、legacy_obs完整JSON、poststate checkpoint完整bytes（若生成）、result完整JSON；receipt_b追加 final record。检查器 mock 示例还内嵌完整 checkpoint base64、stage1/stage2 ledger，均可`HistoryWorld.restore`恢复（非仅digest）。
- 资源：每次显式赋值成本1 credit；Stage1 12 + Stage2 21 = **33显式赋值**，唯一材料格 **28**（production token与feedback token同格等重叠已区分）；mock legacy credit 53248→53215（53248−33）；若legacy credit<33则STOP_INSUFFICIENT_CREDIT；post World写入credit_after，检查0≤credit_after≤GRANT。D04未闭合，不称D04/完整物理成本。
- 归档入口单buffer：`strict_archive_load_single_buffer` 读取 raw bytes 一次，验证gzip/logical SHA 后仅从同一logical bytes解析320条/unique keys；missing/empty/无关/首行-only均结构化FAIL；无校验后按路径重读。

## 2. 隔离非物理 mock 控制流结果（非物理执行）

在 monkeypatch 真实 `u1r.step` 为 forbidden（全程调用0）下，使用固定 P1 前态 bytes 作为 stub 返回状态与临时 claim root：

- 第一次 mock：`P1V2_COMPLETED`，mode `MOCK_STUB_NOT_PHYSICS_CONTROL_ONLY`，physics_execution=false，stub调用1，native_step_calls=0；Stage1 ledger 2条 accepted；Stage2 reads/ledger/V/X/Y 正常；q sensitive=true；state legal/checkpoint restore/old accepted/row scope/protected/recognized[0,12,24]全过；evidence文件完整并可从bytes restore；credit 53248→53215；unique cells28/assignments33。
- 第二次同root：`P1V2_ALREADY_CONSUMED`，stub调用仍1。
- 删除 receipt_a 后重复：`P1V2_ALREADY_CONSUMED`；删除 sentinel：`P1V2_SENTINEL_INVALID_OR_MISSING` (sentinel_missing)；损坏 sentinel：同拒；伪造 receipt（首次前）：`P1V2_CLAIM_FAIL_CLOSED` stub0；篡改 sentinel候选hash：`SENTINEL_INVALID` stub0；错误授权：PermissionError stub0。
- 异常 stub：第一次`P1V2_STOP_LEGACY_EXCEPTION`，已消耗、evidence存在；第二次`ALREADY_CONSUMED` stub仍1。
- 保护格冲突 stub（legacy_obs写marker84）：`STOP_PROTECTED_CONFLICT_ATOMIC` 冲突[84]，已消耗；二次ALREADY stub1；无保护格覆盖。
- 完成门不敏感 mock shape：`P1V2_STOP_NEGATIVE_COMPLETION_GATE_FAIL` failed_check=q_changes_consumer_product，不 COMPLETED。

## 3. 边界

- 上述均为隔离非物理stub/mock控制流证据，不是原生机器转移、物理可行性、自然历史或能力验收；固定前态为合成合法夹具，实际授权运行时的 legacy accepted writes/protected/footprint/actual R/实际成本仍未知，只能在单独授权后由真实 step 揭露。
- 纠偏满足D P1三项代码/证据闭合要求但D独立准入复审尚未进行；当前 live sentinel 未创建、native_run_authorized=false、ready_to_run=false；须 D 复审后再另请 A/用户对精确版本单独一次授权；若授权运行遇任一 STOP 则消耗并停止，无重试/第二边/扩格/标签/免费历史/自然/M9/H2/Stage9/10/D04。
- 信任边界：本地 receipt/sentinel 防重复/伪造/损坏/删除在正常存储语义下 fail-closed；整体存储回滚或拥有底层写权限者可恢复模板，须由外部授权/receipt保管约束，不属本零原生证明范围。
