# A · U1-R UNIFIED · 原位合并预注册
精确起点：ce921a478503702fdf9d00a2c9883b5e4212813b，Draft PR1 工程分支；冻结 U1/L567/I08 完全不改。R0/R1 源码与既有证据只保留原件及 SHA 链；不删除、不移动、不复制、不过度宣称直接全局等价。目标是现有 U1-R 唯一整机工程入口，不是 G2 或另一台独立候选。

## 原有资产作为代码及实际试验输入
- R0 decoder 和读写足迹→现有 g0a/relations.py 中 derive；保留原 R0 独立原语及其实际见证。
- R1 同快照、同值并集、异值竞争整事务拒绝→现有 g0a/relations.py 中 compose；保留 R1 的有限旧证据及未保全的旧关系反证。
- G0 状态与 INPUT/AGE/GATE、资源和关系物理→g0a 模块，原 src/world.py 精确参考不变。
- G0A 分层及观察非干扰→同一个 g0a/transition.py，观察仍只读。
- G1 动态历史 H 与关系激活→原 g1.World 和原 checkpoint U1-R-G1/v1 格式，统一入口使用这一完整状态；不重复执行 INPUT/AGE/GATE、关系枚举、成本计算。
- 原件：artifacts/U1_R_G0/world.jsonl.gz、artifacts/U1_R_G1/world.jsonl.gz；它们在已提交原仓中，无须重新启动自然动力学。

## 数学、状态转移及实际验收
统一状态 W=(B,H)，B=G0A.World(profile,rows,tick,tape,cursor,credit)，H 为有限上一拍关系前快照。固定物理准备 P(B)=(X,token,active,occupied,input,age,gate,window,all R,base cost)。原 G0A 步进 F0=compose(X,R)；原 G1 步进 F1=compose(X,{r in R: W(r)非空且(read(r)∪epoch)∩delta(H,X)非空})，成本及完整后态保持原算法，H'=X。这里 F0/F1 仍分别作为历史回归入口，真正当前 U1-R 唯一官方入口 u1r.step=F1；两者只调用同一个 P 和同一个 R0/R1 派生关系/合成原语。绝不把 G0/G1 两种运行拼成一条自然历史。

工程夹具：从 G1 归档320条逐拍记录的每组首条 H 与 tick 重建20原段×2profile的真实前边界和后续8个原外部符号；用 G0 和 G1 两份原始账本对照，每拍比较当前新实现的完整事件与原件、完整后态、检查点与逆枚举；4+4 恢复、观察非干扰、非法历史及 EOF 控制，附 SHA256 输出。历史归档先核对 SHA256SUMS。旧真实数据来源只作固定工程切点，非新自然运行；若前边界的历史或输入无法无歧义重建则拒绝而不猜测。

有一项差异即 FAIL，停止接受新权威入口；原引用、冻结基座及原始证据原地保留。不改变 profile、材料窗口、竞争规则、成本及阈值，不加入 UID、HALT 或目标保护。实际验收成功也只批准同法则工程去重，不声称9b/10或完整原始自然开局。独立D待审。

## 实际执行与接续
已完成原位整合的限定回归；见 [RESULT.md](RESULT.md)、[result.json](result.json)、[验收器](../../bases/U1-R/tests/verify_unified.py)。G0/G1 320/320各自全态和事件等同；观察非干扰、复算恢复、历史因果原件保持。独立D待审，统一窗口无LIVE反证未解除，9b/10未通过。后继从现有u1r.step发展D02/P08、D03/M09、D04真实绑定身份与消费闭合，不能另造候选平台或启动新自然历史；旧工程回归是基线。

## 委方单一工程迭代裁决及实际收口
继承 e2de1d6c：当前唯一源码包为 [src/u1r](../../bases/U1-R/src/u1r/__init__.py)。原 g0a/g1 只兼容，R0/R1/G0仅历史参考。冷启动及物理隔离旧源码的真实回归各320拍全状态事件吻合；原640拍和366因果回归结果逐字节复现。见 [收口结果](SINGLE_ENGINE_RESULT.md)、[实际JSON](single_engine_result.json)、[验收器](../../bases/U1-R/tests/verify_single_engine.py)。以后直接在当前包内继承迭代，不建立平行当前候选；仍遵守固定自然实验身份及独立审计要求。下一构造义务不变。

## 当前源码审查及修复
输入d226a16c；现行U1-R完成确定缺陷F01—F10修复，原640回归拍及366因果回归全部原样保持、548输入对照、隔离运行与非法约束负控通过；继承结果见 [REPAIR_REVIEW.md](REPAIR_REVIEW.md)、[repair_result.json](repair_result.json)。Q01—Q12待委方裁决，未改变合法态固定物理或自然运行授权。下一轮优先确认低层关系来源及可信历史界面，然后结合D02/D03/D04推进绑定/消费闭合；不另造机器。

## Q01—Q12 增量执行预注册
起点 c625b73d0511a7f5a5a68765ae66cc65cf7e4bc5。继续同一源码；固定 40 个 G1 归档工程切点，320 拍，不启动自然开局。约束：旧合法逐拍事件和状态必须保持；公开伪关系及不可能 epoch 必须拒绝；紧凑接续以外部给定开局摘要、物理身份、词带身份和确认头为锚，逐拍重演等于确认头才能认证；缺失、篡改、重排、错误身份必须拒绝。观察新字段仅作外部证据，不反写物理；预算拒绝区分所需和实耗，不提高信用。D04 材料绑定若缺完整闭包或不能同时保持既有生产，不接入当前固定物理。未通过自然准入的能力不计科学增量。
绑定有限试验：仅替换实际 derive 的 D04 双端口 READ/WRITE/指针操作数（保留现有 G1 历史激活、组合、LOAD/ALLOC/SEAL/HALT；无PC，不模拟BRANCH/JUMP）。比较相同 40×8 切点，旧首次填充的 (tick,slot,epoch,address,value) 必须全部保持；新增填充和LIVE仅为筛选，不能作为自然共同生产证书。任一旧签名丢失则拒绝此直接替换，保持现行物理不变。代码只在工程验收器内临时替换 derive。

## Q01—Q12 实际裁决
见 [CLOSURE_RESULT.md](CLOSURE_RESULT.md)、[closure_result.json](closure_result.json)、[closure_regression.json](closure_regression.json)。Q01接口及Q08有限工程修复；Q11保留历史参考决策。Q02/Q03/Q05/Q07/Q09/Q10/Q12有限补齐；Q04/Q06直接双端口移植被真实旧生产反证拒绝。后继在原u1r工程解决实际完整消费闭包、微动作费用与D05独立确认，不启动自然历史或把归档工程切点拼接为自然历史。


## 委方目录清理
当前旧 R0/R1/G0/G0A/G1 源码与兼容入口删除；历史源码从固定 38577b24 回查，原计算数据及历史清单保留。当前所有测试直接使用 u1r，历史基础投影仅供共享内核回归；见 [CLEANUP.md](CLEANUP.md) 和 [cleanup_regression.json](cleanup_regression.json)。不改变后继科研构造目标及自然授权。

## 清理后源码边界复审
继承714baf1c，A01—A08确定缺陷修复，54项新边界验收及原640拍/366干预/548输入对照/320紧凑接续保持，观察宿主基准5.36倍；新v2身份与原件不同，旧链仍按历史固定提交复算。见 [BOUNDARY_AUDIT.md](BOUNDARY_AUDIT.md) 及 [audit_boundary.json](audit_boundary.json)，B01—B09为审查保留缺口，非新自然运行授权。
