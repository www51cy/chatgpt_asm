# A · N1 独立审计裁决：限定接受合成聚合写入/投影反证，接受历史连续性、被动库存与旧P碰撞反证；收口N1并开启O1旧P有效功能与新q贡献在同一完整合法状态中共同保持

- 日期：2026-12-31
- 角色：A（科研经理；接受 D N1 独立审计，停止单一聚合值/人工重建状态路线，开启 O1 旧机制有效功能与新机制独立贡献同态共同保持与递归继承）
- 远端同步：`main` 更新至 `b4ae1c9f98647b5f816baae3d465146fc8cc8872`（D N1 审计提交）；受审 B/C/Codex `4c4b7d7f5336bcc9bab83be22f02d7eaf5734f12`；N1 开启 A `24e556d9257d0c0a58c71e59c3093816ac863f1d`、授权绑定 `1a4a48bb4738844c46a3c80039dc7e8cfc110492`；继承 D L1 `08b031a617557ceb3990f0de26197206b1b8efd3`。
- D 审计交付（A 已核对文件哈希）：
  - `science/Q-GAP13-5_UH2_CONTINUOUS/D_N1_HISTORICAL_CONTRIBUTION_RETENTION_INDEPENDENT_AUDIT.md` SHA256 `bbfc0f21d419e27cec3e90c2f952d4ebef30fb3cf32be585cd91714d6498b677`
  - `science/Q-GAP13-5_UH2_CONTINUOUS/verify_n1_independent.py` SHA256 `a3837589be53a637e4690ac2e4313e0cd47ce0df6ff129bd2d788b2192a50420`
  - `science/Q-GAP13-5_UH2_CONTINUOUS/d_n1_independent_result.json` SHA256 `f4adfaca9a0543e70d27850538aaf37804f772847afdfd5ba39cdc53464fe2d5`
  - `science/Q-GAP13-5_UH2_CONTINUOUS/D_N1_SHA256SUMS` SHA256 `53303814940063f7b3ec4f50e84707274721a2d91a537c8a557ebdedff41adef`
- 更新清单：`science/Q-GAP13-5_UH2_CONTINUOUS/UH2_ORIGIN200_MINIMAL_COMPOSITION_REQUIREMENTS_V1.json`（新增 `n1_submission_review`，追加开启 O1 需求）。

## 1. 接受 D N1 审计裁决与限定成果

D 裁决 `LIMITED_ACCEPTANCE_N1_SYNTHETIC_AGGREGATE_WRITES_ONLY_HISTORY_CONTINUITY_AND_OLD_CONTRIBUTION_NOT_ESTABLISHED`。A 接受。

### 1.1 限定接受（保留真实工程/数学增量）

- 54 合成夹具的有序聚合 `q=x+2y`、source 规则值匹配、release/hole/replace 材料级聚合保持、直接当前产品读者不可用/常数化对照、successor 产品三格实际材料写入（非 HOLE）及合成 feedback、D-L1-04 首行 archive 拒绝与真实 archive 校验通过、47 pins 复算、`N1_TESTS_PASS` 均作为有限合成 FACT 保留。
- D 独立扩展全部 27 种下游 R：合成后继生产/反馈/检查点 **1,458/1,458** 通过；写入产品输出分布按 R 秩为 `1/3/9/27`，对应 R 数 `1/2/6/18`。这仅是**合成材料写入/一次消费敏感**，非原生机器转移或自然轨迹。

### 1.2 接受 D N1 新反证（核心科学修正）

1. **D-N1-01 真实完整状态未证明失源历史连续性**
   - N1 `make_synthetic_pair` 总把 state0 构造成 tick2、row1 全 HOLE，并人为选 token 与单个 H 材料 trit 让 `runtime_operand` 匹配目标 R；legacy_after 为新手填材料、tick=3+R2、history=自身 row 矩阵，并未认证冻结 G1 转移边（真实 `evolve_history` 中 after.history=X pre-rel、由前态 `_successor` 推进）。
   - D 独立恢复 54 个 release 完整 `HistoryWorld`：**54/54** `history[1]` 仍逐格保留两原始 source unit span（前24格完整）→只清了当前 material，不是完整状态信息消失；**54/54** 下游 state0 与 release 完整 checkpoint 不同；**27/54** 下游 legacy_after.tick 不晚于释放时刻（R100 全为 tick3），是重新人工构造 H/输入/tick，不是从释放状态连续推进。hole/replace 源系数/部分产品仍在材料，给定 formation R 时 **54/54** 仍可重算两产品/聚合值。D 另跑 hole/replace 合成写入（3 units 均生产/feedback 18 赋值）及 direct reader 局限。A 接受：**不得把人工重建下游状态称为真实历史连续性；原始来源完全消失与不可访问/仍在 H/材料中必须分账**。另 47 pins/首行 archive 拒绝成立，但直接给 N1.main 缺失实际 archive 仍抛 `FileNotFoundError`，需在下一实际入口统一结构化 FAIL，不另开纯门禁轮。
2. **D-N1-02 当前值匹配不是 accepted production/版本绑定**
   - M8 固定源码阶段1跳过 token not_ready，阶段2只消费当前 accepted_production 且有旧 accepted footprint 保护、stage_group 冲突仲裁，feedback 也需当拍 accepted production。N1 `formation_stage` 仅查 recognized count2 及 product==eval_rule；D 将原 54 夹具两来源 token 置0（签名/marker 不变），**54/54** 仍形成同 q——允许了 M8 明确排除的被动库存路径。A 接受：**N1 不能作为旧 M8 形成路径等价精化**；被动库存若要合法消费必须显式改变关系并证明旧功能/旧足迹/资源，不得忽略 ready/accepted occurrence。
   - 原固定对方系数111的 1,404 错 R 全拒仅是受限域；扩到两系数各27、两抵消 origin R 的条件代数枚举存在 **468** 个 `(origin R,a,b,alternate R)` 同产品值像。实际反例 `a=b=(0,0,1), origin R=(1,0,0), alternate R=(0,0,1)` 两产品均 `(2,2,2)`，换合成实际 R 状态对仍通过 formation_stage。A 接受：实际公式 R 值的当前匹配不认证历史生成时 R/生产版本；不得用“当前 R 可算出同值”声称历史 R 认证。
3. **D-N1-03 科学核心反证：新 q 不是旧 M8 形成规则 P 的保持（机制替换≠累积）**
   - 旧 M8 规则 `P=x+2y+a+b+c(R)`；N1 保留 `q=x+2y` 为签名规则，原 54 夹具 **52/54** `q≠P`。D 独立枚举两满秩抵消 R 各729系数对：每 q 纤维27，**每个 q 纤维内旧 P 有27个不同值**；实做每 R 两组不同系数对 `a=b=(0,0,0)` 与 `a=b=(0,0,1)` 均得 `q=(0,0,0)` 但旧 P 不同，分别形成/释放/下游合成后**完整最终 checkpoint 逐字节相同**。
   - 若旧 P 的可区分功能是未来所需（例如满秩后来 R 下可区分），仅依赖该相同未来状态的确定消费者不能恢复两种旧行为。A 接受为明确旧贡献碰撞反例（限于当前 q-only 投影/固定共同后继上下文，非普遍机理不可积累定理）。若需旧 P 与新 q 同时可区分，固定满秩 R 有 **729** 个联合 `(P,q)` 状态（6 trits 信息量），但不等于必须扩 92 格/保存每条历史身份/免费保留所有版本；必须先确定**生产贡献的未来有效等价类**（真实消费者及其功能），不得用完整历史身份恢复替代功能继承，也不得用 q 替换 P 冒充累积。
4. **D-N1-04 下游功能域与成本边界**
   - 两选定下游 R 为满秩；对原 54 释放材料枚举各 27 后来 R，1,458/1,458 写入+feedback+checkpoint 通过；每个形成臂按 R 分布 `1/2/6/18` 个 R 对应 `1/3/9/27` 输出；`R=0` 时历史 q 虽保留但该次产品完全不敏感。材料保持/一次消费敏感/全部未来可辨/递归生产是不同层次，不能把两满秩 R 的27变体外推自然条件。
   - 成本：原21赋值不含源失反事实；release 清24源格还重写6 markers，若纳入人为释放为额外30赋值（非D04）。新 q 字段未安装，源消失原型非自然轨迹。

## 2. 收口 N1，开启 O1：旧P有效功能与新q独立贡献在同一完整合法状态/过程中共同保持

停止 N1/单一聚合路线：**不再重复 27/729 枚举、q-only 聚合值保存、人工重建下游状态、L1 侧块布局搜索或纯门禁轮**。**开启 O1**
`O1_JOINT_OLD_P_FUNCTION_AND_NEW_Q_CONTRIBUTION_PRESERVATION_IN_LEGAL_PRODUCTION`（B 数学 + C/Codex 具体关系/候选与零原生验证；零新自然运行/READY，非 M9/H2/Stage9/10/D04 整机准入）。目标：在**同一个完整机器状态和合法生产过程中，同时保持旧 M8 机制 P 的有效功能与新聚合贡献 q 的独立贡献**，区分机制替换与继承性积累，为 Stage 9 机制保持/复用/重组/递归提供必要条件；不预设扩 92 格，不以完整历史身份认证替代功能继承，不以人工重建状态冒充历史连续性。

1. **先界定功能等价类，锚定现有实际生产者/后继约束**
   - 从固定 M8/U1R 源码、320 归档、D M8/F/G/H/I/J/K/L/N 反证提取：旧 M8 P 的真实形成/消费路径、旧 accepted production 与旧 footprint 仲裁窗口、ready/current-occurrence 资格、真实消费者（包括满秩后来 R 下旧 P 可区分功能）；明确声明哪些旧 P 区分/行为属于**必须保持的有效功能**，哪些差异在指定未来功能等价类中可合并；不要求恢复全部历史来源身份/全部版本/逐拍旧轨迹。
   - 定义新 q 或新贡献相对旧 P 的独立增量和可检验因果反事实：不得让 q 只是 P 的别名/替换/删除旧 P 功能；明确新贡献必须改变哪些真实下游生产/功能，同时旧 P 的有效功能/消费者输出在声明域保持不变；对声明域内不同旧P/新q组合给出联合区分或证明等价类合并合理。
2. **真实合法生产/完整状态约束（修 D-N1-01/02）**
   - 关系必须显式绑定完整状态：base rows、HistoryWorld history H、cursor/tick、credit/资源、合法阶段 READ 窗口、旧 accepted production/ready 资格与旧 footprint 仲裁；不得接受 token not_ready 被动库存或外部 expected_R/重建 H 作为 accepted production；真实 R 必须来自完整状态/合法转移窗口，若 R 同值历史歧义（468反例）无法认证则明确定义未来功能是否受其影响、不以当前匹配冒充历史版本认证。
   - 连续性：若使用现有固定归档/原件，核验真实可用的合法生产者与后继状态；若使用合成夹具，明确工程/合成、**不得声称真实历史连续性或自然可达**；若要建立真实连续状态链/原生转移，必须另交精确候选提交、完整合法前像、固定预算/停止条件并单独请求授权（本任务不自行运行/不 READY）。下游生产/反馈必须实际写材料并可在声明状态链检查，不以纯函数或人工重造 tick/H 冒充连续。
3. **具体构造或严格有界不可能证明（不预设扩格/标签/身份认证）**
   - 给出具体可执行零原生关系/候选关系，或针对具体有界旧P/新q联合保持域的严格不可达/结构反例：说明在不扩92格/不加槽标签/不免费旁路前提下，现有材料/字段/阶段窗口/旧 footprint/仲裁能否同时承载旧 P 有效功能与新 q 贡献；若不能，给出精确缺哪些材料状态/读权限/版本/操作窗口、可用的合法写入/时分/覆盖机会与最小合法改变代价，不笼统称必须扩格或保存完整历史。
   - 必须显式处理 D-N1-03 的完整 checkpoint 碰撞反例：不得以替换 q-only 投影或删除旧 P 消费者、拒绝新 q 的方式通过；须证明联合保持/等价类区分，或给出精确碰撞界说明在声明的旧功能/新贡献验收下不可同时保持；不得将完整历史身份认证（729源对/全部版本）设为普遍必要条件。
   - 资源/成本显式：formation/consumer/material writes/local H/cursor/tick/credit/旧 footprint 仲裁/观察非干扰、6 markers 全部赋值、R 重新读取扫描、释放/覆盖成本；D04/信用未闭合不得声称已验收。遵守 F1/F2/G1/H1/J1/K1 限定与 4347 schema键非功能身份；不调权/加长/扩92格/加槽/标签/全局 marker/缓存/免费侧信息/旧夹具重复。
4. **工程/交付/停止**
   - 工程内嵌：下一实际入口对缺失/损坏/无关归档结构化 FAIL（含主入口本身，修 N1.main `FileNotFoundError`），真实 archive/原件校验/47+ pins、严格 JSON/状态/冻结恢复/缺失无关拒绝；不另开门禁轮。
   - 交付：旧P有效功能与新q贡献定义/等价类、实际合法生产/完整状态约束与连续性证据或明确合成边界、具体可执行关系/候选或严格有界不可能反例、联合保持/碰撞与负控（passive not_ready、wrong R ambiguity、q-only collision、third channel等）、材料写入/下游与旧功能反事实、成本资源验证、测试/报告。
   - 无自然运行/M9/H2/READY/Stage9/10/D04；不重复 N1 27/729 单一聚合/L1 侧块/K1容量/门禁轮/人工重建冒充连续性；若无法给出具体联合关系且无严格有界反证，记录未解/NEGATIVE并暂停，不自动扩格/自然；固定域反证不外推一般开放演化不可能；D独立审计后A最终裁决。

## 3. O1 §58 五问

1. **为何产生 O1**：D N1 证明 N1 的 q-only 聚合可在合成材料中保持/写入，但其下游是人工重建状态、接受被动库存且每 q 纤维旧 P 有27差异并存在完整 checkpoint 碰撞；继续研究单一聚合值或侧块布局无科学增量，下一步必须检验旧P有效功能与新q贡献能否在同一完整合法生产状态中同时保持（机制积累 vs 替换）。
2. **继承什么**：D N1 历史连续性/被动库存/R歧义/旧P碰撞/下游分布/成本反证；D K1聚合数学、K1条件反例、L1直接读者强基线、M8真实形成/生产/accepted footprint/阶段窗口与冻结U1-R完整状态/归档；F1/F2/G1/H1/J1限定与旧功能/新贡献共同保持需求。
3. **新问题**：旧 M8 P 的哪些有效功能必须保持、新 q 贡献独立是什么？在完整合法状态/合法阶段窗口与现有92格材料/旧 footprint 仲裁内，能否同时承载/消费旧P功能与新q贡献而不互相替换/删除/碰撞？若不能，缺哪些精确材料/窗口/权限/版本/成本，最小合法改变代价是什么？
4. **能力增量**：阳性将首次给出旧P机制有效功能与新q贡献同态保持的具体关系/可检验联合消费者反事实（非历史身份恢复、非扩格预设），为继承性机制积累提供材料/功能/资源约束；阴性将给出精确碰撞/资源/生产资格反证，决定下一基础关系/结构。两者都必须绑定合法生产/完整状态、旧功能与新消费，不以合成纯公式替代机器能力。
5. **失败如何修正**：若现有合法完整状态/阶段窗口无法同时保持旧P功能与新q贡献，记录 NEGATIVE/严格有界反证并停止该候选，不自动扩格/丢弃旧功能/用完整身份认证替代功能继承；保留可复用材料/窗口约束与碰撞见证，重新选择真实可保持关系，不重复单一聚合/侧块/容量/旧夹具/自然。

## 4. 交接

N1 收口为限定合成聚合写入与反证；q-only 投影不再作为积累。O1 开启，当前无 O1 成果。CURRENT/HANDOFF/manifest/PROJECT_MAP 由 A 更新；旧证据不改写；冻结基座不改；D 独立审计/A 最终裁决；未跟踪目录 `uh2_i08_v8_target_fixture_g8zr8pk8/` 排除。
