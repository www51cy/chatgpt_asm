# A · R8 配对后继审计裁决：功能因果目标、接口阻断与完整成本缺口

- 日期：2026-12-30
- 角色：A（科研经理；接受 D R8 配对后继限定审计，纳入阻断缺陷，更新 R9 下一关构造输入）
- 远端同步：`main` 更新至 `e8ed4e94647f43bd5a6562de93f87854a9750ec7`；受审 B/C 提交 `02ca4887a53cb71bb0f8aa36adf2a87b5c199a34`；生产原件固定 `430d3dad4ca6251c861843ed886789826e62d8ec`。
- D 独立审计交付：
  - `science/Q-GAP13-5_UH2_CONTINUOUS/D_UH2_MCL1_R8_VALIDATION_AUDIT.md`（SHA256 `ce4f0deaef2ffdba705178b60fe17d36922469f86d406f2ca4c65cb9de3ef706`）
  - `verify_r8_validation.py`（SHA256 `3521c216ac4b81a6e16e1cbde7c35aa880d5c93710c033f796d00ba8b909a982`）
  - `d_uh2_mcl1_r8_validation_result.json.gz`（SHA256 `8f82312d0c239e33782ef2301e5f036bc0f835347c5fb7558c54e211ca458647`；解压 `e49d48c02a9949e3a8ccba85b223dae27e6e4ddd092a785898fc9a835321d4bc`）
  - `verify_r8_selection_sensitivity.py`（SHA256 `07c1e95684430b05ec034d05b4bc2e7bb33f21b68d7b56be2a70740b1ae58dc4`）
  - `d_uh2_mcl1_r8_selection_sensitivity_result.json.gz`（SHA256 `5a6db943fb790a15ac8f270f11e65c8f541c94b807e1ee6fcfe76800bb8b48eb`；解压 `74d4af19f45de859a55c5820f168e7712821e33c1a7ac25243699026747d0371`）
  - `d_uh2_mcl1_r8_new_objects.json`（SHA256 `d7efe33a0f0818739ce62d66289b8853323d9a3e663987bdcc3511cc6c57644d`）
- 更新后的构造/验证输入：`science/Q-GAP13-5_UH2_CONTINUOUS/UH2_ORIGIN200_MINIMAL_COMPOSITION_REQUIREMENTS_V1.json`（新 SHA256 `e76ab22ac8d6566bd579f7c54dbf5d56b5e6fcaec37eedd6ec3b2b9988f89237`）。

## 1. 接受 D 限定裁决

裁决：`LIMITED_ACCEPTANCE_R8_PAIRED_FIXTURES_WITH_BLOCKING_INTERFACE_AND_COST_GAPS`。接受有限配对后继生产实证、位掩码核心等价性、191 冲突一拍配对、45/45 后继模型/归档一致与 4/4 预算边界测试；**拒绝 R8 全闭合、D04 完整成本验收与任何 READY_TO_RUN/自然运行授权**。

D 独立新取 207 个生产对象块并认证，A 历史重置归因复算逐字节一致。补充选择敏感性检查：15 个活动夹具由冻结 `t+1 accepted>0` 筛选；其余 176 个冲突起点的一拍后继冻结与候选 accepted 均为 0，所有生产指标为 0，未发现被排除事件中的一拍优势/损失被筛掉；该结果仍只限一拍，不证明第 2/3 拍或长期。

## 2. 新增科学增量与功能问题

15 个固定夹具 × 3 后继拍合计（冻结→MCL1）：accepted 101→190，子体关系 25→29，材料写对 49→63，材料变化 12→27，子体材料变化 4→14，子体填孔 1→7，材料真实 GET 438→809。7 个填孔全部发生在 slot1；冻结的 1 个填孔（fixture 905 field 40）保留；没有冻结已填→候选退回孔。

但 D 发现 6 个夹具终点共有 **7 个此前已填实的子体材料格被不同值替换**，无法由现有证据区分有效重组还是功能破坏；生产计数增加不等于有效加工功能增加。固定研究对象已写入 R9：

- **6 个新增终点子体填实键**：fixture 692 field 36；fixture 5448 fields 11,62；fixture 6392 field 66；fixture 28309 field 41；fixture 36592 field 38（均 slot1，原始字段索引含 `st.M=9`）。
- **保留对照**：fixture 905 field 40（冻结与候选均填实）。
- **7 个已填格值偏离**：fixture 1294 field 9: 1→2；5448 field 10: 2→0；6599 field 13: 0→1；24402 fields 9,10: 2→1；36592 field 9: 2→0；37016 field 9: 0→2。

这些是固定配对终点候选/差异对象，不是已证明的功能形成或损失；下一关必须追踪真实消费者、供值版本、实际 GET/WRITE、执行行为与后继生产，用配对干预/恢复区分功能形成、保持、替换与损失，禁止用计数阈值替代。

## 3. 阻断级接口缺陷

D 在 C 的 `model_step/state_valid` 上实际执行得到反例，A 接受为阻断：

1. `H[0][M]=99`（非法历史材料值）被接受并 COMMIT；冻结 `HistoryWorld` 拒绝。
2. 非法历史 epoch 行被接受并 COMMIT。
3. 当前 tape token `0xd800` 或 `-1` 通过接口校验，随后才在物理层报错；缺少完整 tape/输入身份校验。
4. 注入 `grant=106496` 成功 COMMIT 并输出 `credit=76584 > GRANT=53248`。
5. `cursor==len(tape)` 是冻结 World 可保存 EOF 状态但当前接口拒绝，合法状态与可执行域未区分。
6. `state_valid` 仅查形状/整数/X 合法，未验证 HistoryWorld 的 H 合法、epoch 兼容、完整输入身份、输出合法性与 checkpoint/来源认证；生产 GRANT 不得由调用方任意覆盖，预算注入只能是隔离测试函数。
7. C 夹具选择循环捕获任意异常 `pass`，是潜在缺证误接受路径；本轮未漏项，但必须改为 fail-closed 并绑定认证来源。

## 4. 成本与工作量缺口

- 已审 23,801 有效读键基数/2,397 关系访问/822 位或/570 popcount 只覆盖核心预扫描阶段，**不是完整优化实现工作量**。
- D 在原样 `optimized_compose` 局部 `eff` 入口插桩 191 事件：实际 `eff` 调用 **8,822** 次，返回集合基数累计 **88,864**；尚未计入重复 eligible/writer 扫描、mask 构建/清除重建、字典/排序、pvalues 重建、组合提交与 helper 内部，且不等同 CPU 指令数或真实键访问。
- 位图长度至多 306，需计工作存储；D04 信用换算和全路径最坏界仍阻断。候选抽象 `control_cost` 与完整资源成本不可混同；不得将核心模型与 naive 核心模型直接当作全程序性能比较。

## 5. 已更新 R9 与下一步任务

Manifest 新增 `r8_validation_audit`、`R9_FUNCTIONAL_CAUSAL_TARGETS_INTERFACE_AND_COST_CLOSURE` 与 `validation_protocol.next_stage_r9_functional_causal_interface_cost`。下一关由 B/C 做零原生三件实质工作，不再重复 191/270 账本：

1. **修复接口并给出负控**：完整合法 X/H/HistoryWorld epoch、全 tape token 域、输出合法性、grant≤冻结 GRANT、来源/选择 fail-closed、EOF 合法态与可执行域区分；保留冻结预算拒绝语义（关系提交原子拒绝非整拍回滚）。
2. **完成整机资源精化**：按实际优化实现全路径计数（全部 `eff` 调用/返回基数、重复扫描、分配/排序/组合）并给合法最坏界与工作存储上界，或修订算法；明确与 D04 信用单位的关系，未证明前不称 D04。
3. **6+7 固定对象功能因果验证**：在合法固定夹具上追踪真实消费者/供值/执行/后继生产，成对反证功能形成/保持/替换/损失；若发现功能损失或无法形成有效加工，修正或淘汰候选。保留 60 格真实历史生产回归与合法三态材料组合，92 格不作为下一代硬约束。

本裁决无 `READY_TO_RUN`、无新自然运行；旧 68,488 预算已耗尽不重用；冻结 `bases/U1-R`、生产原件与旧证据不修改；Stage 9/10 未通过。B/C 成果需经独立 D 审计后由 A 再裁决。
