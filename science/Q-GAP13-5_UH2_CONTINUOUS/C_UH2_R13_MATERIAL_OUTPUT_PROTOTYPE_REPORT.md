# C · UH2 R13 滑动窗口材料输出耦合原型（SWC/MUSC2）验证报告

- 日期：2026-12-30
- 角色：C（原型实现、五臂固定夹具验证、控制与 60 格回归；B 合同见 `mathematics/UH2_R13_MATERIAL_OUTPUT_COUPLING_PROTOTYPE.md`）
- 任务：执行 A R12 裁决后的 R13 任务——针对 R12 控制 token 零材料输出的失败根因，构造并零原生验证能产生非控制材料输出的候选原型，记录有限阳性/阴性，不自然运行。
- 输入提交：`82248135d21799fb49968e25dc55979e70cdc7a0`
- 状态：**R13_PROTOTYPE_SUBMITTED_FOR_INDEPENDENT_D_AUDIT**；研究者显式新元法则原型，不是 A/D 验证通过的自然候选，不是 READY_TO_RUN。
- 未修改冻结 `bases/U1-R`、原始证据、生产原件、CURRENT/HANDOFF；`native_calls=[]`。

## 1. 交付与 SHA256

- 数学/验证合同：`mathematics/UH2_R13_MATERIAL_OUTPUT_COUPLING_PROTOTYPE.md`
  - `3f1636035a7850f7a429ef1da4d61c22aed31296457e83d86b4ffb5d91308898`
- 原型程序：`science/Q-GAP13-5_UH2_CONTINUOUS/c_uh2_r13_material_output_prototype.py`
  - `a95b09f46b9b69c1c2772fd6ac57cb89cabe07d57ee9e6d027fb2868dd5cb1fa`
- 实算结果：`science/Q-GAP13-5_UH2_CONTINUOUS/c_uh2_r13_material_output_prototype_result.json`
  - `c095880681678920e966726e851c10640dd656620748d7a20053040f76e4a36f`

复算入口（约 2 分钟，零原生固定夹具）：

```bash
python3 -I science/Q-GAP13-5_UH2_CONTINUOUS/c_uh2_r13_material_output_prototype.py \
  --out science/Q-GAP13-5_UH2_CONTINUOUS/c_uh2_r13_material_output_prototype_result.json
```

## 2. 相对 R12 的新候选法则

- **SWC 滑动窗口**：在 `S=1` 分配子体上扫描全部连续偏移 `b=0..88` 的完整非孔 4 格材料词（不再限于对齐 `0,4,...`），按冻结 `op/arg` 解码；合法同槽非生命周期操作 READ(1)、LOAD(6)、NEXT0/SET0/ZERO0(3)、WRITE(2) 生成 token。
- **材料输出所有者接口**：`op=2 WRITE` 的所有 arg 奇偶在分配态按同槽材料写解析为 `(u,M+P0)=R0`（R0≠3）；这是**显式新候选元法则**（冻结 even arg 指向子体），不是历史继承语义。ALLOC/SEAL/HALT/不支持仍不执行；不改出生/SEAL 守卫、不标孔子 LIVE、无跨槽写。
- **MUSC2**：CPR 条件关系 + 仅 guard 前缀内（`b+4≤first_hole`）的 SWC 词。
- 完整状态 Q 仍仅冻结字段；token 每步由 `X/H` 确定性重算，无外部持久侧表；冻结材料表/历史/严格 `World/HistoryWorld` 输入输出；显式 `token_cost=Σ(4+2|writes|)`。

## 3. 五臂固定夹具结果（18 合法起点 × 3 步 = 每臂 54 步）

18 个起点为 9 夹具冻结/候选 post-state；五臂同起点。

| 指标 | frozen | CPR | CWR | SWC | MUSC2 |
|---|---:|---:|---:|---:|---:|
| COMMIT / Q_REJECT | 54/0 | 54/0 | 54/0 | 54/0 | 54/0 |
| token 生成 / 接受 | 0/0 | 54/35 | 36/19 | 171/48 | 109/23 |
| token 实际 GET 键次 | 0 | 233 | 113 | 323 | 112 |
| token 控制写关系 | 0 | 35 | 19 | 22 | 18 |
| **token 材料写关系** | 0 | 0 | 0 | **26** | **5** |
| **token 实际改变材料格** | 0 | 0 | 0 | **5** | **2** |
| material_cells_changed | 30 | 30 | 30 | **33** | **31** |
| child_material_cells_changed | 15 | 15 | 15 | **18** | **16** |
| filled_cells | 6 | 6 | 6 | 6 | 6 |
| complete_windows_delta（聚合） | 1 | 1 | 1 | 1 | 1 |
| 与 frozen 行差异步数 | 0 | 48 | 10 | 10 | 28 |
| 与 frozen 历史差异步数 | 0 | 45 | 10 | 25 | 23 |
| token-disable 改变输出步数 | — | 22 | 7 | 14 | 16 |
| token 材料写 disable 行差异步数 | — | 0 | 0 | **7** | **3** |
| token 材料写后继 frozen 一步处理差异步数 | — | 0 | 0 | **1** | **1** |

关键证据：

- **真实材料输出出现**：SWC 接受 26 个材料写 token 关系、实际改变 5 个材料格（材料总变化 33 vs frozen30；子体变化 18 vs15）；MUSC2 接受 5 个材料写 token、实际改变 2 个材料格（总31，子体16）。CPR/CWR 仍为 0，符合 R12 对照。
- **因果干预**：关闭 token 后，SWC/MUSC2 的材料写相关行差异步数为 7/3；在 **fixture 24402 C start step24403**，token 材料写使后续 frozen 一步的 accepted 关系从 disabled 7 条变为 enabled 5 条，material_changed 从 0 变为 1，记录为真实后继处理差异 1 步。全部 18 个 material_events 保存在结果 JSON。
- **但机制链仍不完整**：无新增填孔（filled_cells 均 6）、无新完整词窗口增量（complete_windows_delta 聚合均 1，与 frozen 同）、无子体激活/出生、无再生产；MUSC2 相比 SWC 的材料写/变化更少（5/2 vs26/5），未显示条件前缀组合增益。结果只是有限材料输出与一个后继处理差异，不是有效加工机制/递归再生产证明。

## 4. 控制、回归与严格性

- **SWC 词控制**（在隔离孔状态，只保留四个非孔格，避免相邻滑动词干扰）：`WRITE_EVEN` 与 `WRITE_ODD` 均生成 1 个 `CWR_WRITE` 材料写 token；`READ` 生成 1 个 `CWR_READ`；`LOAD` 生成 1 个 `CWR_LOAD`；`UNSUPPORTED` 与 `HOLE` 不生成 token；所有控制状态合法。
- **60 格历史首填局部回归**：五臂在 60 个固定 pre_rel 快照上均 **60/60** 保持目标值；其中 SWC/MUSC2 分别有 52/4 个 accepted token 材料写关系，仍保持 60/60（说明这些局部 token 写入未破坏首填目标，但不等于全局功能已形成）。
- **契约边界**：所有五臂步均严格 `World/HistoryWorld` 合法、无外部持久 token 状态；未改变冻结出生/SEAL 条件；SWC 的 op2 双奇偶同槽写已明确标记为研究者新元法则，不冒充冻结旧语义。

## 5. B/C 结论与建议（待独立 D 审计）

- 相对 R12，R13 SWC/MUSC2 首次产生了受控的非控制材料写与有限后继处理差异，属于有限实证进展；但未形成新完整词、未增加填孔/出生、未实现机制保持/重组/再生产，MUSC2 也无优于 SWC 的组合增益。
- 按 R13 边界，建议将其记录为**有限材料输出阳性、完整机制链未通过**：不晋升为自然候选，不再默认扩大窗口或加控制 token；保留严格接口、三态材料表、60 格回归和全部阴性/阳性证据；下一候选必须解释为何出现后继差异且实现新完整词形成/再生产，而非仅有限材料改写。
- 来源认证与完整 D04 成本闭合仍待候选选定后完成；无 `READY_TO_RUN`、无新自然运行，Stage 9/10 未通过。

## 6. 待独立 D 审计

复核五臂同起点实现、SWC 滑动词生成与 op2 双奇偶显式语义、控制状态隔离、60 格回归、material_events（尤其 24402 C step24403 后继 accepted/material 差异）、无侧表与严格合法域；裁定该有限材料输出与后继差异是否足以进入下一阶段或仍需淘汰/修正。
