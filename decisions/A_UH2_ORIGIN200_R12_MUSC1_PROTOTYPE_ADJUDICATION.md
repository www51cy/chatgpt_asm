# A · R12 MUSC-1 四臂原型裁决：控制 token 阴性、原型退出与材料输出耦合物下一关

- 日期：2026-12-30
- 角色：A（科研经理；对 B/C R12 原型提交作管理裁决，待独立 D 审计确认数值；不把样核当作 D 审计）
- 输入提交：`9b5eef323dea3326eb6248c3e417893938e46734`
- B/C 交付：
  - `mathematics/UH2_R12_MUSC1_PROTOTYPE_AND_FOUR_ARM_CONTRACT.md`（SHA256 `39f03508126a582a235fed8e5bdc77c5427709dd4e0a4b3d2117056093162440`）
  - `science/Q-GAP13-5_UH2_CONTINUOUS/c_uh2_r12_musc1_prototype.py`（SHA256 `33db28dca3ebf69453982ad2a522352380019ad92d093f6512fde6423cccdf8e`）
  - `science/Q-GAP13-5_UH2_CONTINUOUS/c_uh2_r12_musc1_prototype_result.json`（SHA256 `fb897065a799006a057814dcd1c2f512abaa09d2741314fcc3edbb8b8c4ed018`）
- 更新后的构造/验证输入：`science/Q-GAP13-5_UH2_CONTINUOUS/UH2_ORIGIN200_MINIMAL_COMPOSITION_REQUIREMENTS_V1.json`（新 SHA256 `a1ac9d4063bddf692868372d1f82c487b207480f6bc6012542881735df022565`）。

## 1. R12 原型实测阴性

A 对 B/C 提交 JSON 作了输入哈希与关键汇总核验（不等同于独立 D 审计；D 审计尚未返回）：

- 18 个合法起点 × 6 步 = 每臂 108 步；四臂均 108/108 `COMMIT`、0 `Q_REJECT`，输出严格 `World/HistoryWorld` 合法；`native_calls=[]`，无外部持久 token 侧表。
- CPR/CWR/MUSC1 确实生成并接受 token、发生真实实际 GET 与控制字段写：
  - CPR：生成 108、接受 35（全 CPR_CONDITION 控制写）；
  - CWR：生成 72、接受 21（LOAD16/READ4/ZERO0 1，全控制写）；
  - MUSC1：生成 132、接受 31（CPR_CONDITION30/ZERO0 1，全控制写）。
- 但 **token 材料写关系数 = 0**；四臂的 `material_cells_changed=30`、`child_material_cells_changed=15`、`filled_cells=6`、`complete_windows_delta=1` 与 frozen 完全相同；无非 token 行差异；token 后继 frozen 一步处理差异为 0；无新完整词、出生/再生产。
- MUSC1 接受的 token 反比 CPR-only 少（31 vs35），门控滤除了 CWR-only 多数 LOAD/READ，未形成单独臂无法提供的加工能力。
- 负控/回归合格：CPR 0/1/2 相同 7 键路径写 R0=3、HOLE 3 键写 R0=2、同值不同位置动作改变；CWR READ/LOAD/不支持/含孔/同内容历史差异对照符合；60 格历史首填四臂均 60/60。

## 2. A 管理裁决

按照 R12 合同“无法形成有效加工及后继生产则按反证修正/淘汰、不得扩大观察窗”：

1. **不晋升 MUSC-1 原型**；在当前测试范围内将 CPR/CWR/MUSC-1 控制 token 原型退出下一代默认路线，停止默认继续控制 R0/P0 token 写入、填孔或扩窗调参。
2. 保留已验证资产：严格合法状态接口、合法三态材料表、60 格历史局部生产回归、R12 阴性对照/失败证据及独立 D 审计入口。
3. **独立 D 审计仍是必须**：本轮 A 仅为管理样核；若 D 审计发现数值/实现错误，按新证据修正。当前无 `READY_TO_RUN`、无新自然运行，旧 68,488 预算不重用，Stage 9/10 未通过。

## 3. 下一关 R13：材料输出与后继机制耦合

Manifest 新增 `r12_submission_review` 与 `R13_MATERIAL_OUTPUT_AND_NEXT_MECHANISM_COUPLING`。下一次 B/C 零原生工作必须针对 R12 失败根因：token/condition 仅写控制寄存器与清历史，不产生材料输出。任何下一候选须满足：

- 规则/条件耦合必须能因果提交**非控制材料/供值写入**，或形成被后继实际使用的**新完整词/供值**，进而改变后继加工或再生产；不能以控制写入、历史清除、真实 GET、accepted 数或窗口计数替代。
- 保持严格 `World/HistoryWorld` 状态闭包、无外部持久 token 侧表；保留合法三态材料表与 60 格历史局部生产全路径回归；固定合法配对/四臂消融/移除干预，真实 GET/WRITE；记录全部阴性。
- 不降低冻结出生/SEAL 条件、不强制填孔、不扩格/保护指定谱系、不预选未来目标；若仍无可测非控制材料输出或后继加工，按反证淘汰候选，不扩窗。
- 来源认证（可信外部 production 锚、拒绝自洽伪造）与完整 D04 成本在候选选定后精准完成；无自然运行授权。
