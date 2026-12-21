# G0 整机实际结构

- R0/relations.py 与 R1/relations.py 按历史版本保留。
- src/world.py 是独立可计算G0候选：状态与Q、固定输入解释器、AGE/GATE、关系推导、竞争组合、advance、checkpoint/restore。
- tests/verify_world.py 从 R0锁定原始段取实际完整前像；分别做原生路径槽投影和固定20×8×2拍整机，与原输入符号和逆枚举/分段恢复对照。
- tests/verify_age_boundary.py 追加两个预注册真实AGE释放边界；不更改原试验样本。
- evidence/README.md 指向唯一实验归档，不复制历史账本。
- 全仓唯一科学进度入口为 [CURRENT](../../CURRENT.md)，不制造第二个CURRENT。

G0检查点序列化profile、全部槽字段、tick、输入带/游标、credit，恢复验证schema、SHA与Q；摘要是内容完整性检测而非来源签名。每拍机器账本保存pre_rel、实际读写、冲突、变化、产出及完整终态。旧I08的PC、存储历史/计数器并未作为G0状态继承，不能等同真实I08全面恢复。固定槽组织仍在，未完成跨槽任意材料表达或自然组织边界重构。
