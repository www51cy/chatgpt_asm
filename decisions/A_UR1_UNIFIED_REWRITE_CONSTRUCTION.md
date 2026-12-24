# A · Q-GAP13-5 统一材料—规则改写结构实际构造：U1-R-UR-1（初始可执行H-U原型，零转移）

- 角色：A（科研经理）；基线 HEAD `5fb43ea5737ebc340da3fa31b5b1659383498e4d`。
- 输入：用户所附 AUD-288—294（综合III LIMITED ACCEPTANCE；AUD290统一编码不等于统一物理；AUD291防止预装机制；AUD292完整资源；AUD293历史资产转化待完成；AUD294地图表达）及“下一实质成果须为统一候选可执行构造或具体数学反证、不再交综合IV报告”。
- 结论：**实际交付同U1-R包内版本化可执行原型候选 `U1-R-UR-1`、零转移预注册与固定8次门控执行器。** 本轮零新增机器转移、零D/用户凭证；旧冻结U1-R/`u1r.step`/旧证据未改；不宣称统一基础物理完成或旧F保持。

## 一、AUD-288—294的直接构造响应

| 编号 | 本轮实现 |
|---|---|
| AUD-288 | US-1既有资产保持未改；本轮为独立新候选模块，不修改US-1。 |
| AUD-289 | 采用独立复算成本269,518 vs 204,997、差64,521与相对31.4741%；不再使用审计旧笔误。 |
| AUD-290 | 不使用“统一编码+四专用处理函数”。UR-1单一token值空间和单一固定改写律：材料、规则、条件、贡献、产物、历史都是同一multiset中的token/模式；没有按角色分支的主机模块。 |
| AUD-291 | 固定元法则仅限：全token发现扫描、规则优先级/规范序、lhs多重集包含匹配、扣除lhs/加入rhs、容量与资源。没有内置历史保持缓存/多贡献组合器/条件表/规则形成模块；延迟、联合、条件改写、规则再入均由普通token与规则数据产生。 |
| AUD-292 | 每步计费含 `discovery`（扫描全部token）、`match`（含失败规则的lhs检查数）、`resolve`（测试规则数）、`rewrite`（消费+产出计数）、`maintain`（新token数）；`NO_MATCH`同样全额计费并扣credit，不排除失败搜索。 |
| AUD-293 | 诚实定位：这是H-U的**初始可执行原型**，从最小token/规则律出发演示四类现象的可能统一表达；尚未完成全部历史资产导出、旧U1-R编码映射、自然形成或递归积累。 |
| AUD-294 | 不增地图流水；只最小记录S01新候选事实与边界，保持48节点/89边/13 GAP。 |

## 二、实际产物

- 源码：[`bases/U1-R/src/u1r/unified_rewrite_v1.py`](../bases/U1-R/src/u1r/unified_rewrite_v1.py) SHA256 `8fb138dcdc9efa3e8998c8c135ccab7ebfef2fa90352e7bce62aad9ae00dcf7c`；候选ID `U1-R-UR-1`，规律 `unified-multiset-rewrite-v1`，checkpoint `U1-R-G1-UR1/v1`，入口 `step_ur1`；旧 `u1r.step`未改。
- 核心结构：state为有限token multiset（`MAX_TOKENS=64`）；字符串原子与rule token `(rule, priority, lhs_multiset, rhs_multiset)`同一值空间；规则作为普通state token存续；每步扫描全token、按 `(priority, canonical)` 排序测试规则、首个lhs被state多重集包含的规则消费lhs并加入rhs；无单独history字段，未消费token即保留的历史差异。
- 预注册：[`candidate_prereg.json`](../artifacts/U1_R_UNIFIED/unified_rewrite_v1/candidate_prereg.json) SHA256 `27a0967bd84c7d6ccfcc3998997d89f484985cee89b3c6b1f3190f86b3205fd8`；构造脚本 [construct_candidate.py](../artifacts/U1_R_UNIFIED/unified_rewrite_v1/construct_candidate.py)；结果说明 [RESULT.md](../artifacts/U1_R_UNIFIED/unified_rewrite_v1/RESULT.md)；门控执行器 [run_ur1_validation_after_admission.py](../artifacts/U1_R_UNIFIED/unified_rewrite_v1/run_ur1_validation_after_admission.py)。
- 5个种子/固定8步静态预检（零转移，未调用 `step_ur1`/`advance_ur1`）：
  - `S_joint_rule_delay`（3步）：step1 `s1+s2`联合触发产生新rule token `(sub+delay→out)`与`seedcond`（cost17/credit4079）；step2新规则因缺`delay`等待，仅条件规则`seedcond→delay`触发（tested3/checks3/cost18/credit4061）；step3新规则收到`sub+delay`产出`out`（cost15/credit4046）。
  - `S_only_s1`/`S_only_s2`（各1步）：仅单贡献时`NO_MATCH`，state不变，但全额扣费（cost13/credit4083；cost12/credit4084），无新规则/out。
  - `S_cond_change`（2步）：step1 `c1→c2`（cost14/credit4082），step2 `c2+target→out2`（cost19/credit4063）；`S_cond_no_change`（1步）直接`c1+target→out1`（cost13/credit4083）。条件token为普通材料；改写条件改变后继结果。
- 门控执行器绑定 prereg/源码/冻结7源码2ROM/自身SHA；D schema `u1r-ur1-d-admission-v1`/decision `ADMIT_UR1_VALIDATION_8`；用户 schema `u1r-ur1-user-authorization-v1`/budget_calls=8；usage refusal exit1已测；静态预注册成本/credit链校验通过；未生成D/user凭证、未执行。

## 三、边界与下一步

- UR-1是**新状态schema的初始原型版本化候选**，不与冻结U1-R 92格state/physics/relation直接兼容，也未建立旧U1-R/旧F的编码映射；不替换当前机器或冻结基座。禁止把原型静态预检说成实际机器能力或历史继承完成。
- 与US-1/UB-1/CB-1/CLR-1关系：UR-1不导入任何现有候选实现；四类证据只提供结构约束，不能拼接为同一天然轨迹或已继承能力。
- 下一步须独立D在运行前审查精确版本（source `8fb138dc…` / prereg `27a0967b…` / runner）并提交独立准入；用户明确授权后才可执行固定8次一次。若失败或映射/资源问题被反例否定，按具体反例/有界排除记录，不退回模块拼接或综合IV文档。
- 不重跑已结项实验/T8，不建US-2/US-3/UB-2/CB-2，不改冻结U1-R/旧入口/GRANT/旧证据；`PROJECT_MAP`保持v0.5 DRAFT无节点/边变化，S01 IN_PROGRESS、GAP-13/U10 OPEN，阶段9b/10未通过。
