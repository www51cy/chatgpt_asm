# A · Q-GAP13-2 预注册：固定状态集上的有限未来功能分区

- 角色：A（科研经理）；基线 HEAD：`b335b55ecf5a9accddfb78c322fcf6551b607f3a`。
- 依据：Q-GAP13-1 阴性边界与路线关闭、`_compose_derived` 源码事实、外部审计关于“状态分区—加工关系—后继可达性”的方向建议。
- 边界：本文件是先于计算的具体预注册；不运行新机器/自然步骤，不改公开入口、GRANT=53248、128/offer、冻结 U1/L567/I08 或旧证据。

## 已知限制记录

1. `verify_gap13_fixed_archives.py` 的 `EXPECTED_TOTAL` 断言固定了当前全零结果，因此非零分类分支在当前配置下不可达。该脚本只作为固定阴性回归验证器，不作为未来开放性阳性发现工具；Q-GAP13-1 路线已关闭，不再为已关闭路线追加修补任务。
2. `_compose_derived` 只筛选、合并各关系已有 writes 并做 legal/Q 检查，不在合成阶段合成新写入值；该事实只作为下一步数学对象的边界约束，不代替新命题证明。

## §58 五问

1. **为什么由上一步产生？** Q-GAP13-1 证明当前合成阶段在固定归档中没有 pair-only 单格新值，说明继续在单次写入并集内寻找联合新值不能刻画 BR-W 的组合能力；需要把问题提升到完整状态的未来加工功能分区及其后继可达性。
2. **继承什么？** BR-W 的有限 B1/B3 结果（672 配对、L3/L4 身份稳定、严格同任务对双向 B3 672/672）；恢复的 BR-W 组合/闭包/转换结构文档与已执行审计；U1-R 固定 G1/formation 920 事件、788 个归档端点摘要及既有 `World`/关系/观察语义；SR-01 旧能力损失反证、U10 资源/Q 约束和 Q-GAP13-1 阴性结果。不把 BR-W 当 U1 祖先，不继承任何自然运行授权。
3. **新问题是什么？** 在固定归档端点状态集合 \(H\) 上，定义有限探针输入集 \(A_0\) 与一步观测函数 \(\Phi_1\)，构造精确数学对象：
   - \(A_0\)：冻结 G1/formation 归档实际出现的 11 个 token 加上 `ABSENT`，共 12 个固定探针（数值：`65,66,67,19990,19993,20320,22909,30028,65281,65292,1114112,128512`）；
   - 对状态 \(h\in H\) 与探针 \(u\in A_0\)，把状态恢复/投影为保持 profile、rows、history、tick、credit 的状态，并用 `tape=(u,)`、`cursor=0` 的同一冻结 `u1r` 转移计算一步；\(\Phi_1(h,u)\) 记录该步的原生加工结果：status、accepted writes/relations、firstfill、relation_changes（按规范 JSON 编码）；
   - 定义 \(h\sim_1 h'\) 当且仅当对全部 \(u\in A_0\)，\(\Phi_1(h,u)=\Phi_1(h',u)\)；
   - 首阶段问题 Q-GAP13-2a：计算 \(\sim_1\) 在 \(H\) 上的等价类，报告类数、非单点类及是否存在“材料/历史状态不同但一步功能完全等价”的见证；同时报告全部 \(\Phi_1\) 空/异常/非法状态负控。
4. **若成功会增加什么？** 得到固定归档状态上的可复算功能分区表和边界；若存在非平凡功能等价类，后续才进入“关系是否改变该功能分区/后继可达类”的阶段。该结果只是有限数学/证据约束，不自动成为新机器能力。
5. **若失败或反证如何改变认识？** 若在 \(A_0\)、一步口径下分区全为单点或结果未提供功能等价信息，记录该有限域边界，不把它扩大为任意输入/任意时域无功能等价；不启动机器/自然运行，下一扩展只能另立预注册。

## 执行前置条件与输入身份

- 固定输入：`artifacts/U1_R_G1/world.jsonl.gz`（SHA256 `4b938e583df5334783964badc241ccb0b234dada79842f7012c4936964fab04c`）和 `artifacts/U1_R_UNIFIED/formation_integration_world.jsonl.gz`（SHA256 `8c4f34afa8188087a519b03521f256d0229e9aa2889fbd1e4c39eb4d4656e2db`）。
- 状态集 \(H\)：从上述固定窗口根逐拍重放到所有 920 个事件端点，取完整 `HistoryWorld` 状态并按 `(profile,rows,history,tick,credit)` 去重；探针计算只替换输入 tape/cursor，不改其他字段。
- 脚本须在开始前固定输入哈希、输出 schema、统计项与负控，单独 D 准入后再执行；本文件不授权执行。
- 不得把 `A_0`、一步时域的结果外推全部 Unicode、长期可达性或自然机制；不得修改 `bases/U1-R/src/u1r` 公开内核或冻结基座。

## 当前状态

Q-GAP13-2a 预注册完成，尚未执行；等待独立 D 准入。GAP-13 保持 OPEN；U10 资源/Q 必要约束、GAP-12 残余缺口、冻结 U1/L567/I08 与全部旧证据保持；无新自然运行或机器能力宣称。

## 2026-12-23 准入修订（AUD-01—AUD-05）与执行定义

依据外部准入审计，A 在任何 Q-GAP13-2a 计算前补齐以下定义：

1. **AUD-01 加工律身份**：状态键与分区均加入 `law_id ∈ {G1, formation}`：
   - G1 归档端点的探针严格使用 `formation_trial=False`（公开 `u1r.step` 语义）；
   - formation 归档端点的探针严格使用 `formation_trial=True` 及同一 `_formation_permit`；
   - 两律分别统计，不跨律去重、不隐式混用。`H` 的规范键为 `(law_id, profile, rows, history, tick, credit)`，去掉原输入 tape/cursor（由固定探针替换）。
2. **AUD-02 完整一步观察**：对评估状态 `(profile, rows, history, tick, credit)` 施加探针 `u` 构造 `tape=(u,),cursor=0`，按对应 law 执行一步；观测 Φ1 取完整原生 event 去除身份字段 `before` 后的 canonical JSON（含 `status, token, cost, base_cost, history_fixed_cost, compare_cost, active, occupied, input_changes, age_releases, gate, offered, activated, accepted, conflict, firstfill, relation_changes, allocation, seal, released, image`），并以 SHA256 作为该观测的规范身份。该观测覆盖 INPUT/AGE/GATE、关系生成/激活/合成及完整后继状态 FINISH，而不只覆盖 relation_changes。
3. **AUD-03 活动/生产分类**：对每个唯一状态按端点前态判定：
   - `INACTIVE`：无 `S∈{2,3}` 的活动槽；
   - `ACTIVE_NO_PRODUCTION`：有活动槽，但 12 个探针下全部 `firstfill` 与 `relation_changes` 均为空；
   - `ACTIVE_PRODUCTION`：有活动槽且至少一个探针产生非空 `firstfill` 或 `relation_changes`。
   分区报告分别列出三类状态数、各类等价类数、非单点类及其材料差异；非单点本身不等于功能保持成功。
4. **AUD-04 后继非传递边界**：Q-GAP13-2a 仅建立固定 12 探针的一步观测分区，不声称 `h~1h' ⇒ T(h,u)~1T(h',u)`，不声称未来闭包、递归或自然机制；后续若研究需另预注册。
5. **AUD-05 固定执行身份与负控**：
   - 固定状态出现数：120 个窗口根 + 920 个事件后态 = 1040 个端点出现，按规范键去重；
   - 逐窗口重放必须断言根摘要与每条归档 `after` 摘要一致；
   - 负控固定为：非法材料格 `rows[0][M]=9` 必须被 `World` 构造拒绝，非法探针 `-1` 与孤立代理 `0xD800` 必须被合法 token 校验拒绝，`ABSENT=0x110000` 被接受；
   - 归档 gzip 的 SHA256 仍强制匹配；12 探针固定为 `65,66,67,19990,19993,20320,22909,30028,65281,65292,1114112,128512`；
   - 不修改冻结快照/公开入口/GRANT/旧证据，不运行自然轨迹；固定归档离线探针计算是本预注册范围，结果待独立 D 复核。
