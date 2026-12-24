# A · Q-GAP13-5 统一材料-规则基底实际构造：U1-R-US-1（零转移，待独立D）

- 角色：A（科研经理）；基线 HEAD `a07ec61af6fa4152a0ca7fdcdda88a03d804b83d`。
- 输入：用户提供的最新独立审计 AUD-260—265（UB-1结项保持；AUD-261不要把reads∩delta提升为唯一公理；AUD-262有效历史等价压缩；AUD-263不要收缩为局部独立激活；AUD-264地图结构保持；AUD-265下一实质成果须可执行统一基础组合候选或具体数学反证，不能只交合同）。
- 结论：**实际交付同U1-R包内版本化可执行候选源码 `U1-R-US-1`、4种子零转移预注册与固定14次门控执行器；不新增主机组合公式、不加表激活模块、不改冻结基座/旧入口；未执行任何转移，未自签D准入或用户授权。**

## 一、对AUD-260—265的直接落实

| 编号 | 本轮实现 |
|---|---|
| AUD-260 | UB-1源码/预注册/执行器/16次结果/D准入/用户授权/最终状态保持未改。 |
| AUD-261 | 不把 `reads∩delta` 声称为普遍基础公理。US-1把冻结 `reads∩delta` 明示为本候选选定的激活机制；事件 `dependencies` 只读分离完整读取依赖（read_keys/read_values）、实际触发原因（trigger_causes/decision）与输出写（output_writes），承认条件依赖、激活依赖与结果依赖可不同。 |
| AUD-262 | 不宣称保存全部历史；US-1使用冻结 `H'=X` 的有限历史基线，只有与当前读取/触发相关的差异实际影响该拍行为；历史等价以未来行为为标准，不把顺序/重数/来源全保留当作无条件目标。 |
| AUD-263 | 不把方向收缩为“条件表独立激活”。US-1的种子验证普通材料写入共同形成新规则并触发后继真实加工（formation/recombination），单贡献负控不能形成目标规则；写入材料同时作为下一拍规则读取条件被复用（有限reuse）；冻结旧compat路径保持对照。长期保持/重组/递归仍未证。 |
| AUD-264 | `PROJECT_MAP`仅最小更新S01证据摘要，保持48节点/89边/13 GAP、DRAFT、S01/GAP13 OPEN，不增节点边、不写流水账。 |
| AUD-265 | 本轮交付可执行源码、预注册、构造预检与固定14次门控执行器，不是独立合同；下一执行仍待独立D运行前准入+用户本人授权，A不自转D凭证。 |

## 二、实际构造：U1-R-US-1 统一材料-规则基底协议

- 源码：[`bases/U1-R/src/u1r/unified_substrate_v1.py`](../bases/U1-R/src/u1r/unified_substrate_v1.py) SHA256 `01d88beb59a78fd12dd93ffbad0b45acbd4b62c84df9861de0c49e2e40f19a97`；入口 `step_us1`；checkpoint `U1-R-G1-US1/v1`；候选要求 `profile='unified'`。
- 主张（HYPOTHESIS/协议，不宣称新物理定律）：在冻结U1-R既有统一profile下，92个材料格的对齐四格窗口（偏移0..88，23窗）全部可作普通规则内容；材料、规则、条件读取、产物与上一拍历史使用同一材料载体与同一derive/冲突拒绝/资源/观察语义，不增加主机算术、公式选择器、组合表或专用缓存。冻结 `u1r.step` 本身已支持unified profile；US-1将该基底明确为版本化候选协议，并非伪称新增主机法则；`compat`旧入口/旧物理未改。
- 预注册：[`candidate_prereg.json`](../artifacts/U1_R_UNIFIED/unified_substrate_v1/candidate_prereg.json) SHA256 `050314e4daa37179d4978d1056d49ce602b236a02c20349a8e8da4f365e920b9`；构造脚本与结果说明在 `artifacts/U1_R_UNIFIED/unified_substrate_v1/`。
- 4个种子（候选unified vs legacy compat对照，固定预算14次）：
  1. `S_recombine_both`（2拍）：B写A.cell0 `2→0`、C写A.cell3 `0→1`，把初始不支持word `[2,2,0,0]` 共同变为WRITE规则 `[0,2,0,1]`；step2新规则原生读取其word单元并触发，写A.cell6 `0→2`。静态预检候选step2 offered3/accepted3，legacy compat offered2/accepted2且cell6保持0。
  2. `S_recombine_onlyB`（2拍）：只写cell0得到 `[0,2,0,0]`（WRITE_CHILD无child→无新关系），无cell6变化。
  3. `S_recombine_onlyC`（2拍）：只写cell3仍op8不支持，无新关系、无cell6变化。
  4. `S_no_conflict_control`（1拍）：单一program WRITE写A.cell2 `0→2`；候选/legacy结果相同，但unified扫描全部材料窗导致抽象成本27085 vs compat17869，明示资源代价。
- 静态预检（零转移）：仅构造合法种子/checkpoint roundtrip，以冻结 `prepare/derive/cost/_compose_derived` 做纯只读快照预检；未调用 `step_us1/advance_us1/u1r.step/evolve_history/World._successor`；`candidate/legacy/natural transitions=0`。
- 固定14次门控执行器：D schema `u1r-us1-d-admission-v1`/decision `ADMIT_US1_VALIDATION_14`/40hex commit；用户 schema `u1r-us1-user-authorization-v1`/budget_calls14/authorized=true；无凭证usage refusal exit1。本轮未生成凭证、未执行。

## 三、边界与下一步

- US-1实际测试的是“统一材料-规则基底中的规则形成/联合重组与有限复用、条件/触发/输出依赖分离及旧compat对照”。不证：所有统一结构的唯一形式、机制长期保持/复用/重组、递归积累、完整旧F、D04成本或自然谱系。
- 固定四格窗口对齐/92格/3槽/控制脚手架仍继承而非基础公理；旧F兼容对照仅限固定种子；所有新性能仅静态预测，未实测。
- 下一步必须由独立D在运行前审查US-1精确版本并提交独立准入，再经用户本人明确授权后执行固定14次一次；A不自转D凭证、不执行；不建UB-2/CB-2、不重跑UB-1/T8、不改冻结U1-R/旧入口/GRANT/旧证据；MAP无节点边变化，阶段9b/10未通过。
