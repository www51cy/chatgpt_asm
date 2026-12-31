# P1 报告：固定证据无合法联合 W 边的有界缺口与单边一次原生测试预注册包

- 任务：`P1_SINGLE_LEGAL_EDGE_JOINT_W_CONSUMER_QUALIFICATION_AND_FOOTPRINT_ARBITRATION`
- 角色：C 机器/实验分析（B 数学文档同轮；Codex 工件）
- 输入提交：`main` `23aa8764965ffea932ca44283777cccad5038ecd`（P1 开启 `fa4b4d2bb0946489c1d483784dba29817664928f`）
- 交付目录：`artifacts/P1_SINGLE_LEGAL_EDGE_JOINT_W_CONSUMER/`
  - `p1_edge_checker.py` SHA256 `d7100531319587db6844bfcbc0dd9694809f57b4761192ac707fabeda27cdba8`
  - `p1_candidate_edge.py` SHA256 `ada526d99499a129735de1ec73815b16b17e3e11dd6aaefe6f91a9c0b12f19f7`
  - `p1_prestate_checkpoint.json` SHA256 `7bc61ec7a4ba94d20bdde912fe49592ea53d2b296061c64cc939e62bf8c7179a`
  - `p1_result.json` SHA256 `fff7a8024de5a0a134e3958555cf979cd9511ecfb67fad2a136dd4ef92a931fb`
  - `test_p1_edge.py` SHA256 `ee33b7dc02f2a73baaaa6c06668167bc3bcc954529e1598891ed0a6b40d91159`
  - `P1_CONTRACT.md`
- 数学文档：`mathematics/P1_SINGLE_LEGAL_EDGE_EVIDENCE_GAP_AND_PREREGISTRATION_BOUND.md`
- 状态：`P1_STRICT_GAP_AND_ONE_SHOT_PREREGISTRATION_DELIVERED`（零原生严格证据缺口 + 待单独授权的单边一次预注册包；无原生运行/无 READY）。

## 1. 执行边界与工程门禁

实际运行：
1. `python3 -I artifacts/P1_SINGLE_LEGAL_EDGE_JOINT_W_CONSUMER/test_p1_edge.py` → `P1_TESTS_PASS`；
2. `python3 -I .../p1_edge_checker.py` 生成 `p1_result.json`；
3. `tools/check_repository.py` 全 PASS，`tools/test_root_contracts.py` 5 tests OK。

`natural_run=false`、`ready_to_run=false`、`native_step_calls=0`、`fixed_archive_replay_steps=0`。未调用 `u1r.step`/M8 candidate step；未改冻结基座/旧证据/A 专属文件；未触碰未跟踪 `uh2_i08_v8_target_fixture_g8zr8pk8/`。

**73 pins 全通过**（D O1/O1/N1/L1/K1/D K1/M1–M8/F/G/H/J、固定P1前态/候选源）；**D-O1-03 主入口修复回归**：`strict_archive_load` 先完整校验再解析，`main_with_archive(missing)` 返回 `status=P1_ARCHIVE_GATE_FAIL,error=archive_missing` 不抛异常；首行-only 归档返回结构化 FAIL；真实 320 归档 gate通过；严格 JSON/状态/冻结控制通过。

## 2. 固定证据扫描与严格有界缺口

- **320 U1-R 归档**：280 条 window 内转换的前态可由前一记录 image+当前 history 重建为合法 `HistoryWorld`（280/280）；320 after 状态仅1个识别 M8 unit（index238）；pre满足仅1个（index239）；**无任何记录/前态有≥2个 ready complete signed units**；`archived_legal_edges_hosting_joint_W_consumer=0`。
- **D M8 九步链**：仅 `events/step/units_before/units_after`，完整状态字段条目0，缺 base/H/tape/cursor/credit；有6个旧P base24生产记录可作输出基准，不能作完整合法边。
- **D O1 合成局部关系**：固定 H 释放18/27改变、全HOLE产品被接受、替代材料未绑定、受保护 markers84..89中四格被修改，不能作为合法生产边。
- 结论：`zero_native_legal_edge_deliverable_possible_from_fixed_evidence=false`。这是固定证据不足的严格有界缺口（非一般不可能）；本轮不自行执行原生 step，改交单边一次预注册包待 A/用户单独授权。

## 3. 单边一次固定预算预注册包

固定合成合法前态（明确非自然历史）：
- SHA `7bc61ec7...`，strict checkpoint restore/digest通过；tick2/cursor0/credit53248；units base0 oldP `p=(1,0,2,2)`、base12 newQ `p=(1,1,1,0)`，products三格全HOLE；行/HistoryWorld合法。

候选单边实现 `p1_candidate_edge.py`（未授权调用在 `u1r.step` 前抛 `PermissionError`；检查器只调用 preflight）：
- 仅带外部授权令牌才执行 **1次** frozen `u1r.step`；随后从真实 `legacy_obs` 计算 accepted footprint `protected`与实际R；要求 post-legacy units 恰 `[0,12]`、P/Q未变且ready；规划旧P/Q production+feedback、consumer W=P+2Q signed unit、markers全部6格、consumer production共 **28个唯一材料写入格**；若任一格在真实 protected 中则**原子 STOP 不写任何候选格**；否则写入并验证产品非HOLE、feedback、q-removed对照 `eval_rule(P,R)`、合法完整状态/checkpoint；无重试/无第二边/不重置前态/不复用旧68488预算/不声称自然。
- 预注册预算/停止/验收详见 `p1_result.json:pre_registration_package`；运行后若实际R∈归档 {211,222,210}，要求旧P输出匹配102/202/202、q输出001/121/022；否则记录实际R/实际输出不冒充归档匹配；q去除不改变consumer输出则闭塞/无能力声明；旧格保护与不重建H/tick为硬约束。

## 4. 成本/边界与后续

- 成本：候选最多28材料写入格 + 1次 frozen legacy step；实际legacy cost/credit/保护集合仅授权运行后观测；D04/信用未闭合，不把28当完整成本证明。
- 预注册包**不是 READY_TO_RUN**，无 A/用户单独一次授权不执行；若拒绝授权或执行触发STOP，路线按 NEGATIVE/严格边界停止，不自动重试/扩格/加槽/标签/免费历史/生成合成排列。
- 无自然/M9/H2/Stage9/10/D04；本轮没有新增机器能力或历史连续性证明；仅提供固定证据有界缺口与精确单边测试对象，供 A/D 决定是否批准一次有界原生测试或停止该路线。

待 D 独立审计、A 最终裁决；本报告不代替审计/验收。
