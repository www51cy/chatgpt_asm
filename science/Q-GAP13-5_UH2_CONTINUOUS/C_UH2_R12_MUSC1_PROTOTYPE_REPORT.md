# C · UH2 R12 MUSC-1 零原生四组原型构造与配对验证

- 日期：2026-12-30
- 角色：C（原型实现、四臂运行、负控与回归；B 语义合同见 `mathematics/UH2_R12_MUSC1_PROTOTYPE_AND_FOUR_ARM_CONTRACT.md`）
- 任务：执行 A R12 授权，构造并配对验证 frozen / CPR-only / CWR-only / MUSC1（CPR+CWR）四组固定夹具，保持完整状态闭包、不降低冻结出生守卫、保留 60 格回归与严格接口。
- 输入提交：`2a6ce33cda8130d1d9e9e43b81a258bfe4b34cdd`
- 状态：**R12_PROTOTYPE_SUBMITTED_FOR_INDEPENDENT_D_AUDIT**；原型为研究者显式候选元法则，不是 A/D 验证通过的自然候选，不是 READY_TO_RUN。
- 未修改冻结 `bases/U1-R`、原始证据、生产原件、CURRENT 或 HANDOFF；`native_calls=[]`。

## 1. 交付文件与 SHA256

- 数学/合同：`mathematics/UH2_R12_MUSC1_PROTOTYPE_AND_FOUR_ARM_CONTRACT.md`
  - `39f03508126a582a235fed8e5bdc77c5427709dd4e0a4b3d2117056093162440`
- 原型程序：`science/Q-GAP13-5_UH2_CONTINUOUS/c_uh2_r12_musc1_prototype.py`
  - `33db28dca3ebf69453982ad2a522352380019ad92d093f6512fde6423cccdf8e`
- 原型结果：`science/Q-GAP13-5_UH2_CONTINUOUS/c_uh2_r12_musc1_prototype_result.json`
  - `fb897065a799006a057814dcd1c2f512abaa09d2741314fcc3edbb8b8c4ed018`

复算入口（约数分钟；零原生固定夹具）：

```bash
python3 -I science/Q-GAP13-5_UH2_CONTINUOUS/c_uh2_r12_musc1_prototype.py \
  --out science/Q-GAP13-5_UH2_CONTINUOUS/c_uh2_r12_musc1_prototype_result.json
```

## 2. 原型语义与状态闭包

- **完整状态 Q 不变**：仍为冻结 `rows/history/tick/tape/cursor/credit/profile`；无新持久字段、无外部 token 侧表；token 每步由 `pre_rel X/H` 确定性重算；每步输入/输出均在冻结 `World+HistoryWorld` 严格合法域。
- **CPR**：每个 `S=1` 分配子体由材料首孔 `f=first_hole material index` 产生关系 `CPR_CONDITION`，实际 reads 支持检查前缀全部键（含首孔）与旧 `R0`，写 `(u,R0)=min(f,3)`；仅占位/前缀长度驱动，无值 hash，不改出生守卫。
- **CWR**：完整非孔 4 格词按冻结 `op=3w0+w1,arg=3w2+w3` 解码，仅同槽非生命周期合法所有者操作执行：READ(1)、LOAD(6)、奇数自写 WRITE(2)、NEXT0/SET0/ZERO0(3)；ALLOC/SEAL/HALT/不支持 op 不执行；无跨槽/生命周期写；无预装词→目标映射。
- **MUSC1**：CPR 条件关系 + 仅 `word_end ≤ first_hole` 的 CWR 词（在 guard 检查前缀内的完整词）。
- 每步使用冻结 `_prepare_composition/_compose_ub1` 材料表与冲突规则；cost 含冻结 base/fixed/compare/latent + material cost + 显式 token cost `Σ(4+2|writes|)`，无 D04 声明。

## 3. 四臂同起点同夹具结果（18 合法起点 × 6 步 = 每臂 108 步）

18 个起点为 9 固定夹具（692/1294/5448/6392/6599/24402/28309/36592/37016）的冻结与候选 post-state；四臂从相同起点运行。

| 指标（108 步合计） | frozen | CPR | CWR | MUSC1 |
|---|---:|---:|---:|---:|
| COMMIT / Q_REJECT 状态 | 108 / 0 | 108 / 0 | 108 / 0 | 108 / 0 |
| token 生成数 | 0 | 108 | 72 | 132 |
| token 接受数 | 0 | 35 | 21 | 31 |
| token 接受种类 | — | CPR_CONDITION 35 | LOAD 16, READ 4, ZERO0 1 | CPR_CONDITION 30, ZERO0 1 |
| token 实际 GET 键次（已接受 token） | 0 | 233 | 125 | 193 |
| token 控制写关系数（P0/R0） | 0 | 35 | 21 | 31 |
| token 材料写关系数 | 0 | **0** | **0** | **0** |
| accepted 总数（基础+token） | 162 | 197 | 183 | 193 |
| material_cells_changed | 30 | 30 | 30 | 30 |
| child_material_cells_changed | 15 | 15 | 15 | 15 |
| filled_cells | 6 | 6 | 6 | 6 |
| complete_windows_delta（聚合） | 1 | 1 | 1 | 1 |
| 与 frozen 行差异步数 | 0 | 96 | 22 | 87 |
| 与 frozen 历史差异步数 | 0 | 93 | 25 | 84 |
| token-disable 改变输出步数 | — | 22 | 7 | 19 |
| token-disable 非 token 行差异步数 | — | 0 | 0 | 0 |
| token-disable 非 token 历史差异步数 | — | 19 | 3 | 16 |
| token 后继 frozen 一步处理差异步数 | — | 0 | 0 | 0 |
| token 生成总成本 | 0 | 648 | 432 | 792 |

关键结论：

1. **tokens 确实被生成、实际 GET 并作为关系接受/提交**：CPR/CWR/MUSC1 分别接受 35/21/31 个 token 关系，产生真实读取（233/125/193 键次）和受控的 `R0/P0` 控制写；token-disable 干预会移除这些直接控制写（退出步数 22/7/19）。
2. **但所有 token 接受都是控制字段写，零材料写**：四臂的 `material_cells_changed=30`、`child_material_cells_changed=15`、`filled_cells=6`、`complete_windows_delta=1` 与 frozen 完全相同；没有新的材料加工、完整词形成或填孔变化。
3. **没有后继加工或再生产**：token 写只改变子体控制 `R0/P0`，非 token 行差异步数为 0；历史差异仅在 token 有效读清除历史的非 row 路径（19/3/16 步）；从 token 使能 vs 禁用后像各自再走 frozen 一步，accepted/status/material 结果没有差异（`token_successor_processing_diff_steps=0`）；无 token 材料写、无新完整词、无出生/繁殖。
4. **MUSC1 没有出现单独臂无法提供的处理能力**：MUSC1 接受 31 tokens（CPR30 + CWR ZERO0 1），反而因前缀门控滤掉 CWR-only 的多数 LOAD/READ（CWR-only 21 tokens）；三臂材料/children/filled/complete windows 相同且均无后继处理差异，MUSC1 不优于单臂，不产生结构性组合增益。

## 4. 负控、回归与闭包检查

- **CPR 对照**（固定 fixture 5448 合法合成状态）：f11 填实 0/1/2 均检查 7 键、首个孔 f15、写 R0=3（相同动作、值不敏感；reads 值仍对应实际 GET）；f11=HOLE 检查 3 键、首孔 f11、写 R0=2；同值 0 放在不同地址/更早孔（f12=0、f11=3）产生不同前缀动作（检查3/写2），证明动作取决于占位路径而非值身份/hash。
- **CWR 对照**：完整 READ 词生成 1 个 CWR_READ；完整 LOAD 词生成 1 个 CWR_LOAD；完整不支持词不生成可执行 token（仅 skipped）；含孔词无 token；内容 X 相同仅历史 H 不同则 tokens 完全一致（token 仅由 X/H 确定性函数、无外部状态）。
- **60 格历史首填局部生产回归**：四臂在 60 个历史首填固定快照上均 **60/60** 保持目标值（frozen/CPR/CWR/MUSC1 全通过），严格状态合法。
- **状态合法性/无侧表**：所有 432 臂步均严格 `World/HistoryWorld` 输出合法、COMMIT，无外部持久 token 状态；native_calls=[]。

## 5. B/C 结论与建议（待独立 D 审计）

- R12 原型证明：在不破坏严格状态/60 格回归/材料表且不降低出生守卫的前提下，CPR/CWR/MUSC-1 可以由完整状态函数生成真实可接受 token 并产生真实 GET/控制写；但**固定测试范围内，三臂均未产生新的材料加工、后继处理或机制再生产**，且 MUSC-1 未展现组合独有能力。
- 按 R12 合同“无法形成有效加工及后继生产则按反证修正/淘汰，而非扩大观察窗”，B/C 建议：**在测试范围内不晋升 MUSC-1 原型，记录负结果并停止默认 CPR/CWR token 控制写路线**；保留严格接口/材料表/60 格回归资产。若未来提出修订，必须更换产生非目标加工/后继生产的机制，而不是增加控制 token、填孔或窗口计数。
- 本结果为固定零原生设计原型有限证据，不外推所有可能结构；来源认证与完整 D04 成本闭合仍未完成（待候选选定后），Stage 9/10 未通过，无新自然运行授权。

## 6. 待独立 D 审计

复核四臂同起点/同夹具实现、token 状态闭包无侧表、CPR/CWR 控制与值/历史对照、60 格回归、token accepted/material/successor 计数及 MUSC-1 组合阴性；确认是否接受 B/C 淘汰建议或要求修正原型。当前无 READY_TO_RUN、无新自然运行授权。
