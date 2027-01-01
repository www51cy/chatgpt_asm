# P1-v3 精确冻结物理/受审版本身份与异常回执 fail-closed 的零原生纠偏

- 任务：`P1V3_EXACT_FROZEN_PHYSICAL_IDENTITY_AND_FAILURE_CLOSURE`
- 角色：B（有限身份/失败语义证明）；输入基线 `bafe1f36cf3eaf232ac9e7afa9f429ab3613f0fb`
- 工件：`artifacts/P1V3_EXACT_FROZEN_IDENTITY_AND_FAILURE_EVIDENCE_CLOSURE/`；`p1v3_executor.py` SHA256 `9bd6e35a...`、`p1v3_frozen_core_expected.json` `a90954b7...`、`p1v3_pin_manifest.json` `14b968f7...`、`p1v3_claim_sentinel_template.json` `4946afd1...`、`p1v3_result.json` `b11cd3cb...`；110 pins核对。
- 证据等级：FACT（身份哈希/隔离非物理故障注入控制流）；非原生/非物理执行。

## 1. D-P1V2-01 精确身份绑定

目标：任何候选执行前，实际被导入的冻结机器物理源码/微程序与受审预期一致，并且独立受审提交/host/authority绑定到一次授权记录，不能依赖`u1r`启动自算pin自身或公开固定token。

### 1.1 外部预期冻结清单

`p1v3_frozen_core_expected.json` 记录：
- `u1r_loaded_core_pins` 9个键：`__init__.py,state.py,physics.py,relations.py,resources.py,transition.py,observe.py` + `sha48_microprogram`（`design/D04_SHA48_MICROPROGRAM.json`）+ `microprogram`（`artifacts/D09_I08_ORIGIN144/unified/candidate/D04_MICROPROGRAM_CONTRACT.json`）；
- `all_frozen_files` 20个文件：`bases/U1-R/src/u1r/*.py` 18个 +上述2微程序文件。

`p1v3_pin_manifest.json` 106 entries = 既有84 P1-v2 pins + P1-v2 manifest + frozen expected + 20 frozen files；manifest SHA固定于executor `14b968...`。

### 1.2 单次字节验证与独立比较

`verify_pins_and_prestate_single_buffer()`：读manifest bytes一次，核SHA；逐项读每个file bytes一次并核SHA（prestate/expected bytes保存在同buffer）；要求expected中每个冻结文件均在manifest同hash绑定；读取实际 `u1r._LOADED_CORE_PINS`（模块启动自算），与外部 `expected['u1r_loaded_core_pins']` 逐键比较，必须完全相等；用同一prestate bytes restore `HistoryWorld`，核预注册SHA/digest。任何不一致返回结构化FAIL，不调用step（claim先消耗，重复ALREADY）。

### 1.3 Sentinel/授权绑定

模板与live sentinel都要求字段：
`schema=P1V3-CLAIM-SENTINEL-v1`, package_id, `candidate_executor_sha256`（必须等于当前executor文件自hash）, `pin_manifest_sha256`（固定）, `frozen_core_expected_sha256`（固定）, `prestate_sha256`（固定）, `approved_reviewed_commit`（必须非`PENDING_`且等于当前`git rev-parse HEAD`）, `approved_host`（必须非占位且等于当前`socket.gethostname()`）, `approved_authority`（非空非占位独立授权标识）, `sentinel_id`, `state`。
模板（artifacts内）`approved_*` 全为 `PENDING_*` 占位，`read_sentinel(template)` 必须拒绝；live claim root/sentinel不创建。测试mock harness在临时root填写当前HEAD/host/mock authority，只验证控制流，不是独立用户授权；实际授权须用户再次明确授权后由A/用户填写受审commit/host/authority并准备live sentinel。

## 2. D-P1V2-02 异常证据/最终回执 fail-closed

执行阶段状态机：

1. 认证/Sentinel/UNCONSUMED校验→原子claim+写`receipt_a`/`receipt_b`+sentinel CONSUMED（step前，任何后续失败已消耗）。
2. pin/prestate单buffer验证，不通过→`P1V3_STOP_PIN_OR_PRESTATE_FAIL`（attempts0/completions0），finalization写出已得pre bytes/result并追加最终receipt（失败语义亦记录）。
3. `step_function_attempts=1` 在调用前设置；调用step：
   - 抛异常→`P1V3_STOP_LEGACY_EXCEPTION`，attempts1/completions0，导出prestate+result evidence，追加最终receipt；
   - 返回→completions1，legacy_after/legacy_obs保存到外层变量。
4. overlay/consumer执行：
   - 抛异常→`P1V3_STOP_UNEXPECTED_EXCEPTION`，attempts1/completions1，finalization用已保存 pre/legacy_after/legacy_obs导出边界bytes+result（不再只剩result），追加最终receipt；
   - 返回→完成门过滤；状态映射P1V3_COMPLETED/STOP。
5. Finalization顺序：先写prestate/legacy_after checkpoint/legacy_obs/poststate boundary files并收集导出错误；任何导出错误把COMPLETED改为STOP_EVIDENCE_EXPORT_FAIL；然后追加最终receipt_b：
   - 追加失败→状态强制STOP_FINAL_RECEIPT_FAIL、`final_receipt_persisted=false`，再写result.json（fail状态），绝不COMPLETED；
   - 成功后写result.json；返回evidence hashes/errors。
6. Claim consumed后任何重复调用（含删receipt_a、删/损sentinel、异常、receipt失败）均ALREADY/INVALID不透传step；mock验证stub调用恒1。

## 3. 隔离非物理故障注入结果

真实`u1r.step` monkeypatch forbidden计数0；固定P1前态stub返回用于控制流（非物理执行）：

- 正常：`P1V3_COMPLETED`，attempts1/completions1，stub1，证据五件全可恢复，Stage1 ledger2，unique28/assignment33/credit53248→53215；repeat `ALREADY_CONSUMED`。
- identity控制：wrong_commit/wrong_host/placeholder_authority/placeholder_commit/wrong_frozen_expected_sha全部`SENTINEL_INVALID_OR_MISSING` stub0；篡改`u1r._LOADED_CORE_PINS`→`STOP_PIN_OR_PRESTATE_FAIL`外部expected mismatch stub0且第二次ALREADY；伪造receipt→CLAIM_FAIL_CLOSED stub0；模板占位拒绝；live sentinel absent。
- step异常→attempts1/completions0，evidence `[prestate.checkpoint,result.json]`，final receipt持久，repeat ALREADY stub1。
- post-step overlay异常→attempts1/completions1，evidence含pre/legacy_after/legacy_obs/result，repeat ALREADY stub1。
- legacy checkpoint导出异常→`STOP_EVIDENCE_EXPORT_FAIL`，export_errors记录`legacy_after.checkpoint`，poststate/pre/obs/result保留，非COMPLETED，final receipt持久，repeat ALREADY。
- final receipt追加失败→`STOP_FINAL_RECEIPT_FAIL`，`final_receipt_persisted=false`，receipt_b仅1初始claim行，result evidence保留，非COMPLETED，repeat ALREADY stub1。

## 4. 边界

- 所有故障注入/正常mock均为隔离非物理控制流证据，不是原生机器/自然轨迹/物理可行性/能力验收；无archive scan/O1/P1数学重复/新合成夹具/新live sentinel/预算。
- 真实原生测试仍需：D独立准入复审受审精确P1-v3提交 + 用户再次明确授权 + A/用户按模板填approved_*并一次性复制live sentinel到固定live root。之后1次legacy step+候选overlay；不得重试/重置前态/旧预算。
- 本地可信存储边界：正常存储语义下missing/placeholder/伪造/损坏/已消耗/追加失败fail-closed；具备底层存储写权限者可整体回滚/删改文件，代码无法防，需外部授权/收据保管约束。D04未过；无自然/M9/H2/READY/Stage9/10。
