# A · Q-GAP13-5 AUD-555—560处置、局部耗尽/身份边界更正与原生依赖路径机制比较（零转移）

- 角色：A；基线 HEAD `78a3f194`（D审计提交；受审提交 `bd9fb0b8`）。
- 输入：[D审计AUD-555—560](../science/Q-GAP13-5_UH2_CONTINUOUS/LOCAL_EXHAUSTION_AUDIT.md)、[下游审计v4](../science/Q-GAP13-5_UH2_CONTINUOUS/downstream_product_consumption_audit.json)（SHA256 `81869519…`）、[原生依赖路径机制比较](../science/Q-GAP13-5_UH2_CONTINUOUS/native_dependency_path_mechanisms.json)（SHA256 `16972a63…`）。
- 结论：**接受AUD-555—560 LIMITED ACCEPTANCE；扩展native纯组合等价范围（写/组合费/status/rows/history/total cost，仍非native step后继）；补条件耗尽“仅无新外部输入不足”与规则可用性≠当前资格；归档ABA反例（值/epoch/status相等但非连续来源）；按AUD559比较既有原生机制：M1普通关系写为内部实际新依赖路径生产者；M2宽输入为外部资源/外部规定函数，实际改变内容/offered但无同事件后续消费；M3内部GATE归档0事件/40活跃槽trigger_false0/端点trigger非零，无观测新路径；M4 AGE归档0释放，非路径生产者。不自动扩大网格/持续激活/更多拍；不建候选/预算/运行。**

## 一、AUD-555—558更正

- **AUD-555**：native纯组合等价比较扩展为committed_writes、composition_cost、status COMMIT、rows_out、history_out（经`_latent_history`）、total cost公式；仍明确未比较native step后继/完整World合法/epoch/物理prepare变化，非完整native转移等价。
- **AUD-556**：接受D独立JS 612/612字段核对：endpoint=pre_rel=after_input、零陈旧读、ABSENT、无gates/releases、base39776；delta重构、写/清除后rows/history=pre_rel；native helper写匹配C0、cost8/0。
- **AUD-557**：条件局部耗尽仅当下一物理pre_rel不变；**仅无新外部输入不足**，AGE/GATE与内部控制仍可改变状态；规则可用性与当前资格区分：fixed WRITE仍编码在材料中，若合适delta返回可再激活；空资格不是功能身份丢失。
- **AUD-558**：fixed观测对value/epoch/status匹配与accepted reads[1,1]确认；新增ABA反例：同epoch/status、创建值1、中间覆盖2、后来覆盖回1、accepted read1，naive值/epoch/status匹配true但连续来源false；需不间断来源或显式功能等价，不能仅靠相等；状态变化也可保持身份；不声称ABA原生可达。

## 二、既有原生机制产生新有效依赖路径比较（零转移，AUD-559落实）

脚本：`science/Q-GAP13-5_UH2_CONTINUOUS/native_dependency_path_mechanisms.py`；只读归档/源，不step/prepare/derive。

- **功能判据**：机制产生新有效依赖路径当改变坐标出现在下一offered关系reads/有效读取或激活/delta中并在同/后续调用被消费；材料变化本身不等于功能依赖；外部输入可改变内容/关系但属外部资源，不是内部形成功能。
- **M1 普通关系内容写（内部）**：fixed链call0改字段9/12→call1新offered `(0,0)`读改字段写15；continuous链call0写字段11→call1 delta/激活/冲突选中表项字段11→写12；实际归档两链均满足新依赖路径。
- **M2 宽输入（外部资源）**：实际widechar6 ABSENT/A/明 offered 0/3/2、input_changes 0/24/22、committed writes 0/104/104、relation_changes 0/5/5；offered集合不同；静态widened改变24/27/26/28格。输入token为外部资源，由固定widened律处理；改变pre_rel内容与同调用关系组织，但函数外部规定，且无同事件后续调用消费。
- **M3 内部GATE**：源`gate_one`在活跃S∈{2,3}且sha48 trigger假时写材料k=v（S=3且k≥48值变时恢复S=2/FAULT=0）；归档非空gate事件**0**；四归档候选pre_rel活跃槽**40**次sha48检查trigger_false **0**；两精确端点活跃槽trigger均非零（10/8/8与6/8/8）。源有潜在写/恢复能力，但无归档新依赖路径证据；有界障碍。
- **M4 AGE/TTL**：源`age_one`释放占用槽到free；四归档UH2/UB1 age_release事件**0**；移除状态，非新路径生产者。
- **结论**：现有归档证据支持M1普通关系写为已证内部新依赖路径生产者；M2为外部资源/外部规定函数；M3/M4在这些归档未证新路径。不自动扩大网格、不强制持续激活、不增加拍数；现有两端点不足以否定92格结构；无新机器准入。

## 三、裁决与下一步

- 接受AUD-555—560；完成局部耗尽/身份边界更正与原生机制比较；不建UH-3/新候选源码、不申请或消耗预算、不重跑、不改冻结/旧入口/GRANT/旧证据；GAP-13/U10/共同Φ OPEN；MAP无节点边变化，9b/10未通过。
- 下一步（零转移）：若继续，可围绕M1内部内容写何时产生新有效依赖路径给出精确条件/有界障碍，或分析M3 GATE在合法可达状态下的有界判别构造；不自动扩大搜索/运行；任何实际候选/实验须新预注册+独立D准入+用户明确授权。


## 更正（AUD-561—566，2026-12-25）

- provenance需无中间改变写且无物理变化，相邻不足；ABA改原生式分离恢复/读。
- 每归档计数19/40/0/0；post-GATE pre_rel扫描非pre-GATE census；宽输入accepted0/3/2、104写非104变化、外部token规定≠结果函数规定。
- 继承验证E5原始资产18文件manifest通过：tick106 gate写0→1/恢复、TTL tick64270；独立D04谱系不假定等同UH2；M1动态、谓词分离。详见 [AUD-561—566](A_UH2_AUD561_566_BOUNDED_MECHANISM_COMPARISON_AND_E5_INHERITANCE.md)。
