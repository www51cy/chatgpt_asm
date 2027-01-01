# U1H4 产物驱动的后继加工关系形成：固定输入有界工程候选与因果分账

- 角色：B 形式/结构分析 + C/Codex 源码/独立候选与固定输入有界工程计算
- 固定输入与源码 pins 见 `artifacts/U1H4_PRODUCT_DRIVEN_SUCCESSOR_PROCESSING_RELATION_FORMATION_AND_INHERITANCE_COMPOSITION/U1H4_CONTRACT.md`（SHA256 `2ab236d1…`）与 `u1h4_result.json`（SHA256 `e754c621…`）；8个G1块首合法起点、3臂×3拍、共72工程转移，归档原始事件 `u1h4_events.jsonl.gz`（SHA256 `829f09af…`）。
- 边界：固定输入有界工程证据，非自然原始开局/自然谱系，不改冻结 `bases/U1-R/`、旧证据或 A 文件，不称 Stage9/10/完整整机。本文件不重复旧 O1/P1/T1 代数或执行器门禁。

## 1. 现有冻结 U1-R 组合结构（源码事实）

冻结 `relations.py/transition.py/state.py` 中：
- 每拍由物理准备得到唯一 pre_rel 快照 `X`；所有关系从 `X` 独立 derive；原子 compose 合并 accepted writes（冲突字段全部 writer 拒绝）。
- `READ(op1)` 读 `cell(j,P0)` 写 `R0`；`WRITE(op2)` 消费同一 pre_rel 的 `P0/R0`，写目标材料 `(target,M+P0)=R0`，**不重写 P0/R0**；`LOAD(op6)` 写 `R0`；`SET0(op3 arg2)` 由 actor 材料 offset0..4 计算 P0；`NEXT0/ZERO0` 另改 P0；`ALLOC/SEAL/HALT` 改变生命周期/material；G1 以 `H_t=X_{t-1}` 的 delta 与 relation reads/actorE 交集作激活。
- 因而单条 WRITE 的产物可进入下拍 material 与 delta，但**不能直接改变后继供址 P0**；SET0 虽可由 material offset0..4 供址，但 active 行的 offset0..47 会在下一拍被固定输入改写（除非 token ABSENT 或输入变换恰好保留）；旧覆盖层自动推进/异址目标由外部层+唯一空格强制（`3b863ce1` 查证）。故“真实产物作为后继加工关系供址/选择条件并与旧生产共存”在冻结 U1-R 中缺少单条通用连接；不等于证明所有多步状态组合都不可能。

## 2. 独立候选版本 `U1-R-WPC-1`

独立实现 `artifacts/U1H4.../candidate/candidate_wpc1.py`（SHA256 `4967574d…`）只读继承 `state/physics/resources/transition.G1` 语义，唯一规则增量：

> 对每个 accepted `WRITE(op=2)`，除原 material write `(target,M+p)=v` 外，同时向同一 actor 的 `P0` 提出写 `(actor,P0) := (P0 + v) mod 92`。

- 不新增字段/格/槽/opcode/常数表/目标地址/专用条件；`P1/R1`、窗口、冲突/Q/成本/观察不改；多 WRITE 或其他关系对 P0 有异值冲突时沿用现有 whole-writer 冲突拒绝规则。
- 控制臂 `candidate_control0` 用同一实现与同一物写/激活/组合，仅把供址增量值设为 `0`（`(P0+0)%92`），作为匹配反事实撤回“产物值→后继供址”贡献，保留起点/输入/材料产物本身。
- `baseline_current` 为冻结当前 `u1r.evolve_history`，8个起点3拍与归档 idx+1..idx+3 逐拍 `before/after/status/offered/accepted/pre_rel/relation_changes` 完全一致（基线身份成立，见 result）。

## 3. 预注册有界链判据与形式定义

固定起点域：8个G1块首记录 image（idx=8,240,256,264,272,288,296,304），各含完整合法 World + 固定 tape 剩余7 token；三臂各3拍，共72转移，一次完成。对同起点/同输入/同其他物理的 actual vs control0：

- **C1 产物供址贡献**：在拍 t 有 accepted WRITE，写普通材料值 `v≠0`，且 `P0_{t+1}^{actual} = (P0_t+v)%92` 与 `P0_{t+1}^{control0}=P0_t` 不同。
- **C2 后继合法消费/有效生产后果**：在 t+1（或 t+2，3拍窗内）actual 与 control0 出现不同的 accepted relation/target/材料写/首填/状态变化（不仅 P0 寄存器差）；记录具体字段、写入前后值与关系。
- **C3 旧生产保持**：至少一条不依赖新 P0 供址耦合的既有 accepted relation/material 写（同 actor/address/kind/write 值）在 actual/control0 同样发生，或其产物在同一历史保留并被读取；不以父体继续存活/执行代替。
- **C4 合法/资源/因果**：同一连续合法起点，不拼接/不换输入；检查点 legal、成本/credit/资源界内；baseline 与 control0 在正例起点逐拍完整后态摘要相同（证明控制臂不改变非供址语义），actual 差异可由候选单一规则解释。
- **C5 有限延续**：记录差异后后继是否继续 accepted 生产/写入；3拍内未观察更长延续时不外推长期/机制积累/Stage。

**有限命题**：若 C1–C4 在固定起点/输入/候选/控制上同时成立，则该固定历史存在“真实产物→后继合法供址→不同有效生产后果，且旧生产保持/产物不被覆盖”的有限因果链。它不是普遍机制形成或自然演化定理。

## 4. 预注册矩阵实际结果（正例与阴性）

- 8起点×3臂×3拍共72转移，所有8个 baseline 身份对照全通过（逐拍 after/before/pre_rel/accepted/offered/relation_changes/status 与归档一致）。
- 唯一阳性预注册链：**opening idx240（compat, tick353, segment 5985）**。
  - 起点/前两步：tick354 baseline/actual/control0 完全同态（READ@48/72、LOAD@84 写 R0=2；P0=[0,0,0]）。
  - tick355（step1）：actual 与 control0 均发生旧 READ/LOAD 及既有 WRITE@56 写 child `[1,9]=2`（firstfill `[1,0,2]`，同状态材料写）；候选唯一差异是 actual 额外把 actor0 P0 `(0+2)%92=2`，control0 为 `(0+0)=0`（P0注册值 actual[2,0,0] vs control[0,0,0]）；C1成立。
  - tick356（step2）：actual 使用新 P0=2，actor0 WRITE@56 目标改为 child `[1,11]=1`（material offset2 firstfill `[1,2,1]`，relation_changes `[0,2]2→3,[1,11]3→1`），原 child `[1,9]=2` 保留不再被覆盖；control0 用 P0=0，发生 READ/LOAD 并 WRITE@56 写 child `[1,9]=1`（relation_changes `[1,9]2→1`，无首填）。actual vs control0 有不同目标/材料格/首填及后继写入；C2成立。C3：tick354/355的旧 READ@48/72、LOAD@84 写 R0 与 tick355 WRITE child `[1,9]=2` 在 actual/control0 均同值发生；且 actual 保留该旧产物而 control 覆盖之。C4：baseline 与 control0 在 opening240 三拍完整 after digest 逐拍相同（control 的 P0 同值写不改变状态），actual 差异仅由候选供址规则解释；成本/credit 在界内、status COMMIT。C5：step2 new product `[1,11]=1` 是后继实际新生产；3拍窗结束，无第4拍，不宣称更长延续。
- 其余7起点：baseline identity均 true；无 C2/C3组合阳性（其中 idx304 在 step2 有 P0 actual1/control0 diff与 accepted差异，但 diff_step=2 后无后继消费步骤且无 C2 within window；其余无 C1）。固定矩阵一次报告全部，不扩窗/不调参。

## 5. `M_{t+1}=C(M_t,N_t)` 与边界

在 opening240：
- `M_t` 保留 actor0 的既有程序/材料/历史与 R0 旧供值链；`N_t` 包含 step1 WRITE 产物 `v=2`；候选 `C` 将 `N_t` 的值写入后继地址寄存器 `P0'=(0+2)=2`，同时在 step2 由 pre_rel P0=2 决定后继 WRITE 读/写窗口与目标材料地址 `M+2`，产出新首填 `[1,11]=1`，而旧 `[1,9]=2` 保持。
- 与 U1H3/run200 工程历史不同：此处仅用冻结 U1-R 极小状态（3槽、92格、现有原语、无专用覆盖层），候选变化是单条通用 WRITE→P0 耦合；未改变程序窗口/格数/标签/目标；不把历史账本当免费 access。
- 该规则不证明是唯一最小变化，也未证明对任意状态/更长时程/自然谱系有效；不把 `[0,2]` 的额外寄存器写当作新物理原语/Stage；候选成本沿用现有 compare_cost 未精化新增 P0 write 成本（与冻结一致），因此不称完整成本/自然。
- 失败边界：若固定矩阵无 C1–C4 链，则记 `NO_POSITIVE_CHAIN_IN_PREREGISTERED_MATRIX` 并给合法状态/失效边；本轮 opening240 阳性属于固定有界因果链，仍需 D 审计、A 裁决，且任何新自然原始开局/更大范围/替代候选需新授权。

## 6. 可证伪预测

1. 若候选规则被撤回（control0 或冻结 baseline），opening240 step1 P0 应保持0、step2 不应出现 target offset2/firstfill `[1,2,1]`，且 child `[1,9]` 被旧值写覆盖为1；与观测匹配。
2. 若把 step1 WRITE 的产物值改为0（预注册控制模型中的贡献0），则 C1 消失且后继目标回到0；若改为1则应预测 P0=1、后继目标 offset1（需新预注册实验，未执行）。
3. 若要求旧生产保持，actual 必须保留 tick355 的旧 READ/LOAD/R0 输出与 child `[1,9]=2`；任何候选若以清空旧产物换取新路径，应判不满足 C3。
4. 若将 opening240 的固定外部输入/起点改成其他合法前像，预测结果依赖该状态/输入的历史 delta 与已接受关系；不能将本正例外推为所有起点/Stage；若在其它预注册起点无 C1/C2，则保持该起点阴性。
5. 冻结 U1-R 不加该候选耦合时，现有单个 WRITE 无直接 P0 更新；SET0 路径需额外状态/输入且旧实例 A 被 HALT 终止；不据此宣称任意多步 U1-R 不可能，若未来发现只靠冻结原语的同链，应更新本结构判断并在同域预注册验证。

## 7. 结论

固定8起点×3臂×3拍预注册工程矩阵得到唯一有界阳性链（opening240）：既有旧生产 READ/LOAD/WRITE child `[1,9]=2` 保持；候选 `U1-R-WPC-1` 让该产物值2成为后继供址增量，使下一拍后继 WRITE 目标由 material offset0 改为 offset2，生成新首填 `[1,11]=1`，而 control0/baseline 不产生该新目标并覆盖旧产物。该结果证明在固定 U1-R 极小状态/原语上，以单条通用产物→地址耦合候选可实现“产物驱动的后继加工关系形成 + 旧生产保持”的有限连续链；但仅为固定输入3拍工程证据，未证明唯一最小物理、长期递归、自然或 Stage9/10，待 D 独立审计与 A 裁决。
