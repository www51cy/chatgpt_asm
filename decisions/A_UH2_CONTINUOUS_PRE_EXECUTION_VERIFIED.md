# A · Q-GAP13-5 连续实验 AUD-388—391：依赖/预注册全量零转移复核与准入待办

- 角色：A；基线 HEAD `18d8e9015e14b55a09ecbd92ae7fc9314ac1af64`。
- 依据：AUD-388—391 LIMITED ACCEPTANCE；本轮不再改物理/预注册/执行器，完成全部哈希、种子差异、静态预测与原件保持的零转移复核，等待独立D正式准入与用户针对新8次的明确授权。
- 独立复核产物：[continuous_pre_execution_verification.json](../artifacts/U1_R_UNIFIED/unified_history_v2/continuous_pre_execution_verification.json) SHA256 `bb41b87694d5139ecb5913a0353adfb433a6d31372f2174b7445f39975d3beda`。
- 复核结果：
  - 构造脚本零转移重新生成 continuous_prereg.json 逐字节一致，SHA `8af5928e0224cc18b5f35378a014dba5b4d5b02dea0acf7366a1e8cb313cdfef`；
  - 源码 `1802885a…`、runner `f8b9e648…`、构造 `e40f0f53…`、helper runner `5d1ffe4d…`、冻结7源码、依赖UB1/CLR1源码、2 ROM哈希全部匹配；SHA256SUMS清单全部通过；
  - 两 seed 数组差异仅 `rows[2][4]` 与 `history_rows[2][4]`：主实验=2，对照=0（单一逻辑供值变量 C.R0，同步当前与历史两个存储位置）；
  - 8个静态预测均COMMIT：主候选step1 changes cell2 `0→2` cost40709/credit12539、step2 changes cell3 `0→2` committed3 cost40717/credit12531；主legacy step1同cell2变化cost40421/12827、step2无变化；负控候选/对照两拍均无变化，候选cost40709两次、legacy40421两次；全部<GRANT；
  - 无 `UH2_CONTINUOUS_ONE_SHOT_CLAIM.json`、无 `continuous_validation_8_result.json`、无连续实验专用D/用户凭证文件；零转移。
- 边界：以上为A侧零转移核验，不代替独立D准入或实际机器证据；连续实验仍只用内部最小单元格材料组合，无宽字符输入，不能作为完整基础物理/共同Φ/自然形成/递归验收。
- 下一步：独立D提交绑定预注册 `8af5928e…` 与执行器 `f8b9e648…` 的正式准入凭证，再由用户针对新8次预算明确一次性授权；执行器将在首调前自写并fsync claim、结果前不得重跑。A不自转D或用户授权；不重跑已耗前8、不建UH3/US2、不改冻结/旧入口/GRANT/旧证据；MAP保持DRAFT无节点边变化，9b/10未通过。
