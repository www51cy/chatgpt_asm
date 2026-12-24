> **最新状态（2026-12-24）：WITHDRAWN — 已撤回固定8次执行请求（0/8，未获D准入/用户授权）。本文前半保留原预注册构造说明，仅作历史原件；当前结论见第4节：预装规则释放、递归产物闭包反证与缺陷，源码/预注册保持为负科研资产，不得执行。**

# U1-R-UR-1 · 统一材料—规则改写结构初始可执行构造（零转移预注册）

- 角色：A；输入 AUD-288—294 与综合III工作假设H-U；**本轮只有初始可执行原型候选、预注册与门控执行器，零机器转移，未获独立D准入/用户授权**。
- 源码：[unified_rewrite_v1.py](../../../bases/U1-R/src/u1r/unified_rewrite_v1.py) SHA256 `8fb138dcdc9efa3e8998c8c135ccab7ebfef2fa90352e7bce62aad9ae00dcf7c`；候选ID `U1-R-UR-1`，规律 `unified-multiset-rewrite-v1`，checkpoint `U1-R-G1-UR1/v1`，入口 `step_ur1`。
- 预注册：[candidate_prereg.json](candidate_prereg.json) SHA256 `27a0967bd84c7d6ccfcc3998997d89f484985cee89b3c6b1f3190f86b3205fd8`；构造脚本：[construct_candidate.py](construct_candidate.py)；固定8次门控执行器（未执行）：[run_ur1_validation_after_admission.py](run_ur1_validation_after_admission.py)。

## 1. 初始统一结构（H-U可执行原型）

- **单一token值空间**：字符串原子与rule token `(rule, priority, lhs_multiset, rhs_multiset)` 均存于同一有限token多重集state；规则本身是普通state token（不透过专用规则区/独立配置表）。
- **单一固定改写律**：扫描全部state token发现规则；按 `(priority, canonical_encoding)` 顺序测试不同规则；首个lhs多重集被当前state包含的规则触发：按lhs扣除token、按rhs加入token。每拍一次改写。
- **角色来自材料/上下文**：材料、条件、贡献、产物与历史都是token/多重集中的模式，没有按“材料/规则/条件/历史”分支的主机专用函数；规则可产出新rule token，条件token可由其他规则改写，历史即未消费而仍存活的token（无单独历史字段）。
- **完整资源计费**（AUD-292）：`discovery=len(tokens_before)` 全token发现扫描；`match`=实际检查的lhs条目数（含失败规则）；`resolve`=检查的规则数；`rewrite`=实际消费+产出token计数（未触发为0）；`maintain`=改写后token数；`NO_MATCH`同样计费。预算 `GRANT=4096` 累积上限、`MAX_TOKENS=64`。
- **边界**：这是H-U的初始有限原型，不是已从全部历史导出或保持旧U1-R能力的新整机；旧冻结U1-R源码/`u1r.step`/compat未改、未声称兼容；状态schema与旧92格完全不同，92/四格/opcode不作为本候选前提。自然形成、递归、旧F映射仍OPEN。

## 2. 种子与零转移静态预测

构造脚本仅构造seeds/合法性/checkpoint roundtrip，用纯只读token/rule匹配辅助计算静态预测；**未调用** `step_ur1`/`advance_ur1`；实际候选/旧/自然转移均为0。固定8次预算=3+1+1+2+1。

| 种子 | 步数 | 目的与静态预测 |
|---|---|---|
| `S_joint_rule_delay` | 3 | 初始 `s1,s2,sub` 与两条规则；step1 `s1+s2` 共同触发产新rule token `(sub+delay→out)` 与 `seedcond`（REWRITE，tested1，cost17/credit4079）；step2 仅条件规则 `seedcond→delay` 可触发（NEW_RULE因缺delay等待；REWRITE，tested3，checks3，cost18/credit4061）；step3 新规则收到`sub+delay`并真实产出`out`（REWRITE，tested1，cost15/credit4046）。体现联合产物成规则、条件延迟等待与后继执行。 |
| `S_only_s1` | 1 | 仅`cond+s1`无`s2`，boot规则不匹配，条件规则不匹配；`NO_MATCH`，state不变，tested2、checks3、cost13/credit4083；无out/新规则。 |
| `S_only_s2` | 1 | 对称仅`s2`；`NO_MATCH`，state不变，tested2、checks2、cost12/credit4084。 |
| `S_cond_change` | 2 | step1条件token `c1→c2`（priority0先于使用规则；cost14/credit4082）；step2 `c2+target`匹配`out2`（cost19/credit4063）。体现普通条件token被规则改写后改变后继组合结果。 |
| `S_cond_no_change` | 1 | 无改写规则时`c1+target`直接匹配`out1`（cost13/credit4083）；与change种子结果不同。 |

所有预测仅为静态只读预检，未实际执行；真实运行须获独立D运行前准入与用户明确授权。

## 3. 门控执行器与边界

- `run_ur1_validation_after_admission.py` 绑定 prereg/源码/冻结7源码2ROM/executor SHA；D schema `u1r-ur1-d-admission-v1`/decision `ADMIT_UR1_VALIDATION_8`/40hex audit commit；用户 schema `u1r-ur1-user-authorization-v1`/budget_calls=8/authorized=true；无凭证usage refusal exit1（已测），未生成D/user凭证、未执行。
- 静态预注册校验已通过（5种子/8总步/成本分量与累计credit链一致）。所有运行资源计费包含失败匹配与扫描，未以改变计费口径隐藏发现成本。
- 下一步：独立D审查此初始H-U原型与固定8次执行器；若准入且用户授权，实算后才可评价联合规则形成/延迟/条件改写；若失败或旧F/历史资产映射无法建立，按具体反例/有界排除记录，不将原型冒充统一完成。不改冻结基座/旧入口/GRANT/旧证据，不重跑已结项实验，不建US-2/US-3/UB-2/CB-2。

## 4. AUD-295—303 审计处置：撤回8次请求、保留闭包反证

- 接受审计LIMITED ACCEPTANCE，撤回固定8次执行请求：不申请D准入、不生成用户授权、不执行（0/8）。不修补后强推该实验。
- 核心反证AUD-297：UR-1固定rhs导致所有可达Token都属于初始递归产物闭包A0，无法内生新规则Token结构；AUD-296确认所谓新规则是初始r_boot rhs完整嵌套预装后释放，不是贡献构造。
- 其他已确认缺陷：AUD-298任意长度/嵌套Token绕过64容量；AUD-299信用不足拒绝分支可导致负信用异常；AUD-300重复lhs项可一Token满足两次检查并静默丢负计数；AUD-301真实结构操作/分配资源未计费；AUD-302 8预测仅解释器行为；AUD-303未继承旧能力/最小单元映射。
- 源码/预注册/执行器保持不变，新增 [UR1_RESEARCH_STATUS.json](UR1_RESEARCH_STATUS.json) 状态WITHDRAWN_BEFORE_ADMISSION_PRESERVED_AS_NEGATIVE_ASSET。后续须按 [A裁决](../../../decisions/A_UR1_AUD295_303_WITHDRAWAL_AND_MINIMAL_ASSEMBLY.md) 的有限最小材料度量、规则结构由同一组合律装配、真实闭合资源与多重集一致性约束构造，不再使用预装嵌套规则/任意大小符号Token作为统一路径。
