# §51 有限原生组织合同验证 — 预注册协议（PROTOCOL）

- **角色**：Codex（有限工程计算；不改冻结物理，不做科学裁决，不动 CURRENT/HANDOFF，不改 B/C/D 报告或原始证据，不合并 PR）。
- **授权**：`decisions/U1_FUTURE_STATE_CLOSURE.md` §51（A）。
- **研究问题**：**实际原生端口能否连接**，以及**观察/封存能否准确区分成功与失败**。这不是寻找自然出生，也不证明第 9 阶。
- **继承**：C 的 13 拍设计 `science/U1_ORGANIZATION_DESIGN_ADMISSION.md` blob `cd21946851c2c91d8ad20932a7d875ee9deea9b1`；B 数学 `mathematics/U1_ORGANIZATION_DEVELOPMENT_PRINCIPLES.md` blob `eb243fc74853d769a27ee2afc63e0ea03cdf244c`；阶段契约 `science/U1_PHASE_STATE_CONTRACT.json` blob `c9a4c7ad29771e165503d97969a4fd2aa6d8b6aa`。开工 HEAD `115b0a9b875754ce59527787afd673ab43b60dd8`。
- **性质**：独立测试目录内的**显式人工工程 fixture**（非自然初态、非历史 checkpoint、非合法自然可达证书）。这是对 §50 禁止预装自然目标程序的**明确边界**：不改变真实元法则，也不把人工构造当作自然阳性。

## 1. 冻结物理身份（仅原 Bootstrap 默认）

- `BootstrapPool`，`capacity=3`、`ttl=20000`、`budget=60000`、`input_law="historical"`、`reference=False`。
- 输入 = 固定原默认循环前缀 `乙丙丁甲`（截断到 60000 标量），SHA `a4ee9d15…c86948`。
- step_fn = `asm_core._bootstrap.state.candidate_step`；实际 MRO 15 项逐项核验；机制 8 ON/4 OFF 与默认完全一致（`configuration_matches_defaults=True`）。
- 119 源镜像逐条原字节核验（present 119 / mismatch 0）。零拍预检结论见 `precheck.md` / `source_verify.json`。

## 2. 人工 fixture（预注册、非搜索）

不对状态律 / 门 / 调度做任何固定或覆盖；不搜索输入、seed、门前像；不改程序以迎合符号表；不额外调用 `_fetch_code`；不人为触发/抑制门；不补跑、不扩预算。

**父节点 p（uid0）**：
- `mem[:48] = p_state = (1,2,2,1,0) + 43×0`（人为设定；任意合法三态，未搜索）。
- `mem[48:] = p_program`（11 词，见下）；`pc=1`、`ptr=0`、`reg=0`、`child=1`（C 设计：p 从 PC1 开始，PC0 不约束）。
- `p_state` 的选择是预先固定的任意合法状态，**不为门命中或指针目标而调参**。

**子节点 c（uid1，pending 前提）**：
- `mem[:48] = c_state = (0,1,1,2,2) + 43×0`（人为设定）。
- `mem[48:] = c_program`；`live=False`、`born=0`、`pc=0`、`ptr=0`、`reg=0`、`child=-1`。

**关系前提（明确标注为单元测试前提，非已证形成链）**：
- `validated = {(0,1)}`、`leases = {(0,1): {52,53,54,55}}`（= p 在 PC1 fetch 会产生的字节窗口）。
- 该旧 pair/lease 由 fixture 安装，不计为任何已生成边。

**程序字节（C 字面；不改写以迎合符号表）**：

| PC | p 词（P/N3） | N1 改 | N2 改 | c 词 |
|---|---|---|---|---|
| 0 | 0000 (ALLOC) | 0000 | 0000 | 0000 (ALLOC) |
| 1 | 2101 (BRANCH op7 arg1) | **0101 (READ)** | 2101 | 2101 (BRANCH) |
| 2 | 1200 (HALT) | 1200 | 1200 | 1200 (HALT) |
| 3 | 1002 (NEXT 字面) | 1002 | 1002 | 1002 (NEXT) |
| 4 | 0100 (READ) | 0100 | **2000 (LOAD)** | 0100 (READ) |
| 5 | 0200 (WRITE child) | 0200 | 0200 | 0200 (WRITE child) |
| 6 | 1100 (SEAL) | 1100 | 1100 | 2212 (JUMP 5) |
| 7 | 1200 (HALT) | 1200 | 1200 | 0000 |
| 8-10 | 0000 | 0000 | 0000 | 0000 |

**子节点 c 的孔**：P/N1/N2 中 `c[52]=None`（唯一一个孔，PC1 首格），故 SEAL 会因 None 而 fault；N3 中 `c[52]=2`（c 满填，SEAL 可成功）。

## 3. 解码与规范化的实测事实（关键）

`normalize_operands=True` 下 `_fetch_code` 对 op3 做 `arg=(0,2,3)[arg%3]`：
- 字面 `1002` = op3 rawarg2 → 有效 arg3 → **ptr=0**（非 C 符号表里的 sum/52）。要得到 sum 需字面 `1001`，但改写即"迎合符号表"，被 §51 禁止，故保留 `1002`。
- 因此最早分歧在相对拍 1：真实 ptr=0（内容带）而非 C 符号 52；后续 WRITE 落在内容带（ptr<48），不产生 program provenance，故验证消费链不可达。此即 C 自己标注的"低五格 52 非已证状态律前像"之同一后果。
- 静态解码表：`2101→(7,1)`、`1200→(5,0)`、`1002→(3,2→eff3)`、`0100→(1,0)`、`0200→(2,0)`、`1100→(4,0)`、`2212→(8,5)`、`2000→(6,0)`、`0101→(1,1)`（见 `fixture.json::decode_table`）。

## 4. 四臂

| 臂 | 名称 | 说明 |
|---|---|---|
| P | 正常结构尝试（C 字面） | `c[52]=None`；尝试完整链。 |
| N1 | C 负例①：控制词替换 | p PC1 `2101`→`0101`（BRANCH→READ），控制流应在 PC2 HALT 而非跳到 PC3。 |
| N2 | C 负例②：LOAD 来源 | p PC4 `0100`→`2000`（READ→LOAD），`reg_source.op` 应为 6 而非 1；`actual_read` 谓词应判 False。 |
| N3 | C 负例③：活性/满填 | `c[52]=2`（满填），激活 `release_on_full`（active_key→None），并实测 birth / reclaim / 后继 ALLOC。 |

各臂独立初始化；每臂从 `checkpoints/<arm>_s00.json` 恢复进全新同配置池后运行。

## 5. 预算（固定调用上界）

- 每臂最多 **13 次**真实完整 `step()`，合计最多 **52 次** step 及 **156 UID 槽**（52×3）。
- 预置旧 pair/lease 属 fixture 前提，**不计入** 13 拍；它们不伪装为内生生成。
- 不补跑、不延长、不扩预算。

## 6. 预注册分项判据（PASS / FAIL / NOT_REACHED / UNKNOWN）

逐臂分别判定，**不以末端单一出生验收**：

1. **真实控制**（C1）：该臂实际执行并观测到相对控制（op3/7/8）。
2. **来源**（C2）：`reg_source` 对实际 READ/LOAD 记录 src op 与值。
3. **验证消费**（C3）：由 `actual_read` 的 copy_check 产生**新** validated pair。
4. **满填释放**（C4）：`release_on_full` 在某拍使 active_key 变 None（子满填且 pending）。
5. **门先 ISA**（C5）：每拍 DERIVED 门候选与 DIRECT `generic_writes`/`blocks` 逐条一致（0 失配/幻触发/漏触发/veto 失配）。
6. **资源回收与后继 ALLOC**（C6）：观测到 RECLAIM 与随后新 ALLOC。
7. **旧控制后续消费**（C7）：新关系形成后旧控制 lease 仍被真实 fetch 消费。
8. **新关系实际门拒写**（C8）：新关系下门对租约地址异值实际拒写（blocks>0）。

语义：
- **PASS** = 该臂实际完成相关边。
- **FAIL** = 实际尝试该边但真实实现违反预注册局部守卫（工程反证）。
- **NOT_REACHED** = 因条件路径未满足而未到达该边（含"控制词被替换故无相对控制"这类）。
- **UNKNOWN** = 缺项。
- 正常自然出现的门/状态/控制偏离符号预期是**条件路径未满足**，非实现错误。
- **只有同一臂实际完成相关边**才可报告工程联合路径，且仍**非**自然可达、非独立因果。

## 7. 观察与封存（复用既有接口，非干扰）

- 唯一引擎调用：`pool.step(t)` + 只读读取池属性/方法（`active_key` 属只读查询）。
- 门候选 DERIVED：用纯冻结 `step_fn` 作用于**拍前状态律像**（`flat(step_fn(unpack(mem[:48]), tape[t]))`），算 `sha256` / 触发 `%27==0` / `addr %92` / `val %3`；引擎 `generic_writes`/`blocks` 为 DIRECT。逐拍对账，含**无触发**候选。
- 每臂记录：每拍全 92 格及执行字段、门前 48 格与真实候选、实际源地址与 `reg_source`、逐 UID trace/flow/soft/provenance/copy_checks、validated/leases 活性与门实际拒写、ALLOC/SEAL/BIRTH/RECLAIM、资源与游标。DIRECT/DERIVED 分标，缺项 UNKNOWN。
- 起终完整 checkpoint（`checkpoints/<arm>_s00.json` / `<arm>_s13.json`），端点恢复+重捕获等价（零额外机器拍）校验。
- 调用前计数、必需键/唯一键/合法三态域即时校验；`step()` 包 `BaseException` 捕获，异常时封存最后合法边界并非零退出。
- 若人工 fixture 不能通过原恢复接口则标真实边界（本 fixture 可通过，但 `profile.initial_program` 恒为 `"0"*44`，**不**反映注入程序——恢复保真依赖 checkpoint 节点 mem，不依赖 profile 字段，此为已知真实边界）。

## 8. 不宣称

- 不宣称自然可达、已证形成链、第 9 阶、独立因果、任何 U1 物理/引擎改动。
- 单一默认参数、固定输入、每次一次观察；不把时序相关当因果。
- 工程组织生成物理**未验收**；科学 8 阶局部阳性保持、9 未通过、10 未证。

## 9. 复算

```bash
export PYTHONPATH=engineering/interfaces:engineering/observation:bases/U1/G14J:bases/U1/G14J/source
# 零拍预检（不推进历史）：生成 fixture.json / source_verify.json / precheck.md / *_s00.json
python3 artifacts/U1_FUTURE_STATE_CLOSURE/organization_contract_test/run_organization_contract_test.py --precheck-only
# 正式一次运行（4×13 ≤ 52 步）：生成 arms/*.json / *_s13.json / run_summary.json
python3 artifacts/U1_FUTURE_STATE_CLOSURE/organization_contract_test/run_organization_contract_test.py
```
