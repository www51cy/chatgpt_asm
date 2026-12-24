# U1R-CLR-1 · U1-R 可消费潜伏材料历史基础组合候选（v2 审计边界修订，零转移）

- 角色：A；修订基线 HEAD：`983db647cc0b014acb0c8e19e0ecdd91bb66f141`。
- 性质：**同一 U1-R 工程谱系内的版本化基础组合规律候选源码**，不是外围数学模型或预置程序夹具；未替换当前 `u1r.step`，冻结核心 7 源码/2 ROM 未改；**零转移执行、零自然运行、零旧 F/能力/观察/恢复后续拍宣称**。
- 源码：`bases/U1-R/src/u1r/combination_v1.py`（当前 SHA、边界与种子 identity 见 [candidate_prereg.json](candidate_prereg.json)）；零步构造：[construct_candidate.py](construct_candidate.py)；有限验收协议：[finite_validation_prereg.json](finite_validation_prereg.json)；校验和：[SHA256SUMS](SHA256SUMS)。

## 1. 候选规律（CLR-1）与审计修正

在冻结 U1-R 的同一物理/状态行 schema 上，候选只版本化历史基线的跨拍规律；`step_latent` 是候选入口，要求 `CLR1World` 状态类型，`advance_latent` 是候选无观察入口；旧 `u1r.step` 仍要求普通 `HistoryWorld`，两入口不接受对方恢复出的状态。

1. `prepare(base)` 使用冻结 INPUT/AGE/GATE、derive、资源与 offered 关系；`X` 为物理准备后、组合前快照。
2. `delta = {(j,k): H[j][k] != X[j][k]}`；关系按冻结 `reads∩delta` 条件激活，按冻结冲突拒绝/并集写/Q 组合。
3. **读清规则（AUD-156）**：accepted relation 的 `reads` 命中的 delta 键在本拍从潜伏基线清到 `X`；`reads` 包括写目标旧值读取。事件同时记录 `latent_cleared`、`accepted_write_keys`、`accepted_noop_write_keys`，并标明这只是**物理 accepted-read clear**，不是有效功能消费的证明。
4. **保留的真实边界（AUD-154/155/157）**：未被清、槽状态/epoch稳定、且当前 `X != H` 的材料格才保留旧基线；若之后物理 `X` 回到与 `H` 相等，差异自行消失，不是“未消费永远保持”；每格只保留一个基线值，不保留中间加工序列；新写是否进入下一拍 delta 取决于下一拍物理准备/生命周期是否保留它，**P3 不是无条件整机定理**。
5. **重置/合法域**：free、槽状态改变或 epoch 改变的槽整行重置到当前 `X`；控制/时间字段始终取 `X`，仅 92 材料格可保留潜伏材料；历史仍通过 `HistoryWorld` 合法域校验。
6. **成本（AUD-158）**：每拍新增固定抽象费用 `LATENT_RETENTION_COST = C×92 = 276`。事件明确区分 `requested_cost`、`charged_cost`、四项 `cost_components_*`、`uncharged_requested_cost`、`compare_cost_charged`；正常路径 `requested==charged==base+fixed+compare+latent`，`CREDIT_REJECT` 路径实际扣除 `base+fixed+latent` 且 `compare_cost_charged=False`；276 仅为抽象计费，拒绝处理/完整 D04 成本精化仍标 OPEN。
7. **执行身份（AUD-159）**：新增 `CLR1World` 包装类型；检查点 `U1-R-G1-CLR1/v1` 绑定 `candidate_id=U1-R-CLR-1` 并恢复为 `CLR1World`；候选入口拒绝普通 `HistoryWorld`，旧入口拒绝 `CLR1World`；legacy checkpoint 与 candidate checkpoint 互不接受。

不新增字段、格、指令、opcode、目标/评分特判或观察写权限；不预装注意力/关系模板/语义映射。冻结源码与固定 ROM SHA 由构造脚本核验。

## 2. 保留 / 修改 / 放弃 / 新增清单

| 类别 | 内容 |
|---|---|
| 保留 | 3 槽×102 字段、92=48内容+44程序三态格、冻结 INPUT/AGE/GATE 与 ROM、derive 词窗/守卫、`reads∩delta` 激活、冲突拒绝/并集/Q、GRANT/抽象资源组件、完整 `HistoryWorld` 行 schema 与只读观察投影 |
| 修改 | 历史基线语义改为有限潜伏材料基线；accepted-read 清键；稳定槽未清键保留至 X==H/重置；固定成本 276；独立候选状态/检查点/入口身份；成本账本分栏 |
| 放弃 | 无（原 `u1r.step` 不变；候选为版本化独立入口） |
| 新增 | 无新物理字段/单元/指令；候选模块 `combination_v1.py`、`CLR1World` 与 `U1-R-G1-CLR1/v1` 检查点封装、潜伏事件账本、有限验收协议 |

## 3. 零步构造结果与未验证边界

`construct_candidate.py` 在任何转移前核验冻结 7 源码、2 ROM 与候选模块 SHA，并构造两个合法种子（均用 `CLR1World` 包装、未调用 `step_latent/advance_latent/u1r.step/prepare/derive`）：

- `free_seed`：三槽 free(0)、history 相同；合法但为惰性空状态（无活跃槽，不能自然启动）。
- `active_latent_seed`：slot1 `E=1,S=2,P0=0,R0=0`、92 格全 0，history 仅 cell0=1；是公开工程种子，不是原始空白。两枚种子均完成候选 checkpoint roundtrip 精确校验，且候选 checkpoint 与 legacy 不同。

**尚未执行**：候选任何转移、自然运行、P1—P4 动态证据、旧 F 工程回归与 Q-GAP13-2a 1040×12 旧 K/Y/D 域、观察/无观察配对、保存→恢复→后继逐步等价、完整资源/Q/拒绝成本细化、原始空白开局验收。**不宣称**旧能力保持、新功能、机制复用/重组/递归积累、92 格最优或阶段 9b/10。

## 4. 有限实际机器验收协议（[finite_validation_prereg.json](finite_validation_prereg.json)）

已固定为协议（未固定执行种子/未执行；执行前须另立 D 审查的精确种子+预算预注册）：
- T1 延迟激活：相同种子下候选是否产生 legacy 不能产生的具体 later accepted/写/任务结果；**仅历史差异数量增加不算成功**；
- T2 差异抵消：X 回到 H 时差异自行消失；
- T3 同值读清：accepted 读清与有效功能消费分账，记录 no-op 写；
- T4 材料再生成：下一拍物理阶段保留/覆盖新写的条件检验；
- T5 旧 F 保持：冻结 `verify_single_engine.py` 与固定 Q-GAP13-2a 1040×12 K/Y/D 分账；
- T6 观察/恢复：配对完整状态/事件与 checkpoint 恢复后续拍等价；
- T7 资源成本：正常与低信用/拒绝路径 ledger 恒等式，276 抽象边界不冒充 D04 精化。

执行前必须冻结精确合法种子 JSON、固定拍数、legacy/candidate 匹配臂、预期事件/摘要/成本、总转移预算与停止条件；禁止事后挑种子、调阈值、重跑或把离线搜索结果算作机器能力。

已据此生成精确预注册 [exact_validation_prereg.json](exact_validation_prereg.json)（v3 SHA `6e1d08504ad8d375604e8fcbf706bb197b028a99fe48712eec38de204994cb73`）与种子构造脚本 [build_exact_validation_prereg.py](build_exact_validation_prereg.py)，直接纳入 AUD-161—171：固定合法种子（含 AUD-166 的 `S_isolated_latent_write`、AUD-168 的 `S_cancel_probe`）、21 次新候选/legacy 转移预算、T1—T8 对照与 stop conditions；T8 另绑定 25,880 次固定旧域调用执行器 [t8_old_f_runner.py](t8_old_f_runner.py)；精确预注册直接绑定两固定 ROM SHA，零转移构造校验通过。

**AUD-166/168/169 关键修正（尚未执行）**：
- T5 改为 `S_isolated_latent_write`：第1拍两个 WRITE 对 A cell0 冲突全部被拒，accepted=[]，只有 CLR-1 保留 A cell0=1；第2拍 B 的 TTL 释放只改变 A 关系不读取的 B 字段并移除冲突，A 的窗口词/P0/R0/控制均不变；静态预测候选以保留的 A cell0 delta 接受 WRITE 并写 cell0=2，legacy 无 accepted/无 base 变化；这是隔离 CLR-1 保留律的必要性，而非原机器下一拍词差激活。
- T2 改为 `S_cancel_probe`：固定 SHA48 内容模式使第2拍 gate 写 cell0=1，与候选保留 H=1 相等，cell0 从候选 delta 消失且无 accepted clear；legacy H 保持0且仍有 cell0 delta。
- T7 改为从 T5 第1拍后真实潜伏状态保存/恢复 CLR1World 检查点，再续算第2拍并与不中断 observed 路径逐事件/状态比较；无观察路径只比较完整状态/credit。
- T8 旧能力执行器固定 Q-GAP13-2a 1040×12 配对及 920 状态重放总 25,880 次调用；按 K/Y/D 功能与 +276 声明成本分账；仍为待 D 准入脚本，未运行。
- T6 U10 69-offer 种子在 CLR-1 下静态请求/实扣 47,291≤53,248，预期 COMMIT（credit 5,957；legacy 47,015/6,233）；不降低初始信用、不改 GRANT、不宣称拒绝路径。

**v3 / AUD-172—178 修正**：
- AUD-172：T2 时刻字段显式化：legacy step2 `history_before_cell0=0`、delta 含 cell0、`history_after_cell0=1`；candidate `history_before=after=1` 且 delta 不含 cell0；不再用含糊 `legacy_history_cell0`。
- AUD-173：T5 阳性仅能解释有限“潜伏保留→延迟激活→实际写入”，不证明产物后继复用、机制保持/重组/递归积累。
- AUD-174：T8 输出将 G1 与 formation 分开统计；formation 对比包含 `formation_trial` 额外许可/128 预留，明确不能单独归因于 CLR-1。
- AUD-175：T8 结果同时保存完整 `combined_counts` 与每 law 计数（functional_diff_total/old_functional_loss_total/new_candidate_difference_total/alternate_path_only_total/rows/accepted/reject），样例上限20与完整计数分离。
- AUD-176：T8 任何异常立即停止并写出含已执行调用/阶段性计数的 FAILED 证据、非零退出；不再 continue。
- AUD-177：T8 运行前直接核验两 ROM SHA。
- AUD-178：一次性执行与授权真实性仍属外部提交/信任边界，不开特殊物理分支。
- **分开准入**：v3 明确 `small_validation_21`（T1—T7，21次）与 `T8_old_f_25880`（25,880次）为独立准入单元；T8 缺陷不阻断小规模21次独立 D 审查。

精确预注册仍未执行；所有静态预测均待独立 D 准入及用户授权后以固定预算核验。

## 5. 停止与下一步

- 接受 AUD-154—160 的全部静态边界，不再以旧 v1 的“未消费一直保留/P3 无条件成立/读=功能消费”表述授予正面解释。
- 停止 RM 系列局部修补与外围数学模型/桥接主线；CLR-1 保持零转移冻结待审。
- 下一步仅由独立 D 审查 v2 源码/边界/cost/身份隔离与有限验收协议，决定是否准入精确有限种子预注册；未获 D 准入与用户明确授权前不得调用任何候选转移或自然运行。若未来执行出现任一反证/旧 F 损失/观察或恢复不等价，停用保留证据，不调参/不重跑/不改冻结核心。

## 6. 实际执行结果（2026-12-23，21 次固定转移，PASS_SMALL_VALIDATION_21）

按独立审计对 `small_validation_21` 的 PASS 结论归档正式准入/用户授权后，执行固定 runner：
`run_small_validation_21_after_admission.py`，**实际 21 次候选/legacy转移**，结果见 [small_validation_21_result.json](small_validation_21_result.json)（SHA256 `ebbf98581bab8aa1d4a98aafb6f2a4a6eb67a2311705e44cfa406af3c50bbc1f`），状态 `PASS_SMALL_VALIDATION_21`。全部静态预测字段、种子/源码/ROM SHA、候选 checkpoint restore、观察配对与恢复后事件等价断言通过。未运行 T8 25,880 旧域对照、未运行自然。

实际结果摘要（均迹于 result JSON）：
- **T1**：S_latent_filler 候选 H cell0 保留1、legacy 清为0；base无变化、accepted空；候选cost 18136/credit35112，legacy 17860/35388；仅保留边界。
- **T2**：S_cancel_probe 第1拍 WRITE 写cell1=2；第2拍 gate 实测写cell0=1（`[[1,0,0,1]]`）；候选第2拍 history_before cell0=1、delta不含cell0、history_after=1；legacy before0、delta含cell0、after=1；两者base changes=[]，accepted WRITE；证明候选差异因X回到H而消失且非read-clear。
- **T3**：S_same_value_read accepted READ 同值写 R0=0（`accepted_noop_write_keys`记录），候选 latent_cleared cell0；base changes=[]；H cell0=0；记录读清与功能消费分账。
- **T4**：S_write_regen step1 accepted WRITE 写内容 cell0 0→2；step2 delta记录见JSON（候选/legacy均含[1,9]）；验证物理再生成条件，不作无条件承诺。
- **T5（隔离因果）**：S_isolated_latent_write step1 双WRITE冲突 `[[0,9]]`、accepted空；候选 history A cell0=1，legacy=0。step2 B释放（age_releases [1]）；候选 delta含[0,9]→accepted WRITE，base changes `[[[0,9],0,2]]`，cost24801/credit28447；legacy delta不含[0,9]→accepted空、base changes=[]，cost24525/credit28723。实际机器确认 CLR-1 潜伏保留是唯一必要激活差异；科学范围仅限有限延迟写入，不证明后继复用/机制重组/递归。
- **T6**：S_u10_69offer 实测 offered69、base45920、compare483、候选charged47291/credit5957、legacy47015/credit6233，双方COMMIT；未触发CREDIT_REJECT，不宣称拒绝路径。
- **T7**：S_isolated_latent_write `advance_latent` 两拍完整状态/credit与observed reference逐拍相等；T5第1拍后候选 latent H 检查点恢复后续算第2拍事件与状态（digest c2705c…）和不中断路径完全相等；观察非干扰与动态恢复通过。

边界：T8旧域25,880对照尚未运行，旧能力保持仍待独立验收；本轮不称新机器整体能力/自然/阶段9b/10。

## 7. AUD-182—186 证据补档与独立复核（零新转移）

- 补档脚本 [verify_small21_evidence.py](verify_small21_evidence.py) 仅读取已冻结结果JSON并调用无转移的 checkpoint restore，不重新执行任何机器转移；输出 [small_validation_21_evidence_verification.json](small_validation_21_evidence_verification.json)。
- **AUD-183 完整后继状态并非丢失**：原事件JSON的 `image` 字段含完整 `CLR1World` image；已从中无损提取并验证完整候选检查点：
  - [T5 step1 latent checkpoint](small_validation_21_t5_after_step1_checkpoint.json)（SHA `f82255ad91874a84e8a0ca0d471ea852269184738008c6eb9e0d1ce0fab46475`，digest d3440ce…）；
  - [T5 final checkpoint](small_validation_21_t5_final_checkpoint.json)（SHA `c4c73fa97b85792c9beee561d5390190f94eeab25d57e8eff6e325f1f1a741b7`，digest c2705c20…，A cell0=2）。
  - `restore_clr1` 恢复后 digest 与存档一致；T7恢复事件 image与T5最终image完全一致；无需重复实验。
- **AUD-184 覆盖范围**：runner未逐项断言的 T4 legacy 成本/状态后补从JSON直接核验为 COMMIT/credit35379，与对称预期一致；结论表述限定为“执行器断言+后补静态核验”。
- **AUD-185 无观察状态**：runner执行时仅保存 equality 断言，未单独落盘原始无观察对象；已生成 [unobserved derived evidence](small_validation_21_unobserved_derived_checkpoints.json)，明确标注“derived equality, not independent second capture”，其完整相等状态由已存档 T5 checkpoints 给出；后续执行若需独立无观察checkpoint须直接落盘。
- **AUD-182 元数据更正**：原结果JSON SHA `ebbf9858…` 保持不变；其 `boundary` 为从 exact v3 继承的旧 v2/zero-transition 文案；新增 [metadata correction](small_validation_21_metadata_correction.json) 说明实际已完成21次、T8未执行，并保留 exact v3 SHA 绑定。
- **AUD-186 授权真实性**：由A转录的D准入/用户授权文件仍属外部提交/信任边界，不作密码学或自动认证声称；原始用户指令与独立审计来源保留。
- **独立读取核验**：T5 第2拍候选 reads∩delta=`{ [0,9] }`、legacy=`{}`；候选accepted=`[WRITE]`、relation_changes `[[[0,9],0,2]]`；legacy均空；仅从已归档事件重建，零新机器拍。

## 8. SCI-AUD-187 后继寿命边界与待D一步预注册（零转移）

- 只读恢复 T5 最终检查点（SHA `a07d456a…`，digest `c2705c20…`）核验：`tick=40001,cursor=2,credit=28447,tape=(ABSENT×3)`；A `E=1,S=2,BORN=1,cell0=2`，history cell0=0，年龄 `tick-BORN=40000=TTL`；下一 token=ABSENT。
- 固定物理 INPUT→AGE→GATE 顺序下，下一正常拍 AGE 先释放 A，offered/accepted=0，材料值2被 free 行 HOLE=3 取代，不能直接称后继复用阳性；详见 [生命周期证据](small_validation_21_successor_lifecycle_evidence.json)。
- 已固定待独立D+用户授权的2次调用边界测试 [successor_lifecycle_prereg.json](successor_lifecycle_prereg.json)：预期 `age_releases=[0]`、三槽S=0、A.cell0→3、status COMMIT；候选 cost/credit=18136/35112，legacy=17860/35388。本轮执行0次；不得修改归档BORN/TTL/tape/程序材料冒充原检查点连续演化。
- T8执行器按AUD-179—181修正：粗活动代理≠功能身份、严格差异与activity proxy分栏、样例带state_digest+完整旧端口/事件、attempted/completed调用计数与失败证据；未执行25,880对照，待独立D准入。

## 9. AUD-188—193 最小准入收口（零执行）

- 生命周期预注册 v2（SHA `c6f72530…`）明确 legacy 对照为 `candidate_checkpoint.inner` 完整 `HistoryWorld` 投影（全 base/history/profile/tick/tape/cursor/credit 保持；相同状态不同物理规律对照，非legacy自然连续历史）；精确执行器 `run_successor_lifecycle_after_admission.py` 已交付/编译，硬绑定 prereg/checkpoint/源/ROM 与 D/用户准入字段，固定2次调用断言，未执行。
- T8 runner（SHA `aa1d3138…`）按 AUD-189—193 修正：D准入绑定执行器SHA与`ADMIT_T8_OLD_F_25880`、用户授权绑定T8及`budget_calls=25880`、重放completed先于摘要比对、投影摘要改名`old_domain_state_digest`、结果显式`old_f_functional_preservation_verdict=NOT_DETERMINED_BY_THIS_FIXED_SCREENING`；25,880预算不变，未执行。

## 10. AUD-194—196 修复与生命周期2次实际结果（52b11ec…）

- 修复T8 runner未定义`executor_sha`/旧准入未落地：当前执行器SHA `f167d51b…`；D/user新schema+executor/prereg/budget绑定；旧schema/错误executor入口拒绝exit1；T8 25,880未执行。
- 修复生命周期runner绑定executor SHA与用户prereg/budget2；预注册v2新SHA `1fceb025…`，runner SHA `8f53b7e4…`；错误executor拒绝exit1。
- 归档D/用户凭证后实际执行2次转移：`PASS_LIFECYCLE_BOUNDARY_2`，结果JSON SHA `79509a7333221ce6d9e9376adfefb5902a54654eee55367ad3c37da00bf3f54b`。实测tick40001 token ABSENT、cursor→3、age_releases[0]、offered/accepted空、status COMMIT、三槽free E[1,1,0]、A.cell0=3、候选cost18136/credit35112、legacy17860/35388、history_after=X free rows。
- 候选完整终态digest `52b11ec88c5398610f0db1dbcd0c4bfa00b3e06335467b7b3b6983903f31de8b`；完整检查点 `successor_lifecycle_final_checkpoint.json` SHA `5823145b…`。仅确认该夹具直接续算寿命边界阴性，不外推所有产物或开放进化。

## 11. 生命周期实测收口与 AUD-197—200（零新转移）

- 独立复审接受2次实际生命周期结果为有限实证：T5直接续算为阴性并结项，不重复该实验；结果不证明所有CLR-1产物无法发展。
- AUD197：D/用户凭证由A转录，保留外部信任边界；AUD198：one_shot无持久化防重复，由外部治理/禁止重跑约束；AUD199：按审计暂不改地图，阴性结果入CURRENT/HANDOFF/本记录，后续综合入S01；AUD200：终态只读证据见 [successor_lifecycle_postconditions_evidence.json](successor_lifecycle_postconditions_evidence.json)：tick40002、cursor=3=|tape|、H=X、S=[0,0,0]、E=[1,1,0]、A.cell0=3、credit35112；下一正常拍EOF，不能重复续算或人工延寿/加驻留体冒充连续演化。
- T8 限固定旧域严格差异筛查科学准入通过（执行器 `f167d51b…`，prereg `6e1d0850…`，预算25,880不变）；本轮**未执行**，缺正式D执行准入文件与用户对T8/25,880明确授权。下一步仅在授权后执行一次；随后综合§159/178/180/R5B与CLR-1正反结果形成下一基础组合构造命题，不再延续CLR-1历史保持时间或局部夹具。

## 12. T8 固定25,880次实际执行结果（一次性完成，STRICT_DIFFERENCES_FOUND）

- 继承远端归档D准入/用户授权后，本地固定归档存在并核验通过；实际执行25,880次（重放920+candidate12480+legacy12480，attempted=completed），无异常/CREDIT_REJECT。结果JSON `t8_old_f_result.json` SHA `4dbc369390ccf721aba20bbdb53d8d8c44d1ec563b5198603d9ac272d0424f65`，最终状态 `T8_EXECUTION_FINAL_STATUS.json`。
- 固定1040×12=12,480对：G1 4,320对严格K/Y/行/status差异0、history-only3,905；formation 8,160对严格差异593、行差469、accepted差593、history-only6,835；合计严格593、history-only10,740，strict diff均属双方activity proxy存在，候选/legacy/credit reject均0。
- 成本差：10,573对为+276；1,907对在formation侧负差（formation_trial额外许可/128预留在CLR1费用口径中的差异），不可单独归因CLR1。
- 科学边界：G1固定域内无严格旧端口差异的有限筛查；formation差异与formation_trial规律混淆，不能判完整旧F保持/损失或递归/自然；`old_f_functional_preservation_verdict=NOT_DETERMINED_BY_THIS_FIXED_SCREENING`；一次性额度已消费，禁止重跑。

## 13. T8 结果综合与 AUD-201—207（零新转移）

- 接受T8结果限定：G1无严格差异仅固定域有限筛查；formation严格差异593与formation_trial额外许可/128费用混淆；仅20严格差异样例逐项保存，余573只存汇总（AUD-204更正，禁止补跑）。
- 状态优先级（AUD-205）：`T8_EXECUTION_STATUS.json`为历史BLOCKED轨迹；`T8_EXECUTION_FINAL_STATUS.json`与`t8_old_f_result.json`为权威最终状态，见 [T8_STATUS_SUPERSESSION.json](T8_STATUS_SUPERSESSION.json) 与 [T8_EVIDENCE_BOUNDARY_CORRECTION.json](T8_EVIDENCE_BOUNDARY_CORRECTION.json)。
- PROJECT_MAP更新v0.5 DRAFT（snapshot 3f8bfd85）：§4.2/S01/GAP-13纳入T5生命周期阴性、T8实际筛查与综合后基础问题；48节点/89边不变，GAP-13 OPEN，坐标S01。下一主线不是CLR-2/3局部修补，而是综合§159/178/180/R5B等资产反推最小单元在有限生命周期内的基础组合结构；未预注册/D/用户授权前不执行。

## 14. AUD-208 摘要修复与 AUD-209 CB-1 实际基础组合构造（零转移）

- AUD-208：更新 [T8_STATUS_SUPERSESSION.json](T8_STATUS_SUPERSESSION.json) 的最终状态哈希为当前 `a6c4c6fb…`，并同步历史/结果引用；T8结果与最终状态字节不改、不重跑。
- AUD-209：在同一 U1-R 包新增源码 `bases/U1-R/src/u1r/base_composition_v1.py`（`U1-R-CB-1`，冻结7核心/2ROM/旧入口不改），仅改变同目标字段 distinct 写值的组合律：单值幂等、异值集合写 `sum(V) mod 3`，每冲突字段抽象成本+4，独立CB1World检查点；不新增字段/指令/目标D与K，也不纳入CLR-1潜伏历史律。零转移构造两合法种子并验证checkpoint；静态预注册 `S_conflict_compose`（候选合成写2 0→2/accepted2/cost24541 vs legacy冲突全拒/保持0/cost24537）与 `S_no_conflict_control`（双方写2/cost17869）。未执行任何转移，待D与用户授权；结果见 [base_composition_v1/RESULT.md](../base_composition_v1/RESULT.md)。

## 15. CB-1 v2 按 AUD-210—215 修订（零转移）

- 接受HOLD，不申请CB-1执行；在同候选源码修复材料域限制：仅 `M..BORN-1` 92材料格做 Z3 异值组合，非材料冲突保持冻结拒绝并整条拒绝；事件分 `participating/composed_attempted/committed/committed_writes/raw_write_realization/necessary_contributors`，不再用含混accepted；成本分requested/charged/compare_charged/composition_requested/charged。
- 预注册v2扩6种子：{0,2}冲突、无冲突、{1,2}互补both/onlyA/onlyB、非材料冲突负控；`C({1,2})=0`为互补判据，onlyA=1/onlyB=2；非结合性(1⋆1)⋆2=0≠1⋆(1⋆2)=1保留边界。
- 源码SHA `50322004…`，checkpoint `U1-R-G1-CB1/v2`；零转移构造通过，未执行机器/自然；旧F/下游消费/完整成本待D与执行。详见 [CB-1结果](../base_composition_v1/RESULT.md)。

## 16. CB-1 v2 有限代数审计与 HOLD 维持（零转移）

- 独立逐条复核AUD-209—215后维持CB-1 v2 HOLD、不增CB-2。有限枚举81个三态集合组合律：Z3 sum非结合（(1⋆1)⋆2=0≠1⋆(1⋆2)=1）；二元交换幂等结合律27个，n元一致后9个（6全序半格无novel pair +3 V半格需选bottom/novel pair）。见 [CB-1代数结果](../base_composition_v1/composition_algebra_result.json)。该边界不否认一步集合假设，但禁止递归/任意分组及“Z3由历史唯一导出的”声称；旧F/后继消费/成本/D准入仍未验，候选执行0。

## 17. CB-1 v3 补处理 AUD-216—219/222—223（零转移）

- v3源码SHA e037987a…/checkpoint U1-R-G1-CB1/v3：材料冲突只对0/1/2 Z3组合；含HOLE/非三元值的冲突不可组合并整条拒绝写者，事件分列nonmaterial/nonternary冲突；attempted vs committed参与与合成结果分账；onlyA/B单窗口工程负控记录准确3格差异；历史压缩/非结合性/局部必要非全局必要边界写入；不选择V半格/CB-2，不执行。详见 [CB-1结果](../base_composition_v1/RESULT.md)。

## 18. CB-1 v4 AUD-225/226修复、后继消费链与固定16次预注册（零转移）

- 源码SHA6b261bfd…/checkpoint U1-R-G1-CB1/v4：保留raw offered（AUD225）；事件before用CB1World身份、before_inner另列（AUD226）；新增S_successor_chain两拍链（{1,2}→0后代READ写R0 2→0，legacy停滞）；固定16次预算runner与D/user绑定已写，未执行；7合法种子零转移构造，CB-1仍HOLD，旧F/下游材料生产/完整成本待验收。详见 [CB-1结果](../base_composition_v1/RESULT.md)。
