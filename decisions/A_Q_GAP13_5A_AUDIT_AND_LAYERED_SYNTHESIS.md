# A · Q-GAP13-5a AUD-67—72 复核与“接受/状态/后继加工/功能组织”四层综合

- 角色：A（科研经理）；基线 HEAD：`ff6bd16b369e5f173929496e65e3e54d4014bc95`。
- 输入：外部审计 AUD-67—72；[v1 结果（ff6bd16b）](https://github.com/www51cy/chatgpt_asm/blob/ff6bd16b369e5f173929496e65e3e54d4014bc95/artifacts/U1_R_UNIFIED/gap13_5a_chain_causal_check/RESULT.md)、[v1 JSON（ff6bd16b）](https://github.com/www51cy/chatgpt_asm/blob/ff6bd16b369e5f173929496e65e3e54d4014bc95/artifacts/U1_R_UNIFIED/gap13_5a_chain_causal_check/causal_check_result.json)、[v2 验证器](../artifacts/U1_R_UNIFIED/gap13_5a_chain_causal_check/verify_chain_causal_check.py)、[v2 结果](../artifacts/U1_R_UNIFIED/gap13_5a_chain_causal_check/causal_check_result.json)；固定 64 见证及 G1/formation SHA 不变。
- 边界：本文独立复核审计并形式化四层区别；只修正/重放固定归档反事实，零新机器/自然运行，不改冻结基座、公开入口、GRANT、旧证据，不把局部结果升级为功能组织或自然证据；待独立 D。

## 一、§58 五问

1. **为什么产生这一步**：Q-GAP13-5a 从 64 条见证收窄到 11 条单关系局部链后，外部审计指出两个科学边界：两条 content 链实际是后继关系把字段反向写回；字段/关系恢复不等于完整事件/状态恢复，且后继关系的可归因写入仍可能是多关系共同结果。因此必须把“关系被接受、独立改变状态、改变后继关系读取/加工、形成功能组织贡献”分开，不能再把读取消失写成功能机制。
2. **继承什么**：固定 64 条见证 JSON/CSV 与 G1/formation 归档；前轮 `ff6bd16b` v1 逐条、逐字段结果；`u1r` 原生 `evolve_history/_compose_derived/observe_history` 语义；R5B/F/S 与 S01 的 K/Y/D、S+Cert_h 框架。零新机器/自然运行。
3. **新科学问题**：在固定 64 条记录中，哪些关系只是一般 accepted 成员、哪些独立改变 t+1 合成状态、哪些独立改变 t+2 关系形成/读取/局部输出、哪些能构成功能组织贡献；AUD-67—72 的异常是否改变 11 条结论与下一步？
4. **成功增量**：v2 真正重算 R4 全部 accepted 合成（64/64 rows/event 精确），严格判据接入程序后仍为 11 条（与最小判据零差异）；独立复算确认 53 条排除、R3 角色计数 64/64 但完整事件仅 62/64、R2 事件一致仅 35/64；11 条中同一关系仍有 10 条 offered/4 accepted，内容链为反写，3/11 有共享输出变化字段。四层约束进入 S01。
5. **反证与停止**：若恢复字段/关系不能恢复完整事件，或同名关系仍可在旧值下继续形成，则“配对读取消失”不能称为消费/功能贡献；若输出变化共享，不能归因单个读者。故不扩四/五拍、不重扫归档、不授权机器/自然；下一步只能以四层约束准备 Q-GAP13-5 的具体预注册候选/命题并等待独立 D。

## 二、AUD-67—72 独立裁定

| 编号 | 独立复核结果 | 裁定 |
|---|---|---|
| AUD-67 | 两条 content 签名确为同字段反向写回：357 `1:9` 1→2 后 t+2 2→1；4451 `1:56` 2→1 后 t+2 1→2。不能称周期/积累，也不预设 content 比 P0 更接近北极星 | 接受；补充为局部两拍反写边界 |
| AUD-68 | 以 R3（移除 d 后仅恢复 p）计：角色计数 64/64 与实际一致，完整事件 62/64 一致；两差异为 G1/formation 2244 SEAL，移除 d 同时改 S 与 BORN，恢复 S 不能恢复 BORN 其余效果。另 R2 仅字段回置的事件一致为 35/64（29 差异），别混淆 R2 与 R3 | 接受但精确区分 R2/R3 |
| AUD-69 | v1 R4 实际执行 `step(post_rows)`，未通过 `_compose_derived` 重算全部 accepted；v2 以 `_compose_derived(X1, accepted)` 重算 rows/status 并步进 t+2，64/64 rows 与 event 精确。修正 v1 验收表述，不改变 11 条计数 | 接受；v2 已修正 |
| AUD-70 | 11 条中移除 d 后同一 `(actor,address,kind,word)` 关系仍有 10 条 offered、4 条 accepted，只是读取值变为旧值；配对 `(p,v)` 消失不等于关系身份消失，也不等于无替代路径 | 接受；写入 v2 边界 |
| AUD-71 | v1 分类只按 `rows_changed and not rm_roles`；v2 将值改变、唯一 writer、无物理覆写、delta、R1/R2、R3 角色、R4 重算全部纳入 strict 合取，strict=11 且与最小判据无差异 | 接受；v2 已修复程序缺口 |
| AUD-72 | 11 条中 10 条有 accepted 配对读者实际写出变化，但 3 条存在多个 accepted 读者写同一变化字段（SEAL 两记录 `1:4`；holdout 362 `0:4`）；输出是共同合成结果，不能唯一归因单个读者，HALT 2241 实际零变化 | 接受；保持共同归因边界 |

补充：外部独立表称“字段恢复后完整观察事件 62/64、读取角色 64/64”，对应 R3；与本轮 v2 计算一致。v2 执行 `python3 -I -B` 重现字节一致，输入 SHA 读取前强制，未修改机器物理源码。

## 三、四层组合数学（A 形式综合，非 B 新定理/D 验收）

固定冻结转移语义，记 t 拍：
- \(B_t\) 为 t 前 base rows，\(H_t\) 为 history；物理 prepare 得 \(X_t=\mathrm{Phys}(B_t,H_t,u_t)\)；
- \(O_t\) 为 offered 关系集合，\(A_t\subseteq O_t\) 为 activated，\(R_t\subseteq A_t\) 为经冲突/许可后的 accepted；
- 合成 \(C(X_t,R_t)=\mathrm{patch}(X_t,\bigcup_{r\in R_t}\mathrm{writes}(r))\)（冲突键先排除，实际 accepted 内无冲突；这是 `_compose_derived` 的实际语义）；
- 下一拍 \(B_{t+1}=C(X_t,R_t)\)，\(H_{t+1}=X_t\)，\(X_{t+1}=\mathrm{Phys}(B_{t+1},H_{t+1},u_{t+1})\)；
- \(\Delta_{t+1}=\{(p,H_{t+1}(p),X_{t+1}(p)):H_{t+1}(p)\ne X_{t+1}(p)\}\)；
- 事件输出 \(E_t\) 包含 offered/activated/accepted、relation_changes、firstfill、allocation、seal、released、status 等。

对 accepted 关系 \(d\in R_t\)，定义四级（依 R5B/S01 的 K/Y/D 与 S+Cert_h 细化）：

1. **接受层 \(L_0(d)\)**：\(d\in R_t\)。本轮 64/64 见证都满足；接受本身不说明状态贡献。
2. **独立状态层 \(L_1(d)\)**：移除 d 的 accepted 合成结果不同，即 \(C(X_t,R_t)\ne C(X_t,R_t\setminus\{d\})\)（固定 offered/activated/cost/credit/history/tape）。在无冲突 accepted 集合上，若 d 写入 \((p,v)\)，则 \(L_1\) 要求 p 的实际写入值改变且不存在其他 accepted 关系写同一 \((p,v)\) 覆盖它：若 \(X_t(p)=v\) 则移除 d 对字段 p 是 no-op；若存在 \(d'\ne d\) 同写 \((p,v)\)，移除 d 不改变该字段的 union。本轮：p 值改变 29（其中唯一有效写入 11、同字段多 writer 冗余 18），另 35 为 no-op；故 \(L_1=11/64\)。
3. **后继加工条件层 \(L_2(d)\)**：由 d 的写入改变下一拍关系形成、激活或读取/输出。至少要求 p 的差异进入 \(X_{t+1}\) 且被后继 derive/激活实际使用；需要看 \(\Delta_{t+1}\)、物理覆写与后继关系集合/事件输出，不能由 \(L_1\) 推出。本轮 11 条 \(L_1\) 记录：t+2 物理覆写 p=0，delta 含 p=11，移除 d/字段回置都会杀掉配对读取；但同一关系仍有 10/11 offered、4/11 accepted，只是读值变为旧值；两条 content 是后继反写，4 条 P0 产生局部首填。故仅得到固定分支的 \(L_2\) 局部配对读取差，不能称消费。
4. **功能/组织贡献层 \(L_3(d)\)**：在固定背景 b、合法输入域 W、输出契约 Y（含拒绝/终止/期限域 D）下，d 参与产生能力签名 \(F=(K,Y,D)\) 的既有功能保持或新增组合，并有匹配自然/对照臂的 S 与独立 Cert_h（h→m→K→Y）；不是单个字段写回、一次 offered 读取或 shared 读者写出。本轮 0 条证明 \(L_3\)；11 条中 10 条有 accepted 读者实际写出变化但 3 条为 shared 字段变化，无独立消费/生产证书。

**层次关系（本轮可检验的推论）**：\(L_3\Rightarrow\) 需要可归因的 \(L_2\) 与可追溯状态来源；但 \(L_1\nLeftrightarrow L_2\nLeftrightarrow L_3\)。\(L_1\) 只说明合成状态差异，可能被物理输入/AGE/GATE 或历史 delta 不消费；\(L_2\) 只说明后继关系/事件变化，不说明实际消费者、旧 F 保持或新 K/Y/D；\(L_3\) 需要跨候选/匹配对照与生产输出，不能由配对读取、accepted 写出或字段恢复代替。R2 字段回置在 29 条杀读取但其中 18 条不是 \(L_1\)（多 writer 共同供值），正说明“字段值依赖”不等于单关系独立贡献；R3 角色 64/64 但完整事件 62/64（SEAL 的 BORN），说明局部角色恢复不等于完整事件/状态恢复。

## 四、对 Q-GAP13-5 的约束与 MAP 处理

- Q-GAP13-5 的下一具体候选/命题必须显式分开报告 \(L_0,L_1,L_2,L_3\)：至少给出非冗余合成写入（\(L_1\)）、经物理保持与 history delta 的实际后继关系形成/读取/输出差异（\(L_2\)）、以及固定 b/W/K/Y/D 下的功能贡献与旧 F 保持（\(L_3\)）；禁止把 accepted 读取、单值反写、共享读者写出或摘要相等当成 L3。
- 11 条（8 归一化签名）只作为 **固定输入边界**，不再扩四/五拍、不再重扫归档；P0 首填、S 生命周期转换、content 反写分别作为三种既有加工方式的局部证据，不能预设 content 更优或宣称新机制。
- MAP：不新增节点/边；将 [v2 结果](../artifacts/U1_R_UNIFIED/gap13_5a_chain_causal_check/RESULT.md) 与本综合加入 S01 的直接证据/综合认识，S01 仍 OPEN，当前坐标仍 U10，GAP-13 OPEN。GOVERNANCE 与冻结基座不变；独立 D 复核与准入仍未完成，零新机器/自然运行。

## 五、结论

AUD-67—72 的主要发现成立，但应精确区分 R2 与 R3、并把“配对读取消失”限定为固定分支的局部条件。四层组合关系把本轮 64→11→53 的结果转化为下一候选的准入约束：关系可被接受、可写值、可被读到，仍不等于具有独立状态贡献、后继加工贡献或功能组织贡献。当前没有发现 11 条计数错误，也没有出现新机制/旧 F 保持/递归/自然证据；继续扩拍或扩扫不增加科学信息，下一步须在独立 D 准入后针对具体有限候选检验 \(L_1\)—\(L_3\) 的分离与保持条件。
