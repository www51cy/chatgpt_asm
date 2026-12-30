# D · UH-2 origin200 v20 运行后独立远端审计

- 日期：2026-12-30；角色：D；受审 main：`2c1e601a4c9cf53e3d364797776d8edd06dd3c17`；生产 ref `run/uh2-origin200-uh2-origin200-20261228-03` 精确 tip：`430d3dad4ca6251c861843ed886789826e62d8ec`。本窗口不同于 d282；无该宿主私有本地文件系统访问。
- 裁决：**LIMITED_PASS_READBACK_AND_BOUNDED_SEMANTIC_RECOMPUTE；NEGATIVE_NATIVE_PRODUCTION_CONTINUITY**。工程运行完成的远端证据有限独立接受；不是所有 68,488 次独立逐拍复算通过。科学上固定原根此次没有形成可持续出生谱系。GAP13/U10/Φ、9b/10仍OPEN。
- 只读远端并在本窗口隔离目录下载、复算既有事件；无新原生机器转移、无claim、无重跑、无新授权；不变更冻结物理或CURRENT/HANDOFF。

## 1. 本轮实际独立核验

1. GitHub API实际读回 main、生产ref、生产tip 的 data tree：STATE.json 与按序 536 段目录。最终 STATE.json 为 PUBLISHED, seq=536, count=68488，run_id/root/head/manifest/staged_commit 对上结果和D/U。末段 PUBLISHED 的父提交为 f746f564... STAGED；251段 PUBLISHED 5b4d0ca8... 的父提交为7d558e0a... STAGED，后者父为6df43853...；GitHub compare确认恢复锚至最终tip ahead=570, behind=0（285段×2），不是全链逐对象认证。
2. main 最终结果/本地审计/冷副本审计/恢复journal 4项 SHA256SUMS 逐字节通过；D/U/报告/runner SHA与声明精确一致，D/U共有字段相同；受审524c2b5d...至2c1e601a...新增4提交，仅报告、授权、测试/证据、CURRENT/HANDOFF更新，无runner或物理变化。v18 review 650ebd5d... 至终点13提交，未变更 bases/U1-R。实际下载并重算20项 FROZEN+ENGINEERING_LOCKS 20/20通过。
3. 直接从生产tip下载1/250/251/252/313/535/536七个manifest与71个传输对象，恢复71份原始文件821111字节；核对chunk SHA256、解压/原格式字节、manifest长度/SHA、CLOSE单元压缩及raw SHA；七份CLOSE真实下载。536终段完整33/33文件（8拍×4+1 CLOSE）；250→251→252与535→536实际CLOSE及前后checkpoint链连续。首根原始gzip SHA与解压根 SHA正确，终点checkpoint SHA e8238c7b...；独立恢复模型tick=cursor=68488。
4. 对既有1、32129、40000、40001、40002、68481..68488共13次真实转移，调用冻结观察器 verify_event 重新推导全部47字段；611/611精确一致，并校验 attempt.before、verified.event/checkpoint/world digest、前后checkpoint字节。运行两种PYTHONHASHSEED=1/222结果逐字节一致；以profile guard阻止 u1r 原生step/advance/evolve入口，native_calls=[]。不创建新机器历史。
5. 终局声明中68488×47=3218936是固定schema字段数；不是本窗口逐字段实算数量。536份宿主原始receipt和两个宿主完整目录未独立读取，整段271k+文件没有全量重取；A报告的2份fast审计附件虽逐字节相等且哈希正确，但其独立完整审计及每个中间事件仍需宿主原件核验。v20 fast 明确为NONREPLAY，不可冒称完整语义复算。D/U归档绑定通过，委方原始对话、宿主claim字节和独占执行的外部事实不由Git文件独立认证；接受合作式单宿主限定范围，不追加授权。

## 2. 新科学反证（生产分支原件＋冻结语义）

| 边界tick | 创始槽0 | 子槽1 | 槽2 |
|---:|---|---|---|
| 0 | epoch1 S=2 92/92 | 空 | 空 |
| 1 | epoch1 S=3 92/92 | epoch1 S=1 0/92 | 空 |
| 32128/32129 | S=3 | S=1 53/92 | 空 |
| 39999/40000 | S=3 | S=1 60/92 | 空 |
| 40001 | 空 | 空 | 空 |
| 68488 | 空 | 空 | 空 |

首步事件独立复算得 handle513 的真实 ALLOC 形成 handle515，并产生HALT。第40001次转移（事件tick=40000）独立重构 AGE release [513,515]，没有提交关系/出生。终点三槽合法free行，epoch向量为(1,1,0)。子体在到期前仍待出生，60/92，内容37/48、程序23/44；缺格（0基址）7,9,10,11,12,18,21,24,25,28,29,49,58,59,60,65,67,68,73,74,76,77,79,81,82,83,85,87,88,89,90,91。

依据冻结 state/relations/physics/unified_history_v2，epoch只在ALLOC加1，AGE/HALT释放保留epoch；S=1只由对free槽ALLOC写入，SEAL使S=1→2，不能在相同epoch回到1。非材料竞争不产生新的状态值。因此在该合法固定物理轨迹、可信根/边界锚条件下，根到40000的epoch变化只有一次ALLOC；其唯一子体仍S=1，排除已经出生后又以同epoch变回待生产的解释。从40001全空开始，ACTIVE/OCC为空，输入只加工ACTIVE，AGE/GATE/derive无施事者，无ALLOC来源；三槽为空对后续合法输入保持吸收（游标/tick可继续增加）。故剩余28487次（41.59%）仅属于空机器输入消耗/记账，不是连续自然组织。终段8次也实测无offered/accepted/input_changes/gate。该判断不是任意初态/输入的UH2不可能定理；也不是单凭空终点断言历史无出生，而是结合唯一epoch、仍pending与实际释放事件、固定律的条件结论。

## 3. 后继科学义务

- 长程工程执行通道结项（本轮独立验收有限）；不重复相同自然运行或用耗尽输入=演化成功。
- 接续已有原件，对1..40001做全量生命周期/真实GET→WRITE→首填/门写/复活/冲突/信用/缺格时序分析。特别把32缺格按地址和实际写入使能、规则形成与消费、父体长期停驻和AGE前可用机会分账，区分供值、寻址、表达、竞争、生命期的实际限制。机器自身的60格生产是保留研究资产，未出生是反证。不得凭此直接加格、延TTL、预置目标保护或改冻结物理；A依据原件约束后再裁决构造及回归。不重复68488预算；无新自然运行授权。
- 未独立全量核验的原件需由指定宿主提供/进行后验只读审计；可直接消费本次归档，不重启机器。科学判断有新证据可订正。

## 4. 可复算程序和证据

同目录 `d_v20_postrun_sample_verify.py`、`d_v20_postrun_sample_result.json`。程序输入一个隔离目录，其 repo相对路径存储上述锁文件、D/U/run JSON/SHA256SUMS及runner等；data来自精确生产tip。下载manifest：段1、250、251、252、313、535、536；由manifest按文件名取得chunks的原始Git对象，保存到`data/segment_NNNNN/objects/<hash>`。段1=identity、root boundary、CLOSE及step1四件；250=CLOSE/boundary32000；251=CLOSE/boundary32128/attempt,event,verified32128；252=CLOSE/step32129四件；313=CLOSE/39999..40002四件；535=CLOSE/boundary68480；536全件。另取data/STATE.json。运行 `PYTHONHASHSEED=1 python -B d_v20_postrun_sample_verify.py <isolated input dir>`；seed222复核一致。程序SHA256 081b26db41d311a8449f66baea8847591ab46a49ed066b293e79fb02c0aa221c；结果SHA256 b74dfe92a4349b76cbe4ee7d66b798c65ce3723d5c8d2fdf702713ddf79ca2ca。输入原件不重复入库；生产tip已锚定。
