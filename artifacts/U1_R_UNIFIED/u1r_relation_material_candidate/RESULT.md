# RM-1 · U1-R 真实关系—材料程序候选预注册（零执行，v2 准入/对照修正）

- 角色：A；修订基线 HEAD：`ed4a6184fc395d98b5f101dfea0e32b93995b530`。
- 性质：**冻结 U1-R `World/HistoryWorld` 上的公开预置程序工程种子与执行前预注册**；不是新基础机器、自然演化、功能增量或外围独立模型；**零 U1-R 转移、零自然运行**。
- 文件：[construct_rm1.py](construct_rm1.py)、[rm1_prereg.json](rm1_prereg.json)、[run_rm1_after_admission.py](run_rm1_after_admission.py)、[SHA256SUMS](SHA256SUMS)。
- 预注册文件 SHA256：`6bba004feeeaa9c8d659510d493eb434e38694126633290201c81b48e388d2b0`；runner 以硬编码常量核对预注册文件身份。完整源码/固定 ROM 身份、控制臂、停止条件均在 prereg JSON 中固定。
- 同轮恢复完整 [U1_NEXT_ITERATION_PRINCIPLES.md](../../design/U1_NEXT_ITERATION_PRINCIPLES.md)（六原则、工程结构版本化、反向约束、关系/注意力约束、版本/迭代门禁和科研成果转化条款）。

## 1. 构造内容（未改冻结内核）

固定 `bases/U1-R/src/u1r/` 七文件 SHA（`__init__.py`、`state.py`、`physics.py`、`relations.py`、`resources.py`、`transition.py`、`observe.py`）和两份固定 ROM SHA；profile=`compat`，tick=0，tape=3×`ABSENT`，cursor=0，credit=0。三槽中 slot1 active：`E=1,S=2,P0=63,R0=2`；其余 free(0)。内容格0..47全0；程序区11个4-trit字初始填充 `[2,1,0,0]`（op7 unsupported），仅：

- window48 word `[0,2,0,1]`：op=2 WRITE，arg=1（自身目标，目标由 P0 指定，值来自 R0=2）；
- window60 word `[1,0,0,0]`：op=3 NEXT0（P0 加一）。

初始 `history_rows` 为 base rows 的合法副本，仅 active 槽 cell63（绝对字段 `M+63=72`）为1（base 为0），提供公开合法非空初始 delta；这是工程种子，不冒充自然原始空白开局。零转移校验：base/history `legal`、`HistoryWorld` 构造与 checkpoint restore 精确；digest 保持 `c90d8dbe5c093a624ffc2c5f414484a7b542b6927c3002123556851f4f19c29f` / `90ad894e91a0ef1e62846f0f0965277bd69cf05fce766fdcb15f5ea954305996`。

## 2. 精确预注册轨迹（纠正旧预注册第3拍遗漏）

旧 v1 预注册第3拍漏记 window60 ZERO0 的**写目标旧值读取**：`derive` 会把写目标加入 `reads`，因此 step3 ZERO0 的 P0 写目标（field2）也在 delta 中而 eligibility 为真，接受为同值 no-op。v2 修正为：

1. **step1**：delta `field72 (history=1, X=0)`；offered window48 WRITE、window60 NEXT0，两者激活；accepted WRITE + NEXT0；实际关系变化 `P0 63→64`、`field72 0→2`；window48 写 field72=2，window60 写 P0=64；cost=17876（base 17248 + fixed 612 + compare 16），credit 35372。
2. **step2**：delta `field2 63→64`、`field72 0→2`；window60 word 已变 `[1,0,0,2]` → ZERO0；accepted WRITE + ZERO0；实际变化仅 `P0 64→0`；window48 写 field73=2 为同值 no-op；cost=17876，credit 35372。
3. **step3**：delta 仅 `field2 (history=64, X=0)`；offered window48 WRITE + window60 ZERO0；两者均因读取/写目标旧值包含 field2 而激活；accepted WRITE + ZERO0；实际变化仅内容 `field9(cell0) 0→2`；window60 写 P0=0 为同值 no-op；cost=17876，credit 35372。

同一 4-trit 程序格同时充当关系/材料载体；无新字段、状态位、单元、专用 D1 指令或外部解码器写状态；全部使用现有 `derive/_compose_derived/evolve_history`。

## 3. 准入、身份绑定与配对对照

- **执行器绑定**：`run_rm1_after_admission.py` 在执行任何转移前核对预注册文件 SHA、七源码 SHA、两 ROM SHA、种子 digest、schema、固定 14 次转移上限；拒绝仅凭 CLI 标志运行。必须同时提供 `--execute-after-d-admission`、D 准入 JSON（`schema=u1r-rm1-d-admission-v1`、`decision=ADMIT_EXECUTION`、精确 `prereg_sha256`、40-hex `d_audit_commit`、RM-1 scope）和显式用户授权 JSON（`schema=u1r-rm1-user-authorization-v1`、`authorized=true`、RM-1 scope、reference）。这只是文件绑定，不是密码学签名；由 D 审计提交与用户身份核验。
- **PASS/FAIL 断言**：逐步断言 status=`COMMIT`、offered、accepted kinds/writes、delta、activation/causes、relation_changes、cost/credit/ledger identity、tick/cursor、legal、World/HistoryWorld checkpoint restore、输入/gate/age 无额外变化；任一不符立即写出 `state=FAILED, executed=false` 并以非零退出，不再无条件打印 `executed=True`。
- **观察非干扰配对**：从同一初始种子分别执行 `u1r.step`（有观察）与 `u1r.advance_state`（无观察）3 步，逐拍断言完整 `HistoryWorld` 相等且最终相等；不改变物理。
- **固定工程对照臂**（均非自然证据，执行前固定）：
  1. `control_initial_history_no_delta`：初始 `history=base`（无 field72 delta），3步；预期 offered 两关系但 activation/decision=false、accepted=[]、无状态变化、COMMIT。
  2. `control_no_first_program_write`：base 与 seed-history 的 window48 改为 filler（移除首拍 WRITE，保留 field72 delta），3步；预期只接受 NEXT0，P0 63→64→65→66，field72 保持0，无 ZERO0、无内容 field9 写入。
  3. `control_step2_no_new_relation_consumption`：在自然 step1 后施加工程设计干预 `HistoryWorld(base=natural1.base, history=natural1.base.rows)` 清除 step2 delta，再走2步；预期 window48/window60 均不激活、P0 保持64、内容 field9 保持0。该臂明确是从自然 step1 后的状态干预，不是自然谱系。
- **固定转移上限**：自然3 + 观察配对shadow3 + 对照臂3/3/2 = **共14次**，一次运行、不重跑、不扩容；每步固定预算/Grant与完整状态。

## 4. 边界与停止

- 公开预置程序工程种子，不是自然原始开局；不证明机器自主形成新规则、新功能、旧 F 增强、递归、自然或 92 格结论。
- 零 U1-R 源码改动；**既有 `verify_single_engine.py` 回归本轮未执行、不得据此宣称通过**，明确标 PENDING，需在独立准入后实际执行或另行审查。资源/Q/观察/检查点的实际数值验证也须在准入执行后取得；本文件仅有预注册静态推导。
- 执行独立 D 准入与显式用户授权前禁止调用 runner 的转移路径。若执行出现任何预期不符、对照/观察/检查点/成本失败，立即停用该候选并保存失败证据，不调阈值/不重跑/不改 kernel。停止继续外围 UC 模型或桥接规范。
