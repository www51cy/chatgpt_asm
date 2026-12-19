# NL54-R6 生产周期有效加工组织：已有证据分析
角色 C；输入 HEAD 14b62ecc1a80e581352b1b815e51475b8e9015ea。依据 CURRENT 第7节及 artifacts/NL54R5B/HANDOFF.md；R6 独立 HANDOFF 尚不存在（404），沿经理明确指定的 R5B 结项入口继承，不自行创建。Draft PR #1 未合并。仅做既有材料分析，不运行新后缀或反事实，不改物理。

## 1. 继承及执行身份
实际读取 README、CHARTER、AGENTS、CURRENT、R5B HANDOFF、正式 RUN/effects/results、D AUDIT、R/R3/R4 报告、R5B 真实执行入口及归档依赖源码。R5B 已结项；C 旧报告首拍 historical 转录错误已由 D 纠正、Codex widened 原生九臂验证，撤销旧表，不再沿 28/35 做实验。真实 Probe 显式 input_law=widened，BootstrapPool._LAWS 选 asm_core.state:candidate_step，非 _bootstrap.state。冻结身份和 17 类 MRO 继承自 artifacts/NL54R5B/result.json；本轮不运行机器、不重算基座全部哈希。

## 2. 生产周期与实际端口（源码限定定义）
周期以具体父子事务 (parent, child, alloc ordinal) 标识，而非全局出生间隔；父出生是可选上游边界，首次成功 ALLOC 建立 pending child，最后成功 SEAL/BIRTH 是完成边界，TTL/reclaim/失败另记；同父可多事务，不假设串行。满填时钟与封存时钟分开。成功加工记录包括事件身份(tick,phase,ordinal,uid)、真实输入、输出端口、接受条件及实际效果；同值写入是提交而非改值，未通过守卫的尝试不算成功传递。关系图的边须有原生记录或源码条件，条件边不是自然活性证书。

|端口|真实依赖及成功判定|证据|
|---|---|---|
|内容/输入|实际 step_fn 对 live 节点48格更新，输出进入全48格哈希|bootstrap.py、_bootstrap/pool.py、distributed_gate.py|
|资源|状态更新后 TTL 删除；ALLOC 需容量且生成实际 pending UID；persistent ALLOC 可能复用不产生新节点|fairpool.py、pool.py、combined_trial.py|
|门/保护|哈希触发、目标、值、租约 veto、实际提交、改值分别记；validated 只在当前 pending child 匹配且未满填时可激活保护|distributed_gate.py、validated_copy_leases.py、cyclic_construction.py|
|控制|真实程序字取指/归一化、PC/ptr/reg、直接 mem[0:5] 解码、相对分支及复活；soft failure 与正常推进区分|local_flow.py、dataflow_leases.py、mutation_revival.py、completion_entry.py|
|数据|READ/LOAD 返回与 reg_source；消费者为分支或成功 WRITE 等；覆盖读取源不是消费；trace.reg 是读前值|pool.py、verify_transfer.py、DriftProbe|
|写入|实际目标存在且合法；pending 填孔与覆盖分离；程序 provenance 不覆盖全部内容写，copy_checks 也不是成功复制计数|pool.py、DriftProbe.copy_writes|
|关系生成|TraceCombined 从 provenance 生成检查，actual_read 且跨节点才加入 validated；active_key 和 fetch 才形成有效租约|verify_transfer.py、validated_copy_leases.py|
|封存|实际 BIRTH 与父子、完整92格；同时核对外层真实 SEAL 守卫和满填，不能把 opcode 出现当出生|pool.py 及真实 MRO；额外守卫仍需核对|
|后继表达|子节点独立执行并实际接受、输出、参与后续生产；出生材料和代码解码不是表达|R3/R4/R5B 反事实证据|

限定依赖图（源码条件）：输入→状态律→内容→哈希门→程序/内容；TTL→可用资源→ALLOC→pending；程序/控制/内容→READ/LOAD→reg/source→成功 WRITE→子代填充；程序 provenance→copy_checks→validated→active_key→leases→后续门写准入→程序；满填→保护释放，程序/复活/资源/满填→SEAL→BIRTH→下一周期。各边存在不等于在某条自然轨迹均激活；不是闭合投影或穷尽依赖图。

## 3. 新增实际账本计算（非动力学）
通过连接器读取固定 HEAD 的完整 artifacts/NL54R5B/consumed_history_ticks.csv，实际以 JS 分行、逐行比较计数、检查时间连续性；另读取正式 results.json 自然臂，计算出生内存分区与原始指令解码。结果：
- 11432 行，608681..620112 连续；全部 native_checks-trim_checks=138，validated_count=lease_count=32。
- 新检查增量为44次，每次+1；时间 t=619853+6k，k=0..43，末次620111；其余拍无增量。开始前零新增，末尾 native=182、trim=44。
- 正式 RUN 报告首次子代分配608898。父出生608680→分配218拍，分配→出生620112相差11214拍，分配→首次新增检查10955拍，末次检查距出生1拍。这是三种时间结构，非满填时刻证据。
- UID42 出生内容=0 后47个2，程序44个2；按冻结 ISA 原始解码11条均(op8,arg8)，相对 JUMP 语义为 PC=(PC+9)%11（条件：取指时字未变、正常执行）。这不是 UID42 实际执行轨迹；未来门写及复活可以改变它。
- 切点 UID39/41 live、40 pending；39.child=41 已live，41.child=-1；32 validated 键中无(41,42)，无活节点满足当时 active_key 的必要条件。旧报告的长程 new_validated=[] 与逐拍计数一致；源码只 add validated。因此没有新(41,42) validated 关系形成的证据；若某检查确为41→42，则不能具有触发该 add 的实际同址 READ 条件。不能从44条检查推断44次成功复制、全部由41发出、租约地址集合不变或没有其他功能。后续实际写入的地址/值/来源/满填需原始 ledger。
- R5B 已审计三次 READ 的消费者：608853、608895 WRITE 无子软失败，608855 TEST/LOAD 覆盖。三者不能列为成功生产数据端口；材料00与自然这三次读取相同但生产不同。故按出生值或读次数寻找组织不可靠。

可复算的本轮账本统计（Node.js，输入为上述仓库原始CSV及 results.json；实际运行等价 JS 逻辑，未进行机器重放）：
```js
const rows=csv.trim().split(/\r?\n/).slice(1).map(s=>s.split(","));
const changes=rows.flatMap((x,i)=>!i||x.slice(2).join()!=rows[i-1].slice(2).join()?[[+x[0],...x.slice(2).map(Number)]]:[]);
console.assert(rows.length===11432);
console.assert(rows.every((x,i)=>+x[0]===608681+i && +x[2]-+x[3]===138 && +x[4]===32 && +x[5]===32));
console.assert(changes.length===45 && changes.slice(1).every((x,i)=>x[0]===619853+6*i && x[2]===i+1));
const m=JSON.parse(results).arms.find(x=>x.arm==="material20").births[0][5];
console.assert(m.length===92);
const decoded=Array.from({length:11},(_,i)=>{const x=m.slice(48+4*i,52+4*i);return [i,3*x[0]+x[1],3*x[2]+x[3]]});
```

## 4. 连续自然周期候选筛查
读取 NL52/53/71 真实实验源码与 R/R3/R4 已有报告，区分历史源码的断言/报告与本轮原始记录。
NL52：39→41(608680)→42(620112)，已经有材料总效应，三个指定READ端口无生产性消费；上述周期结构并未显示独立旧新贡献。按经理结项，不重新开放28/35。
NL53：同一 NL52 前缀至620112，然后既有固定续带“乙”“二”；42→43(636499)→44(647382)→45(654439)。历史脚本断言 P13 content/program/all 恢复均无后继，P14/P15 content 恢复改变路径，链接5/1/0；这些是历史脚本断言，非本轮重新验证的消融账本。R 独立复算报告显示 NL53 六条实际直接链接源出生值连续保持0/6；不能把链接当跨周期旧角色保持。
NL71：58→59(816048)，59→60(829810)、59→61(835728)，60→62(859532)；后两支不可误排成60→61→62。R3 36次数据返回对照改变前两个子代地址90而不改出生，第三次出生及终态投影一致；R4 出生90改值在首次记录取指前共同覆盖，限定功能继承阴性。R4 真实新边 UID60 READ90 at859454→WRITE UID62[90] at859458→BIRTH859532，后READ诊断改变出生地址1/90但保留出生；是数据到子程序因果边，并非旧角色继续有效或正生产收益的证书。现无独立旧角色与新角色共同贡献依据。

**本轮可准入候选数量：0（未识别，非不存在证明）。** 不选择新的局部地址，不把旧材料因果总效应和晚期写入拼为共同生产。若 A 批准进一步仅做既有归档解包分析，优先完成一个已存在且证据最齐的 NL52 41→42 事务图（不是重开28/35），核实44条检查的 writer/recipient/actual_read、真实成功写入、reg_source、门写、full_snapshots 与 BIRTH 前的完整覆盖，以及前后继的角色对应；没有可区分旧新贡献即停止。不得以该图自动批准后续计算。

## 5. 证据缺口与下一角色
固定 HEAD 递归 Git tree 查询未发现 NL52/53/71 原始逐项 products/seals/reads CSV（脚本及报告存在；可能在历史本地包/嵌套归档中，不能判不存在）。R5B material20.tar.zst 确实可用连接器读取 base64；但本轮未建立至解压环境的二进制传递，未解包其 phases.csv/ledger.csv，故没有逐行分析六阶段全量记录。没有新动力学、反事实或独立机器复算，也未完成全量周期图。下一角色 A 可据此裁决是否由 Codex 仅离线读取既有归档（不运行机器），再交 C 解释；B 尚无独立具体数学缺口，不另派抽象研究。C 未改 CURRENT/HANDOFF、不升级科学阶段。状态：限定源码及已有可读账本研究完成，R6 整体部分完成/证据可访问性阻塞。
