# U1H1 真实历史有效机制事件链、物理转换与积累丧失取证

- 任务：`U1H1_HISTORICAL_EFFECTIVE_MECHANISM_ORIGIN_AND_ACCUMULATION_LOSS_FORENSICS`
- 角色：B 形式取证；输入基线 `bcb81ad8dd729140cd5871c5fddc21d4b91f5188`
- 固定证据：`artifacts/U1H1_HISTORICAL_EFFECTIVE_MECHANISM_ORIGIN_AND_ACCUMULATION_LOSS/`；G0/G1 world.jsonl.gz、result.json、SHA256SUMS、RESULT 原件 pins；`u1h1_forensics_checker.py` SHA256 `c1544a88...`、`u1h1_result.json` SHA256 `6bf1721b...`；零原生、无合成夹具、无旧代数/归档重跑（仅读取固定归档记录）。
- 证据等级：FACT（固定 U1-R G0/G1 工程历史记录/反事实 witness 静态核验）；非自然谱系、非新机器实现。

## 1. 证据对象与边界

对象为固定 U1-R G0/G1 工程历史归档：320条记录/320 unique `(tick,before,after)`；G0逻辑SHA `f176b136...`、G1逻辑SHA `519b0ad2...` 与 result ledger_raw_sha256 一致；G1 result含原始匹配反事实 witness。这些是固定原始存储段/前像上的工程历史，不是自然演化的连续谱系，也不是新合成夹具；不调用 `u1r.step`/不新运行。

## 2. Instance A：材料规则 word 内生改变 → 后继 SET0 → HALT/生命周期断链

### 2.1 记录事实（G0/G1 共见）

- 段 `store/writer/segments/000000075617-000000075888`，profile unified，source_boundary 75633；归档步 idx296/297/298，ticks 4449/4450/4451。
- step idx296 tick4449：
  - pre_rel row0 material offsets0..3 = `[0,0,0,1]`（word at address0，op0 ALLOC族）；
  - accepted relation actor0 address36 word `[0,2,1,2]` writes field `[0,9]` (row0 material offset0) value `1`；
  - after row0 offsets0..3 = `[1,0,0,1]`。
  实际 accepted 写改变了 executable material word；非外部标签/预置。
- step idx297 tick4450：
  - pre_rel word row0 offsets0..3 = `[1,0,0,1]`；
  - accepted SET0 actor0 address0 word `[1,0,0,1]` writes `[0,2]=17`（P0=17；另一 SET0 addr44亦17）；
  - 同拍 accepted HALT actor0 address36 word `[1,2,1,1]` reads `[0,1]=2` writes `[0,1]=3`：row0 S 2→3；
  - after P0=17，S=[3,3,1]。
- **G1 原始反事实 witness**（result.json，tick4450 unified，field `[0,9]` actual1/reverted0）：
  - `actual=1, reverted=0`；
  - `effect_lost=[[0,2],17], [[0,4],1]`；
  - `effect_gained=[]`, firstfill无。
  即把 step idx296 形成的材料偏移0值1回置0，step idx297 的 SET0 P0=17 输出消失，直接证明该新形成规则材料对后继生产有真实因果贡献。
- step idx298 tick4451及以后：
  - pre_rel row0 offsets0..3 被INPUT变异为 `[1,1,0,1]`，不再等于形成的规则 word `[1,0,0,1]`；
  - accepted relation数 idx298..303 全为0；虽然 occupied含S3槽，derive要求 S==2 live，故无后继关系执行；
  - P0=17 在 idx298..303 无任何 accepted relation 读取；
  - 窗口末 idx303 S=[3,3,1]，无 LIVE；rule state未被保留/转移/再入。
- **结构/物理结论**：有效加工机制形成并在下一拍实际执行（ALLOC→SET0，P0=17），但同拍 HALT 把唯一执行主体 S2→3，下一拍 INPUT又改写规则材料且资格守卫拒绝S3，输出17未被消费、无存活载体或后继对象；机制只取得一拍有效生产，随后在生命周期HALT/资格阻断中丧失积累/复用能力。G0/G1均呈现该链，说明不是G1 H激活伪影或抽象选择算子。

## 3. Instance B：供给值 R0=2 → firstfill=2 → 下一拍覆写无消费者

- 段 `store/writer/segments/000000005985-000000006256`，profile compat，source_boundary 6001；G1归档 idx241–243，ticks354–356。
- idx241 tick354：pre_rel R0 `[0,4]=0`；accepted READ@48、READ@72、LOAD@84 共同写 `[0,4]=2`（after R0=2）。
- idx242 tick355：pre_rel R0=2；accepted WRITE@56 word `[0,2,0,0]` writes `[1,9]=2`（child row1 material offset0）；firstfill记录 `[1,0,2]`，after row1 off0=2；G1 result witness tick355 compat field `[0,4]` actual2/reverted0：
  - `effect_lost=[[1,9],2]`，`firstfill_lost=[[1,1,0,2]]`，`firstfill_gained=[[1,1,0,0]]`。
  证明供给值R0=2是后继firstfill产物2的实际因果贡献。
- idx243 tick356：pre_rel row1 off0=2；accepted WRITE@56 writes `[1,9]=1`；`relation_changes=[[1,9],2,1]`；firstfill空；after row1 off0=1。
  之后 idx244–247 无任何非W目标消费者读取旧值2；row1在整个窗口终止仍 pending S1，未被seal/live消费。R0同时被后续READ/LOAD写1替代。
- **结构/物理结论**：历史供给值完成一次后继生产（firstfill2），但没有被任何真实消费者保留/读取，下拍即被同通道覆写为1；贡献只跨一拍生产便丢失，积累丧失于“覆写+无消费者/保持路径”物理转换，而非抽象首末选择。

## 4. 与 T1 必要约束/反证的对照

- 核判据：两实例均符合“声明源类到后继可观察状态的核/路径”必要条件：Instance B源值R0=2的可观察像只在firstfill2出现一拍，之后被覆写，无readout路径；Instance A规则word只被后继SET0消费一次，之后无live carrier/consumer，P0=17从未被读。信息可辨/单射不等于真实功能保持，功能必须在合法活状态路径延续。
- 生命周期/资格：Instance A的物理断点是accepted HALT `[0,1]` 2→3 与后续derive S2必须live；并非容量不足或材料值自然消失；规则word还遭INPUT改写，说明无保护/版本化时规则身份仅是瞬态材料巧合。
- 与D-T1-01区别：抽象矩形带用首末选择解释覆盖；真实历史给出两类更具体物理丢失机制：(i)形成规则执行后载体HALT失活+无后继/消费者；(ii)供给值产物被下一拍接受写覆写+维度slot pending无消费/保持。因此不能只用抽象算子替代真实机器历史；也不据固定记录外推所有构造不可能。

## 5. 从真实历史导出的下一构造结构约束与可证伪预测

- **C1 活载体/后继与再入**：形成机制被后继生产实际使用后，必须保留一个合法可读活载体或有合法后继对象承接其机制/输出；若HALT/释放使唯一载体S≠2且无接管，则后续无关系执行。预测：若某候选在类似tick4450产生规则后用HALT杀载体且不转移，下一拍仍无对应生产/输出不被消费。
- **C2 产物消费或可读持久**：新材料/寄存器产物在被下一合法写覆写前，必须被真实消费者读取或存入合法可读/版本化状态；否则覆写使贡献丢失。预测：若firstfill2在tick356前无消费者且下一write值1，则任何后续readout无法区分2/1，历史贡献丢失。
- **C3 规则材料身份持续**：材料word被接受写改变后成为可执行规则；若INPUT/其他写可在无版本/保护下改写该word且无再入/再保存，规则功能不稳定。预测：候选需给出规则/机制的合法持久或重编码路径与成本，不可只依靠瞬时材料巧合。
- **C4 不预设扩格/全身份/全局不可能**：以上只需相关格/载体的合法生存、读取与再入关系，不推出92格必须增加、不要求永久保存所有历史、不以完整历史身份替换功能继承；固定G0/G1历史阴性不证明所有架构不可能。
- 可证伪验收检查点：未来候选在类似两条历史链上应分别保持规则执行后的活后继/输出消费与firstfill贡献至合法消费者；若仍出现无消费者覆写/HALT失活即重现同一物理损失，应判 NEGATIVE；若满足则观察到新功能延续（需后续独立机器/原生授权验证）。

## 6. 范围与边界

本取证只读取固定G0/G1归档/结果原件，不新增自然/合成夹具/原生步/预算；无机器实现/Stage9/10/D04声明；旧共识与T1必要约束/反证保留。若未来需要验证候选在同类事件上的新行为，须另立精确候选、合法前像、预算与授权；当前仅交付历史事实驱动的结构约束和可证伪预测。
