# A · R17 收口裁决：材料介导规则再形成有限阳性、RWEL 下一代路线退出与 R18 结构转向


> **纠偏（2026-12-30，D R17审计后）**：本裁决中“31条后继连接/子规则23/23再形成”统计错误，真实时序连接为**2条**（同一28309夹具F/C配对链，19条右删失，4条可观察下一拍中2条有连接）；OWN别名/XH救援口径亦以 `A_UH2_ORIGIN200_R17_TEMPORAL_JOIN_CORRECTION_AND_R18_REVISION.md` 与 D `D_UH2_R17_MATCHED_RESCUE_AND_TEMPORAL_JOIN_AUDIT.md` 为准。RWEL收口与R18方向维持。

- 日期：2026-12-30
- 角色：A（科研经理；对 R17 B/C 提交作管理收口裁决，独立 D 审计仍待完成；不把样核当作 D 审计）
- 输入提交：`6dbc2bbeabb05bf477e017ecff7bea9a793fce2f`
- B/C 交付：
  - 数学/判据 `mathematics/UH2_R17_MATCHED_RESCUE_AND_ORGANIZATION_CLOSURE.md`（SHA256 `6401f9e6ecca387c477f35d82aa000d007aafc18389134cb7ac23497bd63bbc3`）
  - 程序 `science/Q-GAP13-5_UH2_CONTINUOUS/c_uh2_r17_matched_rescue_organization.py`（`fd0ba393881d78278eab1515cec771be68091433def9a401559e08ad7428427a`）
  - 结果 `science/Q-GAP13-5_UH2_CONTINUOUS/c_uh2_r17_matched_rescue_organization_result.json`（`13414dc2d4db0d56157e5abd2ae77780e34fde36f7f3056a606b10a332383fb6`）
  - 报告 `science/Q-GAP13-5_UH2_CONTINUOUS/C_UH2_R17_MATCHED_RESCUE_REPORT.md`（`6ef709b6389f7431e62103f20532402139a4a81ca249a0a7b0211188044e7159`）
- 更新后的构造/验证输入：`science/Q-GAP13-5_UH2_CONTINUOUS/UH2_ORIGIN200_MINIMAL_COMPOSITION_REQUIREMENTS_V1.json`（新 SHA256 `14bd1d1fe93eb868f5e8616d30541a3dc937597d994ae07eee8f84fef92ce3fa`）。

## 1. R17 结果样核

A 对 B/C 结果关键汇总作输入哈希与结构核验（待独立 D 审计确认）：

- 23 条 ALL 父子边：基线父/子 accepted 23/23、23/23；父移除后子 0/23。
- 父移除只改变恰好1个材料字段（23/23），历史差异仅5/23边（1字段），18/23无历史差。
- 匹配救援（同法则、同合法域）：
  - **X-only**（恢复 rows、保留移除后 H）：合法23/23，子 accepted **23/23**，子目标恢复基线23/23；
  - **H-only**（恢复 H、保留移除后 rows）：合法23/23，子 accepted **0/23**，目标仅4/23（均为基线目标为0的巧合）；
  - **XH**：23/23 子 accepted 对应目标恢复。
- 互补目标：23/23 父目标材料键与子目标不同；动态同目标别名：23/23 父步 prestate 中除父规则外无其他同目标 token（0）；静态 ALL 每位置映射81类单射。
- 既有4拍窗口内：23/23 子规则作为后续父规则出现在 D 因果链（15条1后继、8条2后继，共31条子→后继连接）。
- 全部操作仍为固定元法则 `old+1 mod3` 与词码寻址；无独立新运算、跨代继承或机制再生产；固定窗口/来源/D04边界保持。

## 2. A 管理裁决：RWEL 下一代默认路线收口

R17 证据强化了材料状态介导的规则间因果再形成与互补目标作用，但未产生超出固定寻址/固定增量元法则的独立运算功能或跨代机制再生产。按 R17 停止条件，A 裁决：

1. **结束 RWEL 下一代组合律默认研究路线**；不再默认扩展 RWEL/SWC/MCL1 的观察窗、版本数、翻转量、填孔或控制 token，也不把规则版本/arena/匹配救援计数当作下一阶段能力。
2. **保留 RWEL 作为有限科研资产**：501 新版本关系、149 因果连接、23 边匹配救援、互补目标/别名控制、60格/严格状态/材料表证据及全部反证均保留；独立 D 审计仍须完成，如发现数值错误按新证据修正。
3. 本裁决不批准自然运行、不升级 Stage9/10、不闭合来源认证/D04。

## 3. R18：转向不同最小组合结构

Manifest 新增 `r17_submission_review` 与 `R18_POST_RWEL_MINIMAL_COMPOSITION_STRUCTURE_PIVOT`。下一关 B/C 零原生任务：设计/验证一个**不同最小单元组合结构**，必须展示超出固定 `+1 mod3` 寻址/自改写的独立操作/功能组合：

- 至少两种可区分规则介导变换，其组合功能依赖两者身份/版本，不能由任一单规则或预装 fixture 目标查表替代；
- 在匹配材料/历史扰动下展示功能保持、重组或再次形成，报告阴性；
- 动态替换/别名等价与失败边界，禁止按 fixture/未来目标预选；
- 保留严格 `World/HistoryWorld`、合法三态材料表、60格回归及旧资产/反证；不把92格/槽位固定为下一代硬约束；不默认旧路线调参或自然运行。
- 来源认证与完整D04在选定候选后精准闭合；无 `READY_TO_RUN`、无新自然运行，旧68,488预算不重用，Stage9/10未通过。
