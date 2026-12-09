# §59 M52B-RETENTION：UID6 是否共同消费“继承旧角色 + 自形新角色”并参与 UID7 生产

角色：Codex（`artifacts/` 内有界工程计算）。未改冻结物理/基座、未改 `CURRENT.md`/`HANDOFF.md`、未合并 PR、未运行机器/引擎/step/restore/复跑/补跑、未搜输入、未扩窗、未给旧 M52B 脚本重跑许可。零机器拍。
读取基线：HEAD `98e04cfe0e4a7ed0fb7d658a32ba5af4651f41e2`（A 通过远端提交下发 §59 授权）；§59 原文见 `decisions/U1_FUTURE_STATE_CLOSURE.md` / `HANDOFF.md`。
证据等级：本报告仅用 DIRECT（原归档账本行）+ 明确标注的派生量；不把派生统计伪装成独立因果。

---

## 1. 范围

做：
- 选定已有原归档 `shuffle51042` 自然 **none** 后缀 `64288..68487`（非诊断臂），固定 UID5→6→7 两出生。
- 用本地已解包 M52B 的原始 `states/原生 events` 与 `run_b/audit_b/继承依赖` 直接取证。
- 判别 UID6 是否实际消费从 UID5 继承的有效旧角色；UID6 内是否形成可区分新角色并参与 UID7 生产；新角色参与时旧角色是否仍独立消费（把 CEG2 同址替换反例变为实际检验）。
- 交付：小型可运行只读分析程序 + 一张「原始键引用／实际消费者／形成时序」表 + 最小直接原证据（不重复大包）。
- 同一历史内有共同合法切点且两来源可分离才提出一个最小四臂干预方案（不授权执行），否则 NONE。

未做（明确排除）：不运行引擎、不复制大包、不扩展到其他历史/其他臂、不补 M53A DATA、不裁决科学阶梯、不写 CURRENT/HANDOFF。

---

## 2. 身份核验（先确认原包 SHA、精确 profile、原自然账本身份）

| 项 | 值 | 核验 |
|---|---|---|
| 外 ZIP | `ASM_RC16_M52B_selector_rule_joint_causality_complete_v1.zip` sha256 `c449cd6273f0b3cb1228f4b357ac1b1088ab6934aac2ae5a205c5dee930062cc` | 实测一致 |
| profile | `historical-bootstrap-path-b`，`source_pin=510d1520f`，`input_law=widened`，`reference=False`（`_0`） | 源码 `bootstrap.py:profile_record`，`run_b.py` 参数 |
| 运行参数 | `cut=64288, H=4200, budget=68488, capacity=3, ttl=40000`；`seed=021200211200222202210201111101000121220222101102` | `run_b.py` 顶部 + `U1_PANEL.json` |
| 纸带 | cycle `sha256 604c…603c` / shuffle51042 `sha256 7dfb…f021`，len 268859；前 64288 字符相同（`run_b` 断言） | 实测 |
| states 账本 | 解压后 sha256 `bdc2c266cca54e87d1a182116fd9462e5c040adc3f1048ed875f9fddddc74242` == `_0.states_hash` | 实测一致 |
| events 账本 | 解压后 sha256 `12e0cca00c9e8ec0b4da9171262ff6c0fdccac13e49480b70759aacfde27ad54` == `_0.events_hash` | 实测一致 |
| 内包 `SHA256SUMS_B.txt` | states.gz `60504f33…` / events.gz `6b74178c…` | 实测一致 |
| 源守卫（原自然身份） | none 臂 states 与 `inherited/u1_switch_shuffle51042_0_states.jsonl.gz` 在 64288/66000/68487 采样逐节点全等；`run_b` 本身对每 tick 断言相等 | 独立抽样一致 |

结论：分析对象就是原归档自然 none 自然账本身份，未被替换或重算。

---

## 3. 方法：DIRECT 与派生分离

- 机器是冻结 path-b 引擎：`mem[0:48]` 演化态（含 `T=mem[42:45]`、`rule=mem[45:48]` 选择子），`mem[48:92]` 为 44-trit 程序（11 指令×4 trit，`decode(4)=(3a+b,3c+d)=(op,arg)`）。上述解法仅静态读取 `asm_core/_bootstrap/*.py`，**未实例化、未 step**。
- DIRECT 账本行：`events`（BIRTH/ALLOC/RECLAIM）、`trace`（每条被执行指令，控制流 op3/op8 除外）、`flow_events`（op3 NEXT / op8 JUMP，用于补全被执行 pc 集）、`provenance`/`copy_checks`（`ptr>=48` 的子程序区材料流）、`generic_writes`（门对**自身** mem 的自写）、`_states.jsonl.gz`（逐 tick 全节点 92-mem 真值）。
- 被执行 pc 集 = `trace.pc ∪ flow_events.pc`。对 UID6 = `{0,1,2,3,4,5,10}`；**死槽 = `{6,7,8,9}` = 地址 72..87**。
- 修正一处口径：`provenance.changed = (目标槽 before != 写入值)`；新子槽 before 为 `None`，故 `changed` 计的是“首次填入/与旧值不同”，**不是变异**。`rec7.changed=52` 是首次填充计数，不得当突变。

---

## 4. DIRECT 发现

### 4.1 执行中的复制机在 UID5→UID6→UID7 完全守恒
逐地址比较三个出生边界（`UID5@64288`、`UID6@64702`、`UID7@68244`）的 44-trit 程序：

- **被执行 28 个 trit（pc 0,1,2,3,4,5,10）全部 CONSERVED**（下方表全为 `OLD (conserved)`）。
- UID6 实际执行就是这台固定 5 段复制环：`pc0=SEAL(4,1) / pc1=WRITE(2,2) / pc2=NEXT(3,1) / pc3=ALLOC(0,8) / pc4=READ(1,7) / pc5=JUMP(8,4) / pc10=SEAL(4,5)`；op 在其一生内恒定（trace 无执行槽 op 漂移）。
- 结论（DIRECT）：**继承的旧角色（复制机）被 UID6 真实执行并消费**——不是仅同址覆盖。

### 4.2 全部程序差异落在“死槽”，不构成功能新角色
- 出生边界上程序差异仅 8 个地址：`72,74,81,82,84,85,86,87`，**全部 ∈ 死槽 72..87（pc6/8/9）**；这些指令 UID6/UID7 从不执行。
- UID6 生涯内改变自己程序的 `generic_writes`：地址 `[72,74,78,79,81,82,84,85,86,87]`，**也全部在死槽**。
- UID6 对**执行槽**（含控制槽 56-59/68-71）的门自写共 12 条，`changed=0`（全为 no-op）——UID6 从不改动被执行指令。
- 结论（DIRECT）：UID6 内**没有形成可区分的功能性新角色**；变化的是死代码里的中性漂移，随拷贝把数据转给 UID7，但不改变任何被执行行为。

### 4.3 子程序被忠实按址复制（消费是真实读→写）
- UID6→UID7 程序写 205 条，覆盖**全部 44 个程序地址**；`copy_checks` 205/205 `actual_read=True`（值来自同址 READ），即 UID7 程序 = UID6 当前程序的忠实按址拷贝（最后写入者语义）。
- UID5→UID6 程序写 30 条（25 个不同地址），差异点仅 addr85（继承值 0 保留，UID5 自身已漂到 2）——旧值**独立保留**而非被父覆盖，属“旧材料被再次读取并写出”的直接例证。

### 4.4 状态/选择子区的子代转移是黑箱（BOUNDARY）
- `provenance`/`copy_checks` 仅记录 `ptr>=48` 的子程序写；**状态区 0..47 的子写完全不落账**；BIRTH 事件只记 `mem[48:]`（程序），不记状态。
- 真值对比：`UID6@68243` 状态 vs `UID7@68244` 状态有 38/48 位不同——UID7 的状态**不是** UID6 当前状态的拷贝。但缺状态区写账本，**无法 DIRECT 归因**这条状态转移，也无法 DIRECT 判定 `T/rule` 选择子是否被继承/被新形成并参与生产。
- 结论（BOUNDARY）：选择子（T/rule）层面的“旧/新角色共同消费”在本账本集内**不可直接识别**，只能报程序区结论。

---

## 5. 表：原始键引用／实际消费者／形成时序

逐 trit 完整表见 `evidence/retention_facts.json:program_table`，并由 `analyze_retention.py` 打印。摘要：

| 类别 | 地址 | 原始键引用（账本） | 实际消费者 | 形成时序 |
|---|---|---|---|---|
| 旧角色·执行槽（28 trit, CONSERVED） | 48-55,56-59,60-67,68-71,88-91 | `_0.prefix_nodes[uid5].mem[48:]` + `births[*].[5]` + `trace/flow_events` | UID6（trace pc0/1/2/3/4/5/10）+ 写 UID7（`copy_checks` actual_read, 205/205） | 继承自 UID5（@≤64288），两次出生保持 |
| 死槽中性漂移（8 trit） | 72,74,81,82,84,85,86,87 | `generic_writes`(uid6) + `births[uid7].[5]` | 仅被 UID6 作为数据写入 UID7；从不被执行 | UID6 生涯内经门自写形成（64702 之后） |
| 状态/选择子 T,rule | mem[42:48] | `_states.jsonl.gz` 端点 | 子写未落账 | 黑箱（不可 DIRECT 归因） |

---

## 6. 判定（CEG2 反例的实际检验）

- **旧角色是否被实际消费：是（DIRECT）**。执行中的复制机在 UID5/UID6/UID7 完全守恒且被 UID6 真实执行；UID6 对其程序的读取→写入 UID7 全部命中同址实际读（`actual_read=True`）。这比 CEG2“同址替换后无法推出旧功能仍在”更强：这里旧材料被**读回再写出**，确有独立消费。
- **UID6 内是否形成可区分新角色并参与 UID7 生产：否（DIRECT）**。UID6 的所有程序改动都在不执行槽 72..87；执行槽门自写 12 条全 no-op；因此没有功能性新角色，也就谈不上“新角色参与生产”。
- 由于存在致命的不对称——**旧角色在、功能性新角色不在**——“新角色参与时旧角色是否仍独立消费”这一联合命题**无法成立为可分离候选**。
- 状态/选择子层面的潜在新角色：**本账本集内不可直接识别（黑箱）**。
- **结论：NOT_IDENTIFIABLE**。当前记录是“忠实同类按址拷贝 + 死代码中性漂移”，**不支持生产性积累**。

---

## 7. 四臂干预方案：NONE

§59 要求“同一历史内有共同合法切点且两来源可分离才提出一个最小四臂方案，否则 NONE”。
- 程序区：两来源（旧复制机 vs 新功能）不可分离——新功能侧为空（变化全在死槽），无共同合法切点可供对照。
- 状态区：子写不落账，无法证明两来源可分离。
- 因此 **four_arm = NONE**（不提出、不执行任何干预）。

会改变该决定所需的新证据（供 A 裁决参考，不自行获取）：若能从**同一历史、同一合法切点**取得状态区（0..47，尤其 T/rule 选择子）的**子写直接账本**，并显示存在一个在 UID6 内形成、可区分、且在 UID7 生产时被真实消费、同时旧选择子仍被独立消费的两个可分离来源，则可重开四臂设计；在此之前维持 NOT_IDENTIFIABLE。

---

## 8. 边界

- 仅**单历史单臂单后缀**（shuffle51042 none），不推及其他臂/历史/诊断；非诊断因果分离实验。
- 程序区结论为 DIRECT；状态/选择子区因账本不覆盖子写而**不可 DIRECT 判断**，不得用程序区结果冒充选择子结论。
- `provenance.changed` 已修正为“首次填入”口径，不当作突变证据。
- 未运行引擎；所有“执行/消费”结论源自已归档的 `trace/flow_events/provenance/copy_checks` 与逐 tick `states`。
- U1 冻结、L567 归档、M52B 历史 profile 分账；科学：8 阶局部阳性、9a 有限保持、9b 未通过、10 未证；本报告不改变阶梯。

---

## 9. 复现

```bash
# 只读，不运行引擎：
python3 artifacts/U1_FUTURE_STATE_CLOSURE/m52b_retention/analyze_retention.py \
  --newruns /tmp/asm_sync/x/ASM_RC16_M52B_selector_rule_joint_causality_complete_v1/newruns
```
程序自校验 `states_hash`/`events_hash` 与解压账本一致后，打印第 5 节表并写出 `evidence/retention_facts.json`；`evidence/none0_summary.json` 为最小原摘要（2.2 KB，非大包复制）。

## 10. 交付物

- `analyze_retention.py` — 小型只读可运行分析程序（无引擎 import）。
- `evidence/none0_summary.json` — 原 `_0.json` 摘要（身份/births/prefix/terminal 最小直接原证据）。
- `evidence/retention_facts.json` — 本程序生成的派生抽取（可复算）。
- `RESULT.md` — 本报告。
