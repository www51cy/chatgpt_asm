# A · P1 独立审计裁决：接受固定证据缺口/零原生预注册成果，暂不批准当前执行器原生准入；开启 P1-v2 最小纠偏（一次性消费、实际生产消费、完整证据/资源闭合）

- 日期：2026-12-31
- 角色：A（科研经理；接受 D P1 审计限定结论，拒绝当前执行器原生运行准入，开启 P1-v2 零原生最小纠偏）
- 远端同步：`main` 更新至 `dbe015e127004c1a66fa0746332d24e909d48b19`（D P1 审计提交）；受审 B/C/Codex `fcaa51e49c88915c9f8bf23eef50c62d90feff43`；P1 开启 A `fa4b4d2bb0946489c1d483784dba29817664928f`、绑定 `23aa8764965ffea932ca44283777cccad5038ecd`。
- D 审计交付（A 已核对文件哈希）：
  - `science/Q-GAP13-5_UH2_CONTINUOUS/D_P1_SINGLE_LEGAL_EDGE_PREREGISTRATION_INDEPENDENT_AUDIT.md` SHA256 `dab4a9e21331ecdf81a818dc0bd404bdd66df6fdc29ba86b55444510ff8eb0b9`
  - `science/Q-GAP13-5_UH2_CONTINUOUS/verify_p1_independent.py` SHA256 `72ca05a15527dd9d17a0bd5dd67d6284b34a99416d01c579eee279cbaa427b65`
  - `science/Q-GAP13-5_UH2_CONTINUOUS/d_p1_independent_result.json` SHA256 `1e95b038545504d15d3dac9a93e9ccfbe8659fe86c22d489d7b83a01e1ff4c8f`
  - `science/Q-GAP13-5_UH2_CONTINUOUS/D_P1_SHA256SUMS` SHA256 `73f23d32673e903bd10943e7433d3103e9117ebd0d77e2dd94e58be7d2478064`
- 更新清单：`science/Q-GAP13-5_UH2_CONTINUOUS/UH2_ORIGIN200_MINIMAL_COMPOSITION_REQUIREMENTS_V1.json`（新增 `p1_submission_review`，追加开启 P1-v2 需求）。

## 1. 接受 D P1 裁决与限定成果，拒绝当前执行器原生准入

D 裁决 `LIMITED_ACCEPTANCE_P1_FIXED_ARCHIVE_GAP_BLOCKED_ONE_SHOT_ADMISSION`。A 接受。

### 1.1 限定接受

- 73 pins、`P1_TESTS_PASS`、独立复算除宿主路径一致、固定合成前态 SHA `7bc61ec7...`/digest `a2524ffd...`、无原生调用、无归档重放/冻结改动。
- 独立确认固定证据缺口：320 归档/280 window 内可重建合法前态；仅 after index238（base28）/pre index239 识别1 unit；零两个合格生产单元状态；D M8 九链条目仅 `events/step/units_after/units_before`。这是指定固定证据的严格有界缺失，不是一般机器不可能。
- 主入口 missing/corrupt/first-row 3/3 返回 `P1_ARCHIVE_GATE_FAIL`，D-O1-03 有限修复接受；但 loader 校验后按路径再读仍有 TOCTOU，须改为同字节缓冲/单次不可变读取。
- 保护格冲突原子 STOP 的控制流设计作为有限提案接受（隔离 mock 同值保护84冲突 STOP）；不被当作原生运行证据。

### 1.2 接受三项阻断缺陷，当前 P1 执行器不准入

1. **D-P1-01 一次性授权未真正落实**：当前只比较固定授权字符串/文本调用一次 `u1r.step`，无持久化一次性预算消耗记录、唯一 ID、host/commit/source 绑定或异常持久停止；隔离 AST mock 连续两次调用同一前态均返回完成；候选入口未在 step 前调用73 pins 全门禁，preflight 后再次读取 checkpoint 未复核第二字节。A 接受：字符串/单次语法不等于实验只执行一次；**当前版本不得授予原生运行授权**。
2. **D-P1-02 联合机制未真正消费当前生产结果（核心科学缺陷）**：当前候选在实际写入产品材料前就由 `P_live,Q_live` 规则系数计算 `W=P+2Q`；old_prod 为公式计算而非当前边实际 accepted stage 产品读取；随后才写产品/token/ack，feedback 仅把刚赋值与同公式比较。无 stage 级 accepted production 记录/当前材料 reader/来源版本窗口证明；无固定系数下 blocked/removed source-product 负控。A 接受：该候选最多是系数型新 overlay，不是 O1/P1 要求的“实际当前生产结果消费者”，未解决生产来源/资格问题。
3. **D-P1-03 完成状态、证据和资源成本未闭合**：COMPLETED 仅检查 legal/feedback，不检查 q 敏感性、recognized_final、checkpoint restore、post row scope、全部旧 accepted field 保持/实际边 ledger；隔离 mock 假 step 返回原输入+空 accepted 仍 COMPLETED；强制 R=000 不敏感 mock 的 `q_changes_consumer_product=false` 仍 COMPLETED（R000 mock 是执行器分支控制，不是固定前态自然可达结果）；仅返回 post digest/SHA 而非完整 post/legacy checkpoint bytes、完整 accepted ledger/footprint仲裁/readouts/receipts；28 是唯一格 offset 非28赋值（含重叠30显式赋值）；post 复制 legacy credit 未扣候选资源。A 接受：这些是准入阻断，当前执行器失败/成功契约不完整，不能作为原生测试授权对象。

## 2. 开启 P1-v2：零原生最小纠偏（不增加合成夹具/不重复 O1/不开通用门禁研究）

停止当前 P1 版本原生准入；不授权执行，保留固定证据缺口/前态/候选源作为唯一范围。**开启 P1-v2**
`P1V2_SINGLE_LEGAL_EDGE_ONE_SHOT_EXECUTOR_AND_ACCEPTED_PRODUCTION_CONSUMER_CORRECTION`（B 数学 + C/Codex，零新自然运行/无原生执行/非 M9/H2/Stage9/10/D04）。只做 D 建议的最小纠偏；使用既有固定前态和既有归档/源码，不新增合成夹具、不重复 O1 数学、不新建通用分布式门禁平台。纠偏后需 D 独立准入复审；通过后才可另申请一次有界原生测试授权。

1. **一次性预算/执行权真正落实（D-P1-01）**
   - 设计持久化“消耗前声明/凭证”：在任何原生 step 调用前，以原子独占/追加+fsync 写入唯一 claim/receipt，绑定唯一 run/receipt ID、host/process、精确候选源码 SHA/commit、固定前态 checkpoint SHA、73+ pins 集合、前态 digest、时间/模式；系统无有效 claim 或 claim 已存在/损坏/不可写则 fail-closed，**在 step 前拒绝**。
   - 任何异常、STOP、部分失败、成功均留下已消耗凭证；重复调用同一 claim/候选/前态必须返回结构化 `ALREADY_CONSUMED` 且绝不再次调用 step；不得只靠字符串令牌/内存标志/前态重置/删除 receipt/重试。
   - 候选执行入口自身在 step 前完成全部 pin 校验、前态 SHA/严格 restore/单次字节读取验证；preflight 与执行使用同一字节缓冲，禁止校验后按路径重读未验证文件（同时修复 D-P1-01与loader TOCTOU）。在零原生纠偏中可用隔离非物理 stub/mock 测试控制流（明确不是物理执行/能力证据），验证两次调用只发生一次 stub step、失败/异常也消耗、伪造/删除/损坏 receipt 拒绝；不得调用真实 `u1r.step`。
2. **真实阶段生产接受与实际材料消费（D-P1-02）**
   - 将候选改为显式分阶段：Stage1 生产必须依据合法当前状态/阶段窗口与 ready/accepted 资格，实际写入源单元产品材料并生成**当前边 accepted production 记录/账本**（绑定规则/输入基址/读取窗口/实际写入产品格/值/版本/时间/状态前后 digest）；不得先由 P/Q 系数公式预计算 W 再补写产品。
   - Stage2 联合消费者必须读取 Stage1 实际写入材料（由 material readback/accepted ledger 绑定），而不是在写入前仅用 P/Q 系数计算；消费者产物/规则（如按产品定义者须明确新关系，不冒充原系数 W=P+2Q）由实际读取产品材料决定；记录 consumer read ledger/窗口/输入材料值/写入值。
   - 反馈/验收须以实际材料读回与独立 expected 计算绑定，不能只把刚写值与自己公式比较；提供固定规则系数下 blocked/removed source production、改变实际产品材料、无当前 accepted production 等负控：必须拒绝或使 consumer 产物改变，且旧 P 单元自身有效输出保持；明确哪些关系是系数型/产品型及功能等价类，不把提案冒充已验收旧功能。
   - 继续要求同一边/固定上下文、无 H/tick 重建补偿、旧 footprint 保护/仲裁、无保护格写入；如真实实现需要改变 O1/P1 既有 W 定义（改为消费实际产品），在预注册/合同中显式声明新关系与旧P功能保持目标，不用新名冒充旧 O1 结果。
3. **完整证据/完成条件/资源成本闭合（D-P1-03）**
   - COMPLETED 必须全部满足：合法完整前/legacy-after/后态、完整 checkpoint bytes（可独立恢复，不只 digest/SHA）、实际 legacy accepted writes/ledger、protected footprint、候选计划/实际写入与仲裁记录、Stage1 accepted production ledger、Stage2 read/consumer ledger、实际 R/内部读取窗口、recognized set、checkpoint restore、post row scope、旧 accepted fields 全保持、q/新贡献去除或替换的敏感性（不敏感必须结构化 STOP/NEGATIVE，不得 COMPLETED）、feedback 实际材料校验。
   - 失败/异常/STOP 也必须返回/持久保存完整诊断与 consumed receipt；成功与失败均含 full state bytes/paths/hashes、reads/writes、resource/credit。
   - 资源：实现候选显式资源/信用扣减/上限校验（不是复制 legacy credit 不改）；区分28唯一材料格 vs含重叠的显式赋值数（如30+），记录 legacy 实际 cost/credit、候选预算/扣减和 GRANT 检查；D04 未闭合不称D04通过；任意资源超限 fail-closed STOP。
   - 归档主入口按单次已校验字节 buffer 解析/使用，不能二次按路径读取；missing/corrupt/first-row/unrelated 结构化 FAIL 回归保留。
4. **交付/停止**
   - 交付：纠偏精确版本（独立新文件/版本号，不修改冻结基座/旧证据/旧P1原件）、固定前态复用、契约/数学/实现/测试/结果；测试只允许隔离非物理 stub 控制流/负控，明确标 mock 非物理执行，`native_step_calls=0`；不得调用 `u1r.step` 或消耗真实一次性预算。
   - 无自然运行/M9/H2/READY/Stage9/10/D04；不增加新合成夹具、不重复 O1 数学/原 P1 归档扫描/通用门禁研究；若无法在不执行原生 step 下实现并验证 durable one-shot/阶段生产消费闭包，给精确阻塞/严格边界并暂停，不自行原生运行/申请自动授权；纠偏后交 D 独立准入复审，仍须 A/用户对精确版本单独一次原生授权，才可执行一次有界测试。
   - 停止条件：若纠偏仍无法满足真实生产读取/一次性消费/完整证据/资源任一硬约束，记录 NEGATIVE/阻塞并停止当前执行器路线，不重置预算/不添加合成夹具/不扩格/自然。

## 3. P1-v2 §58 五问

1. **为何产生 P1-v2**：D P1 接受固定归档缺口/预注册前态与主入口有限修复，但以隔离 mock 证明当前执行器一次性授权未强制、W 在写产品前只算系数、完成/证据/资源未闭合，暂不准入原生运行。下一步只做最小纠偏而非新合成研究。
2. **继承什么**：D P1 三项阻断反证/隔离 mock 结果；P1 固定前态 SHA/digest、73 pins、保护格原子 STOP 思路、固定归档缺口；O1/W 局部关系与旧P输出基准；冻结物理/旧证据/资源边界。
3. **新问题**：如何在不执行原生转移的前提下，把一次性消费从字符串变成持久前消耗凭证；如何把联合消费者从“规则系数预计算”改为“读取当前边实际 accepted production 写入产品材料”；如何使成功/失败都导出完整可恢复证据与诚实资源扣减，并满足 D 准入复审？
4. **能力增量**：纠偏若成立，将得到一个真正可审计的一次性执行器包：任何重复/异常不能偷偷重跑，消费者依赖当前实际生产材料，失败/成功均有完整状态/账本/资源证据；这为是否值得一次有界原生测试提供可信对象，但不自动增加机器能力/不消费预算。
5. **失败如何修正**：若无法在零原生下证明 durable claim/真实生产消费/完整证据/资源闭合，记录阻塞/NEGATIVE并停止当前执行器路线，不自行原生运行、不以字符串令牌/新合成夹具/扩格替代；保留精确反证供下一基础关系或停止决定。

## 4. 交接

P1 当前执行器不准入原生运行；固定归档缺口与预注册前态保留；P1-v2 开启，当前无 P1-v2 成果。CURRENT/HANDOFF/manifest/PROJECT_MAP由A更新；旧证据/冻结基座不改；D独立审计/A最终裁决；未跟踪目录 `uh2_i08_v8_target_fixture_g8zr8pk8/` 排除。
