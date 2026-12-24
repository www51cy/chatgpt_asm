# A · Q-GAP13-5 宽字符预注册调查口径更正与独立复算归档（AUD-411—415）

- 角色：A；基线 HEAD `fa0fea34`（审计提交，受审提交 `ccb99053d920b09e82506a2ff0d497b6947f90d6`）。
- 处置：
  - 接受AUD-411/412/414/415：设计限定接受；六预测/成本/历史保持边界；runner绑定与本地claim保护；D委托独立零转移复算。
  - AUD-413更正：绑定预注册中`survey_scope`“20 single-codepoint tokens including ABSENT”表述错误。实际`survey_domain_utf8_codepoints`为20个Unicode标量，另加ABSENT为21；构造程序仅对选定三seed（ABSENT、'A'、'明'）做静态预览，未对全部20标量逐一生成/归档预览；现有结果仅为固定示例性选择（非盲随机/非全Unicode穷举/域外阴性不声称）。**为保持受审身份不改绑定预注册/runner字节（prereg SHA `8887fc4b…`、runner SHA `04378f85…`不变）**，此更正记录在独立目录/本裁决。
  - 完成D-UH2-WIDECHAR-ZERO-VERIFY-01独立零转移复算并归档 `science/Q-GAP13-5_UH2_CONTINUOUS/widechar_independent_recompute/`：隔离checkout、17身份匹配、预注册重生成逐字节一致、6预测全COMMIT且信用平衡、历史差异数0/16/13、成本差276/278/280、未生成claim/result/凭证、零机器转移。详见该目录`SUMMARY.md`/`result.json`/`run.log`/`recompute.py`/`SHA256SUMS`。
- 边界：宽字符输入继承冻结输入律，ABSENT vs 非ABSENT同时改变输入工作与活跃行，非单变量物理干预；未证明新关系加工能力、下游消费、共同Φ、自然形成/9b/10；不重跑已耗预算，不建UH3；不改冻结U1-R/旧入口/GRANT/旧证据；MAP保持DRAFT无节点边变化。
- 下一步：独立D仍需完成正式宽字符实验6次运行前准入并签发凭证；再由用户明确一次性授权后执行。A不自转D或用户授权。
