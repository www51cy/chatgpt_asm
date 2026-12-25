# A · Q-GAP13-5 AUD-591—596处置、原生表域限制定理、iterative清除修复与表输出保持分析（零转移）

- 角色：A；基线 HEAD `10742d02`（D审计提交；受审提交 `f872501c`）。
- 输入：[D审计AUD-591—596](../science/Q-GAP13-5_UH2_CONTINUOUS/FINITE_CLOSURE_V3_AUDIT.md)、[有限闭包v4](../science/Q-GAP13-5_UH2_CONTINUOUS/bounded_finite_closure.json)（SHA256 `ef5dba2c…`）、[表功能保持分析](../science/Q-GAP13-5_UH2_CONTINUOUS/table_functional_preservation_analysis.json)（SHA256 `b43debd…`）。
- 结论：**接受AUD-591—596 LIMITED ACCEPTANCE；接受原生结构证明（条件于合法pre_rel与native derive）：S2/3材料全三元、S1仅唯一owner WRITE同快照P0/R0无不同材料值、S0只ALLOC同free HOLE、HALT仅S2，因此所有原生不同值材料冲突在S2/3三元表，任意eligible子集保持；次级HOLE在原生合法域不可能，非仅未观测；one-pass/iterative阻塞集在此原因下重合但非完整变体等价；抽象81/192非原生频次。修复iterative分支COMMIT未更新ledger_cleared回归（fixed端点两变体均清(0,15)历史相同）。停HOLE补丁循环，分析81合法三元表输出保持：仅3常量表多值子集不变，含singleton bypass 0/81；归档7表全三元且多值不变0；示例[0,1,2,2] triple2/pair01=0，[2,2,2,2]多值2但singleton原始值。区分合法性/输出不变/功能身份/可达性；下一步内容形成/保持与宽输入。**

## 一、AUD-591—594更正

- **AUD-591**：分支helper测试不证完整后继/charged历史语义；本模型仅有限受限域。
- **AUD-592原生结构证明（条件合法pre_rel+native derive）**：
  - 合法状态S2/3材料全三元（state.legal禁止HOLE）；
  - S1只能被唯一owner WRITE以父句柄guard和同快照P0/R0目标，材料写值唯一，无不同值冲突；
  - S0只能由ALLOC释放全部free材料HOLE，无不同值；
  - HALT材料free写仅actor S2；其他opcode不写材料；
  - 故原生不同值材料冲突全在S2/3，表内容全三元；任意eligible子集保持该性质；
  - 之前次级HOLE fixture在原生合法域**不可能**，非仅未观测；物理INPUT/GATE保持active三元材料，AGE释放并移除依赖child；完整pre_rel合法保持若作全称定理仍需显式证明，本裁决仅条件定理。
- **AUD-593**：原生合法快照下次级HOLE表异常不可能发生；one-pass与iterative阻塞写者集合在此特定原因下重合（removal不新造非材料/非三元贡献冲突；表有效）；不证完整变体等价；HALT HOLE vs ternary冲突初始即阻塞；抽象81/192计数正确但非原生频次或独立设计需求。
- **AUD-594修复**：v3 iterative分支COMMIT后漏更新ledger_cleared；已补清除更新；fixed端点两变体均清`(0,15)`、history_out相等（回归验证通过）；此前条件性历史差异已消除。

## 二、表输出保持/功能身份分析（零转移，AUD-595落实）

脚本：`science/Q-GAP13-5_UH2_CONTINUOUS/table_functional_preservation_analysis.py`；只读归档/枚举，不step。

- 81个合法三元表（4项全0..2）：
  - 多值子集不变表仅3个常量表`[0,0,0,0],[1,1,1,1],[2,2,2,2]`；
  - 含单写者singleton（绕过表直接写原值）后全结果不变表**0/81**；
  - 示例：`[0,1,2,2]` triple子集结果2、pair{0,1}结果0，移除写者改变输出；`[2,2,2,2]`多值子集全2但singleton写0/1/2有差异。
- 归档7个table_word：全部三元；多值子集不变0；全结果不变0。
- 宽输入静态耦合：widened改变slot0材料格（含可能表窗）；实际widechar组合提交0，故为静态耦合非已观测冲突结果变化。
- 区分：
  - **合法性**：原生定理限制不同值材料冲突表为S2/3三元表；81合法三元表均合法；抽象HOLE字排除。
  - **输出不变性**：仅3/81常量表多值不变；含singleton0/81；归档7表0不变。
  - **功能身份**：输出相等/不变本身不等于功能身份；需下一加工读取/激活/消费，OPEN。
  - **可达性**：81/192抽象计数非原生可达/频次；归档7表全三元；表内容可被普通写和宽输入改写；不声称所有表可达或稳定。
- 不预装稳定表；下一步研究实际内容形成/保持与宽输入。

## 三、裁决与下一步

- 接受AUD-591—596；完成原生表域限制定理、iterative清除修复与表输出保持分析；不建UH-3/新候选源码、不申请或消耗预算、不重跑、不改冻结/旧入口/GRANT/旧证据；GAP-13/U10/共同Φ OPEN；MAP无节点边变化，9b/10未通过。
- 下一步（零转移）：研究合法原生内容如何形成/保持/改变组合表与关系组织、宽输入如何经固定widened影响内容与依赖，区分合法性/输出不变/功能身份/可达性；不自动扩大网格/运行；任何实际候选/实验须新预注册+独立D准入+用户明确授权。


## 更正（AUD-597—602，2026-12-25）

- 表字直接从pre_rel导出7/7；4输出不在原值集/3一保持singleton/14限制3保持11改变非实际写者移除。
- 条件定理不同pair无表双保持、triple恰一；功能身份可条件未来可用非仅立即激活；WIDE_SYNTH哈希补入。
- 替代供值：同调用无替代raw提供者；UB1链表上下文变化提供输出2（组织替代路径）；US1需两贡献；功能等价OPEN。详见 [AUD-597—602](A_UH2_AUD597_602_ALTERNATIVE_SUPPLY_AND_FUNCTIONAL_EQUIVALENCE.md)。
