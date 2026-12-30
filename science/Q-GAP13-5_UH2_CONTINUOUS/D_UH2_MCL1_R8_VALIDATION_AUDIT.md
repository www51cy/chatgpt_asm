# D 独立科学审计｜UH2-MCL1 R8 配对后继、成本、接口

- 2026-12-30
- 审计对象 main: `02ca4887a53cb71bb0f8aa36adf2a87b5c199a34`，tree `ee1efda740ca33da69b9e443119a773babe1501e`；A 前置提交 `9bc639469bac34e308a091ce75a6115d24304450`；继承 D `a923865bb9ea1478781b5909c7d3834ce3abdf77`。
- **LIMITED_ACCEPTANCE_R8_PAIRED_FIXTURES_WITH_BLOCKING_INTERFACE_AND_COST_GAPS**。接受有限配对生产与核心位掩码等价实证，拒绝 R8 全闭合/READY_TO_RUN；不批准新自然运行。
- 新增审计不更改 bases、原始生产、CURRENT/HANDOFF，不自任 A 裁决；native=0。用冻结纯助手及受审模型函数执行离线固定夹具，非独立重写整个物理实现，非自然轨迹。

## 1. 身份、来源、A 纠偏
A 文件 SHA256: reset script `0c9d254cf2ab53b0c989b81ac16c27d0653d0f817364b5f98b234d8b794bca95`，result `aca042a56437d39aea8ac69f4e715c1f02a64f3d23f807fd925e6247ea1ac234`，R1–R8 requirements `029bad1972ff6f9fe28f9f21accd631eb568f949fc829c751ff63449067073c0`。C script `a65e24b7aa1f172947aa402a5d19159d630d0fe4751f51f2d0e88ed10cff3e62`，result `ef3a12a678d9cf7d363d6c8be0f854a635e3f3797dd304adc9cf92cf55e391d6`，B math `8f7825db5c21c2ed86b58e95a9669efdad8100b3a4c8b27012cb0b970a51936e`。
A reset 程序在既有认证 archive 上运行，输出逐字节一致：71 次真实清除改变材料历史保留（18 events），1,062 次 H3→X2 状态重置（167 events），其他 0；不构成 1,133 次持久功能积累。
独立新提取 207 个生产对象块，认证 chunk SHA、manifest 条目、CLOSE 锚、event gzip/raw SHA，并继承已认证对象。生产 root/head 外锚边界不变；未全量重新取得 40,001 事件。对全部 191 冲突事件的 t+1 进行 fail-closed 读取，确认 15 个有原冻结 accepted>0，另外 176 个为零。C 的 selection 循环捕获任意异常并 pass 是潜在缺证误接受路径，本次审计没有漏项，但应删除。

## 2. 后继固定夹具
将受审函数从绑定 SHA 的源码 AST 提取原样调用，用认证事件作为固定输入，逐拍核对冻结与候选，不把候选写拼接原历史。15×3=45 对，冻结完整 rows/H/tick/cursor/tape/credit 与原件 45/45 一致，原始 MCL1 与 optimized 在 45 个候选后继步亦同状态/清除/指标 45/45，冻结及候选所有端点为冻结 World/HistoryWorld 合法域。逐项复核 C 45 拍报告的指标和 charged cost 全匹配。

| 事件计数（非功能单位） | frozen | MCL1 |
|---|---:|---:|
| accepted 关系 | 101 | 190 |
| accepted 子体关系 | 25 | 29 |
| accepted 材料写对 | 49 | 63 |
| 材料变化 | 12 | 27 |
| 子体材料变化 | 4 | 14 |
| 孔→三态变化 | 1 | 7 |
| 实际 GET 不同键次 | 580 | 960 |
| 实际材料 GET 不同键次 | 438 | 809 |

7 个填孔全部为 slot1，冻结 1 个（905 fixture, field40）候选保留，在 692/5448/6392/28309/36592 增加 6 个终点填实键（field36; 11,62; 66; 41; 38；field index 包含 st.M=9）。15 对终点中没有冻结已填⇒候选孔；但 6 对终点共有 7 个冻结已填子体键在候选中不同值：1294 f9:1→2；5448 f10:2→0；6599 f13:0→1；24402 f9,f10:2→1；36592 f9:2→0；37016 f9:0→2。不能把更多材料变化当成功能继承或将这 7 项预判为损害；要求以真实后继消费者与因果干预检验实际功能。十五样本由冻结 t+1 活动条件筛选，非 191 总体；不是相对 support-only 或其他仲裁的独立功能优势证明。C 的实际 GET 是每事件 accepted GET 集合基数之和，不是跨事件唯一键；计数不足以证明材料被有效执行或出生。审计 sidecar 留存 45 对 X/H/rows/clear/cost，以便后续直接定位。尚需逐关系 GET/WRITE、retained 及功能对应证书（不是更多总计）。

独立选择敏感性：对全部 191 个认证冲突起点执行各一个配对固定后继，冻结 191/191 完整状态吻合原件。15 个上述活动组的一拍 accepted 79→135、子体关系21→21、子体材料变化2→10、填孔1→6；176 个排除组冻结和候选均 accepted=0，所有十项生产指标为0。191 个一拍对无负向计数差。这排除了“176 个被排除者一拍生产优势/损失被筛掉”的疑问，但未证明其第2/3拍或长期优势。

## 3. 成本
191/191 优化选择、接受、rows、clear、status、abstract composition_cost 与 MCL1/D 相符。570 tuples, 822 combo OR 次与上界 lex 822，核心预扫描 2,397 eligible / 23,801 effective-key cardinalities；naive 5,330/55,288 为已审选集扫描模型。证实数学位掩码恒等式，不接受“完整优化最坏界”的表述：受审函数实际重复扫描 eligible 查 writers、winners，构建/排序字典、base/group mask、解码 clear mask、重构 pvalues，调用 composition，再检查及重建 clear，并计数时再求 eff。
在原样 optimized_compose 的局部 eff 入口插桩 191 事件，实际 8,822 次调用、返回集合基数合计 88,864（包括 mask 预扫描、验证/返回清除重建、统计等；不是 CPU 指令或真实键访问次数，也不含冻结 helper 内部/派生）。故 23,801 只是一阶段模型，不能作为整个实现精确成本，更不能和 naive 核心模型作全程序性能比较。lex 822 是字段数乘元组数上界，非实际短路比较数；位图长度至多 306，需要位宽/工作存储计费。D04 信用换算和全路径最坏界仍阻断。

## 4. 接口及预算
真实验证 692→693 四边界：raw=30,142, requested=30,175；grant 30,141/30,174/30,142 均 CREDIT_REJECT、只扣 29,912、无关系写/clear，纯助手独立重算 H 与输出相等；30,175 正常提交余量 0。关系提交拒绝不是整拍回滚；step99 状态重置为 helper 层夹具，不是完整 model_step 预算拒绝复现。
新增实测反例（从认证 step1 后像注入）：
- H[0][M]=99（非法材料域）和 H[0][E]=0（非法历史行）：state_valid 均接受，model_step 均 COMMIT（Frozen HistoryWorld 拒绝输入）。
- 当前 tape token=0xd800 或 -1：state_valid 接受，后续 physics.input_one 拒绝；完整 tape 边界验证缺失，不能称接口已验证所有输入。
- grant=106496：model_step COMMIT，credit=76584 > GRANT=53248，冻结 World 拒绝输出。
- cursor==len(tape) 是 World 可保存的 EOF 边界；模型入口拒绝可理解为只接受有下一输入的状态，但必须区分合法状态与可执行域。
- state_valid 仅验证形状、整数和 X 合法，没有 HistoryWorld 的 H 合法与 epoch 兼容，未绑定 checkpoint/origin、完整输入身份；应验证完整 World/HistoryWorld、输入与输出，生产 GRANT 不得任意覆盖；预算注入仅作为明确隔离的测试函数。
因此 R8 来源/接口及完整成本均未闭合。

## 5. 下一步交给 A
停止重复 191/270 账本。首先修复上述实证缺陷，完善资源最坏界并与冻结信用单位精化；用同一候选和完整合法输入对 6 个新增子体格与 7 个不同值格开展读者、供值版本、执行/产出目标的配对功能反证，给出保持或替换因果证书；保持 60 格历史生产回归及合法材料表组合。若功能失配需修改候选或拒绝，不能仅增加计数阈值。Stage9/10 未通过，无 READY_TO_RUN、无自然运行授权、旧预算不得复用。

## 6. 复算资产
本目录新增 `verify_r8_validation.py` 与 `verify_r8_selection_sensitivity.py`、两个 gzip 结果及新取原始对象清单。脚本依赖此前 D 审计工作区缓存（audit_v20/v2/increment/v3/recomp/mcl/r8），从工作区根执行；新对象清单中的三元组为 segment、chunk SHA、事件 step，按生产固定提交 `430d3dad4ca6251c861843ed886789826e62d8ec` 的 `data/<segment>/objects/<sha>` 恢复至 audit_r8v/data。受审源码与既有资产通过前序 D 链及源码 SHA 绑定。独立验证不是完全无缓存环境冷启动重建。
