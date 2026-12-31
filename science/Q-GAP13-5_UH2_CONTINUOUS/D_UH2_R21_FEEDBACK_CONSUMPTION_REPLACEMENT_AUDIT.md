# D · UH2 R21 独立审计：材料中介反馈有限成立；发展性保持/替代未成立

- 日期：2026-12-31；角色 D；受审 main `fd2845fc885707a42c2ca33230de92b6312b09dd`。
- 基线独立 D `b62615c3e39c407c4cbc03b6e08f1efbd8f31f0f`；A 开启 `505d5083db9ec938d275991160749d5babef7f5e`，授权引用纠正 `4766747240b3037e7be7cd2e117ad7220b1dee02`，C 输入绑定后者正确。三提交仅8文件增量，无冻结基座/生产原件改动。13/13 远端读取文件本地 Git blob hash一致（8变更+5根文档）；C数学、程序、结果SHA256均吻合报告。
- 裁决：`LIMITED_ACCEPTANCE_R21_MATERIAL_MEDIATED_LOCAL_FEEDBACK_NEGATIVE_DEVELOPMENTAL_REPLACEMENT`。不签发 READY_TO_RUN；无自然运行授权；Stage9/10未过。

## 1. 实际重放

复用上一轮 D 已独立认证的9归档事件与 D12 join/origin gzip，不重新取得全部40001原事件；旧档外锚边界不变。使用 C 原程序、显式 archive 与 D-R9、8 worker、python -I，退出0；结果逐字节等于 C 入库原件 SHA256 7312369b499fd00d3358d9db6645d78e2c474d8b24d50aba4e298c4de135e46d。72/72 COMMIT/legal，463 offered/396 accepted，267 not-in-start occurrences，365材料变化键，max30402≤53248，label72/72，60/60局部首填/base接受/base committed 输出；36材料例213非目标键次、35 H差异，非全状态等价。C/native guard为空。复核范围固定至6步，不启动原生转移。

独立程序 `verify_r21_independent.py` 不调用 C R21 的分类函数；直接继承受审前 R20 SMC 固定模型和认证 D12 sidecars，重建 D12 reader occurrence，检查 accepted 全关系写者、实际 GET、epoch、目标和提交值，并做精确删除、单键 X 恢复、H-only (完整baseline history替换、保留删除臂其他状态)、两种持续抑制。所有模型输出严格合法且 COMMIT；native_calls=[]。程序以各依赖位于原仓 science 目录、已有认证 archive 为输入:
`python -I verify_r21_independent.py --repo /path/to/science/Q-GAP13-5_UH2_CONTINUOUS --archive /path/to/verified_archive --out /tmp/d_r21_independent_result.json`
独立结果 `d_r21_independent_result.json.gz`；SHA256SUMS列逻辑字节及程序。无新起点、新参数、新窗口、额外原生运行。

## 2. 实际生产与关键口径纠正

- 12/12 D join消费者写入均为唯一 accepted writer，且实际提交改变值=proposal；后继快照值与其输出相同，epoch一致。3个原可观察案例下一拍仍0 GET；9个右删失均有后继 accepted GET，17 occurrences，16唯一且实际 productive，1（37016 C @33）竞争组合保旧值0，提议2，不具生产效应。
- 17/17 GET来自真实声明且在实际GET集合；但16/17读入规则词跨度，15/16 productive；37016 F case9 @42→@42 只读写目标旧值(relative8)，不是新规则词输入，也非跨规则消费。因此严格跨词生产性消费为8/9有后继案例（15个productive后继），不可将17全部当作跨词机制消费。
- 删除消费者12/12仅一格 X 差、基线新值GET全消失；但并非所有原关系身份消失：37016 F @42仍接受同身份且读旧值，故C“消除基线new值followers”成立，“消除全部原关系”不成立。单键X恢复（删除臂H、credit等保持）17/17恢复精确关系、真实新值GET及提交目标值；完整H-only 0/17。精确删除后继16/17真实目标改变。
- C的36替换合法；仅14/27有productive follower（有基线后继的9例）。不能把旧值GET19条或其他词接力当原版本消费。

## 3. 反馈材料中介

复核6条跨度反馈（4案例，5 productive links，4个productive follower occurrence；同一 follower 在重叠跨度形成两条链接）。5/5 productive links精确移除导致词内容变及下一拍accepted关系版本/目标/写值变；第6条非productive无变化。D独立单写目标键X救援恢复下一拍上游 accepted identity + writes 5/5（H与credit保留删除臂）。C原所谓X-only restore使用全行，D证据更强。
须区分历史词跨度与同版本：例如36592 C @42历史词[2,2,2,0]，反馈前已[1,2,1,2]，反馈后[1,2,1,0]；37016 C @45历史词[0,2,0,2]，反馈后没有该位置accepted关系，删除反馈反而使其有加工。反馈改变生产条件不等于维持历史机制、功能或产出。6 links非6独立机制。

## 4. 持续来源抑制的真实范围与更强固定反证

C排除(主体,位置,词,kind)旧身份，**不是排除来源位置或删除种子材料**。D复算原12臂相同rstep原consumer=0/12、替代=1/12；但12/12臂仍有来源位置上的不同词接受，共64次case-scoped occurrence（重复F/C与同一起点的case，不是64独立机制）；28309 F/C 原consumer @14 在step5/6恢复，依赖来源位置重新参与未被排除，不能说6步原consumer从未接受。C字段 production_function_maintained_via_feedback 与 same_consumer_and_follower_maintained 是相同布尔式（非闭环判定器）；当前均0不影响阴性报告，但不可作为未来正例证书。C字段 follower_identities_removed 实为删除后仍读新值的 identities，不是消失identity列表。

- 原C替代脉冲37016 C case10：step4 @54 [2,2,2,0] 唯一写relative45/abs54从0→1；step5 @42/@44/@45三个原词身份下游读取此新值；精确删替代writer使3→0，单格X救援3/3。**同身份不等于原功能等价**：基线三目标提交[1,0,0]，替代臂[2,1,0]，只有1/3相等；其中@42从被抑制来源位置以新词重现。三个后继写入均不反馈至替代@54词，step5/6 output仅驻留1，无再生产。
- D新增较强固定控制：持续屏蔽全部原来源位置上81种合法完整词（非新元法则，仅反事实排除，12×6步，同一开局）。12/12无来源位置accepted，原case10 step4替代脉冲消失、step5另有@50把输出写1，未证明反馈维持。两例36592 F/C case3/6在此更强干预下新出现同一结构替代脉冲：step4 @54 [2,0,2,2] 写relative5/abs14从0→1，step5 @2/@3两个唯一productive的词内GET后继；移除替代关系2→0，单键X救援2/2（每臂）；无直接消费者反馈至@54跨度，无step5/6 output重新生产，仍只有一次脉冲。两个F/C案例同结构，非两个独立机制。
- 强抑制是诊断敏感性而非对未来所有可能来源或机制的封闭证明。原身份抑制与位置抑制两臂结果非单调（1例消失、2例出现），说明具体竞争及新词条件不同，不应把扰动下脉冲叫自主发展。所有观察限至step6，step7+未知。

## 5. 科学处置与 A 下一步

真实科学增量：从R20的局部双输入join，推进到固定合法域中跨词产出→实际GET→productive后继→材料中介反向改变上游加工（5条因果反馈链接，其中4后继occurrence）。有替代脉冲且验证其材料因果，但无通过自己的输出反馈维持/替代生产功能、无在固定观察窗内重新产生输出/形成自身机制。R21严格发展性判据未满足；不是一般不可能性定理，也不是真实自然谱系。建议按A预注册停止SMC默认优化/扩窗/计数；保留D12、单格救援、来源身份/位置双控制及脉冲阴性资产，下一构造应针对完整生产功能的反馈维持/替代而非局部加一/读写接力；A负责路线决定及CURRENT/HANDOFF更新。60首填局部回归仍非整体生产功能保全；抽象成本非D04完整精化，完整来源认证与整机准入待解决。融合/label负控保留，不声称不可归约。不修改旧证据、冻结物理、CURRENT/HANDOFF；旧68488拍预算不得重用。 
