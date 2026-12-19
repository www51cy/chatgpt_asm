# §60 REGISTER-RELATIVE-JUMP — D 独立自然比较审计（2026-12-09）

**READY_FOR_A；封存自然比较事实限定PASS，候选继承性科学目标FAIL，建议结束该候选比较。不批准补跑、改公式、输入搜索或升为主基座。** 受审HEAD e4acaad043b82960dcd0b3eb03dd7b2dbf197df0；C解释 eb0b7429c071d9bc4f41043daeee0921be072595，Codex交付 d6d44d772ecf51776daf46d2c9a448dad4ca72fa；继承D准入 e231b60747d388e57e2d68ba41ad6939ffced1c4。AGENTS 1c77472008298cc72f96b9fccbcb0389c4feb8ec、README 91255d1f7f8a846d7e3a26d82f29f816fed52f72、CHARTER 99af80da50f397b1b65bce400564691a71fdf0a3、CURRENT 295a47a5e2bfdefc507f5ed0c5258a824a076fe0、HANDOFF d8eeb9eab56c336f73ec9b8d2a647ec245ac80a5实际读取；PR#1 open/draft/未合并且HEAD一致。准入至受审2提交、17新增任务文件，无冻结基座、候选公式、管理文件、原历史证据改动。B无新增数学义务，C已READY_FOR_D。本轮零机器step/fetch/恢复/反事实/输入搜索，不复跑自然历史。

## 1. 原始封存证据独立验收

实际从固定GitHub ref以base64取两臂四个gzip文件，独立JS DEFLATE解码、gzip CRC32及ISIZE检验、解压原字节SHA256（abc标准向量自检）、JSON/JSONL解析；不是重复作者摘要。表内SHA256为解压后的原字节，与各臂summary一致；4/4 CRC、长度及SHA通过。

|臂/原件|Git blob|压缩字节|解压字节|SHA256|
|---|---|---:|---:|---|
|base events|235f388e4c1b59fba046e0eb5171bc98bbcf1992|679372|5614597|4aa0007c4966d489a50eb2b0f8471cc5dd42f716e3abf80a3774385441052ce6|
|base states|7625bca6959f533e2bd2b684ce58535b2b47acd1|5310657|52481030|86803a427dd664d21e4a8ec60fd740258e26de7fc71572260f7ae2963a5654d4|
|candidate events|4ac15406a2086a3461c7013146f7c4029fe16f0e|408499|4337062|8d3d6b37ec640715f8fbd65f0e4dddbbee4b2e6022f0bf9945b09f20a7ec7a3c|
|candidate states|85588bbf52096e26165169f50222c926cada1f48|3901387|39857718|be005873f70c8fe5354ff269a9985737cc31b3c36a1a38018f1219846219ef9e|

原件位于 [runs](../artifacts/U1_FUTURE_STATE_CLOSURE/register_relative_jump/runs)。逐条解析111828个合法完成拍（base68488/candidate43340），每臂tick连续从0、容量≤3、UID唯一、每节点92格且所有非空trit∈{0,1,2}、live无空格，零违反。逐拍累加post-step live-node ticks为114644/85175，与summary相同；末节点完整列表逐字段相等。base最后有live拍68487、终点2 live加1 pending（UID8填29格）；candidate最后有live拍43338、43339首次零live，终点仅UID3 pending填3格。两summary与comparison_manifest中的base/candidate完整对象相等；预算68488+43340=111828≤136976，未使用25148；这些是原始完成拍证据，不是假定真实所有失败调用都有计费。原生事件流38/8，所有BIRTH含44格载荷与summary逐字一致，前两次完整出生事件两臂相同。最大出生gen6/2（不是gen7）。

独立逐拍比较共同43340条节点记录：相等5145、不同38195；首处分歧4372，全部三节点仅UID0字段pc一处不同，base6/candidate2。准确表述为0..4371连续4372相等拍，之后另有773相等拍（局部再汇合，不是5145连续同前史、不是全有效状态汇合）。C关于首处PC的限制得到原始状态支持。共同观测窗结束43339时base已有3次BIRTH/candidate2次，因此不只是两臂终止时长差别；候选提前终止本身也是实际结果。

四个完整检查点实际读取、独立按checkpoint.py的canonical JSON（UTF8/递归排序键/紧凑分隔）重算payload SHA256，4/4一致；逐一核typed pool_state._input_tape与Git输入逐字相等，profile与summary、MRO与summary一致，游标4097/16385，step_fn asm_core.state:candidate_step；文件身份如下：
|臂/拍|blob|内部SHA256|
|---|---|---|
|base4096|5671cc0476af8d0e5dc87cd8610823c204484ea8|43024ecfd856aef22e8c07142d2cb0ae416d968a775a6fbf341f318a0e54ec99|
|base16384|d0f5c5251f808fef0b012a7755a24380d572fa32|87b80e4fa533e25cee3c8c0f295374ba06581d0f2532656efbae4ed03f434332|
|candidate4096|04ec7953ebcee75161340a9fb7a4f2a0a223d66d|13487c0ef7471233c915c06ddf80f9b9c76178d8e6c57e3d6b1627d7b1755be0|
|candidate16384|857438127346511417664721043b8fb89784aaf4|cb20a0222ca7e4f87fc31172862634ca94e0acdb59e877beb8d4bef15185852f|

两profile差仅profile/parent_profile/configuration_matches_defaults/jump_semantics；其余实际参数一致，真实候选MRO只多候选首类，输入68488标量及此前D独立SHA 12d8a9194bc40351f4f2e504613622b84c18d55c6af76be77887d4de21b59b93继承。原ZIP c449cd6273f0b3cb1228f4b357ac1b1088ab6934aac2ae5a205c5dee930062cc、完整纸带7dfbd435078cb49d5d9b30a99b7a28f5b0322c2dfa411eb06b12eb135569f021、119源码核验由Codex preflight和run.log报告PASS且runner确有前置核验实现；D没有原ZIP/全tape或本地119文件，本轮不冒充独立字节重算。此前D绑定的源/候选/CI在Git差异中未变。独立交叉历史none0_summary blob fbc6843ba9d1d7decce447f7216292f24f92ff50：base终点全部节点与旧摘要精确相同，后4200窗中两BIRTH完整载荷与旧摘要精确相同；支持历史身份，但原4200条历史状态文件未取得，不能独立宣布4200/4200逐拍相等或全状态历史等价。当前两臂确为新开局运行（runner及已封存记录支持），未拼旧轨迹。

## 2. 科学反证与C解释独立核验

|指标|冻结U1|候选|
|---|---:|---:|
|完成拍|68488|43340|
|BIRTH|7|2|
|共同时间窗BIRTH|3|2|
|最大出生gen|6|2|
|原生trace条数|35193|28500|
|flow条数|12801|10695|
|trace∪flow实际槽记录（tick,uid）|47994（唯一）|39195（唯一）|
|JUMP|6070|9452|
|相对原公式目标改变|0|9360|
|UID1→3程序区copy_checks|571|4|
|其中actual_read且跨节点|410|2|
|其不同有效ptr|44|1|
|16384后UID3已填格（未出生）|92|0|

原生每条JUMP重算公式，base6070/6070和candidate9452/9452目标一致。候选reg=0/1/2为92/6094/3266，9360位移；10695-9452=1243是非JUMP flow，非None寄存器JUMP。两臂槽键唯一，但trace+flow不等于实际原生_fetch_code调用次数。4372实际flow核UID0 pc4,arg1,reg2→2，原base→6；候选首处分歧仅PC，随后轨迹改变。5175 candidate RECLAIM0及ALLOC1→3，比base5269早94拍；5179 UID1 pc5,arg3,reg1→7（原公式9）。不能把不同时间、不同机器状态的两事务直接作匹配局部反事实。原生copy_checks逐条按writer/recipient/actual_read与ptr聚合：0→1两臂88/88/44，1→2均44/44/44，1→3 base571/410/44、candidate4/2/1，后者地址78（C报告；D独立核到不同ptr数1），3→4 base140/115/44，4→5 175/175/44，5→6 191/191/44，6→7 205/205/44，7→8 10/10/9；不同pair及出生前后须分账（3→4、6→7含出生后写，不能将全窗检查计数当全为出生前生产）。仅原生记录谓词，不证明所有材料版本因果。

16384拍两臂全节点文件与checkpoint各自填充数及live一致：UID1/2均live，UID3 base pending满92，candidate pending空0。base checkpoint validated含(1,3)，leases[(1,3)]为68..83共16地址；candidate此切点只含旧(0,1),(1,2)。历史租约存在不等于活跃保护（满填释放）；终点后续2条有效copy_checks也不能据此断言候选永远不验证。C核心判断成立：已表达新增寄存器控制端口，但旧生产功能未在第三事务完整保持；新增直接操作数是外部固定候选法则，不是自然产生的新法则或独立新生产机制。既有复制与数据流在前两事务保持；不能由共同出生、PC覆盖、门写、租约计数或更早资源获得推出新功能形成/积累。没有识别满足旧A、新B及共同生产的合格候选，不是全域不可达证明。

**新科学增量（RM3）**：在同一开局、固定原料和有界条件下，扩大局部JUMP目标域已真正表达（9360次相对目标变化），却没有继承后续生产。反例否定“目标域扩大本身足以促进持续生产”的充分性推断。整体结构比较支持候选退化这一限域判断；未做匹配局部反事实，不证明某一地址/门/租约或寄存器数据-控制冲突是唯一必要失败原因，也不证明任意形式的寄存器控制不可行。科学8阶局部阳性、9a有限保持、9b/10不升级。

## 3. 证据边界及授权审查

实际runner blob3719f0d575af61aab4067115f4341bbcfefb2598，preflight blob61b3e061750b1c6d398871bdc6668731c7455be9、run.log82b0cd295ac3bf3776f50faa45b0b3c75f45d219、facts1e5019a372e9b620413e11bc0254ad2427f9df0c、base summary86b1b66e3f4c6584773b7a9023533c055ee89f9e、candidate summary89d4c1c1f5149f40cdc0a88be8e342458dd19c5e。真实前置代码重算ZIP/tape/前缀/镜像及prereg SHA256；字段名 candidate_interfaces_matrix_md5 是误称，不是实算MD5。主函数构造两独立实例、从_next_tick=0、按range(BUDGET)并无live即停，不调用额外fetch/restore/干预；日志与完整原始完成拍吻合。未见执行授权偏离的实证，但attempts在step成功返回后累加，one_time_invocation布尔不是持久唯一调用证书，运行目录允许覆盖，未保存逐次尝试日志；失败/重复启动不可由现存原件独立排除。不能把实际正常预算匹配提升为普遍门禁证明。禁止实际调用报告所给复现命令（本次额度关闭）。

完整逐拍节点与原生list流均已核原字节；runner并未按拍封存dict/set关系、状态区子写真实来源、最终完整pool checkpoint，只有4096/16384两次完整边界/臂；没有逐拍完整动态状态或CSV往返本次运行原证据。故完整未来有效状态、所有活性守卫及最终可恢复闭包OPEN/未交付；四checkpoint内部SHA与身份通过不等于真实恢复复算。本次只核节点域/填充、槽键、计数与事件，不声称全逐条checkpoint原生账本前缀或节点全字段跨文件核验；不具备全部观察非干扰的独立实测证据。前置历史原件仍REPORTED，未独立重算119源、gzip压缩外字节SHA或原ZIP；现有四流解压后SHA及CRC已独立核。无新增通用门禁或为补证再消耗机器拍。

## 4. 结束意见

D完成可得范围独立结果审计，事实层限定PASS，工程旧能力继承的限定CI保持，候选科学目标FAIL；完整证据范围保留OPEN，**READY_FOR_A不是整体科学PASS**。依据HANDOFF明确停止条件（旧生产能力退化且无可辨别旧新共同生产），建议A拒绝此候选升级、保留独立负证据、结束该比较。无需B重复现有数学；不得自动第二版、补跑、扫输入或修改JUMP。RM1/2/3/4实际继承：历史对照与取指闭集不是全未来定理；消费谓词及局部端口与生产分账；真实结构反例用于下一次独立科学决定；停止失败路线。D不替A设计下一候选或更新科学路线。未改冻结U1、L567、候选、旧证据、CURRENT/HANDOFF，不合并PR。
