# §37 默认寿命固定输入原生有效槽研究 — 冻结协议（运行前预注册）

- 角色：Codex（有限工程计算；不改冻结物理，不做科学裁决，不动 B/C 权威件，不动 CURRENT/HANDOFF，不合并 PR）。
- 授权：decisions/U1_FUTURE_STATE_CLOSURE.md §37（A，2026-12-08）。
- 预注册锚点：本文件与 `run_reachability_default.py`、`precheck.md` 先于执行单独提交；执行脚本启动时把 `git rev-parse HEAD` 实测写入 `logs/run.log` 与 `RESULT.md`。**协议与产物分两次提交**（§36 教训：协议须可凭 Git 证明运行前冻结）。

## 1. 冻结对象与参数（A 自主选择的单一默认配置）

| 项 | 冻结值 |
|---|---|
| 池类 | `asm_core.bootstrap.BootstrapPool`（原生）|
| input_law / reference | `historical` / `False`（candidate 状态律）|
| 机制 | BootstrapPool 默认机制（`_MECHANISMS`）|
| 初态 / 初程序 | `"0"*48` / 44 零 trit（构造器生成）|
| capacity / ttl / budget | 3 / **20000** / **60000** |
| scheduler | `uid` |
| tape | 默认原生 `乙丙丁甲` 循环截取 60000 标量（显式保存，校验与默认生成一致）|
| tape 标量 / UTF-8 字节 | 60000 / 180000 |
| tape SHA256（UTF-8）| `a4ee9d159a0cb83ea632980fe36dae1f8d15d38419dc714af6a65881c3c86948` |
| 实际 step 调用上限 | **20001**（tick 0..20000，含失败/拒绝）|

目的：**不是寻找出生**，而是观察从空程序、ALLOC/reuse、fault 到门改写、复活及有效加工的实际历史；区分粗上界 A、已观测实际槽集合 V 与尚未证明的未来超近似 U。

## 2. 执行纪律

- 单一原生实例；**严格最多 20001 次 `step()` 调用**（tick 0..20000）。
- **调用前计数**（每次调用 step 前先 `calls += 1`）。
- 停止条件：到预定期限 / 无 live / 异常（含 `BaseException`）/ 已适用证书反证。**不因出生或无出生扩窗**。
- 允许首次 BIRTH 后继续至固定期限并记录后继，但不预设积累。
- 禁止：搜索输入、改 TTL、注入、反事实、恢复续算、调用 `run()`、额外 `_fetch_code`、改冻结物理。
- 异常（含 BaseException）→ 保留已得部分副作用，**非零退出**。
- **每拍即时**检查：若目标此前证书为期限不可出生（A<L），而本拍目标 BIRTH，则反证，立即停止。
- 继承 §35 缺陷修正（新脚本内实现），**不覆盖** §35 旧证据。

## 3. 运行前静态核验（任何不符 → 零拍退出非零）

1. **权威镜像** `bases/U1/G14J_mirror.sha256`：逐条 119/119 路径存在且 SHA256 原字节匹配；0 absent、0 mismatch。
2. **实际 MRO** 与预期逐项比较（BootstrapPool→DataflowLeasePool→LocalFlowPool→ExplorationEntryPool→CompletionEntryPool→CyclicConstructionPool→ValidatedCopyLeases→TraceCombined→CombinedPool→MutationRevivalPool→DistributedGatePool→GatedPool→FairPool→Pool→object）。
3. `step_fn` = `asm_core._bootstrap.state:candidate_step`；`profile_record`：input_law=historical、reference=False、configuration_matches_defaults=True。
4. 初态 `"0"*48`、初程序 44 零、capacity=3、ttl=20000、budget=60000。
5. tape：显式串 == 默认生成串、长度 60000、SHA256 = 上表。

## 4. 目标选择（预注册、数据驱动）

“合法 pending” ⟺ `live==False`、有 `None` 孔、父 `p` 存在且 `p.child==uid`。选**最早出现**的合法 pending，同拍多个取最小 UID；固定该 UID，不再改选。首次出现边界 `s = _next_tick`（step 正常返回后）。

## 5. 逐拍紧凑账本（每拍一行，避免二次方存储）

每拍记录：`t, calls, live 数, pending 数, 新增事件数, 新增门写数, 新增复活数,` 父节点(目标之 parent) `present/pc/ptr/fault/child`、本拍父 ISA 实际结果 `op(-1 无)/reused/revived`、目标 `present`、目标孔数 `m`、`A/L/S`。显著事件（事件/门写/复活/填孔/出生）另以全字段明细登记。

槽来源标记（父实际消耗，V 的来源）：`alloc`（真 ALLOC 建点）、`reuse`（C5 复用，不建点不查容量）、`read`(op1)、`write_child`(op2 arg0)/`write_self`(op2 arg1)、`next`(op3)、`seal`(op4)、`halt`(op5)、`load`(op6)、`branch`(op7)、`jump`(op8)、`dormant`（live 但未执行：fault/halt/越界）、`absent`（已删除）。按原生 `trace`/`reused`/`revivals`/`events` 实测归属。

## 6. 证书与 V/U 区分

- B 定义：`M(c)`=目标孔集，`m=|M|`，`r=p.ptr`，`d_p=p.born+ttl`，`d_c=c.born+ttl`；窗口 `h=min(20001-s,60000-s,60000-s)`；`A=max(0,min(s+h,d_p,d_c)-s)`；`L=1(m=0) 或 2m+1_{r∉M}`；`S=A-L`。
- **A** = 粗资源槽上界；**V** = 本运行**实测**的父槽实际结果集合/计数；**U** = 未来超近似（本轮**不计算、不宣称**）。**有限观察 V 不能充当全未来 U。**
- 若 `S>=0` 仍未出生：**不称证书反证、不称结构不可达**。仅记录真实阴性。

## 7. 完整 checkpoint（不逐拍，避免二次方）

至少在下列边界封存完整 payload（复用 `checkpoint.capture_checkpoint`）：初态(s0)、首 pending、首 fault、首有效程序改写、首复活、首成功填孔、首满填、首 BIRTH（若有）、终点，以及**每 1000 拍合法边界**（s%1000==0）。复用增量/封存能力但**不重复运行**。

## 8. 交付（`artifacts/U1_FUTURE_STATE_CLOSURE/reachability_default/`）

- `PROTOCOL.md`、`run_reachability_default.py`、`precheck.md`
- `source_verify.json`（镜像 119 原字节 + MRO + profile + tape 实测）
- `input_tape.txt`
- `logs/run.log`（stdout/stderr、开工 HEAD、退出码）
- `ledger_ticks.json`（逐拍紧凑账本）、`ledger_events.json`（事件/门写/复活/填孔/出生明细）
- `checkpoints/`（里程碑 + 每 1000 拍完整 checkpoint）
- `RESULT.md`（至少回答：是否出现有效程序改变/复活/首次填孔/生产；主要实际阻断环节；哪些槽可证实、哪些需后续数学或因果验证）
- `SHA256SUMS`、`REPRODUCE.md`（可复算命令）

## 9. 界限

- 属**人为选定单一默认环境/参数**的原生历史观察，**不是**开放进化或第 9 阶自然积累证据；第 8 阶局部阳性保持、第 9 阶未通过、第 10 阶未证。
- 不证 §4 正证、不证默认机器的普遍可达性、不把时序相关当因果。
- 若工具或环境不可执行，记录真实阻塞，不虚构实测。
