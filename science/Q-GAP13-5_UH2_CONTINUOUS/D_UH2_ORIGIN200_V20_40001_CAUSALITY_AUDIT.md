# D · UH2 origin200 v20 40001-cell causality 独立增量审计

- 日期 2026-12-30；受审 main `881bc228c047b1c51d2d73f5cafb51eeb70d5915`；继承 D `a41d0a11493efc7b12b41b90f94349bc27255f4b`；生产 tip `430d3dad4ca6251c861843ed886789826e62d8ec`（实际重新读取 ref 仍一致）。
- 裁决：**LIMITED_ACCEPTANCE_WITH_CAUSAL_AND_ACCOUNTING_CORRECTIONS**。接受已验证的生产事实和直接结构缺口；拒绝 558 同值写的计数与单一供值/写者因果表述、排除上游竞争的强推论。全量40,001独立事件扫描仍未完成（d282宿主原档不可直接访问）；不升级科学阶梯。
- 增量 1 commit / 5 paths，只有 A 裁决、分析脚本/JSON、CURRENT/HANDOFF；冻结物理、原始生产分支与上一 D 证据不改。A 程序 SHA256 d6669c085f632ee7d4d06b3ce99203fc17a6a52ab0b1434d1929454a955c0607，A JSON SHA256 ad248fbdd62e2c3c82a60e2a2540503da75a4d1c1a01d44a0b9e6e5b29a620ba，本窗口实际原字节重算一致。沿用上轮实际下载并核对20/20锁的冻结源码；本次增量没有改源码。零新增原生转移，不改变物理/预算/授权；不写 A 独占的CURRENT/HANDOFF。

## 1. 独立实际计算

从精确生产 tip 获取141个manifest和336个原始传输对象（218个不同事件、118个前边界checkpoint；压缩对象2,541,835 B），以manifest内真实文件名、长度、SHA256、chunk SHA读取压缩原件再解压。不是以A派生JSON代替原始事件。

- 118次既有事件的47字段独立精化复算（锁定观察器verify_event，独立恢复前边界），5546/5546一致；profile guard禁止原生step/advance/evolve/prepare/successor，native_calls=[]。事件选择是 A 60首填、23个孔地址访问事件、6个首次到达与全部引用的R0供值时间的并集；明确不是随机样本。
- 60/60首填：实际前像P0==目标、R0==供值、子体为S=1且目标HOLE，已接受偶参数child-WRITE与真实GET、后像值、首填词/读取字段一致。前后完整状态及事件47字段复算一致。这里认证60条已列首填见证，不独立证明从未遗漏其他中间事件；之前D已认证终端60/92与唯一子体未出生反证。
- 23/23列出孔访问事件实测P0正确，148/148 offer计数，15/15奇参数自写、0偶参数子写；6/6首到达的指针写者组与前/后值一致。26个从未访问孔的**全程排除**仍依赖A完整扫描而非本窗口抽样；静态律P0只经关系控制/生命周期释放变更，故需完整时序覆盖后才提升为独立全程事实。
- 118个事件实际228个编码SEAL词，逐个对原生derive守卫复算确为seal-guard，未被提出；A的1300总量不是本窗口全量认证。
- 额外覆盖所有163个A列出的有效子体材料变化以及8条未激活child-WRITE（第二程序169不同事件与第一程序交叠69），实际pre_rel/after/committed relation/realization逐条核对；8条均activation=false且未被冲突拒绝。注意这里对100新增事件只做原件/字段交叉验证，未逐拍重演47字段。

## 2. 实测纠偏：共同实现不能计为同值写

A脚本用 `accepted_child_write_noops=total_child_accepted-total_child_eff`；这是把关系条数与唯一字段变化条数相减，量纲虽都是计数但计数对象不同。真实第32步子格0从HOLE→0由地址8、28、40三个WRITE同时真实实现；其中两个不能被归类为写回旧值。60首填中26个有多个共同实现者。

对全部163项实际改值逐项重取原始事件：
- 单个写者92项、2写者44项、3写者17项、4写者8项、5写者2项；
- 改值关系条数 92+2*44+3*17+4*8+5*2=273；合并唯一改值163；共写多计110；
- A报告的721条accepted child-WRITE若由后续全量严格扫描确认、163变化清单穷尽，则真正写回旧值条数=721−273=448，而非558。721为A全程汇总未被本窗口完整独立扫描；448为在这些条件下的精确纠正。写回旧值亦不自动等于功能无效（仍可能作为真实同值写/历史消费）。

## 3. 实测纠偏：不能用单一供者代表历史因果

A对每个首填选第一个匹配accepted WRITE作为writer_offer，又按accepted READ/LOAD迭代顺序改变r0_last_supply。实际60个首填引用均找到相应供值关系，但58/60引用（36个不同供值时刻）存在多个同值共写供者。例如step1，R0=0同时由LOAD@20、READ@32、READ@36写入，A选择READ@36；step32格0由三个不同词共同实现。选择记录代表不证明唯一必要的历史供者，否则改变枚举顺序就改变报告的"因果"。应记录全writer group、实际GET、read-before/write-after、真实版本连续性，并对必要性/替代性另给反事实或数学证书。不丢掉这些并行供应机制，不能把同值材料身份当成功能身份。

## 4. 实测纠偏：直接瓶颈不等于上游根因

“没有已经提出的子体WRITE因竞争/信用拒绝”是窄命题，可与32孔直接未得到子写同时成立；不允许推出“供值/竞争不是生产失败原因”。A全程报告的非材料冲突拒绝包含 P0 相关 NEXT/SET/ZERO 767条，R0相关 READ/LOAD 2190条，合计2957。直接原件在23个孔访问事件中7个有P0或R0竞争拒绝，3个有P0竞争：
- step12590, P0=49：ZERO0→0 与两条NEXT0→50冲突，均被拒；R0五个供给候选冲突。
- step12643, P0=49：SET0→26 与NEXT0→50冲突，5条指针候选/3条供值候选被拒；同一步无偶参数写。
- step12674：另有3条指针/7条供值拒绝。
这些是实际阻塞事件，非反事实证明“解除竞争必增加覆盖”；但足以反驳泛称上游竞争无需研究。构造必须区分地址可达、同拍词/值/激活、上游P0/R0控制竞争、寿命。不能直接放宽竞争来凑覆盖。

## 5. 审计程序缺口（真实负控）

A work_segment在文件不存在时continue，main只检查最后活跃事件与固定60/32等，并未断言完整40,001唯一step/tick、before/after链和文件SHA。实际隔离复制原始39999..40001三事件再删除安静40000：函数返回且active仍=1、status计数3→2，未拒绝；全程固定steps_examined不会自动证明实际文件覆盖。已归档A JSON的status合计确为40001，故不是证实此次漏读，而是扫描器失败开放。后续补齐精确文件集合/唯一step、根和CLOSE链、每个事件压缩和raw SHA、前后连续；任何缺失拒绝。并区分533是“至少一个offer的拍数”而非自动等于所有S=2拍，497按程序只统计改变程序格gate（未显式校验gate前S=3，不可仅凭这个计数宣布每次都是复活）；本样本未发现非HALT改变程序格gate，精确全程分类待原件扫描。23孔事件也是A定义的active事件而非所有驻留在该P0的拍。

## 6. 科学裁决与下游义务

保持上轮自然反证与长程工程结项，接受直接约束：目标地址覆盖与偶参数子写同拍实现；满材料和SEAL条件必须协调；实际形成/保留可被真实消费者利用的机制。92格回归是在该冻结结构中的实测约束，不应提前把92格确定为一般最小构造；未来组合结构比较须保留已验证的60格生产功能而非仅要求数值或新格数。下一步无需重启机器：使用全量已归档事件校正计数、共同生产及供值组，重点证明/反驳P0/R0竞争和HALT→GATE→可执行词→真实GET/WRITE的时间耦合，再把约束反馈B/C最小组合律候选。若候选需修改固定物理或新自然运行，另走A/D/委方授权。9b/10仍未通过。

## 7. 复算交付

- `d_v20_40001_causal_audit_verify.py` SHA256 1474a4ff2ec432eaf6a836f760ede4a1df492ec59ea16e6c72d87088a199937a
- `d_v20_40001_causal_audit_result.json` SHA256 2f4f39689bf389fd521ee2462d0edc8ed3c6bd026a8a3e32298f8ad2f80c432f
- `d_v20_child_write_multiplicity.py` SHA256 eb434d58cebf08b9535ffda47e887cd78daf7cf1bba50acf3fc0f498e5741c6d
- `d_v20_child_write_multiplicity_result.json` SHA256 96b9068cdf85873cb1757faf3f93b5dbbf668c0dafd49f4d26929643fd1544a5

输入目录R需含精确A程序/JSON相对路径，以及生产tip按段`data/segment_NNNNN/manifest.json`、`objects/<chunk>`。第一程序选择A.firstfill_relations的step、r0_last_supply.step（非0）、child.hole_pre_p0_events.step及child.hole_arrivals.step并集，取事件与各step-1的boundary。第二程序取child.cells.changes的step及child.inactive_child_write_offers.step并集的事件。F为上轮D已经重取的锁定源码与段313 manifest/39999..40001原始事件。执行 `python -B d_v20_40001_causal_audit_verify.py R F` 与 `python -B d_v20_child_write_multiplicity.py R`。保留准确生产ref和受审main；无原件重复入库。

