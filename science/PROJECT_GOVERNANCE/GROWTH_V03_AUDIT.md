# D · PROJECT_MAP v0.3 科研发生史独立审计与限定纠偏

2026-12-22。角色 D；委方明确授权修复确定的派生文档问题，未授权合并或自然运行。
受审 main: `f6937718f0d94aef2f50f65442afaa9a9521aa18`；受审 PR #6 原始 HEAD: `9b4022b2aed08680325cd127de71cb0a35bab72d`（Draft）。本报告与纠偏同批提交，受审身份为原始 HEAD；纠偏后仍须独立新会话与 A 最终验收，不自签 ACCEPTED。

## 裁决：CONDITIONAL（历史发生史及文档）

限定通过现有 BR-W 构件的实际验证、冻结树身份与结构证据；无法签认从初始立项至 92 格的完整发生因果、源仓库身份或自然谱系。U10 科学与工程状态不变。

## 实际执行与证据

- Bridge v3.9.1：`python bridge39.py doctor` packageIntegrity=PASS；阅读 START_HERE 与 RECOVERY_INTERFACE，start/next 已执行。默认历史分支 `engineering/e1-e2-u1-matrix-contract` 的 git/ref 查询返回 404，DISCOVER 未能完成，未伪造 receipt、未启动传输 Actions。改用 GitHub 连接器固定提交恢复本次最小单元与审计资料；Bridge 完整运行环境未恢复。
- 读取 PR 固定版本 README/CHARTER/AGENTS/GOVERNANCE/PROJECT_MAP/CURRENT、当前 [HANDOFF](../../artifacts/U1_R_UNIFIED/HANDOFF.md) 与历史 [HANDOFF](../../artifacts/U1_FUTURE_STATE_CLOSURE/HANDOFF.md)；读取 [D02](../../design/D02_PHYSICS.md)、[D03](../../design/D03_MATHEMATICS.md)、[D04](../../design/D04_CURRENT_SPEC.md)、[E1](../../engineering/audits/U1_E1_SOURCE_AUDIT.md)、[形成结果](../../artifacts/U1_R_UNIFIED/FORMATION_RESULT.md)、[形成D审计](../U1_R_UNIFIED/FORMATION_AUDIT.md)、[I08审计](../D09_I08_ORIGIN144_EOF/AUDIT.md) 等。未把旧报告当本轮复算。
- 固定 main 与 PR 的 bases 子树同为 `da06ca4282730bb4a62d832fdfa6294b6ba1b887`，artifacts、mathematics、science、engineering、decisions 子树一致；原 PR 只改 GOVERNANCE、PROJECT_MAP、design/MINIMAL_UNIT_TO_92。原 PR 四项 GitHub check-runs success（治理、NL54-R5B、G14-J、L567）；仅绑定原受审 SHA。
- 36/36 MINIMAL_UNIT 远端 blob（逐文件 base64 恢复与 git hash-object 对比），35/35 SHA256SUMS；`python -B -m brw` 17/17 PASS；直接逐一运行五个脚本（PYTHONPATH=. python -B tests/test_*.py）39+17+20+21+27=124 PASS；`PYTHONPATH=. python -B audit_evidence/independent_check.py` 8 MATCH/PASS，独立复现 61 合法三状态基底、610 对、374 H-MS3 见证、二状态 B-box 无合法见证、放宽密度 40 对。unittest discover 不适用于脚本直接 sys.exit(0) 的测试结构，故改用各自独立入口；不是物理失败。
- Unicode 独立 Python 枚举跳过 surrogate：1,112,064 不同 UTF-8 整数，最大 4,103,061,439；(n mod 3^7,8*len(bytes)) 5,876 类；直接整数 21 trit，稠密编码 13 trit；不属于机器运行。
- L567/D222/G1-C4/frozen/asm_vm 与 U1/G14J/source/asm_core/_bootstrap：constants、fairpool、input_domain、isa、law、node、pool、state 八对 Git Blob 相同；顶层 widened law/state/input_domain 与历史版本不同。D02 说明门写、控制、容量与寿命不同；未重放 L567/U1 历史。U1 源码 N=92 K=11 W=4 及 op/arg 编码、三段14+3T+3r 与 44 程序带直接核对。
- U1-R tree 仅 src/u1r 一个当前包。其 README/PHYSICS/INHERITANCE、HANDOFF 与原有形成审计相符：每槽92材料格，H为历史快照，不等同新的可写材料；PC不保留、BRANCH/JUMP未实现，不能称全能力等价。I08 自然轨迹结项；报告136本地PASS、40外部LIMITED。U09 保37增2来自同原生段切点，128/offer为抽象预留，固定GRANT 53248 下完整成本/Q及独立前像 OPEN；无自然授权。
- design D08 清单和 PR 远端完整 design 树 220/220 路径一致，缺失0/额外0。纠偏后本地调用原 checker 的 check_map（单独禁用 evidence 链接检查）41节点/79边/11 GAP、ROOT 可达/无环/唯一 U10 结构通过；82个非空本地 Markdown 链接路径从固定 Git 树逐层查证存在（含嵌套 artifacts），未逐个检查锚点或外部历史 commit 可达性。root tests 的四项负控/历史测试通过，完整 positive 在部分恢复目录因缺少证据文件无法通过；不称完整 checker/CI 通过。

## 本批确定纠偏（仅派生文档）

1. 两条线真实汇合没有证据；图中 ASM→U1 改为明确 GAP-11，BR-W 参考不连接当前 U10；首因果表跨支线触发仅 E 型解释、早期历史 REPORTED。
2. 直接 UTF-8 整数表示与稠密标量编码区分；11 槽为归档程序容量而非最小性；修正 45/48 态指格数；强36包含在弱252之中。
3. 源码路径明确 _bootstrap；GAP-11 区分本仓 BR-W/U1 FACT 与外部 ASM 独立性 REPORTED；早期谱系未证不阻断已有独立工程证据。
4. 增补 L567/U1 实际共享八核心 blob 与不同 profile 边界。不增加/I/N或新的科学裁决。不修改冻结物理、CURRENT、HANDOFF、治理规则或设计合同。

## 待用户/A 审查

- GAP-01：更早原始初衷、D3/D24–30/D282 原始决策、原始实验与 L4-B §145–149 原文未取得；外部会话记忆不是原证据。
- GAP-02/11：需源仓库实际对象、B20/B26、B53–B62、B70–B74 尤其 B71–73 原始包、archive rule tape 与因果决策。45→48→60→84→92 仅工程历史线索；共同数学起点不等同代码继承。
- L567 与 U1 的八同源 blob 不证明最初版本发生顺序；保持两个固定 profile。U1-R 未验证全部原 U1 控制能力，不将同一材料几何称完整继承。
- 需无聊天记忆的新执行者仅沿地图和原件复述初始问题、真实分支、反证、因果与当前 U10；不能由本次审计者自评代替。纠偏后新 CI、A 验收仍待，地图 DRAFT，9a 有界、9b/10 未过。
- Bridge 默认分支失效应由维护者在独立任务版本化修复；本轮不修改 Bridge 本身或其完整性清单。冻结基座、旧证据只读，新增 U1/L567/U1-R/I08 机器拍=0。
