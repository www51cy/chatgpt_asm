# D 方法独立增量审计｜AUD-1041—1044：SET0 继承启动修订复算与证据身份

- 受审 main：`74067f7d892a6f8907e029c83b5f1e640bef5b00`；上轮D：`b8a16eafb6dbb00868c2f7930938714d054aa423`。
- 裁决：**LIMITED ACCEPTANCE — CALCULATIONS REPRODUCED / REJECT TWO CONTROL METADATA FIELDS AND AMBIGUOUS STATUS / NO NEW SCIENTIFIC CAPABILITY / NO NATIVE ADMISSION**。
- A已接受AUD-1036—1040实质正反证和三个后继科学约束；本轮主要是对既有证据的继承和纠偏，不是新的整机能力。接受修订计算及A关于继承差异、已有SET0激活、field31无生产性后继和旧功能替换的科学裁决。拒绝两处错误初始差异清单，要求清除仍表达种子无关的机器可读状态和未限定文本；历史审计须按其固定输入提交恢复，不能把历史文件原位更新后的新版本当作旧证据。冻结物理、A结果、CURRENT、HANDOFF及原始证据均未修改。

## AUD-1041 原件身份与复算

- 相对 `b8a16eaf` 仅1个提交5文件发生变化：CURRENT、HANDOFF、A裁决、候选程序和结果；全部远端Git Blob逐字节一致。根README、CHARTER、AGENTS、GOVERNANCE、PROJECT_MAP亦按受审提交核对。
- A新版程序SHA256 `561f4fbc79fce4ca14161d6d8d1be636bad55e20de13801245616dbd005690f0`、新版结果SHA256 `1f231835cedc7b82a2cc3b76efc90c7055e9f45b871ebbb51a5f729fb559f9da` 与A裁决一致；PYTHONHASHSEED 17、314复跑均与远端结果逐字节一致。候选原始完整检查点身份和前轮A阶段轨迹保持。
- 以D独立组合/H保留实现重建12分析分支、各10阶段及额外局部因果配对；不调用A stage_pure、不调用冻结原生转移入口。独立新版程序以两seed复算结果逐字节一致。

| 核验 | 实测 |
|---|---:|
|原始文件|45/45|
|原始manifest|44/44|
|冻结文件锁|18/18|
|原始检查点恢复|11/11|
|完整原始后继检查点|10/10|
|原始字段|90/90|
|上轮候选阶段及永久切控字段|110/110|
|新增修订字段|41/43|
|独立分析分支/阶段|12/120|
|冻结derive调用|9384|
|原生入口调用|0|

新增修订字段43项是4种继承差异控制×7字段、替代值4字段、stage1单次WRITE切控5字段及6个进一步事实字段。仅2个控制初始差异元数据字段不匹配；实际终值、生产阶段、控制输出、提交阶段、材料坐标等匹配。

## AUD-1042 两个负控的元数据错误，而非实际计算错误

A程序在sync_h_controls中正确执行初始H两个坐标的独立同步；但写入初始差异清单时只按first过滤row1，未按second过滤row2。独立程序由每个已构造分支实际X/H前像计算全差异。

|分支|独立初始H→X差异|A归档的差异|field31首次成2|
|---|---|---|---|
|保留两处|row1 field2:1→0；row2 field2:2→3|相同|stage2|
|仅同步row1|row2 field2:2→3|相同|stage3|
|仅同步row2|row1 field2:1→0|错误：两处|stage3|
|同步两处|空集|错误：row2仍有差异|无|

实际双同步分支10阶段零提交、无材料/控制变化、P0=6、field31=0。两个单同步分支均延迟stage3生产field31，row2同步分支另写field96。因而原1037结论保持。元数据错误是实质证据身份问题：读者按新版JSON直接构造双同步前像会继承错误启动条件，不能据此宣称负控身份闭合。建议A以**各分支真实Hstart与Xstart的逐坐标差异**生成该字段并对双同步空集加断言，而非按标志手写过滤。

## AUD-1043 机器可读语义与可重复性

1. A新版scope已有正确 `seed_free_autonomous_start_proven:false` 及继承启动说明。但顶层status仍为 `ZERO_NATIVE_TRANSITION_PURE_CONSTRUCTED_CANDIDATE_SEED_NEUTRAL`，`seed_neutral_activation_by_history_products:true`、scope note、docstring也保留旧种子无关字样。即使局部补丁差异为零，这些未限定状态仍可能触发错误自动汇总，不能用新说明覆盖旧标志。应改为patch_delta_zero、inherited_seed_dependent等明确字段，历史文件名或schema保留兼容时注明版本含义。
2. A报告的新表达式1011开局即存在、1021非产生field31所必需，单次WRITE切除及替代补丁2均复算通过；field31实际提交读事件为stage2旧目标0、stage3同值2。stage4–9均存在可派生读者但不激活；无生产性后继。旧field9功能未保持。
3. `new_operator_count:0` 仅在冻结ISA/元法则没有新增原语意义成立；原生10阶段归档offer种类为NEXT0/WRITE/ZERO0，候选为SET0/WRITE，归档窗口相对新增SET0这一既有物理内部操作种类，不是创造新元法则或两种独立机制。建议明确比较域，避免误读。
4. 本次实测：在最新main的文件集合中运行上一轮D verifier，因锁定旧候选文件SHA256，正确地在首个hash断言处拒绝；不是旧D结论失效。在上一轮已归档的 `b8a16eaf` 文件集合中运行同一D verifier，则重新生成旧结果SHA256 `fa8a04efc61b8e67a694760fc562520cd5d3ddfdc71f086574e1f93deecc62bc`，与原件完全一致。旧受审A输入是 `97b2d501`，旧D程序及结果在 `b8a16eaf`，均应以固定commit链接作为重建入口。旧A v1原路径被此次修订覆盖，其历史链接不能被当作v1字节身份；历史提交未丢失。不修改旧D源码/断言，提供本轮绑定v2输入的独立程序和结果。

固定版恢复：从 `b8a16eaf` 取完整必要文件后在仓库根运行 `PYTHONHASHSEED=17 python -B science/Q-GAP13-5_UH2_CONTINUOUS/verify_jcc1b_seed_neutral_set0_independent.py`；本次受审v2则运行本审计配套 `verify_jcc1b_set0_inherited_seed_boundary_revision.py`，明确报告两个不匹配而不误判全通过。

## AUD-1044 真实科学增量、科学阶梯与下一指向

修订未增加任何新的构造变量、冻结机制、自然运行或因果链。它把上轮D的实证与反证纳入A结果，属于科研知识正确继承，但不是机器自身增加能力。保留已证有限桥：旧继承启动差异→原有两关系的产物→激活预存SET0→P0=22→既有WRITE产生field31。依CHARTER：此为阶段2（历史进入实际加工）、阶段6（多机制联合加工）与阶段8（生产性复用及因果闭合）的有限工程构造证据；不是阶段3的自主机制起源、不是完整阶段8闭合、更非阶段9/10。不能把不同候选切控拼装为自然谱系。

下一步不再重复SET0取值或书写同义裁决。先修复上述证据元数据与身份引用，既有真实结果不变；然后优先从冻结真实历史/合法宽字符输入形成的实际差异中定位启动支持，再检验同一候选保留旧field9实际贡献以及field31（或有据替代产物）被另一关系读取并生产后续有效状态。新意必须是内生形成与联合生产，而非坐标增加。若新产物只被同值读取或旧贡献被消灭，保持阴性；若须新原生试验，独立预注册与用户一次性授权是必要条件，不动已消耗授权。不推进GAP13/U10/Φ、9b/10通过状态。

本轮由同一执行者进行独立计算方法复核，不冒称第三方签署。未调用其他代理，未增加原生转移或预算。仅新增本审计、独立程序、结果；A保有CURRENT/HANDOFF和原候选的更正职责。
