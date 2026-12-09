# §63 SELF-WRITE-COMBINE-V2 — D 独立准入审计

2026-12-09，角色 D。受审提交 995db9ec7880ffe97a93ce40ad4e25506b4d0093；Codex 继承 A 提交 3bf038d83c4889f2a15a96ca06f15808c0e8da26。branch engineering/e1-e2-u1-matrix-contract，Draft PR #1。开工读取 AGENTS/README/CHARTER/CURRENT §63/HANDOFF、§62 已提交审计（0ba8f528f6b853d5ff3758b56c96fad19f23c6b9）。结论 **BLOCKED / NOT READY_FOR_COMPARISON**，核心写点的旧反证已得到实质回应；阻断对象是新增一次性自然计算入口与累积计费证据，不是组合代数或自然生产的否证。按 §63 停止条件返 A，不批准第三版、不启用 68488 自然尝试。

## 1. 本轮真实独立增量
- Git compare 0ba8f52..995db9e：19 路径变化，仅 A 的 CURRENT/HANDOFF/decision、V2 候选和证据；未改冻结 U1/L567、V1 或原 §60 基线。
- 独立从受审 GitHub 源码取 Pool._instr_loop 与 CombineWritePoint._instr_loop，提取方法（去掉末尾空白），在 V2 删除组合谓词/value 选择块与 combine_writes 追加块。JavaScript 实际运算：原方法 5662 字符，候选 6313，逆向还原 5662，完全相等，firstDiff=-1。此为独立源码证据，不是候选 Python 动态复跑。继承层不再在最上层拦截 raw7；代码定义 SelfWriteCombinePoolV2(BootstrapPool, CombineWritePoint)，Codex MRO 记录显示新写点紧贴 Pool，原生包装链保留。§62 1 vs 3 fetch 的源码反证在该结构下已解除；Codex probe 实测报告 3 vs 3、fetch_log/leases 相等，标 REPORTED，本轮未重新调用机器。
- 直接审查 engineering/candidates/test_self_write_combine_v2.py：合法 word 由 raw//3, raw%3 生成，旧 raw1/3/5 为 0201/0210/0212，测试生成器断言字符在 012；原非法词反证已纠正。按源码重计四组单槽 fixture：18+6+26+6=56，所有 8 个非目标 WRITE 别名均有合法 fixture。verify_v2.json 报告真实 READ→程序组合自写→后继 READ（1+1→2）、非空 combine_writes 检查点恢复、跨类拒绝、CSV 及 forced identity 三拍通过；这些动态结果限于人工夹具，REPORTED；同址 READ 见证不能证明两份独立历史贡献。没有新自然科学证据。
- GitHub push CI 48308593090、PR CI 48308618466 API 均 completed/success，既有工作流回归状态 PASS；未独立复跑其日志或 V2 fixture，不把旧 CI 当 V2 自然准入。
- 读取 §60 base_u1.json：68488 attempts、last_completed_tick 68487、7 births、input SHA、states/events hash 与新版协议声明吻合；远端目录存在 base_u1_events.json.gz (679372 bytes)、base_u1_states.jsonl.gz (5310657 bytes)、ckpt。此仅 summary/目录身份核对，未对压缩原始账本重新解压散列，未认证原 ZIP/全 tape 或 119 源文件原字节；保持 OPEN。

## 2. 决定性自然执行入口反证（FACT: 静态源码）
受审 artifacts/U1_FUTURE_STATE_CLOSURE/self_write_combine/v2/run_natural_v2.py，natural_protocol.json。HANDOFF §63 继承 §62 的一次独占运行、调用前持久计数（失败计费）、首次异常/关键证据断裂即停、完整起终/必要中间 checkpoint、原始关系端点、原包与基线验证。不因核心写点修复而豁免。
1. run_candidate 使用 outdir.mkdir(parents=True, exist_ok=True) 和 ckpt.mkdir(exist_ok=True)，gzip.open(...,"wt") 与 summary write_text 均可覆盖；main 的 RUNS.mkdir 也是 exist_ok=True。没有独占一次性运行标记或拒绝已存在候选目录，entry["one_time_invocation"]=True 只是自报。两个顺序调用可各构造 fresh pool 并重用同一目录，覆盖首轮原始证据。未实际调用自然 runner；这是确定性的控制流反例，不宣称已发生重跑。
2. 自然 loop 先 pool.step(t)，后 attempts += 1；attempts 仅进程内变量，无调用前持久化尝试记录。如果首拍 step 在部分副作用后抛异常，attempts 仍0，except re-raise 后只执行 finally 写 list 事件，summary/manifest 不会执行。失败尝试及完整终态不能按协议封存；一次运行额度与证据链不能认证。此问题直接关系到消耗唯一自然计算机会而不可复核。
3. 只在 t=4096,16384 capture_checkpoint；没有 initial/terminal 完整 checkpoint，terminal=ns(pool) 仅节点字段。finally 只导出 vars(pool) 中 list 类型；validated(set)、leases(dict)、reg_source(dict) 不在事件流内，非节点动态关系端点缺失。逐拍节点及组合记录是有效采集，但没有逐拍关系/必要证据断裂检查，协议 stop_conditions 也省略关键证据断裂。不能据此认定旧新组织共同作用可独立重建；不要求通用平台或全部历史 OPEN 关闭，只核本次明确必需项。
4. preflight 仅 if ZIP.exists()/if FULL.exists() 检查原包与全 tape；两者均缺时可继续。base 仅比较 base_u1.json 自报 attempts/states_hash/events_hash、检查 states 文件存在，不校验实际 events 文件存在或实际流散列/完整性、checkpoint 身份；因此基线事件文件缺失也能通过此段。后续 factual_paths 只读取 states，不能补证。自然协议固定身份与已读基线 summary 相符，不等于实际原件认证。
5. natural_protocol status=PENDING_D，runner 自身未检查 D 授权；角色约定可由执行者外部核对精确提交，故不把此单项作为独立阻断；但明确的一次性执行和持久计费必须落实，当前不成立。

## 3. 工程累计预算证据
attempt_ledger.json 的 captured runs 为 A fixture 56 + harness 6/14；累计 A 两次112，harness 两次10/28，总122/28。若两次 harness 均完整按最终版6次，单槽应为124（仍<=128）；10可能是早期少执行2次，但中间运行未逐项留账，不能独立确定。该文件明确“intermediate runs were not individually logged”。A fixture execute 和 harness 仅内存计数；日志只有末次运行总数。HANDOFF 要求调用前持久计数或独立可审计尝试日志；累计真实性 OPEN/证据义务未通过。没有证明预算超额，也不把122当本轮 D 实测。

## 4. 分账与交接
PASS（限定）：冻结差异、单写点源逆向等价、合法别名 fixture 生成、旧 CI 状态、基线 summary 身份一致。REPORTED：Codex 动态3/3 fetch、9组合、真实来源、非空 checkpoint/CSV、forced identity。FAIL：自然入口独占一次执行、调用前失败计费与异常封存、完整起终 checkpoint 与关系证据采集、实际基线/原包必需校验路径。OPEN：工程累计实际计费、完整原件散列、候选动态独立复算、自然生产及贡献保持。D 零机器 step/fetch/恢复、零反事实、零自然比较；实际仅 GitHub 读取/差异/CI 状态和 JavaScript 源复原/静态算术，没有重复消耗夹具预算。
V2 源码构造应保留；组合科学假设仍未检验。9a 有限证据保持、9b/10 未证。按 §63 HANDOFF 若仍 BLOCKED 则终结本候选，返回 A 最终裁决，不自动第三版或新门禁平台、不改公式/输入、不重跑原生基线。未修改冻结件/候选/CURRENT/HANDOFF、不合并 PR。建议 A 区分已解决的机器写点与未能可靠执行的科研入口，而非将工程失败解释为自然机制不可达。