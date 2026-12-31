# C/B/Codex · M2 结构构造与能力评估报告（M2-IFM 原型）

- 日期：2026-12-31
- 角色：B/C/Codex（M2 结构数学、候选实现、零原生评估；独立 D 审计与 A 裁决待）
- 任务：执行 A M2 开启裁决 `M2_INDEPENDENT_MATERIAL_OUTPUT_CONSUMPTION_NOVEL_MECHANISM_FORMATION_AND_SAME_MACHINE_INHERITANCE`
- 输入提交：`62208761cb4668af43d4bfff36231bc89b0a2cdf`
- 状态：**M2_PROTOTYPE_SUBMITTED_FOR_INDEPENDENT_D_AUDIT**；非自然运行、非准入、Stage 9/10 未过
- 未修改冻结 `bases/U1-R`、原始证据/旧资产/CURRENT/HANDOFF/manifest。

## 1. 交付与哈希

- M2 数学/结构判据：`mathematics/M2_INDEPENDENT_OUTPUT_CONSUMPTION_AND_NOVEL_UNIT_FORMATION.md` SHA256 `e5768e5f...`
- 候选合同：`artifacts/M2_STRUCTURAL_CONSTRUCTION/M2_CANDIDATE_CONTRACT.md` SHA256 `2a126705...`
- 候选源码：`artifacts/M2_STRUCTURAL_CONSTRUCTION/m2_candidate.py` SHA256 `86ba26cbcee6f5a601eb8a1c2d0bdd2feb362fee211537a140d37487dc033b42`
- 评估程序：`artifacts/M2_STRUCTURAL_CONSTRUCTION/evaluate_m2_candidate.py` SHA256 `bcfd8043...`
- 单元测试：`artifacts/M2_STRUCTURAL_CONSTRUCTION/test_m2_candidate.py` SHA256 `6b110604...`（6/6通过）
- 评估结果：`artifacts/M2_STRUCTURAL_CONSTRUCTION/m2_capability_result.json` SHA256 `1ca4153efa4a0c7e9636a258ae28f2145f7919952e4c26576fb39b24185673f1`（60,084 bytes）

## 2. M2-IFM 结构（相对 M1-v1 的改变）

- M2World 仍以冻结完整 `u1r.state.HistoryWorld` 为状态域：active 模式每步先执行未修改 `u1r.step/advance_state`（宽字符输入、AGE/GATE/TTL/生命周期、旧关系/资源/历史在**同一候选转换**中执行），再对普通材料执行 M2 层；legacy-only 兼容模式在同一候选类返回精确旧后继。
- 新最小组合律固定结构：不相交 canonical复合单位 base0/base8，OUT=(80,81,82)，单位函数 `Y=((p1+1)%3,(p2+2)%3,(p3+1)%3)`；production `step()` 不接受结构/控制参数。
- 有序阶段：0) 清空旧公共OUT材料（消费）；1) P阶段扫描材料单位，写公共OUT=Y、消费token、冲突失败关闭；2) F形成阶段扫描固定空白槽（8格全HOLE）与**公共OUT实际材料**，由Y逆编码生成完整新单位并写入空白槽；3) 反馈阶段扫描 p0=0 单位并将单位函数映射与**公共OUT实际材料**比较，匹配才恢复token并推进F ack；无内部信号副本/无active_prop列表遍历/无隐藏侧表。
- 初始 fixture：仅源单位 A@0完整；B槽@8全HOLE（无预置第二生产单位）；OUT初值HOLE；固定合法 U1-R 状态。

## 3. 能力评估结果（零新自然运行；固定合法夹具+归档同候选回归）

| 检验 | 结果 |
|---|---|
| 初始B空白/无预置第二生产单位 | B P/F 全HOLE；仅A完整 |
| 步1形成新机制 | `M2_PRODUCE(A)` + `M2_FORM(base8, reads public OUT)` + `M2_FEEDBACK(A)`；B由空白写成完整新单位；完整映射 `{80:1,81:2,82:1}` |
| 资格集合增长 | 1→2（A→A+B）；B后续每步有自身P/F accepted事件；基线P/F事件数 [1,2,2,2]/[1,2,2,2]；各步边界材料hash变化（F ack/公共OUT清除重写） |
| 公共输出控制形成（27覆盖） | 27/27有效三元组形成新单位且新P词等于该三元组逆编码（27个不同P词）；OUT hole不形成；A反馈仅在覆盖等于A函数映射时发生（1/27） |
| 公共输出控制反馈（27覆盖，A抑制后） | 仅覆盖等于基线函数映射 `{1,2,1}` 时反馈恢复token（反馈数1）；其余26均不恢复 |
| 形成后抑制原来源位置{0,4} | A identity不出现；B每步P/F accepted；完整映射4步与基线全等；边界材料hash每步变化 |
| 从开始抑制原来源{0,4} | 无生产/无形成/无反馈；B保持全HOLE；OUT全HOLE（诚实阴性：形成需源输出启动） |
| 阻断形成因果 | step1阻断形成→B保持全HOLE、A反馈恢复A；随后抑制A→step2/3无生产，OUT被清为HOLE；证明新替代必须由形成生成 |
| 反馈阻断/持续阻断 | A抑制下阻断B反馈：step2 B产生OUT但token0/F未推进；step3清空OUT后无生产/无regen；持续阻断step4无生产 |
| 单键X-only恢复（保持H/credit） | 在阻断后态仅改B token8:0→1，H差异字段数 **0**、credit不变；next step恢复P/F事件、完整映射 `{1,2,1}`，再下一step持续 |
| 负控 | 无就绪token无生产；双单位映射冲突 `M2_OUTPUT_CONFLICT_REJECT` 无生产；production step传 `pair_bases` 参数抛TypeError |
| 工程修复 | record True/False状态/checkpoint一致（true仅事件列表）；credit5两模式均同抛`M2 credit insufficient`；观察器不改变digest/checkpoint；checkpoint绑定candidate/law/structure/flag，4项篡改全部拒绝；restore逐字节一致、恢复后步进状态/事件一致 |
| 同候选继承U1-R | `M2World(composition_enabled=False).step` 320/320 archived U1-R tick内部digest精确匹配；active step先调用旧step；宽字符tape全0 vs全0x10ffff：credit 23395 vs23417、rows/material/events不同 |
| 完整检查/合法 | 所有固定状态经冻结 `World/HistoryWorld` 合法验证；M2结构参数固定不可宿主注入；候选层无外部侧表 |

## 4. 与 M1/D 反证对应的科学增量（仍需 D/A 审查）

- **公共输出真实消费**：M2形成与反馈均读取公共OUT实际材料；覆盖公共OUT值直接改变形成的新机制P词（27/27按值编码）并决定反馈token是否恢复（仅基线映射1/27）；不存在M1式内部信号副本/本拍producer列表旁路。
- **无预置第二单位的新机制形成**：初态B全HOLE；步1由源公共OUT材料形成完整B并具有独立生产/反馈贡献；没有预置B则后续抑制源时无替代（形成阻断/源从start抑制均阴性）。
- **结构不变量改变**：规范闭包中空白槽被已有产出加工成新合格单位，资格集合1→2；后续B维持完整映射，反馈阻断即停、单键恢复。
- **同机继承和工程缺陷修复**：M2类active模式实际执行冻结U1-R step并在320 archived ticks兼容模式精确复现旧机器内部状态；宽字符输入影响active材料/credit/事件；record/credit拒绝、固定接口、checkpoint身份、真单键H/credit、成本/观察均修复并实测。

## 5. 必须保留的限制/边界

- 固定两单位几何（base0源/base8空白槽）和OUT固定三格是候选结构参数；形成槽位置固定，不是通用分配器/开放场；后续需验证参数化/多空位/不得预置目标槽的泛化；不将本固定夹具当自然演化或一般机制发生。
- 形成需源A输出启动：从开始完全抑制源A无输出/无B形成（诚实阴性）；本原型证明“无预置第二生产单位下由公共输出形成替代机制并维持”，不证明无源/空态自发起源。
- active M2层与旧U1-R任意材料/控制字段的交互仍部分OPEN：固定active fixture中legacy step不改变M2布局材料；legacy-only 320 exact证明同候选类保留旧能力，但不等于active模式所有旧物理/旧状态耦合闭合。
- 固定原型/少量单位/抽象成本（P4/F2/形成4+继承legacy成本）未过完整D04精化；无持久开放系统/自然运行；无Stage9/10/来源准入。
- 固定夹具中M2层公共输出/反馈/形成是研究者定义的通用材料律，不预置语义结果/学习机制；但需独立D/A判断形成/反馈结构是否仍预置几何或可作为真正新基础；若D/A发现公共输出未真正独立、形成不可泛化或旧能力未同机闭合，应记NEGATIVE/修订，不扩测试/窗口调参。

等待独立 D 审计与 A 最终裁决。
