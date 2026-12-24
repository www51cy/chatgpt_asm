# U1-R-CB-1 · 同目标异值关系的 Z3 组合律候选（实际源码构造，零转移）

- 角色：A；缘起：T8 结项后的 AUD-209 要求从全部历史科研资产转化为真实基础组合结构，不继续 CLR-2/3 局部历史保持修补。
- 源码：`bases/U1-R/src/u1r/base_composition_v1.py`（新增同包版本化模块；冻结 7 核心源码/2 ROM/当前 `u1r.step` 不改）。
- 文件：[construct_candidate.py](construct_candidate.py)、[candidate_prereg.json](candidate_prereg.json)、[SHA256SUMS](SHA256SUMS)。

## 1. 构造规律

冻结 U1-R 的 3槽×102字段/92格、INPUT/AGE/GATE、derive、reads∩delta激活、H'=X历史更新、GRANT与观察均保持；唯一改变的是**同快照同目标字段的异值冲突组合规则**：

- 单一 distinct 写值：幂等保留该值（与旧律相同的无冲突行为）；
- 目标字段收到 distinct 值集合 \(V\)、\(|V|>1\)：写入 \(\sum(V)\bmod 3\in Z_3\)，并由 `composed_conflicts` 逐项记录字段、值集和结果；
- 所有 eligible 关系被接受（除非合成后Q非法），不再因冲突整体丢弃其全部写；
- 每合成一个冲突字段固定抽象成本 `CONFLICT_COMPOSE_COST=4`，计入总成本/信用；记为抽象包络，不是D04完整成本证明；
- 候选入口 `step_cb1/advance_cb1` 要求独立 `CB1World`/检查点 `U1-R-G1-CB1/v1`；旧 `u1r.step` 仍要求普通 `HistoryWorld`。

该规则无目标/D/K/关系模板/新字段/新opcode，使用既有材料格承载组合结果；其数学来源仅为共享 Z3 三态加法与 BR-W/MC–UC/SC–CF–UC 的“结果写入材料并被后继读取”约束，不声称自然谱系继承。

## 2. 保留 / 修改 / 放弃 / 新增

- **保留**：3槽×102、48+44材料格、原物理/固定ROM、原derive与激活、原H'=X历史更新、原GRANT/抽象成本组件、完整HistoryWorld行与观察投影；CLR-1潜伏历史律不包含在本候选（隔离基础组合律单一变量）。
- **修改**：仅同目标异值冲突由“拒绝所有冲突写入者”改为 \(Z_3\) distinct-sum 合成，并计固定冲突成本。
- **放弃**：无（旧入口保持原行为；候选独立模块）。
- **新增**：无物理字段/格/指令；仅候选模块、CB1World检查点封装、组合事件记录。

## 3. 零步构造与静态预注册

- `construct_candidate.py` 在零转移下核验冻结源码/ROM/候选SHA，构造两枚合法CB1World种子并验证checkpoint roundtrip：
  - `S_conflict_compose`：A/B两活跃槽对A.cell0分别写0和2；history A.cell0=1提供delta；静态预期候选合成值2（`sum({0,2})%3=2`）、双方WRITE accepted、A.cell0 0→2、成本24541/credit28707；legacy冲突`[[0,9]]`、accepted空、A.cell0保持0、成本24537/credit28711。
  - `S_no_conflict_control`：单写2；静态预期候选/legacy均accepted WRITE、写0→2、成本17869/credit35379、composed_conflicts空，验证无冲突行为保持设计。
- 本轮实际候选/legacy转移均 **0**；未执行机器/自然测试，未宣称能力/旧F保持/D验收。

## 4. 边界与下一步

- 本候选是基于T8/CLR-1/生命周期及全部历史资产约束的下一实际构造增量，但只是源码与预注册；其是否保持旧域、是否产生有限组合贡献、是否跨后继加工，须另行固定种子/预算/对照预注册，经独立D准入与用户明确授权后实际机器计算。
- 不修改冻结U1/L567/I08、旧证据与当前主入口；不继续CLR-2/3局部历史保持修补；不声称92格局合理/需扩展，布局变化须由后续综合与实际证据决定。
