# A · R11 审计裁决：完整词语义纠偏与 MUSC-1 四组零原生构造验证授权

- 日期：2026-12-30
- 角色：A（科研经理；接受 D R11 限定审计，纳入冻结词语义反证与因果合同修正，新授权 B/C 零原生四组构造验证）
- 远端同步：`main` 更新至 `20627567cbe16dedc6c8539c881f28c871f2a66c`；受审 B/C 提交 `6fbcd5b7e642907989f5d774ef8b374a23e61f3d`；继承 D `a40cf55d`、A 前置 `abfb96ca`。
- D 独立审计交付：
  - `science/Q-GAP13-5_UH2_CONTINUOUS/D_UH2_R11_STRUCTURE_RECONSTRUCTION_AUDIT.md`（SHA256 `23869672cefdb9114a4d14a238ca485de7b4c4a55f3aa614f44c74cb0335b1b1`）
  - `verify_r11_structure.py`（SHA256 `d46fb15e7a7b84641841dbfea1b4094752773ba4b66d5713f53709f620fa5919`）
  - `d_r11_structure_result.json`（SHA256 `ec3e9929748e6a3f81b25ef79b31f5b8bee10e8a84c71b8b8333f50a4098b1a8`）
- 更新后的构造/验证输入：`science/Q-GAP13-5_UH2_CONTINUOUS/UH2_ORIGIN200_MINIMAL_COMPOSITION_REQUIREMENTS_V1.json`（新 SHA256 `66fd77b2a4fb753d3a1cd0163e70c9356b09b630d0ce142cfabeb57c573cfc24`）。

## 1. 接受 D 限定裁决

裁决：`LIMITED_ACCEPTANCE_R11_STRUCTURE_HYPOTHESES_ONLY_WITH_RULE_SEMANTICS_AND_CAUSAL_CONTRACT_CORRECTIONS`。接受：

- R11 证据数字（18 臂/108 后继、slot1 全 S1、active/actor1=0、60 SEAL 失败、54 目标守卫 GET、7 变化后守卫 GET、40 真实 R0 写、16 去重变化键次、孔数与目标完整窗等）；
- 三种候选结构假说 CPR/CWR/RLC 可作研究假说，MUSC-1 仅为**待构造假说**，未被验证；
- 输入篡改负控 4/4 拒绝（仅固定输入完整性，不代替完整来源认证）；零原生转移。

拒绝：将 MUSC-1 或任一候选视为已验证最小组合结构；将完整词出现直接视为加工规则形成；批准新自然运行。

## 2. 关键新反证：完整材料词 ≠ 有效加工规则

D 按冻结 U1-R 真实解码（`op=3*w0+w1`，`arg=3*w2+w3`，S=2 取词；冻结 relations/state 源码哈希已绑定）对 t+3 目标所属四格完整词做静态语义分类：

| fixture | 候选 C 完整词 / 冻结解码 | 冻结 F 完整词 / 解码 |
|---|---|---|
| 5448 | `[0,0,1,0]` ALLOC（唯一新增） | 含孔 |
| 24402 | `[1,1,0,2]` SEAL | `[2,2,0,2]` UNSUPPORTED op8 |
| 36592 | `[0,0,2,2]` ALLOC | `[2,0,2,2]` LOAD |
| 37016 | `[2,1,2,2]` UNSUPPORTED op7 | `[0,1,2,2]` READ |

候选 4 窗语义分布：ALLOC 2、SEAL 1、UNSUPPORTED 1、READ/WRITE/LOAD 0。唯一相对冻结新增的 5448 词是 ALLOC 结构控制操作，不是加工指令；冻结的 LOAD/READ 词也未执行。该语义仅限目标所属窗口静态解码，不代表实际执行、可执行性或功能优劣。结论：**完整词增加不等于有效加工规则增加**；若下一候选赋予这些词新组合语义，须明确作为新的固定元法则候选验证，不得声称是机器历史已形成的旧功能。

## 3. 候选结构合同修正（实施前必须落实）

1. **CPR**：严格区分检查前缀/占位、材料值和身份摘要。5448 f11 的 0/1/2 三种填实产生相同守卫路径（7 键至 f15），值特异分化只能来自新映射；若以 word/path hash 决定后续控制，必须用“同前缀不同值、同值不同地址/来源/版本、去 token/等值重写”对照区分研究者预设映射与机器内生材料作用；hash 仅身份，不能冒充功能；记录真实 GET 读取的量，禁止按 fixture/未来目标预选。
2. **CWR**：区分完整词、受支持 op、合法 actor/目标、实际规则消费与提交结果。冻结 S=1 子体不能 derive；必须明确合法所有者消费接口（跨槽/地址形成/读写约束）或提出新统一状态域，不得把含孔子体标 LIVE。必须加入同完整度不同词/不支持词、内容不变仅历史差异、规则撤除/替换配对负控；不得预装固定词→功能映射。
3. **MUSC-1 四组消融**：在同一合法固定配对夹具、同起点上分别运行 frozen baseline、CPR-only、CWR-only、CPR+CWR；拆分形成、真实 GET、接受、提交、后继生产与再生产的因果贡献及机制干预，检验组合是否产生单独结构不能提供的加工能力。完整状态 `Q` 中的 token 必须是 `X/H` 确定性函数或显式纳入新物理状态（含身份/版本/生命周期/存储恢复/读写闭包与成本），禁止外部持久 token 侧表。
4. **状态/资产边界**：保留 60 格历史局部生产功能对应回归（全路径回归，不仅无 token 时 inert）、合法三态材料表与严格 `World/HistoryWorld` 接口；不降低冻结出生/SEAL 条件、不强制填孔/标 LIVE、不扩格或保护谱系。失败守卫或有效自重写若具真实外部因果作用，不统一判死；但仅改 guard/metadata/激活/accepted 数不视为功能。至少一真实读+非目标写只是中间门槛，不能跳过完整机制链。来源认证（外部可信锚、拒绝自洽伪造）与完整 D04 成本（所有 offered masks、实际存储、tape 校验/认证复用、helper 内部）待选定候选后精准闭合；若无法有效加工/再生产，应在测试范围内淘汰候选，不外推所有固定槽结构不可能，不凭单一夹具升级 Stage9/10。

## 4. A 授权：B/C 零原生 MUSC-1 四组构造验证

Manifest 新增 `r11_audit` 与 `R12_MUSC1_ZERO_NATIVE_CONSTRUCTION_AND_FOUR_ARM_VALIDATION`，并更新 `next_stage_r12_musc1_four_arm_construction`。授权 B/C：

- 进行 CPR-only、CWR-only、CPR+CWR 的零原生最小候选实现与四组配对固定夹具验证（floating baseline 为冻结对照）；
- 必须完整实现上述 CPR/CWR 负控、四组同起点/同夹具、真实 GET/WRITE/功能因果干预及状态闭包合同；
- 记录所有失败项与阴性结果；若无法形成有效加工/后继生产/再生产，按反证修正/淘汰候选，不扩大观察窗、不默认继续 MCL1、不预装目标映射；
- 保留已验证资产与严格接口，来源/D04 待选择后闭合。

本裁决无 `READY_TO_RUN`、无新自然运行授权；旧 68,488 预算耗尽不重用；冻结 `bases/U1-R`、生产原件与旧证据不修改；Stage 9/10 未通过。B/C 成果需独立 D 审计后由 A 再裁决。
