# U1-R 当前实施物理（工程候选，不冻结）

**当前统一工程说明：** 以下在G0继承物理上补入现行G1历史动力学，非并行机器权威。现行唯一实现为 [src/u1r](src/u1r/__init__.py)，继承原G1有效历史。历史原件可在固定提交 e2de1d6c 回查；当前整合及实证见 [单一整机验收](../../artifacts/U1_R_UNIFIED/SINGLE_ENGINE_RESULT.md)。

历史G0参考原件：[固定提交的原 world.py](https://github.com/www51cy/chatgpt_asm/blob/38577b24f293277aa5e8b9b217251dde58411b5c/bases/U1-R/src/world.py)。当前物理权威：[src/u1r/physics.py](src/u1r/physics.py)、[transition.py](src/u1r/transition.py)、[relations.py](src/u1r/relations.py)。完整状态 W=(B,H)：B由三个有限槽、时钟、固定输入带/游标、固定profile、剩余工程信用组成；H保存上一拍关系前快照的全部三个槽。每个槽92材料格及10控制/身份/生命周期字段；当前与历史合计552材料位置、612槽字段，不等于552可独立写入的当前材料格。每槽有epoch、FREE/PENDING/LIVE/STOPPED、p0/p1、r0/r1、父子代际句柄、fault、92格材料、born_tick。HOLE=3不是第三种材料之外的可执行第四值。合法态要求FREE规范、LIVE/STOPPED无HOLE、PENDING具互指有效所有者；时钟、句柄、地址及值有界。

固定一拍：冻结active/occupied快照 → 宽字符INPUT → AGE释放 → SHA GATE → 材料关系推导 → 历史差分激活及信用守卫 → 同快照组合与Q约束 → 提交时钟/游标，H更新为本拍关系前快照X。输入解释固定D04 1283条微操作，固定blob 5776cf95941466cc0756a1f049eb2acc02afcfea；保留实际48格内容输入、SHA-256门写、程序区实际变化恢复执行、40000拍TTL以及到期父体与其pending子体联合释放。正常缺输入ABSENT与有限带结束EOF分离；EOF不执行新拍。GATE输入仍仅48格。已出生子体不随父体释放。

两固定profile：compat扫描48..91的11个对齐四格字；unified扫描0..91的23字；每个拍初active且当前LIVE的槽按同一快照推导，均无PC，非固定关系图。保留共同p0/r0和代际槽边界作为当前继承脚手架；p1/r1为当前固定schema保留字段，现行关系不以其为显式供值或寻址操作数，但整行分配/释放的旧值足迹可能参与历史激活，不宣称统一全物理已经成立。BRANCH/JUMP未实现，不假装为原操作。ALLOC按有限可用槽，SEAL必须完整待生材料，HALT继承历史停止/释放功能；不指定目标UID或词保护。

每拍抽象信用上界53248；工程计费为2048+32C+6144|active|+512|occupied|+2048|active|（非ABSENT项）+256C×窗口数，超额拒绝。不是D04微程序逐指令成本等价或资源守恒完整证明；不据此授权自然计算。

现行历史固定费用612，差分比较按1+读足迹长度累计；仅非空写且关系读足迹（含来源epoch，当前含补齐的写入旧值）与H→X的差分相交才参加组合。若总信用不足，保留X并提交H=X，记录CREDIT_REJECT，未消费比较额度与所需额度分账；信用拒绝分支的完整物理成本仍OPEN（不改变现有抽象法则）。观察 released 仅关系阶段释放，AGE另列 age_releases。


## 现行SHA48算术精化
实际GATE直接执行D04既有[SHA48微程序](../../design/D04_SHA48_MICROPROGRAM.json)，3889条字级算术与三个余数，固定原Blob a3bce08e。原门映射、时序和抽象信用保持；实际算术操作计量与预留余量分离，不将未细化控制尾部视为已证成本。见[本轮实算裁决](../../artifacts/U1_R_UNIFIED/REMAINING_RESULT.md)。
