# A · Q-GAP13-5 依赖-历史组合代数实际计算（AUD-332—339）

- 角色：A；基线HEAD `07ee83f1818cca7d27b1292501addc0a5319c7e4`。
- 实际计算：[脚本](../artifacts/U1_R_UNIFIED/common_basis_algebra/derive_dependency_history_algebra.py)、[结果](../artifacts/U1_R_UNIFIED/common_basis_algebra/dependency_history_algebra_result.json)；零机器转移。
- 裁定：接受AUD332/333/339数学复算与一般异位组合性质；接受AUD334/335跨位置读写依赖反例与顺序无关充分条件；接受AUD336表索引/四格仅候选；接受AUD337历史尚未闭合、AUD338结合律与历史保持不等同。
- 本轮实际计算：
  1. 依赖标记关系 `r=(D,H,W,F)`：D为当前材料读取依赖，H为所需有效历史差异，W为写入位置，F为D/H到部分赋值的确定性修订；
  2. 顺序反例：U写pos0=2，V读pos0以解pos1冲突；初始[1,0,0,0]下 U后V→[2,2,0,0]，V后U→[2,1,0,0]；独立W写pos3与U可交换；
  3. 对满足 `W_a∩W_b=∅, W_a∩D_b=∅, W_b∩D_a=∅` 的有限代表性D/W掩码在全部81状态上检查 `15,552` 例顺序一致，0反例（有限检查+充分条件讲解，非全类机器证明）；
  4. 历史有效性反例：当前材料同为[0,0,0,0]；无pending历史时规则disabled，有pending pos0旧值1时写pos1=1并消费该历史后状态不同，证明有效历史不是当前材料函数；history作为分析概念，不要求独立存储字段。
- 边界：这些是依赖/历史代数数学结果，不是新整机；D/H/W/F不需专用物理字段；表索引四格/92格仍候选；数据身份/功能身份/生产性贡献需R5B判据；旧F映射/自然形成/递归未证。下一须将依赖-历史-部分赋值三关系合成为有限容量实际候选源码并给同固定配置预注册，经独立D+用户授权实算；不建US2/US3/UB2/CB2、不补UR1/UH1、不改冻结/旧入口/GRANT/旧证据；MAP保持v0.5 DRAFT无节点边变化，S01 IN_PROGRESS、GAP-13/U10 OPEN，9b/10未通过。
