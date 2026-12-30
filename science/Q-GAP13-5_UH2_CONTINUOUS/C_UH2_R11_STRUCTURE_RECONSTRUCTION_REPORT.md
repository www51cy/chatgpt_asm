# C · UH2 R11 最小单元组合结构重构：约束综合、候选假说与反事实计划

- 日期：2026-12-30
- 角色：C（零原生证据综合与候选结构提案；B 结构定义见 `mathematics/UH2_R11_MINIMAL_UNIT_STRUCTURE_RECONSTRUCTION.md`）
- 任务：执行 A R11 裁决，基于认证固定证据综合结构约束，提出不同最小单元组合结构候选及可证伪机制链计划；保留已验证资产，不默认继续 MCL1 优化。
- 输入提交：`abfb96caf9c4a5619e1417622d6214e4c1d7b0e1`
- 状态：**R11_ZERO_NATIVE_STRUCTURE_DOSSIER_SUBMITTED_FOR_INDEPENDENT_D_AUDIT**；结构提案未实现/未验证，不是 READY_TO_RUN，不是自然运行。
- 未修改冻结 `bases/U1-R`、原始证据、生产原件、CURRENT 或 HANDOFF；未执行机器转移。

## 1. 交付文件与 SHA256

- 数学/结构合同：`mathematics/UH2_R11_MINIMAL_UNIT_STRUCTURE_RECONSTRUCTION.md`
  - `8e2e9d62d9fd937cf6841e6bafdf0414836718a35fa5c7d6480b7dc3eae5cba5`
- R11 综合程序：`science/Q-GAP13-5_UH2_CONTINUOUS/c_uh2_r11_structure_reconstruction.py`
  - `9487563624c8eb533f1c69654845c9c0c74eded755b27a7a116a92768b99d9e0`
- R11 结果：`science/Q-GAP13-5_UH2_CONTINUOUS/c_uh2_r11_structure_reconstruction_result.json`
  - `7f22afffede0342c1dc651fe4f97d797fbc4907d69e96898bedf861d03c3067b`

程序只读取经 D 认证的 `d_r10_mechanism_result.json.gz`、`d_r10_guard_probe_result.json`、D 报告与 A 清单的哈希绑定；不调用冻结机器 step/advance/evolve/prepare；无新增原生转移。

## 2. 认证证据提炼的结构约束

| 约束 | 认证数据 |
|---|---|
| 子体从未进入活体执行 | 108 个配对后继后像全部 slot1 `S=1`；child active 状态 0；actor1 offered 0 |
| 局部完整词已形成但未执行 | 候选 t+3 完整非孔 4 格窗口 4 个（5448 `[0,0,1,0]`、24402 `[1,1,0,2]`、36592 `[0,0,2,2]`、37016 `[2,1,2,2]`）；冻结同窗 3 个；相对冻结新增 1 个（5448）；执行 0 |
| 已进入出生条件检查路径 | 60 次 SEAL 守卫失败（F29/C31）、54 次目标守卫 GET（F25/C29）涉 7 目标；7 次在目标实际变化后；5448 f11 填实 0/1/2 读 7 键首孔 f15，HOLE 读 3 键首孔 f11，均无 offered |
| 供值与版本未闭合 | 40 次真实 R0 目标写入；窗内可见有效 R0 版本 22（F4/C18），窗前未知 18（F11/C7）；候选改变 11 目标、冻结改变 2 目标；40 次关系出现对应 16 个去重实际变化键次 |
| 出生距离仍大 | 初始孔 33..88；终点冻结 33..88、候选 32..87；冻结 SEAL 需 0 孔完整 92 格 |

## 3. 候选结构假说（设计层，全部未实现）

1. **H1 `CPR` Guard-Prefix Condition Rule Layer**  
   从材料占位/守卫前缀导出确定性条件 token（检查前缀长度、首孔、材料词），不改冻结 SEAL 出生条件；token 可参数化/门控有限组合选择，但必须被真实非自身规则读取并改变非目标加工。直接 fixture：5448 f11 的 3↔7 键守卫路径。
2. **H2 `CWR` Complete-Window Rule Coupling**  
   完整非孔 4 格局部词成为该单元/所有者的规则 token，不要求完整 92 格或出生；token 由普通材料写入形成并须真实消费。直接 fixture：4 个候选完整词窗口（其中 5448 为新增）。
3. **H3 `RLC` Rule-Lineage / Unit Redesign**  
   若固定槽/92 格结构本身是瓶颈，则将最小单元重构为规则词/条件 token 的谱系（继承、重组、再生产）；92 格仅作为 60 格历史生产回归对象而非通用硬结构。

**推荐脚手架**：`MUSC-1 = CPR + CWR` 作为最小可证伪起点（直接继承 guard 前缀与完整词证据，保持冻结出生守卫），若后继再生产/fixed-slot 约束仍阻断则升级 H3。仅设计提案，未实现/未验证。

## 4. 下一候选可证伪计划

- **现有固定夹具种子**：
  - guard 路径：fixture 5448 step5450 C 分支 `derive(0,24)`，f11 0/1/2 对3读7键，HOLE 读3键，全部 guard fail；
  - 完整词：5448、24402、36592、37016 的 t+3 完整 4 格词；
  - 60 格历史局部生产回归与合法三态材料表保持。
- **必要分层验收**：材料形成 → 完整词/窗口形成 → 条件参与（含失败守卫 GET）→ 非自身真实规则/供值 GET → 非目标提交加工改变 → 后继加工 → 可继承再生产。每层必须逐分支/逐目标版本/真实读写/时序绑定；不得用填充/写数/accepted/GET/guard-path/激活计数替代。
- **禁止**：降低冻结出生/SEAL 守卫、强制填孔、扩格/保护指定谱系、外部预选未来孔/目标、默认继续 MCL1 仲裁优化或重复旧账本、无授权自然运行。来源认证（可信外部 production 锚、拒绝自洽伪造）与完整 D04 成本（所有 offered masks `O·D`、实际存储、tape 校验/认证复用、helper 内部）待候选选定后补齐。

## 5. 边界与待 D 审计

1. 本成果仅为零原生证据综合与结构设计提案，不是已验证候选，不声称有效加工机制或出生/再生产；不把当前固定 92 格/三槽/特定子体结构普遍化。
2. 未修改冻结物理、生产原件或旧证据；未启动自然运行，旧 68,488 预算不重用，Stage 9/10 未通过。
3. 待独立 D 审计：结构约束数字是否与 D R10 一致；候选假说/推荐 MUSC-1 与 R11 四问是否契合；可证伪计划是否避免计数替代和目标预选；A 随后决定是否授权 B/C 实现某一最小候选及固定夹具验证。
