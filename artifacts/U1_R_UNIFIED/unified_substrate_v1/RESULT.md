# U1-R-US-1 · 统一材料-规则基底协议（零转移预注册）

- 角色：A；输入 AUD-260—265（UB-1结项保持、AUD-261/262/263/265纠偏）；**本轮仅实际构造源码/预注册/门控执行器，零机器转移、未获独立D准入与用户授权**。
- 候选源码：[unified_substrate_v1.py](../../../bases/U1-R/src/u1r/unified_substrate_v1.py) SHA256 `01d88beb59a78fd12dd93ffbad0b45acbd4b62c84df9861de0c49e2e40f19a97`；入口 `u1r.unified_substrate_v1.step_us1`；checkpoint `U1-R-G1-US1/v1`。
- 预注册：[candidate_prereg.json](candidate_prereg.json) SHA256 `050314e4daa37179d4978d1056d49ce602b236a02c20349a8e8da4f365e920b9`；构造脚本：[construct_candidate.py](construct_candidate.py)；门控执行器（未执行）：[run_us1_validation_after_admission.py](run_us1_validation_after_admission.py)。

## 1. 候选规律/协议（可反驳假设，不宣称新物理定律）

- 复用冻结U1-R状态/物理/derive/冲突拒绝/H'=X/reads∩delta/资源/观察；**不新增主机算术、公式选择器、组合表模块或专用缓存**。
- 候选要求 `profile='unified'`：全部92材料格的对齐四格窗口（偏移0..88，共23窗）都可作为普通规则内容；内容/程序分区在关系组织上不再固定。
- 材料、规则内容、条件读取、产物与上一拍历史均落在同一状态行材料载体中；不把 reads∩delta 当作普遍基础公理，而是将其作为本候选选定的激活机制，并在事件 `dependencies` 中只读分离：
  - `read_keys/read_values`（完整关系读取依赖，含条件与输出依赖）；
  - `trigger_causes/decision`（实际历史delta触发原因）；
  - `output_writes`（输出写）。
- 冻结旧入口与 `compat` profile 不变；legacy对照臂对同rows/history使用冻结 `compat` 语义（只扫描48..88程序窗）作为工程反事实；冻结 `u1r.step` 本身已支持 unified，US-1是将其明确版本化的基底协议候选，不伪称新主机法则。
- 边界：固定四格对齐/92格/3槽/控制字段脚手架仍继承且非基础公理；未证明自然形成、长期保持/重组、递归积累、旧F完整域或D04成本。

## 2. 种子与静态预测（零转移纯快照预检）

构造脚本仅建种子、验证legal与 `US1World` checkpoint roundtrip，并用冻结 `prepare/derive/cost/_compose_derived` 做只读快照预检；未调用 `step_us1`/`advance_us1`/`u1r.step`/`evolve_history`/`World._successor`。候选/旧/自然转移实际均为0。

| 种子 | 目的 | 候选(unified)静态预测 | legacy(compat)静态预测 |
|---|---|---|---|
| `S_recombine_both`（2拍） | 两普通材料写入共同形成新规则并触发后继加工 | step1 B/C写A.cell0 `2→0`、A.cell3 `0→1`（2 accepted，cost40412/credit12836）；A window0由不支持`[2,2,0,0]`变WRITE`[0,2,0,1]`。step2 新window0规则WRITE触发，offered3/accepted3，写A.cell6 `0→2`，cost40421/credit12827 | step1同B/C两写（cost31196/credit22052）；step2 compat不扫描content window0，offered2/accepted2无变化，A.cell6保持0 |
| `S_recombine_onlyB`（2拍） | 单贡献B负控 | step1仅写cell0 `2→0`；step2 window0为`[0,2,0,0]`（WRITE_CHILD无child→无关系），无A.cell6变化，cost40400/12848两拍 | step1写cell0；step2无新关系，cost31184/22064两拍 |
| `S_recombine_onlyC`（2拍） | 单贡献C负控 | step1仅写cell3 `0→1`；step2 window0仍op8不支持，无A.cell6变化，cost40400/12848两拍 | step1写cell3；step2无新关系，cost31184/22064两拍 |
| `S_no_conflict_control`（1拍） | 旧compat兼容/资源对照 | 唯一program window48 WRITE写A.cell2 `0→2`，cost27085/credit26163 | 同写`0→2`，cost17869/credit35379（compat扫描窗口更少） |

候选step2 `dependencies` 静态应显示：新A window0规则read_keys包含`(0,0),(0,1),(0,2),(0,4),(0,9..12),(0,15)`，trigger_causes为`(0,9):2→0`与`(0,12):0→1`，output_writes `(0,15)=2`。只有B或C单贡献时不形成可触发的新WRITE规则，A.cell6保持0。

## 3. 固定14次门控执行器（待独立D+用户授权）

- 预算14 = `S_recombine_both` 2拍×2臂(4) + `onlyB` 2×2(4) + `onlyC` 2×2(4) + `no_conflict` 1×2(2)。
- runner硬绑定 prereg/候选源码/冻结7源码2ROM/自身executor SHA；D schema `u1r-us1-d-admission-v1`/decision `ADMIT_US1_VALIDATION_14`/40hex `d_audit_commit`；用户schema `u1r-us1-user-authorization-v1`/budget_calls=14/authorized=true。无凭证usage refusal exit1，无结果文件。
- 本轮未生成D/user凭证、未执行任何转移。

## 4. 边界与下一步

- US-1检验的有限命题：在统一材料-规则基底中，两个普通材料写入能否共同改变规则组织并触发真实后继加工，而单贡献负控不能；同时记录完整读取依赖与实际触发依赖差别，兼容旧compat路径并计费。
- 不证明AUD-261的某种激活机制是普遍唯一；不证明AUD-262之外全部历史等价；不覆盖长期保持/复用/重组/递归/机制形成；`S_recombine_both`为工程构造种子非自然演化。
- 下一步须独立D在运行前审查源码/预注册/执行器并给出独立准入，再经用户明确授权后执行固定14次一次；A不自转D凭证，不建UB-2/CB-2，不改冻结基座/旧入口/GRANT/旧证据。

## 5. AUD-266—271 处置：执行器修复与物理等价定位

- AUD-266/267 已只修执行器：接受字段使用 `accepted`、成本字段使用 `cost`，并修正依赖事件 `read_keys` 预期（关系原生reads，不含激活附加的actor E键）及补legacy身份断言。新执行器SHA256 `deb72916f66effa86a8317b827c46e7eb608dd1bff876fcce01ababcfb8c396f`；源码`01d88beb…`与预注册`050314e4…`未改。见[A裁决](../../../decisions/A_US1_AUD266_271_RUNNER_FIX_AND_REPOSITION.md)。
- AUD-268：正式接受US-1与冻结unified物理投影等价（`P∘F_US1=F_unified∘P`）。US-1仅外层身份/检查点/观察依赖协议，不是新基础组合物理；不得按新物理候选宣称。
- AUD-269：负控种子同时改变程序窗口/P0/R0/历史，仅支持固定工程前像行为比较，非严格单变量隔离；不追加预算种子。
- AUD-270：unified扫描成本每拍比compat多`3*(23-11)*256=9216`；加工范围仍由固定全窗扫描而非材料组织决定，基础问题OPEN。
- AUD-271：US-1未继承CLR-1/CB-1/UB-1已证能力，统一综合未完成；不建US-2/US-3。若获独立D准入+用户授权，14次仅验证原有unified物理的联合规则形成/重组能力，不是新机器能力验收。当前无D准入/用户授权，零执行、预算未消耗。

## 6. AUD-272—276：关系类型修复与执行器-预注册一致性预检

- 修复AUD-273：冻结derive WRITE_SELF/WRITE_CHILD均返回`kind='WRITE'`；执行器不再硬编码`WRITE_CHILD`，改为全部期望值直接读取绑定SHA的预注册静态预测（单一来源），并显式断言联合链step2 candidate offered为3个WRITE、legacy为2个WRITE。
- 新runner SHA256 `f517abab2f65cd70e5be05a51d43eee224fe8c7f4988a050c1b5950cf551f4a3`；源码`01d88beb…`/预注册`050314e4…`/冻结核心未改；usage refusal exit1，未执行。
- AUD-276零转移预检：[verify_runner_prereg_consistency.py](verify_runner_prereg_consistency.py)（SHA `65fa6301…`）生成 [runner_prereg_consistency_result.json](runner_prereg_consistency_result.json)（SHA `1e245ed8…`），`status=PASS_RUNNER_PREREG_CONSISTENT`，检查14个预注册静态预测步（3条2拍链×2臂×2步+单拍×2臂=14），确认预注册kind全部WRITE、runner无陈旧硬编码字段，且compare_step对全部预注册形状合成事件逐字段一致。
- 详见[A裁决](../../../decisions/A_US1_AUD272_276_RUNNER_PREREG_CONSISTENCY.md)。当前审计暂不签发准入；A不自转D凭证、零执行、14次预算未消耗。若后续独立D绑定source/prereg/new runner并授权，14次仅验证原有unified物理联合规则形成能力。
