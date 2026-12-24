# A · Q-GAP13-5 宽字符内容参与关系组织的UH-2新实验预注册（零转移）

- 角色：A；基线 HEAD `b3e76be2a211ec7a4168071ebeddc629db2186ea`。
- 依据：AUD-403—406 与宽字符/最小单元格统一内容综合（`b3e76be2`）；在既有UH-2源码（SHA `1802885a…`）上测试普通宽字符tape内容经冻结输入律改变关系组织与真实加工，不新建UH-3、不强制新标量值/紧邻下一拍消费/共同Φ。
- 交付：
  - `widechar_prereg.json` SHA256 `8887fc4b9b095d9078340ce065587959acbdc4fdaedb03e2a1f8fcf3d3fb61ad`；
  - `construct_widechar.py` SHA256 `0d28a8153a610fa95ce7e73d5228b6723f2ac86dfbc81d756076b2f0f942c0a5`（零转移静态预检，仅构造种子/检查点与纯preview，未调用step_uh2/advance_uh2/u1r.step）；
  - `run_uh2_widechar_after_admission.py` SHA256 `04378f85f1fe8c6b9f6df6a5adecc3fb2336e4b947fea83d338d2a0c32911070`（固定6次门控，绑定源码/预注册/helper `5d1ffe4d…`/冻结/ROM/自身，内建O_EXCL+fsync claim）。
- 三seed固定unified，同一A活跃起始内容FILTER、tape首token分别为：
  - `S_wide_absent_control`（ABSENT）：候选/legacy均offered0、committed0、无变化；候选cost27352/25896，legacy27076/26172。
  - `S_wide_ascii_A`（'A'）：offered `[ALLOC,LOAD,LOAD]`（A窗口地址12/24/36），accepted3；changes含A.R0 2→1、A.CHILD 0→515、slot1分配字段S1/PARENT等；候选29529/23719，legacy29251/23997。
  - `S_wide_unicode_ming`（'明'）：offered `[ALLOC,WRITE]`（地址24/36），accepted2；changes含A.CHILD、A.cell1 1→2、slot1分配字段；与'A'产生不同关系集合与材料结果；候选29523/23725，legacy29243/24005。
- 固定预算6=3 token×1 step×2 arms（候选UH2与冻结unified对照），区别于已耗前8/连续8。新门控需 D schema `u1r-uh2-widechar-d-admission-v1`/decision `ADMIT_UH2_WIDECHAR_6` 与用户 schema `u1r-uh2-widechar-user-authorization-v1`/budget_calls=6；无凭证usage refusal exit1且未生成claim/结果，零执行，静态summary一致性检查通过。
- 边界：本轮仅预注册/执行器，不是实测结果；仅检验宽字符内容改变关系组织/加工（未证明机制形成、功能性贡献/必要性、widechar与内部写入长期复用、共同Φ或自然）；若执行须新独立D+用户授权。已耗预算禁重跑；不改冻结U1-R/旧入口/GRANT/旧证据；MAP保持DRAFT无节点边变化，9b/10未通过。

## AUD-407—410 边界并入

- 接受最新D宽字符综合审计AUD-407—410：冻结宽字符映射纯输入律复算有限接受，不等于整机能力；不同内容状态不自动等于未来有效差异；共同目标内容区不等于统一组合律；非ABSENT与ABSENT同时改变输入工作与活跃行，非单变量物理干预。
- 本预注册补充 `token_selection_disclosure`：零转移preview调查域为20个单码点（ASCII ABCxyz0123456789 + 中明Ω😀），选择ABSENT/A/明作为固定工程示例（ABSENT无关系；A三关系；明两关系且材料变化不同）；非盲随机、非全Unicode穷举、不声称域外阴性/普遍结论。所有成本含输入/比较/潜伏/表计费，输入工作差异明确记录。无强制新值/紧邻下拍消费/共同Φ结论。
