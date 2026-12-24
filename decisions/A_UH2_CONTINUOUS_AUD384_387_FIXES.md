# A · Q-GAP13-5 连续实验 AUD-384—387 收口

- 角色：A；基线HEAD `b5aa8a7347965594a3099951702e0a4abc56e1c6`。
- 处置：
  - AUD384：依赖绑定逻辑保留，helper runner SHA `5d1ffe4d…` 在加载前强制校验。
  - AUD385：已补齐实际一次性claim字典，现同时记录 `base_runner_sha256`（与结果JSON、执行器常量一致）；未执行，claim文件不生成。
  - AUD386：构造脚本残留注释已改为单一逻辑变量对照 `C.R0=0`（当前rows与history_rows同步），无代码行为改变。
  - AUD387：接受边界——本连续实验无宽字符输入参与，仅检验内部最小单元格材料组合/历史条件的局部因果；不能作为固定元规则+最小单元格+宽字符统一基础物理或共同Φ验收。
- 新身份：continuous_prereg SHA仍 `8af5928e0224cc18b5f35378a014dba5b4d5b02dea0acf7366a1e8cb313cdfef`（仅注释修改，预注册字节未变）；新执行器 SHA `f8b9e6483babec64f5c4760fef9f137abf5eabf30cdbf998b577595d360e4bc1`；构造脚本 SHA `e40f0f53b99ea1111320aa48378ca8ba54b18335449478c3a96f77caaee2a46e`。
- 校验：py_compile、ETH helperSHA/8预测compare_summary一致、claim字段/注释文本断言通过；usage refusal exit1且无claim文件；零机器转移。
- 下一步：独立D绑定新执行器 `f8b9e648…` 与预注册 `8af5928e…` 准入，再由用户明确授权执行新8次一次；不重跑已耗前8、不建UH3/US2等、不改冻结/旧入口/GRANT/旧证据；MAP无节点边变化，9b/10未通过。
