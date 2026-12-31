# O1 报告：旧P有效功能与新q贡献的合成局部联合消费者原型、归档基准与容量/连续性边界

- 任务：`O1_JOINT_OLD_P_FUNCTION_AND_NEW_Q_CONTRIBUTION_PRESERVATION_IN_LEGAL_PRODUCTION`
- 角色：C 机器/实验分析（B 数学文档同轮；Codex 工件）
- 输入提交：`main` `fd5d68ec51980019452e2c8b8d8b56f2bd9bfea9`（O1 开启 `bdb04e0b7914515773cc4a7c537f78106214e504`）
- 交付目录：`artifacts/O1_JOINT_OLD_P_FUNCTION_AND_NEW_Q_CONTRIBUTION/`
  - `o1_joint_checker.py` SHA256 `9a47dd5968eff40208f541570c991b532e6506a6e9e421b733cc1014cac845cf`
  - `o1_result.json` SHA256 `c23df0cb414b4c40b66b7a0b37e5d8c31394207b8106e74434ad7e237ef96914`
  - `test_o1_joint.py` SHA256 `f831dbe2b2e32672d1e7a920e4f329b301e671b4d18b3d2991ee37708e36c107`
  - `O1_CONTRACT.md`
- 数学文档：`mathematics/O1_JOINT_OLD_P_FUNCTION_AND_NEW_Q_CONTRIBUTION_AND_CAPACITY_BOUND.md`
- 状态：`O1_SYNTHETIC_LOCAL_JOINT_CONSUMER_WITH_CAPACITY_AND_PROVENANCE_BOUNDARY_DELIVERED`（有限合成局部关系+代数/容量/连续性/来源边界；非真实历史连续性/非整机验收）。

## 1. 执行边界与工程门禁

实际执行：
1. `python3 -I artifacts/O1_JOINT_OLD_P_FUNCTION_AND_NEW_Q_CONTRIBUTION/test_o1_joint.py` → `O1_TESTS_PASS`；
2. `python3 -I .../o1_joint_checker.py` 生成 `o1_result.json`；
3. `tools/check_repository.py` 全 PASS，`tools/test_root_contracts.py` 5 tests OK。

`natural_run=false`、`ready_to_run=false`、`new_whole_machine_candidate=false`、`native_step_calls=0`、`fixed_archive_replay_steps=0`；合成夹具均标为合成/非自然。未调用 `u1r.step`/M8 candidate step；未改冻结基座/旧证据/A 专属文件；未触碰未跟踪 `uh2_i08_v8_target_fixture_g8zr8pk8/`。

**61 pins 全通过**（含 D O1/D N1/N1/D L1/L1/K1/D K1/M1–M8/F/G/H/J 原件与源码）；**N1 main 缺失归档异常修复**：`safe_archive_gate(missing)` 返回结构化 `archive_missing` FAIL 而不抛异常；真实 archive 校验通过 320 记录；首行-only 临时归档拒绝；空证据根/无关替换拒绝；继承严格 JSON/状态/冻结恢复控制通过。

## 2. 归档旧P功能基准与零权缺口（独立复核）

从固定 D M8 九步工程链（非自然历史）独立提取：
- step3 形成 base24：`new_p=[1,0,2,2]` 即旧 M8 `P=(0,2,2)`；`payload_ysum=[1,1,0]` 即 `q=(1,1,0)`；来源 `x=(2,2,1), y=(1,1,1)`，形成 `R=(2,2,0)`。
- 后续6个关联生产/反馈记录（archived step4–9）同一R纯公式：
  - 步4/7 R=(2,1,1)：旧P输出 `[1,0,2]` vs q假设 `[0,0,1]`；
  - 步5/8 R=(2,2,2)：旧P `[2,0,2]` vs q `[1,2,1]`；
  - 步6/9 R=(2,1,0)：旧P `[2,0,2]` vs q `[0,2,2]`；
  - 6/6不同、3条件、关联出现非独立实验、纯公式反事实非替换轨迹。
- 所有后续形成 base24 产品排序第3（0-based 2），加权 product 系数 `(2+1)%3=0`：实际生产/读取/反馈/进入来源列表不等于对后续形成有非零有效因果贡献，其他因果路径未排除。与 D O1 result 记录一致。

## 3. 联合(P,q)代数与碰撞

全27R×729系数对枚举：
- 联合 `(P,q)` 状态数/最大纤维按 rank A_R=0/1/2/3 为 `27/27`、`81/9`、`243/3`、`729/1`（R数1/2/6/18）；18个满秩R联合单射729纤维1。
- 每个满秩R每个q纤维含27个不同旧P；见证 R=(2,0,0)：`a=b=000→P=(0,2,1),q=000`，`a=b=001→P=(0,2,0),q=000`（同q不同P）。
- 满秩R保留旧P+q需联合6 trits；仅q替换P会丢失旧P功能，仅P不含新增q贡献。

## 4. 合成局部联合消费者关系与实测

合成合法完整冻结夹具：旧P signed unit base0 `p=(1,P)`，新q signed unit base12 `p=(1,q)`，实际R由状态对内部 `runtime_operand` 计算（无外部expected_R、无R/侧块）；联合消费者要求恰2个 ready signed units（拒绝 token not_ready/第三unit），读材料P,q写第三 signed consumer unit base24 `p=(1,w=P+2q)` 并更新全部6 markers；三units production+feedback实际写入 product 三格非HOLE、token/ack写回、feedback接受、checkpoint合法。

- 三归档R 211/222/210：旧P单元输出精确匹配 `102/202/202`；q单元输出匹配 `001/121/022`；consumer输出 `eval_rule((1,w),R)=[1,0,0]/[1,2,1]/[2,1,1]`。
- 因果控制：q改0→旧P输出不变/consumer改变；改旧P→旧P与consumer均改变；碰撞对 `(P=(0,2,1),q=000)` vs `(P=(0,2,0),q=000)` 完整checkpoint不同、旧P/consumer输出不同；交换旧P/q位置改变w；被动not_ready双方均拒绝 `ready_unit_count_not_two`。
- q单元释放：删q unit span后 `[0,24]` 仍识别，旧P输出/consumer输出不变、checkpoint合法；代数上 `q=2(w-P)`（mod3），旧P+w保留q信息。
- q敏感性（固定P，27 q变化）：consumer输出不同数 `1/3/9/27` 对应R数 `1/2/6/18`；26R中q移除改变输出，R=0不敏感。
- 成本（抽象赋值，非D04）：consumer形成 9+6=15，三unit production/feedback 18，合计 **33/上下文**；q release 清12格+6 markers另计；R扫描184/次；D04/信用未闭合。

## 5. 严格边界与未完成项

- **非自然/非真实连续性**：合成夹具非自然历史；无实际合法G1转移边、accepted production历史、旧footprint仲裁或连续H/cursor/tick链；无自然可达/整机验收。
- **容量**：canonical7旧布局仅余 `[90,91]` 2格9态 < 独立q所需27态；product格被每拍production覆写，unit字段/check/markers被识别/feedback占用，H非免费；本地联合消费者用额外unit槽（3 units≤6）；要同时保留全部7旧units并新增q/consumer需替换旧unit/证明冗余或改状态字段；不自动推92格扩张。
- **来源/版本/R**：只保存规则材料值P,q,w，不是历史来源身份/生产版本凭证；实际R公式来自合成状态对，不认证历史R（468歧义未解）；旧P归档基准是引用归档复算，非O1原生轨迹；q替换历史轨迹未运行。
- **生产资格**：拒绝not_ready被动库存；但无真实legacy accepted production/旧footprint提交证据；旧功能仅合成规则/产品值/checkpoint局部保持，不是整机旧功能继承。
- 无自然/M9/H2/READY/Stage9/10/D04；若A/D要求真实历史连续性或满7容量/旧功能共同保持，须另立精确候选提交、合法完整前像、固定预算/停止条件并单独授权；不能自动扩格/标签/免费历史/旁路。

待 D 独立审计、A 最终裁决；本报告不代替审计或验收。
