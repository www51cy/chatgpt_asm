# O1 旧P有效功能与新q贡献共同保持：契约与交付边界

- 任务：`O1_JOINT_OLD_P_FUNCTION_AND_NEW_Q_CONTRIBUTION_PRESERVATION_IN_LEGAL_PRODUCTION`
- 角色：B 数学 + C 机器/实验分析 + Codex 工件（`artifacts/O1_JOINT_OLD_P_FUNCTION_AND_NEW_Q_CONTRIBUTION/`）
- 输入基线：`main` `fd5d68ec51980019452e2c8b8d8b56f2bd9bfea9`（A 采纳 D O1 开启核验/旧P基准补充；O1 开启 `bdb04e0b7914515773cc4a7c537f78106214e504`）
- 固定输入：冻结 `bases/U1-R/src/u1r/`、固定 M8 源码、D O1/N1/L1/K1/D K1/M1–M8/F1/F2/G1/H1/J1 原件与归档；61 项文件 pins 精确 SHA256 核对（`o1_result.json:evidence_gate.pins`）。
- 运行边界：`natural_run=false`、`ready_to_run=false`、`new_whole_machine_candidate=false`、`native_step_calls=0`、`fixed_archive_replay_steps=0`；所有原型夹具为合成合法状态，非自然历史/非自然可达/非真实历史连续性。未调用 `u1r.step`/M8 candidate step；未改冻结基座/旧证据/A 专属文件；未触碰未跟踪 `uh2_i08_v8_target_fixture_g8zr8pk8/`。

## 交付文件

- `o1_joint_checker.py`：固定证据/主入口归档结构化门禁（修复 N1 main 缺失异常）、固定 M8 归档旧P/零权基准独立提取、联合(P,q)代数、合成合法夹具旧P单元+q单元+联合消费者w=P+2q、实际下游 production/feedback 材料写入、q 单元释放、被动库存/碰撞/顺序/移除负控、资源/连续性/来源边界。
- `test_o1_joint.py`：断言测试，`python3 -I` 返回 `O1_TESTS_PASS`。
- `o1_result.json`：完整机器可读结果（严格 JSON，无 NaN/Infinity）。

## 核心结果

1. **工程门禁/主入口修复**：61 pins全通过；N1 继承的47项与 D O1/D N1/N1 原件精确哈希通过；实际入口 `safe_archive_gate(ARCHIVE)` 对真实归档通过，缺失路径返回结构化 `archive_missing` 而非 `FileNotFoundError`；首行-only 临时归档拒绝；空证据根/无关替换拒绝；严格状态/冻结控制通过。
2. **归档旧P基准与零权缺口独立验证**：从固定 D M8 九步工程链独立提取 step3 形成 `P=(0,2,2)`、`q=(1,1,0)`（new_p [1,0,2,2], payload_ysum [1,1,0]）、源 `x=(2,2,1),y=(1,1,1)`；后续6个关联生产/反馈记录（step4–9）旧P实际输出 `102/202/202`（按R=211/222/210）与纯公式q假设 `001/121/022` **6/6不同**；6个后续形成中 base24 产品均第3来源位、权重 `3 mod 3=0`（零有效形成因果项），确认真实生产/读取/反馈/入列≠非零因果贡献；与 D O1 result 记录一致。仅限定工程归档，非自然轨迹；q输出是纯公式反事实非实际替换轨迹。
3. **联合(P,q)代数与碰撞**：全27R×729系数对独立枚举：18个满秩R下 `(P,q)` 联合状态729、纤维1；每个q纤维恰27个不同旧P；碰撞见证 R=(2,0,0)，`a=b=000→P=(0,2,1),q=000` vs `a=b=001→P=(0,2,0),q=000`，同q不同P。full-rank R下保留旧P与q需联合6 trits；单P或单q均不足。
4. **合成局部联合消费者关系**：在合成合法完整冻结夹具中设置独立旧P signed unit（base0 p=(TOKEN_READY,P)）与新q signed unit（base12 p=(TOKEN_READY,q)），实际R由完整状态对内部 `runtime_operand` 计算（无外部expected_R/R材料）。联合消费者关系要求恰2个ready signed rule units，读实际材料系数，写第三 signed consumer unit `w=P+2q`（base24）并写全部6 markers；随后对三个ready units执行真实材料 production+feedback（product 3格非HOLE、token/ack写回、feedback接受）。
   - 归档三R（211/222/210）复现：旧P单元输出精确匹配归档 `102/202/202`；q单元输出匹配 `001/121/022`；consumer输出 `eval_rule((1,w),R)` 实测 [1,0,0]/[1,2,1]/[2,1,1]；旧P与q输出不同；完整checkpoint合法。
   - 因果控制：改q为0→旧P输出不变、consumer输出改变；改旧P→旧P输出和consumer输出均改变；双碰撞对(P=(0,2,1),q=000) vs(P=(0,2,0),q=000)完整checkpoint不同、旧P/consumer输出不同（不再复现 N1 同 checkpoint 碰撞）；交换旧P/q位置改变w；被动 token not_ready（q或旧P）consumer形成拒绝 `ready_unit_count_not_two`。
   - q单元释放反事实：删除q unit span后发现旧P unit与consumer unit（[0,24]）仍识别，oldP输出不变、consumer输出不变（w保留q贡献），完整checkpoint合法；代数上旧P+w可恢复q=2(w−P)。
   - 下游product三格全部实际写入非HOLE，feedback全接受；全27R对固定P变化q时consumer不同输出分布 `1/3/9/27` 对应R数 `1/2/6/18`，26个R中q移除改变consumer输出，R=0不敏感。
5. **成本（抽象材料赋值，非D04）**：consumer形成 unit 9 + markers全部6=15；三units production/feedback各6共18；合计 **33/上下文**；q release反事实清12源格+6 markers另计；R扫描184格/次；D04/信用未闭合，不当作资源证明。
6. **严格边界（未完成）**：
   - **非自然/非真实连续性**：合成夹具非自然历史、非实际合法转移 accepted production；无真实旧M8完整状态链/旧 footprint 仲裁/连续H/cursor/tick；无法声称真实机器历史连续性或自然可达。
   - **容量界**：canonical7旧布局仅余 `[90,91]` 2格9态；旧P+q需额外3 trits=27态 >9；product格每拍被production覆写，unit p/f/check/markers被识别/feedback占用，H冻结非免费。联合消费者使用额外 signed unit槽；本地夹具3 units可容纳（≤6），但要同时保留全部7旧units并增q/consumer槽需替换旧unit或证明功能冗余/改变状态字段；不一般性推断必须扩92格。
   - **来源/版本/R歧义**：保留的是规则材料值P,q与联合w，不是历史来源/生产版本凭证；实际R由状态公式内算，不认证历史R（468类歧义仍在）；旧P归档基准为引用归档值复算，不是O1原生轨迹输出；q单替换历史轨迹未运行。
   - **生产资格**：拒绝 token not_ready 被动库存；但无 legacy accepted production/旧 footprint 真实提交证据，旧功能保持仅合成规则/产品值/checkpoint 局部，不是整机旧功能验收。
7. **状态**：`O1_SYNTHETIC_LOCAL_JOINT_CONSUMER_WITH_CAPACITY_AND_PROVENANCE_BOUNDARY_DELIVERED`；仅限零原生合成局部关系+代数/资源/连续性/来源边界，非 M9/H2/Stage9/10/D04/READY/自然运行。
