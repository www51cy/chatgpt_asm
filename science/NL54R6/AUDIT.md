# NL54-R6 独立科学审计（D）
2026-12-08；开工HEAD 4d0f94372b8d27297978a1f8470a0faec9c4eafa；按AGENTS、CURRENT第10节及artifacts/NL54R6/HANDOFF.md执行。受审离线提取0a04d6fb39bc37f864715d3c34c0367181d46207，C解释cf3ca3538c0853ab6d50166cfe15721e292e6e35，后继计算9840d5b1bd1c51920bd22b755e7669359ce001a1。零新增机器拍，不作反事实或经理裁决。

## 1. 字节与事务独立核验
从固定后继计算提交读取两个SHA256SUMS及原始base64字节，独立JS SHA256（abc标准向量测试通过）实算离线提取7/7、后继15/15，合计22/22通过。含4966978字节nl53_observation.tar.zst，SHA256 d45f28e530dcf8a5500653582ab51fa6401715e8d3f19ac3c099bcf995305daf。不是复述清单。未自行解包，继承Codex两次提取/重建日志，不宣称独立机器复算。
独立解析原提取transaction_edges.csv 2744行：500成功子写，92目标，248来源，92首填、286同值覆盖、122改值覆盖，410同址。616117源151写/1目标/0末写，616812源103写/91目标/91末写（89首填、2改值、12同值），与C解释相符。44程序检查false不能理解为无真实读取，而是原生同址校验未通过；同源扇出填充非复制父程序。C关于全2条件下relative JUMP PC+9 mod11成立，但不代表实际持续表达。未证明任一独立旧角色生产必要性，0合格候选是未识别。
后继transaction_edges.jsonl独立解析4273行：1717成功子写、92目标/92首填、255检查、232 true、55 blocks、540 generic_writes、83 revivals、1474 read_or_load、143 soft_failed_instruction、1 ALLOC、1 BIRTH、1 RECLAIM、3 RESEAL_IGNORED。对255检查逐tick匹配实际写边并重算source.op=1、source.ptr=目标、source.value=write_value，0缺失/0不符；232 true的来源均与派生read_or_load的reg_source完整匹配。此为派生账本内部独立一致性检查，不代替原卷阶段语义核验。首次true 631129、来源631126 READ75=0；首block631166地址48旧0候选2，末block636391地址60。636431满填后零block；其后636454/636496分别改写程序64/89，支持保护关闭。源码active_key由当前pending child及validated决定，release_on_full满填即返回None；44地址是终态保留的lease集合大小，不是仍活跃保护，出生后亦失活。保护拒写是真实门写因果作用，不等于其对出生的独立必要性。源码TraceCombined的actual_read是来源记录同址同值谓词，不能一般化为出生版本连续；此例READ75值由门改得到，非出生2连续保存。
纠正时间表述：620132已首次程序门改71（2→1）；RUN所述620288地址48是导致后续PC0 HALT的局部改写，不是首个程序改写。观察到新配对验证/租约保护与父代无配对的六拍填充不同；不能证明父代旧角色持续贡献，不能将共享冻结守卫记为新内生规则。

## 2. 异带恢复门禁
实际阅读observe.py、extract.py、preflight.json、result.json、NL53生成源码、Pool.step/run、FairPool、NL15 restore_state及验证/满填源码。NL53生成器固定NL52[:620113]+乙*16387+二续段，预算1100000；NL52预算900000。observe.bound_pool验证原归档checkpoint摘要、恢复后重新capture相等、已消费前缀一致、NL53输入哈希、原历史末拍投影、checked全消费与pair_only=false。原restore拒绝不同profile；派生payload显式替换_input_tape、budget、input_tape_sha256以及对应profile、run_id及摘要；节点/RNG及其它已保存字段保持。Pool.step不以budget决定转移，仅检查游标与输入长度；FairPool uid调度不由预算/带哈希决定，支持该恢复切点上的定域接续合理性。不能把修改envelope后restore成功当作历史等价证明；没有穷尽全部执行栈对带身份/预算/历史的读取闭包，且原UID41起点由NL15 restore_state重建并clear_observables，后续完整检查点只完整保存该恢复轨迹，不证明等于未经恢复的原NL53切点。输入前缀一致是必要非充分条件。结论：派生恢复轨迹可作为明确标注的实验对象，合法原历史接续的充分条件未全部验收。
观察包装沿原DriftProbe逐UID委派，不额外_fetch_code；正式写盘路径与同一起点无观察控制逐拍compare，末态capture与增量重建断言一致。支持该恢复轨迹限定非干扰，不能证明历史切点正确，也不是独立实现。extract核验阶段行、原生记录引用、成功写入前后槽与来源、首满填及出生；其两个重复提取共用程序与同一归档，不是第二次动力学实验。

## 3. 历史身份硬门禁
读取固定计算提交完整递归Git树（truncated=false），仅见NL53实验源码及本轮后继结果，未见原始nl53_uid42_continuation_seals.csv、历史UID43独立出生摘要或已验收NL53切点。NL54-R/REPORT.md记录历史133出生SHA匹配，但未列UID43逐项摘要，不能从汇总推导原始值。所需必需材料：原NL53 natural_full_replay 中636499,42,43,gen33的独立SEAL行及program_sha；若要求完整92格出生身份另需独立原始92格或其可信摘要。原历史归档确切包名未在本轮受审树证实，不猜造。可选历史完整切点用于强恢复证明。现有新生成program SHA 6df96962f44772130e6d42e596bdd3bf183ee38bf200544bb245e92c8e5bbb1e 不可自证；六条产物数量及出生时间一致非唯一身份。原NL53历史身份门禁OPEN，不验收为原自然链复现。原始卷已核验外层SHA，未独立解包或重跑；无历史材料不得靠扩大实验补齐。

## 4. 提交经理
提取与C解释：限定派生账本审计通过；后继：恢复轨迹内事实限定支持、原历史身份未验收；字节22/22通过。真实加工组织有变化，但旧功能保持、旧功能参与新功能形成及共同生产均未识别，9b未通过、10未证。未修改CURRENT/HANDOFF、冻结源码、工程，不扩窗、不重放前缀。经理决定历史缺件处理；不能以本审计替代其裁决。
