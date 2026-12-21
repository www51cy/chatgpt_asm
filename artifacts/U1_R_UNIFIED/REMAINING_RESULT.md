# A · U1-R B01—B09 继承性执行与实算裁决

输入 5569b4990837a160dbcb2346a352c7d9f0c59832。唯一公开物理入口仍为 u1r.step，冻结U1/L567/I08保持；无自然开局新计算、独立D仍待审。预注册见现有HANDOFF，使用D04既有ROM及D05现有协议，不建立并行机器。

|编号|裁决|实际增量及边界|
|---|---|---|
|B01|PARTIAL|同一derive记录实际用于决策/供值的get、仅补齐写入旧值的读取、实际active/occupied和时间检查，含空写/拒绝。320归档工程拍6450实际窗口尝试，16350消费读字段、3079旧值专用字段、6629上下文守卫读取；原提供关系读写逐条闭合。实际形成/消费完整因果及所有物理阶段微读端尚未全闭合，现有H不含完整上一拍上下文。|
|B02|NEGATIVE|两轮固定40×8实算：只按真实get激活保留19/19旧首填但统一LIVE仍0（全profile LIVE10→10）；仅真实变化写参与竞争时，19→19、丢失2原签名/新增2，统一LIVE仍0。两案均不替换现行激活或组合；已有D04直接双端口反证保留。|
|B03|PARTIAL/MATERIALIZED|真实GATE使用已有D04 SHA48算术ROM（源Blob a3bce08ebba43032018ed4b8e6aaf4c294d349bc），不再调用宿主SHA计算门映射；612三态前像与独立字节SHA及三个余数全等，含E5 tick106 [0,76,1]。归档320拍实际执行1470042 SHA算术操作、484974 INPUT ROM操作；prepare实际核验算术实耗不超原每槽6144/2048预留，并分离未精化控制尾。原信用53248、原抽象工作额度不变。D04所有控制、组合、拒绝及物理scratch位级落地仍缺。|
|B04|PARTIAL/MATERIALIZED|同一continuity外部新增本地journal：绑定独立给定根、固定实现、独立SQLite authority文件身份/路径/协议版本，实际单调U/A事务CAS、每单位确认前真实独立重演、固定段gzip/manifest、确认后认证回收、重开恢复及最多一个未确认尾。40×8实际320单位确认、80段归档/重复回收、40仅归档恢复；5个真实os._exit发布/确认/回收切点重开通过。40未确认回收拒绝及错CAS/位置/配置档、伪收据、writer回滚、坏段、缺authority等实际拒绝。仍是同宿主可信单写者原型，非异地独立确认部署、失电耐久证明或完整D05原unit事件/版本消费证书。恢复仍从可信根重演，不承诺高速长程恢复。|
|B05|PARTIAL/STRUCTURAL|结构Q合法后继见下述归纳论证；5537实际有限AGE所有权投影、240真实pending/TTL后继及逆枚举、epoch单调与H'=X通过。结构合法不等于自然历史可达性，不擅禁循环组织；未证明自然根合法性/全可达域。|
|B06|PARTIAL/MATERIALIZED|现行v1历史字节不变。iter_generate逐条产出未确认收据、事件和实际后态；Journal定长段、源/段恢复逐条消费。68488符号长带、2048无活动体合成工程步，流式与旧collector终态/头全部一致；tracemalloc峰值1099080对7538060字节，约85.4%降低（不含预分配词带、非RSS/物理储存）。旧collector保持兼容。完整自然长程、可信中间态加速及外部数据资源政策未验收。|
|B07|PARTIAL|列出物理转移源（含两个ROM）、观察、收据、入口、journal各自源身份，journal持久绑定单独协议SHA；原v2完整工程身份保守继续使用，新旧收据不得直接重签或跨版本确认。跨实现语义等同迁移仍需证据与协议。|
|B08|DECIDED|保持G0/G1历史schema作为编码标签（不是旧机器）；不破坏旧checkpoint/事件字节，旧局部反证仅在测试入口重演。现行唯一机器，journal只是外部协调器。|
|B09|PARTIAL|保留旧640拍、366干预、548输入、隔离320、480合成、54边界；新增上述612 SHA、5537 AGE、240后继、5真实退出、2048流式；12个实际准备集在降低**测试专用**GRANT时触发CREDIT_REJECT，证明拒绝路径效果，不能证明固定53248下可达。原BRANCH/JUMP替代、完整资源及自然活性仍OPEN。|

## 结构Q归纳（固定现行代码，非自然可达性）

设合法完整边界(b,H)，t<2^64−1且存在许可词。INPUT只将48格三态材料映射为三态，不改占位/所有权。AGE逐原occupied处理：释放FREE规范记录且保留epoch；释放合法owner时，其唯一互指PENDING由legal的所有权条件保证能够一并释放；单独PENDING释放只留下合法失效引用；其他live引用允许失效且epoch不回绕。故AGE保持Q。GATE只改合法驻留的一格三态及STOPPED→LIVE、FAULT清除，不改变所有权，X仍合法。组合采用显式legal(result,t)守卫；未经合法提交或信用拒绝时保留X。所有关系中只有ALLOC对原FREE且非MAX_EPOCH槽写E+1，任何HALT释放保留E；同快照原子组合不可能累加两次E+1。因而E后态−E(X)∈{0,1}；H'=X，合法时间上界t+1，游标和信用由后继构造校验。对已合法根的每次成功提交保持结构Q（前提为现行固定律及ROM有效执行、无宿主故障）；不是证明任意合法根能从自然创始体到达，也不是完整微程序细化证明。

## 复算及交付

- `python -I bases/U1-R/tests/verify_remaining.py --raw /tmp/remaining_world.jsonl.gz` → remaining_result.json、remaining_world.jsonl.gz。
- `python -I bases/U1-R/tests/verify_effective_trial.py --raw /tmp/effective_world.jsonl.gz` → remaining_effective.json、remaining_effective_world.jsonl.gz（第二未接受竞争构造）。
- `python -I bases/U1-R/tests/verify_q_stream.py` → remaining_q_stream.json（宿主内存值可能变化）。
- `python -I bases/U1-R/tests/verify_repair.py`、`verify_boundary_audit.py`、`verify_closure.py` → remaining_regression.json、remaining_boundary.json、remaining_prior_closure.json；原归档回归JSON逐字节一致，前轮closure除新实施身份外一致。
- 源与证据清单 REMAINING_SHA256SUMS。旧v2实施身份仍从各自固定提交回查；当前ID不冒充旧链。
- 两条B02未接受的构造保留为有限研究输入；不以新增寄存器、强制保护或调TTL代替实际组织。后继重点为确实能形成持续生产的材料绑定、关系形成/失活和实际消费，继续完整D04非算术微动作及D05外部权威、原事件与可信中间态。9a有界、9b/10未通过；无自然运行授权。
