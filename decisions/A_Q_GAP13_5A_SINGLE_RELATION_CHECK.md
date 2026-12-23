# A · Q-GAP13-5a 固定见证的单关系/单字段因果核验与下一闸口

- 角色：A；基线 HEAD：`ad50cd61494a5a7b43b070d67788f1d2891fec36`。
- 成果入口：[RESULT](../artifacts/U1_R_UNIFIED/gap13_5a_chain_causal_check/RESULT.md)、[verifier](../artifacts/U1_R_UNIFIED/gap13_5a_chain_causal_check/verify_chain_causal_check.py)、[result JSON](../artifacts/U1_R_UNIFIED/gap13_5a_chain_causal_check/causal_check_result.json)、[CSV](../artifacts/U1_R_UNIFIED/gap13_5a_chain_causal_check/causal_check.csv)、[SHA256SUMS](../artifacts/U1_R_UNIFIED/gap13_5a_chain_causal_check/SHA256SUMS)。

## §58 五问与本轮唯一问题

1. **为什么产生这一步**：Q-GAP13-5a 得到 64 条固定三拍链，但此前仅撤销 t 的全部写入，未证明 t+1 特定 accepted 关系 d 的写入是 t+2 读取值的来源。AUD-61/63/64/65 要求值改变、单关系隔离、完整后继读取者与停止扩大扫描；因此本轮只检查这 64 条，不扩四/五拍、不重扫归档。
2. **继承什么**：固定 G1/formation 归档及 SHA；已提交 64 条见证 JSON/CSV 及 SHA；`u1r` 原生 `evolve_history/_compose_derived/observe_history` 语义；上一轮全写入撤销对照只用于复核固定见证集合。零新机器/自然运行。
3. **新科学问题**：在这 64 条固定记录中，哪些见证字段的值变化实际唯一由关系 d 写入、其移除或字段回置会使 t+2 的配对 offered/activated/accepted 读取消失；完整读者是谁、局部写出结果是什么？哪些只是 no-op 或同字段多 accepted 写入者共同供值？
4. **成功增量**：64/64 实际重放及完整恢复精确，旧全写入对照 64/64 复现；只有 11/64 条（G1 3、formation 8；归一化 8 签名、5 窗口）通过单关系移除且字段回置均杀配对读取；53/64 中 35 为写入前同值 no-op、18 为同字段多 accepted 写入者同值冗余。11 条的字段类别为 content 4（2 种归一化签名）、control P0 4（同一 holdout 窗口）、control S 3（2 签名）；操作 WRITE 4、NEXT0 4、SEAL 2、HALT 1；10/11 有 accepted 配对读者写出实际变化。完整读者身份、角色、写入与输出保存在结果中。
5. **反证/停止边界**：若多数不被单关系隔离支持，就不能把三拍 offered 读取当单关系因果。本轮 53/64 被排除，故 64 条不能作为 64 个机制；11 条也仅证明固定分支的值→history delta→后继关系读取/接受局部依赖，不是功能消费、独立消费者、生产贡献、旧 F 保持、新 F 组合新增、持久组织、递归或自然证据；若后续测试失败，应修正 Q-GAP13-5 候选，而非扩大扫描。

## A 裁决

- **接受为 A 固定归档探索性实算，待独立 D 复核**：本轮结果将 Q-GAP13-5a 的 64 条预备链严格收窄为 11 条单关系可归因记录（8 归一化签名）；`revert_p` 在 29 条上杀读取，但其中 18 条由多个 accepted 写入者共同供值，不能归因 d；`remove_d` 在 53 条上不改变状态/读取。
- **拒绝升级**：不得称 11 为新机制/新功能/旧能力保持/消费/递归/自然；不得把 accepted 读者写入变化直接当功能贡献；不得把 64/47/11/8 当独立自然样本数；归一化只合并模式，不是完整事件字节同一。
- **MAP 影响**：普通有界检查，不新增节点/边；S01 与 Q-GAP13 保持 OPEN，当前坐标仍 U10。结果反馈为 S01/Q-GAP13-5 的有界约束，不证明路线已转移。
- **下一步闸口**：只允许以这 11 条（优先 2 种 content 签名，S/P0 作控制边界）为固定输入，提出具体预注册的功能/组合命题或版本化候选；不得继续四/五拍扫描或默认重扫归档。该命题须显式给出旧 F/K/Y/D 保持、值消费与实际输出、资源/Q/观察边界；新计算/机器或自然运行在独立 D 准入前不授权。
- **不变项**：冻结 U1/L567/I08、公开入口、GRANT、旧证据、现有 64 见证与旧阴性边界不变；零新机器/自然运行。D 独立准入/复核缺口保留；本裁决不构成自然运行授权。
