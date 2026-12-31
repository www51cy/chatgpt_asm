# P1 单一合法生产边联合 W 消费者资格与旧写入仲裁：契约与交付

- 任务：`P1_SINGLE_LEGAL_EDGE_JOINT_W_CONSUMER_QUALIFICATION_AND_FOOTPRINT_ARBITRATION`
- 角色：B 数学 + C 机器/实验分析 + Codex 工件（`artifacts/P1_SINGLE_LEGAL_EDGE_JOINT_W_CONSUMER/`）
- 输入基线：`main` `23aa8764965ffea932ca44283777cccad5038ecd`（P1 开启 `fa4b4d2bb0946489c1d483784dba29817664928f`）
- 固定输入：冻结 `bases/U1-R/src/u1r/`、固定 M8 源码、D O1/O1/N1/L1/K1/D K1/M1–M8 原件与归档；73 项文件 pins 精确 SHA256 核对（含 P1 固定前态与候选源）。
- 运行边界：`natural_run=false`、`ready_to_run=false`、`new_whole_machine_candidate=false`、`native_step_calls=0`、`fixed_archive_replay_steps=0`。未调用 `u1r.step`/M8 candidate step；未修改冻结基座/旧证据/A 专属文件；未触碰未跟踪 `uh2_i08_v8_target_fixture_g8zr8pk8/`。

## 交付文件

- `p1_edge_checker.py`：主入口归档结构化门禁修复（D-O1-03 回归）、固定 320 归档合法边扫描、D M8 链完整状态缺口、固定前态/候选 preflight、严格有界反证、单边一次固定预算原生测试预注册包。
- `p1_candidate_edge.py`：单边候选实现；仅带独立授权令牌才调用一次 `u1r.step`，未授权调用在 step 前抛 `PermissionError`；候选所有写入先原子检查真实 legacy accepted footprint，受保护格冲突即结构化 STOP 不覆盖不重试；计算旧P/q产物 + W=P+2Q consumer + q去除对照。
- `p1_prestate_checkpoint.json`：固定合成合法前态 checkpoint（SHA256 `7bc61ec7...`，tick2/cursor0/credit53248，units base0 P=(0,2,2)、base12 Q=(1,1,0)、products全HOLE，严格 restore 往返通过）。明确为合成工程前态，非自然历史。
- `test_p1_edge.py`：断言与主入口缺/首行归档结构化回归；`P1_TESTS_PASS`。
- `p1_result.json`：完整严格 JSON 结果。

## 关键结论

1. **主入口归档门禁修复**：`strict_archive_load` 先 `k1.check_archive` 后仅在通过时解析；`main_with_archive(missing)` 返回 `status=P1_ARCHIVE_GATE_FAIL, archive_gate.error=archive_missing`，不抛 `FileNotFoundError`；首行-only 归档同样 `P1_ARCHIVE_GATE_FAIL`；真实 320 归档 gate通过；73 pins/严格状态控制通过。
2. **零原生合法边严格有界缺口**：
   - 固定 320 U1-R 归档：280 个 window 内结构可重建合法 prestate（前像完整 HistoryWorld 合法）；320 记录中仅1个 after state 识别 M8 unit（index238；pre对应index239），**没有任何记录/前态有≥2个 ready complete signed production units**；`archived_legal_edges_hosting_joint_W_consumer=0`。因此现有固定归档无一条完整合法边可承载 O1 联合 W 消费者。
   - 固定 D M8 九步链：只有 `events/step/units_before/units_after`，`entries_with_complete_state_fields=0`，缺 base rows/H/tape/cursor/credit 完整状态；只支持旧P输出基准，不支持完整合法边。
   - D O1 合成局部关系已被 D 反证固定H重定向、全HOLE产品/材料未绑定、受保护markers冲突，不能用。
   - 由于 P1 零原生不得自行运行原生 step，无法从固定证据交付已认证的单一合法边；本任务交付严格有界证据缺口（不是一般不可能）与单边一次原生测试预注册包，另请 A/用户单独授权。
3. **单边一次固定预算预注册包**（`p1_result.json:pre_registration_package`）：
   - 固定合成合法前态 SHA `7bc61ec7...`、候选源 SHA `ada526d9...`、旧P=(0,2,2)、Q=(1,1,0)、products全HOLE、严格 checkpoint 往返；
   - 预算：`max_native_legacy_steps=1`, `max_candidate_overlay_edges=1`, `max_total_native_steps=1`, 不重试/不重置前态/不复用旧68488预算/不声称自然/非READY；
   - 候选计划原子写最多28个材料格（旧P/Q产物+token/ack 10格；consumer unit 8+check1；markers6；consumer product3）；实际 legacy cost/credit 仅授权运行后观测；D04/credit未闭合；
   - 停止条件含前态/pins不匹配、legacy异常、post-legacy units非[0,12]/规则改变/不ready、无空span、任何计划写入格与真实 legacy accepted footprint受保护格冲突（原子STOP不写保护格）、post非法/feedback失败、q去除不改变consumer输出、任何异常不重试；
   - 验收条件含真实 legacy accepted writes/protected记录、当前边 accepted production、旧P/q实际材料产品非HOLE、feedback接受、W=P+2Q consumer材料写入、实际R内部从状态计算无重建、完整状态合法/checkpoint、旧P输出=eval_rule(P,R)，若实际R属于归档211/222/210则匹配归档102/202/202，q匹配001/121/022，consumer=eval_rule(W,R)且≠q去除eval_rule(P,R)，保护格全保留；无自然/Stage声明。
   - 授权调用保护：候选函数无授权令牌在 `u1r.step` 前抛 `PermissionError`；检查器只调用 preflight，未执行候选原生函数；`native_step_calls=0`。
4. **状态**：`P1_STRICT_GAP_AND_ONE_SHOT_PREREGISTRATION_DELIVERED`；只是零原生证据缺口与待授权预注册包，不是合法边完成/原生结果/READY/M9/H2/Stage9/10/D04。若 A/用户拒绝授权或授权运行遇停止条件，本路线按 NEGATIVE/边界停止，不再自动重试/扩格/自然/合成排列。
