# C · UH2 R14 两因素消融、37016 反馈链闭合与机制积累判别

- 日期：2026-12-30
- 角色：C（零原生实现/固定夹具；B 合同见 `mathematics/UH2_R14_FACTOR_ABLATION_AND_FEEDBACK_CLOSURE_CONTRACT.md`）
- 任务：执行 A 在 D R12/R13 审计后的 R14 任务——2×2 分离对齐/滑动窗口与 odd/both WRITE，并隔离 CPR 门控；闭合 37016 真材料—供值反馈链；区分反馈循环与机制积累。
- 输入提交：`203d6b3f949e924b94599894c12b3ca341e71b6d`
- 状态：**R14_ZERO_NATIVE_SUBMITTED_FOR_INDEPENDENT_D_AUDIT**；候选元法则原型，不是自然候选或 READY_TO_RUN。
- 未修改冻结 `bases/U1-R`、原始证据、生产原件、CURRENT/HANDOFF；`native_calls=[]`。

## 1. 交付与 SHA256

- 数学/合同：`mathematics/UH2_R14_FACTOR_ABLATION_AND_FEEDBACK_CLOSURE_CONTRACT.md`
  - `8b4ef4c947da3d0a97a50ef0943fad765ea66b8be654f3225730d0b8520faa18`
- 程序：`science/Q-GAP13-5_UH2_CONTINUOUS/c_uh2_r14_ablation_feedback_closure.py`
  - `15937f0de4cdb6bd0adf2f0451f6512c810652b24850d66f3760bc14f747e98f`
- 结果：`science/Q-GAP13-5_UH2_CONTINUOUS/c_uh2_r14_ablation_feedback_closure_result.json`
  - `753ba88bf649e4c19302bfb156e5df1591a3ee5bb2305070280e8bcaf6bb12e6`

复算命令（零原生固定夹具，约数分钟）：

```bash
python3 -I science/Q-GAP13-5_UH2_CONTINUOUS/c_uh2_r14_ablation_feedback_closure.py \
  --out science/Q-GAP13-5_UH2_CONTINUOUS/c_uh2_r14_ablation_feedback_closure_result.json
```

## 2. 两因素 2×2 与 CPR 门控消融（18 合法起点 ×4 步 = 每臂 72 步）

| 臂 | token 生成/接受 | token 材料写关系 | 实际改变材料键 | material_cells_changed | new_complete_positions | changed_existing_complete_words | token 反馈步/读次数 | 材料写移除因果步 |
|---|---:|---:|---:|---:|---:|---:|---:|---:|
| aligned_odd | 48/21 | 0 | 0 | 30 | 4 | 8 | 0/0 | 0 |
| aligned_both | 48/21 | 0 | 0 | 30 | 4 | 8 | 0/0 | 0 |
| sliding_odd | 157/24 | 0 | 0 | 30 | 4 | 8 | 0/0 | 0 |
| **sliding_both** | **229/67** | **34** | **6** | **34** | 4 | **12** | **3/12** | **8** |
| sliding_both_prefix_gate | 75/18 | 7 | 2 | 31 | 4 | 9 | 0/0 | 3 |
| sliding_both_cpr_gate | 147/26 | 6 | 2 | 31 | 4 | 9 | 0/0 | 3 |

- 六臂均 72/72 COMMIT、0 Q_REJECT、严格合法、无外部持久 token 侧表；填孔均 6 不变。
- **结构归因**：材料写与反馈只在 `sliding_both` 出现；aligned_odd/aligned_both/sliding_odd 均 0 材料写、0 token 反馈，证明需要 **滑动窗口偏移 + 双奇偶 WRITE 两个因素同时成立**，不是单一滑窗或单双奇偶因素贡献；CPR 前缀门控反而将材料写降至 7/6、材料键变化降至 2 且反馈降为 0。
- **正确滑动窗口统计**：四/六臂新增完整窗口位置均为 **4**、失去0；已有完整词内容变化次数 aligned_odd/aligned_both/sliding_odd=8，sliding_both=12，门控臂=9；再次确认 R13 的“对齐净增1”不能描述滑窗，SWC改变已有词内容但无额外完整位置。

## 3. 37016 反馈链闭合与单格干预

`sliding_both` 从固定 37016 C start 运行 4 步（完整逐拍见结果 JSON）：

| step | f9 pre→post | R0 pre→post | 接受 token 类型 | changed existing words | new positions |
|---:|---|---|---|---:|---:|
| 37017 | 0→1 | 0→0 | CWR_WRITE×2 | 1 | 0 |
| 37018 | 1→0 | 0→1 | CWR_LOAD×4, CWR_READ×1, CWR_WRITE×2 | 1 | 0 |
| 37019 | 0→1 | 1→1 | CWR_WRITE×2 | 1 | 0 |
| 37020 | 1→1 | 1→1 | CWR_LOAD×3, CWR_READ×1, CWR_WRITE×2 | 0 | 0 |

- 全 18 起点中 token 反馈事件共 3 个（均为 sliding_both，每事件 4 个 accepted 非自身 READ/LOAD，共 12 读关系）：`36592 F step36596`（前拍 f9 2→0）、`37016 C step37018`（f9 0→1）、`37016 C step37020`（前拍 f9 0→1）；其余五臂 0 token 反馈。
- 37016 固定单格干预（固定 H 与其余字段，仅改变 f9=X）：
  - step2（37018）前态：X=0 → R0=0，accepted 非自身读 0；X=1 → R0=1，读 **4**；X=2 → R0=0，读 0；
  - step4（37020）前态：X=0 → R0=1，读 0；X=1 → R0=1，读 **4**；X=2 → R0=2，读 **4**。
  证实目标材料值可因果改变后继 R0 供值读取，且激活/冲突同时影响结果，不是普遍恒等函数。
- 三个反馈见证均显示：供值来自真实 READ/LOAD 对已改变材料键的读取；但这些读取由既有的 [1,46]/[1,53]/[1,70]/[1,78] 等规则位置执行，反馈改变的是已有材料/词内容（changed existing words=1），**没有产生新的完整窗口位置**（new=0），也无子体激活/出生或跨代继承/再生产。因此当前证据是**短时局部供值—写回反馈环**，不是已证实的递归机制积累。

## 4. 因素控制、回归与边界

- **因素控制**（隔离孔单词）：aligned offset0 even WRITE 仅 aligned_both/sliding_both 生成 CWR_WRITE，aligned_odd/sliding_odd 不生成；sliding offset1 even WRITE 仅 sliding_both 生成；sliding offset1 odd WRITE 仅 sliding_odd/sliding_both 生成；与 2×2 因子定义一致；门控臂因首孔在前门控跳过该词。
- **60 格历史首填回归**：六臂均 **60/60** 通过；所有步严格合法；无外部 token 状态；native_calls=[]。
- **边界**：SWC/MUSC2 op2 双奇偶同槽写是研究者新元法则，不冒充冻结历史语义；反馈来自固定候选下一拍，不是自然观察窗或自然历史；没有机制再生产/继承/Stage9 升级。来源认证与完整 D04 成本仍未闭合，待候选选定后补齐。

## 5. B/C 结论

R14 将 R13 有限材料输出进一步定位为 **滑动窗口 × 双奇偶 WRITE 的交互产物**；仅 `sliding_both` 具备真实材料写因果、6 个实际材料改变键与 3 步 12 次后继供值反馈，37016 的 f9/R0 链经单格干预闭合为真实材料—供值—写回短反馈。但无新完整规则位置、无新规则身份/独立重组、无机制再生产与继承，不能升级为递归机制积累。建议保留 SWC 作为局部反馈研究资产，不晋升 MUSC2，不扩窗/填孔，等待独立 D 审计与 A 进一步裁决。
