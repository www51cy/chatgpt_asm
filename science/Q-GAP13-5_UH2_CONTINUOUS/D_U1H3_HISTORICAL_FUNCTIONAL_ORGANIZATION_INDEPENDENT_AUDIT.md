# D · U1H3 独立科学审计（2027-01-01）

裁决：**LIMITED_ACCEPTANCE_U1H3_FIXED_HISTORY_PROGRAM_CONSTRUCTION_AND_PRODUCTIVE_WRITE_REUSE_STRONG_L4_UNPROVEN**。

审计对象 main 9904b33b27b60f0ea2cb76d2c790cf53c869ecc4，上一 D dc5a20d7e3cf132d5d70725b1df2ebfc85b71304；增量 3 commit/11 paths（A 开启 d083cfee、绑定 2578831、B/C/Codex 9904b33）。路径仅 CURRENT/HANDOFF/PROJECT_MAP/requirements、A 决策和 U1H3 六交付；未改冻结基座、旧证据、执行器。任务为零原生历史取证，不是运行许可。D 本轮只读旧原件与提供的 checker，不导入机器，不新增拍/预算/claim/READY，不发新任务。

## 1. 原件与独立复算

从精确 subject ref 取回 21 个不同文件（15 pins 与六交付无重合）。每个 Git blob hash 匹配；15/15 SHA256 pins 一致，run200 五压缩原件解压与 status 共 6/6 SHA256 匹配原 manifest。B/C checker 重跑与 8dcd10d5fa4ce7b9c5605b322de08a3daa3f547e0c53ce31cf5962bf87dcda0c 逐字节一致，test U1H3_TESTS_PASS。D 独立脚本不调用 B/C checker，逐行对齐 68488 个拍末状态 0..68487、136976 行严格交替 attempt/done 及 tick、34877 trace、15 ALLOC/14 BIRTH、0 alternate branch。14/14 已出生体全空 ALLOC，44/44 程序格由父体独占写入，末写逐格等于 BIRTH 与出生状态。独立对 1003 条出生前 program provenance 所有记录，逐条匹配真实 (tick,writer,pc,op2,arg0,ptr,reg,child) trace、接收者前拍 old/后拍 new：各 1003/1003。302/1003 条 source_value 不等于父同址拍前/拍末值（同值不等于同版本；异值不等于新功能）。仅指程序格写入记录，不是1290首填或全局生产次数。无原生重演，也不等于全转换合法性/完整未来状态或因果反事实证明。

## 2. 两条实例的纠偏

- **UID7**：22674 空 ALLOC，46 次程序 WRITE，44 格覆盖，23055 BIRTH，23056 执行 pc0 READ (1,1)，1152 postbirth trace，24230 生 UID8；父6 postbirth 445 trace、7 次 gate 程序改变。与出生前父程序比较 pc0/8/9 不同、8/11 相同。关键纠正：pc0 四次最终写 (22724@48=0、22784@51=1、22820@50=0、22836@49=1) **均等于当次父体同址的前/后值**；父在23054的 HALT 与这些写时的同址 READ 材料并非同一版本。46写中仅1次异于同时父同址。故不能把 birth-minus-one HALT→child READ 称为产物计算创造的新 READ；这是历史复制后保留早期程序字、父材料后变，后代执行事实成立。
- **UID9**：24992 空 ALLOC，46 次程序 WRITE（其中16次异于父同址前/后值），44格覆盖，25793 BIRTH。25579 父8 ptr90/reg2/mem90=2、mem49=1；25580 READ90（reg已为2，实际读取不是新值生成）；25581 WRITE child90=2，随后 ptr49；25582 WRITE child49=2（old None，与父同址1不同），child pc0=[0,2,2,0]；25591 cell50 2→1，出生 pc0=[0,2,1,0]；25794 实际 trace op2,arg1（raw op2,arg3，候选归一化）并自写 content[0] 2→0，selfwrites 原件一致。3258 postbirth trace、后代 UID10/11。接受**异址产品传递形成新的子体程序组织并真实消费，产生局部状态变化**，不把 READ 现成2称为创造新值，不把有效 selfwrite 称为机器新发明原语，不把后代出生当然归因于 pc0。父8 postbirth 802 trace、13次 gate 程序改写，不能凭活着继续执行证明原有效功能不丢失。
- **真正可验收的有限生产性复用补证**：用相邻拍末程序字前/后均等于出生 shared word、排除同tick该 actor 已记录 program gate change 的保守 trace 代理，UID6/7 都实际执行5个 shared pc 2,3,5,6,7 的相同有效(op,arg)；UID8/9 仅共有pc1/op0,arg6（49/62条代理记录）。更直接地，UID6→7 的 pc5 与 UID7→8 的 pc5，均为同一出生/继承字 [0,2,0,2] 的有效 WRITE(2,0)，各45条真实程序产物写、各覆盖44格，前后拍该pc字及 trace 都吻合；例如 22860 6写7@57=2、24037 7写8@70=0。两次子体出生。接受同一历史内**具体 WRITE 生产原语的跨代实际再使用**，而非仅共享pc或父存活。注意父6 出生7之后 provenance/selfwrite均0，父8 出生9之后 provenance0、content selfwrite47；父继续执行不证明原有生产功能此时仍有效。拍末相等不能认证拍内所有版本/唯一供值；没有完整因果对照，不证明整个功能组织保持/新旧机制共同生产或递归机制积累。

## 3. 数学与证据边界

拒绝把 N1–N6 提升为功能继承充分定理。N1全空、44/44、唯一父写者是该出生夹具的取证形式，不是所有合法部分改写、多来源重组的必要条件；N2覆盖空位甚至同址复制仍可能成立，不意味着新有效贡献；N3/4 可支持材料被实际执行及局部状态后果，不能排除语义等价、环境/资格变化或既有原语；N5 的析取把共享字、父继续trace与功能保持混为一谈，逻辑不足。精确功能需要明确旧生产目标、消费者、真实产物/版本、后果及合格对照，既不要求全字节永久恒定，也不要求另一主体消费。M/N/C 可作为分账记号，不能在未证状态闭包/实际独立生产、保持/失效判据时当成充分数学。保留 N1–N6 为本样本的材料构造和局部执行筛查，修订 OFR 为上述有限 WRITE 生产复用，强 L4 未证。

## 4. 全局科研位置

原 §200 RESULT200.md 已明确固定候选兼容阳性、alternate branch 消费0、68488 节点拍末与已有对照相等、新候选能力无增量；既有 D09 I08 science_inheritance/RESULT.md 已记录14出生、1290首填（1288属于已出生）、78保守实际出生字/首填写候选及D07需绑定版本、消费者、生产后果、匹配反事实；不是本轮新机器能力。U1H3 新增最有价值的是在同一真实旧历史中精确识别异址产品进入后代程序的 cell49→有效 WRITE→content[0] 路径及校正后可验的局部生产跨代复用；不能与 G0/G1 不同历史拼成自然强 L4。§200 多层工程候选、distributed gate、0新增条件消费（原 §200 结论），不等于当前冻结 U1-R 最小物理自然谱系。不得宣称 Stage9/10、强L4、M9/H2/D04通过或自动启新原生。建议 A 限定接受材料构造/异址实际执行/局部生产复用；更正新 READ、OFR 与充分定理，保留精确缺口；**不重复 §200 扫描/一般代数/执行器补丁，不自动开启新任务**。若未来另有授权，最有信息增益的科学问题是同一固定最小物理的实际产物能否改变后继功能组织、其旧生产和新生产是否共同有效且可因果分账，而非新增格数/门禁。D 未执行反事实实验、不签发许可，A 最终裁决。

复算：从仓库根 python science/Q-GAP13-5_UH2_CONTINUOUS/D_U1H3_independent_verify.py，输出 D_U1H3_independent_result.json；哈希见 D_U1H3_SHA256SUMS。D 独立脚本只检查已保存状态/事件的匹配，不重新运行原始候选，也未独立比较 §195/191 所有原件或完整源码 MRO 精化；原 §200 对照结论为被引用的历史报告。
