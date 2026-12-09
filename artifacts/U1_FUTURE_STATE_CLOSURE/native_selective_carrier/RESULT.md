# §61 NATIVE-SELECTIVE-CARRIER — Codex 只读分析（事实层 + 证据等级）

角色：**Codex**（`artifacts/` 内有界工程）。**零机器拍、只读**：不导入引擎、不 step/fetch/restore、不改冻结源码或原始证据、不扫其他 UID 谱系或 candidate 臂、不扩窗、不输入搜索、不构造阳性。
本报告只给**原始封存证据上的事实与判据**；「是否构成新的因果/独立构造」属 **A** 裁决。本任务**不**证明或否定全域积累，不升级阶段阶梯（9b/10 未过），不合并 PR。

- 继承输入（§60 新封存原生 base UID1 臂）：`../register_relative_jump/runs/base_u1/{base_u1_states.jsonl.gz, base_u1_events.json.gz}`（只读解压）。
- 固定契约：`science/U1_EFFECTIVE_EXECUTION_CONTRACT.json`（81 词）。
- 证据等级：**FACT**（封存账本/逐拍原状态上实算） / **DERIVED**（条件派生） / **BOUNDARY**（不得由缺记录断言）/ **UNKNOWN**。

---

## 1. 范围与问题（§61 HANDOFF 固定）

- 窗口：UID1 第二次出生结束（tick 3339 出生、3340 起）**至** 第三次出生完成（tick 20180 含）；目标 UID3（`BIRTH @20180 parent=1 gen=2`）。
- 机制：NEXT 词在槽 `pc` 占绝对地址 `48+4*pc .. 51+4*pc`，四 trit `[t0,t1,t2,t3]`。`LocalFlow._fetch_code` 把 NEXT 归一化为 `effective_arg=(0,2,3)[raw_arg%3]`，`raw_arg=3*t2+t3`；因 `raw_arg%3==t3`，**第三 trit `t2`（地址 `50+4*pc`）不改变有效 NEXT**。问题：同一已执行 NEXT 词的被忽略第三 trit，是否被后续真实 READ 当普通材料消费，且该 READ 结果在被覆盖前被**实际 BRANCH 或成功非单纯同址复制的 WRITE** 消费，同时旧 NEXT 角色仍表达、消费真实进入 UID3 生产。

## 2. 契约认证（FACT）

81 词全域；NEXT 原始别名三组（每组 3 词仅第三 trit `raw[2]` 变 0/1/2，其余固定，`effective_word` 相同）：

| effective_arg | raw aliases | 第三 trit 地址 |
|---|---|---|
| 0 | `1000 1010 1020` | `50+4*pc` |
| 2 | `1001 1011 1021` | `50+4*pc` |
| 3 | `1002 1012 1022` | `50+4*pc` |

（`analyze_native_selective_carrier.certify_next_aliases` 断言三组结构，任一不满足即抛错。）

## 3. 事件键 / 材料版本 / 消费者表（FACT）

键 = (NEXT tick, carrier pc, addr `50+4*pc`) → (READ tick, t2 值, 同版本) → (消费者)。窗口内 UID1 执行 NEXT 2263 次；落在 carrier 地址（`50+4*pc`, pc∈0..10）的 READ **104** 条，**全部在 READ pc=5**（UID1 复制环）。其中 **15** 条与一次**同一 NEXT 词**（四 trit 逐位相同）的执行构成同版本连接（逐拍原状态两端字节相等 + 其间无 ISA 写/provenance 与无已提交 gate 写/generic_writes 触及该词 4 地址）。15 条同版本候选：

| # | NEXT tick | carrier pc | addr | t2 | READ tick | 同版本 | 消费者 | 消费目标 | 旧 NEXT 仍表达 |
|--:|----------:|-----------:|-----:|---:|----------:|:------:|--------|:--------:|:-------------:|
| 1 | 10236 | 2 | 58 | 2 | 11587 | 是 | WRITE_sameptr | child=3 ptr=58 | 是 |
| 2 | 10236 | 2 | 58 | 2 | 11791 | 是 | WRITE_sameptr | child=3 ptr=58 | 是 |
| 3 | 10236 | 2 | 58 | 2 | 11959 | 是 | WRITE_sameptr | child=3 ptr=58 | 是 |
| 4 | 11705 | 7 | 78 | 2 | 11707 | 是 | WRITE_sameptr | child=3 ptr=78 | 是 |
| 5 | 12657 | 7 | 78 | 2 | 12659 | 是 | WRITE_sameptr | child=3 ptr=78 | 是 |
| 6 | 12849 | 7 | 78 | 2 | 12851 | 是 | WRITE_sameptr | child=3 ptr=78 | 是 |
| 7 | 13465 | 7 | 78 | 2 | 13467 | 是 | WRITE_sameptr | child=3 ptr=78 | 是 |
| 8 | 13473 | 7 | 78 | 2 | 13475 | 是 | WRITE_sameptr | child=3 ptr=78 | 是 |
| 9 | 14373 | 7 | 78 | 0 | 14375 | 是 | WRITE_sameptr | child=3 ptr=78 | 是 |
| 10 | 14741 | 7 | 78 | 0 | 14743 | 是 | WRITE_sameptr | child=3 ptr=78 | 是 |
| 11 | 16109 | 7 | 78 | 0 | 16548 | 是 | WRITE_sameptr | child=3 ptr=78 | 是 |
| 12 | 16237 | 2 | 58 | 1 | 16468 | 是 | WRITE_sameptr | child=3 ptr=58 | 是 |
| 13 | 16237 | 2 | 58 | 1 | 16836 | 是 | WRITE_sameptr | child=3 ptr=58 | 是 |
| 14 | 16499 | 4 | 66 | 2 | 16500 | 是 | WRITE_sameptr | child=3 ptr=66 | 是 |
| 15 | 16867 | 4 | 66 | 2 | 16868 | 是 | WRITE_sameptr | child=3 ptr=66 | 是 |

**消费者分类（全部 104 条）**：`WRITE_sameptr`=104；`BRANCH`=0；`WRITE_diffptr`=0。（消费者判定：READ 值 `reg=mem[ptr]` 后沿指令序跟踪；`reg` 仅被 READ/LOAD 改写，被 BRANCH 使用、被 WRITE 写入；NEXT/JUMP/ALLOC/SEAL 不改 `reg` 跨过；GO 至首次改写为止。）

## 4. 两个代表见证（FACT）

**(A) 首个按 (NEXT tick, READ tick, pc) 排序候选**：tick 10236 在 pc2 执行 NEXT（词 `1022`，有效 arg3），该词 t2=2@addr58；其间 pc2 无再执行 NEXT、无写触及词 4 地址；tick 11587 READ pc5 ptr58 读到 t2=2；tick 11588 WRITE pc6 arg0 把 reg=2 写到 **child=3** 的 `mem[58]`（provenance `recipient=3 new=2 changed=1 source='READ at pointer' source_value=2`）。

**(B) 最紧的自指 carrier（自然选择性载体槽）**：tick 11705 在 pc7 执行 NEXT（词 `1021`，有效 arg2），`arg2` 计算 `ptr=sum(mem[0:5]*3^i)%92 = 78`，而 `78 = 50+4*7` **恰为该词自身第三 trit 地址**；tick 11707 READ pc5 ptr78 读到 t2=2；tick 11708 WRITE pc6 arg0 将其写到 **child=3** 的 `mem[78]`。

两者均**印证机制自然出现**：同一 NEXT 词的第三 trit 被其自身数据流指针暴露、被后续真实 READ 同版本读到、并被复制进目标子代（UID3）程序区——**但唯一消费者是普通同址复制（WRITE to child at same ptr）**。

## 5. 证据义务核对

| # | 义务 | 结果 | 依据 |
|---|---|:--:|---|
| 1 | 程序词为 NEXT 原始别名，寻址第三 trit `50+4*pc` | **满足** | 契约认证 + 逐拍词解码；15/15 词为 NEXT 别名 |
| 2 | 同一材料版本（NEXT 的 t2 == READ 读到的字节；其间无破坏性写） | **满足(15 条)** | 逐拍原状态两端四 trit 逐位相等 + 无 provenance/generic_writes 触及 4 地址（不假造前像） |
| 3 | READ 结果在覆盖前被**实际 BRANCH 或非单纯同址复制的 WRITE**消费 | **不满足** | 15/15 消费者均为 `WRITE_sameptr`（同址普通复制）；全 104 条 carrier READ 亦无 BRANCH/`WRITE_diffptr` |
| 4 | 旧 NEXT 角色之后仍实际表达 | **满足** | 每次同版本 READ 之后该 pc 仍被执行 NEXT |
| 5 | 该消费真实进入 UID3 生产相关加工 | **部分/限义** | 同址复制写入 `child=3`（UID3，@20180 出生、@5269 ALLOC）程序区——进入 UID3，但属复制核本身，非可分离新消费 |

> 关键否证点：义务 3 是全 104 条 carrier READ 的**结构性**结果。窗口内 UID1 的 READ→消费环为 `READ(pc5) → WRITE(pc6, arg0 同址) → NEXT/JUMP → 回 pc5`；`reg` 在下一次 pc5 READ（≤4 拍内）被改写，其间**无 BRANCH**。全窗口 UID1 的 `BRANCH` 消费者只出现在**状态区**读（ptr=15@tick6191 分支；ptr=1@16115+ 的 `WRITE_diffptr`），**从不**来自程序区 carrier 读（ptr=50+4\*pc）。故第三 trit 的**唯一**消费是普通同址复制。

## 6. 裁决（Codex 事实层）

**NOT_IDENTIFIABLE**。按 §61 HANDOFF：无「真实后继消费者」（义务 3 特指 BRANCH 或非单纯同址复制 WRITE）→ 限定义结项，**不**扫描更多历史、**不**安装新物理、**不**构造阳性、**不**恢复 checkpoint、**不**扩窗/补拍/输入搜索。

- 已确证（FACT）：原生 NEXT 词第三 trit 在自然 base 中**确实**被其自身数据流指针暴露（如 pc7 自指 78），被后续真实 READ **同版本**读到，并被复制进目标子代 UID3 程序区，且旧 NEXT 角色持续表达。
- 未确证（本题核心）：该消费并非「可分离的新消费者」——它只是复制核的普通同址复制；任务明确「不以同值或普通复制计数代替新角色」，故不能据此宣称**选择性双重加工**或新的独立功能/因果。
- 该结果**服务于**第 9b「同一自然历史旧/新贡献并存」的**负向限定**：自然 base 在此窗口**未**展现「旧 NEXT 动作 + 另一真实可分离消费」共存。

## 7. 边界（不得越界推断）

- **BOUNDARY**：`provenance/copy_checks` 只覆盖程序区（ptr≥48）ISA 写；gate 写（`generic_writes`）已计入；状态区（0..47）子写不落 ISA 账。同版本判定锚定**逐拍原状态实际字节**（两端相等）+ 已记录写，不依赖「无记录=无写」。若存在未落账的瞬时改写-回填则版本不可分（本 15 条无此类记录）。
- 单谱系、单历史、单窗口（tick3340..20180）、UID1→UID3；不对全域积累、其他谱系或候选臂作任何断言。
- 「进入 UID3 生产」仅指普通复制写入 `child=3` 程序地址；**不**等于可分离新功能、因果充分或独立构造依据。
- 未运行引擎、未新增机器拍；`13b` 声明：本分析把 §60 封存账本当真实事件源使用，非重跑。

## 8. 建议对照（仅当存在完整同版本自然见证时才提出）

按 §61 HANDOFF：**无**完整自然见证（义务 3 缺）→ **不提**三值/匹配对照，**不**构造。留 A 裁决是否在别处开启独立因果或构造（当前未授权）。

## 9. 复现

```
# 分析（只读，无引擎）
PYTHONDONTWRITEBYTECODE=1 python3 \
  artifacts/U1_FUTURE_STATE_CLOSURE/native_selective_carrier/analyze_native_selective_carrier.py
# 纯回归（unittest，14 项）
PYTHONDONTWRITEBYTECODE=1 python3 \
  artifacts/U1_FUTURE_STATE_CLOSURE/native_selective_carrier/test_native_selective_carrier.py
```

产物：`evidence/native_selective_carrier.json`（sha256 `223dd8d0703a7f8eaf0af2184be4c5c6f40fb04401cd34c4b8a921c1ac353565`）——含全 104 条 carrier read 明细、15 条同版本候选、契约认证、输入 SHA、裁决与理由。

## 10. 合规

零机器拍；未改冻结源码/原始证据；未改 CURRENT/HANDOFF；未合并 PR；未扩窗/补跑/输入搜索/恢复/反事实；未扫其他 UID 或 candidate 臂；未构造阳性。
