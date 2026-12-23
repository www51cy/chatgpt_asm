# RM-1 · U1-R 真实关系—材料程序候选预注册（零执行）

- 角色：A；基线 HEAD：`ccc78b70d9fa072ea449479ba0a12df21bc9117c`。
- 性质：**U1-R 真实 World/HistoryWorld 上的版本化种子/程序构造与预注册**；不是数学玩具或独立引擎；**零 U1-R 转移/零自然运行**。
- 文件：[construct_rm1.py](construct_rm1.py)、[rm1_prereg.json](rm1_prereg.json)、[run_rm1_after_admission.py](run_rm1_after_admission.py)、[SHA256SUMS](SHA256SUMS)。

## 1. 构造内容

使用未修改的冻结 `bases/U1-R/src/u1r/`（state/physics/relations/transition SHA 固定），profile=`compat`，tick=0，tape=三个 `ABSENT`，cursor=0，credit=0。3 个 slot 中 slot1 活跃（E=1, S=2, P0=63, R0=2），其余 free(0)；内容格 cell0..47 全0；程序区 11 个 4-trit 字初始为填充不支持字 `[2,1,0,0]`，仅：

- window 48 word `[0,2,0,1]`：op=2 WRITE，arg=1（写自身目标，目标由 P0=63 指定，值来自 R0=2）；
- window 60 word `[1,0,0,0]`：op=3，arg=0 NEXT0（P0 加一）。

初始 `history_rows` 是 base rows 的合法副本，仅把 active slot 的 cell63（绝对 row field `M+63=72`）设为1（base 为0），以提供一个合法的非空初始 delta 使首拍 relation 激活。该历史游标/种子完全公开，不是自然前像。

构造脚本只做零转移合法性/检查点验证：
- base rows 与 history rows 均通过 `state.legal`；
- `HistoryWorld` 构造成功，checkpoint `restore` 逐字节等于自身；
- 初始 World digest `c90d8dbe5c093a624ffc2c5f414484a7b542b6927c3002123556851f4f19c29f`；
- 初始 HistoryWorld digest `90ad894e91a0ef1e62846f0f0965277bd69cf05fce766fdcb15f5ea954305996`。

## 2. 为什么它是关系与材料统一的实际 U1-R 构造

- window 48 的 accepted WRITE 将 **程序区 cell63（绝对字段 72）** 从0写成2；
- 同一 cell 是 window 60 的 4-trit 程序字最后一位；下一拍 window60 word 由 `[1,0,0,0]` 变为 `[1,0,0,2]`（op仍3、arg变为2→`ZERO0`），因此关系加工结果直接改变了未来关系规则；
- 同一批内容/程序格同时是材料与规则载体；没有新增字段、状态位、单元或专用指令（不是把 UC-1 的 D1 操作硬编码为 U1-R 指令）；只用原有 op2/op3 语义；
- relation 形成/激活/写入/历史 delta 均由现有 `derive`/`_compose_derived`/`evolve_history` 原生机制处理，无外部观察器/解码器写入状态。

## 3. 预注册的未来 3 步预期（尚未执行）

来源规则静态推导，**执行需独立 D 准入及用户明确授权**：

1. step1：window48 WRITE 写 field72=2；window60 NEXT0 写 field2(P0)=64；初始 history delta(field72 1→0) 使二者激活；
2. step2：window60 读到更新后的 `[1,0,0,2]` 变为 ZERO0，写 P0=0；window48 写 field73=2 为同值 no-op；history delta(field72/P0) 使二者激活；
3. step3：P0=0；window48 写内容 field9(cell0)=2；window60 ZERO0 所读 word 不在 delta，故不激活；预计只有 window48 被 accepted。

`rm1_prereg.json` 保存了精确 base/history rows、源 SHA、上列预期与边界。`run_rm1_after_admission.py` 默认拒绝执行，必须显式传入 `--execute-after-d-admission`，并在脚本内再次核对源 SHA 与种子 digest；本轮未执行它。

## 4. 边界与准入

- 该构造使用**公开预置程序字**，属于工程种子/配置试验，不是原始空白自然开局，不证明机器自主形成新规则、新功能、组织、递归、自然或 92 格结论；也不自动继承旧 U1 谱系。
- 内核未改动；旧 F 的既有 U1-R 回归由冻结源码保持（`verify_single_engine.py` 仍通过），但本候选的执行结果、资源/Q/观察与检查点仍需在 D 准入后实际验证；不因预注册通过而宣称候选通过。
- 本候选暴露的是“同一材料/规则格可被关系写后改变未来关系语义”的实际 U1-R 可能性；没有证明它带来新功能或旧能力增强，需真实执行后与固定 W/K/Y、匹配对照、观察非干扰、资源/Q 记录一起审计。
