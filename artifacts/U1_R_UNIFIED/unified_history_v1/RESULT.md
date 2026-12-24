# U1-R-UH-1 · 统一历史/条件/材料律候选（零转移预注册）

- 角色：A；输入 AUD-304—308 与“从U1-R及历史资产生长、不建新符号解释器”；**零机器转移、未获独立D准入/用户授权**。
- 源码：`bases/U1-R/src/u1r/unified_history_v1.py` SHA256 `18453890519091b120a0bb852939494f43edd51b70884bd1221eaa6ae125892f`；checkpoint `U1-R-G1-UH1/v1`，入口 `step_uh1`；冻结旧 `u1r.step` 不变。
- 依赖的既有同包候选纯函数：`unified_basis_v1.py`（SHA `6d29d53d…` 材料表组合）、`combination_v1.py`（SHA `6b4306a8…` 潜伏历史保持）；依赖文件哈希写入预注册。
- 预注册：`candidate_prereg.json`；固定5次预算=1+2+2（`S_uh_latent`/`S_uh_table_chain`/`S_uh_rule_chain`），构造脚本仅建种子/检查点与纯只读预检，未调用 `step_uh1`/`advance_uh1`，转移0。

## 1. 候选统一律（单一U1-R状态lineage）

继承标准3×102行状态、冻结prepare/derive/observer/resources，在一个候选转移中统一：
1. `profile='unified'` 全92材料格对齐窗口0..88为普通规则内容；
2. 冻结 `reads∩delta` 激活使用**可消费潜伏历史差异**（材料delta合法保留，accepted关系读取后清除）；非自由/epoch或状态变化槽重置；
3. 同快照材料字段三元异值冲突读取目标对齐四格窗口的普通材料表作为结果（无主机算术/公式选择器）；非材料/非三元/非法表值整条拒绝；
4. 抽象成本 = base+fixed+compare+latent(276)+表组合(4+2|V|)；requested/charged分账；非D04证明。

## 2. 静态预测（零转移）

- `S_uh_latent`（1步，compat/S_latent_filler）：COMMIT，offered0，无材料变化，`latent_retained=[[1,9]]`，cost18136/credit35112——历史差异保留而未消费。
- `S_uh_table_chain`（2步，compat/UB-1链）：step1三关系提交，表字`[1,0,0,0]`将`{0,1}`解为1写A.cell1 `0→1`并C写表cell0 `1→2`，changes另含cell0，cost31489/credit21759；step2表字`[2,1,0,0]`同冲突解为2，A.cell1 `1→2`，cost31489/credit21759；accepted读delta清除`(0,9),(0,10)`，retained=[]。
- `S_uh_rule_chain`（2步，unified/US-1链）：step1 B/C两普通材料写cell0 `2→0`、cell3 `0→1`，cost40688/credit12560；step2内容window0新WRITE规则与B/C共3 accepted，写cell6 `0→2`，cost40697/credit12551；step1清除P0 delta，step2清除`(0,9),(0,12)`，retained=[]。
- 以上仅静态预检，未执行；值均在GRANT内且无负信用。

## 3. 边界与下一步

- UH-1是统一lineage整合原型，不是统一基础物理完成；它组合既有已验证历史/表/材料规则律，未证明所有现象可由单一更基础律推导；固定四格/92格/control scaffold与成本抽象仍是接口边界；不继承旧F完整域、不证自然/递归。
- 本轮无独立D准入/用户授权；不得执行。下一步应独立D审查源码/预注册并决定是否补充固定5次门控执行器及准入；不修补UR1、不建US-2/US-3/UB-2/CB-2、不重跑已结项实验/T8、不改冻结基座/旧入口/GRANT/旧证据。
