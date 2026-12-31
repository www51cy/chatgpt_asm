# C/B/Codex · M1 新整机综合构造与能力评估报告

- 日期：2026-12-31
- 角色：B/C/Codex（M1-A 资产综合、M1-B 基础数学反推、M1-C 独立继承候选原型、M1-D 机器实际能力评估；独立 D 审计与 A 裁决待）
- 任务：执行 A M1 开启裁决（`M1_SYNTHESIS_MINIMAL_COMPOSITION_REVERSE_DESIGN_AND_INHERITING_NEW_MACHINE`）
- 输入提交：`a0bb2031972e75a53c4575215e41f4e129b8a5b2`
- 状态：**M1_PROTOTYPE_SUBMITTED_FOR_INDEPENDENT_D_AUDIT**；非自然运行、非 READY_TO_RUN、非候选准入，Stage 9/10 未过。
- 未修改冻结 `bases/U1-R`、原始 68,488 拍证据、旧资产、CURRENT/HANDOFF/manifest；`native_calls=[]`。

## 1. 交付与哈希

- M1-A 全资产综合：`mathematics/M1_ASSET_SYNTHESIS_AND_FAILURE_CONSTRAINTS.md` SHA256 `e6179acd...`
- M1-B 基础组合数学反推：`mathematics/M1_MINIMAL_COMPOSITION_REVERSE_DESIGN.md` SHA256 `d11c40c6...`
- M1-C 候选合同：`artifacts/M1_MACHINE_SYNTHESIS/M1_CANDIDATE_CONTRACT.md` SHA256 `031eba21...`
- M1-C 候选源码：`artifacts/M1_MACHINE_SYNTHESIS/m1_candidate.py` SHA256 `ad1042bfd4cfca6537a110b90ae9955dec630e9b94a070d68c32fb092ba9cf68`
- M1-D 评估程序：`artifacts/M1_MACHINE_SYNTHESIS/evaluate_m1_candidate.py` SHA256 `7cf74df9...`
- 单元测试：`artifacts/M1_MACHINE_SYNTHESIS/test_m1_candidate.py` SHA256 `6597f0d4...`（5/5通过）
- 能力结果：`artifacts/M1_MACHINE_SYNTHESIS/m1_capability_result.json` SHA256 `09ff10fc92732a4c0642811ee788cf680669c36d7baa278b73256d26f2bfdb8f`

## 2. M1-A / M1-B 实质综合结论

- 全资产综合覆盖 U1、L567、U1-R、BR-W/MINIMAL_UNIT、UH-2 R1–R22 及历轮形成/继承/消费/联合/再生产/阴性；明确区分已验证机器能力、局部数学/固定夹具正证、硬反证与来源/未决缺口。
- 失败结构归因：旧SMC/ICR/RWEL 重叠4词、无稳定机制边界；生产输出与自身再生产未在同一最小单位内闭合；身份/值/功能三层混淆、同值/旧值驻留/部分映射替代完整生产功能；来源位置抑制/种子依赖/目标反解与融合标签污染。
- M1-B 反推基础：**有序功能—反馈复合单位（FFFM）**；最小复合单位含不相交 P（生产）块与 F（反馈）块；输出函数由当前材料内容决定，阶段P写多目标输出/消费token/写信号，阶段F同单位顺序读取实际P输出并写回反馈token；无隐藏侧表/预置语义结果；完整多目标生产函数要求每拍由accepted P重写并匹配全目标，不接受值驻留；来源位置抑制/反馈阻断/单键恢复/冲突失败关闭/旧能力回归明确。
- 92格/4词块视为继承兼容实现参数，不是基础唯一常数；候选抽象以复合单位/材料域描述，后续可参数化。

## 3. M1-C 候选（M1-FFFM-v1）与 M1-D 能力实测

固定合法夹具由冻结 `u1r.state.World/HistoryWorld` 构造（unit0 active、unit1 S=1、unit2 free；epoch1；tape64；credit GRANT），无外部归档依赖。默认双不相交复合单位 A(base0)+B(base8)、producer word `[1,0,0,0]`、输出初值0、输出通道 `(80,81,82)`。

| 能力测试 | 结果 |
|---|---|
| 基线4拍：accepted P / F 事件每拍 | 2 / 2（4/4拍）；输出映射每拍 `{80:1,81:2,82:1}`；final outputs `(1,2,1)` |
| 持续抑制原来源位置 `{0,4}` 全词4拍 | 源A身份0出现；B单位每拍 P→F accepted；每拍完整映射与基线全等；A反馈身份0出现 |
| 反馈阻断（抑制A下阻断B反馈） | 首拍B P事件1、F事件0、P token 1→0；后续2拍无P/F事件、无映射再生（输出格旧值驻留不计）；合法 |
| 单键恢复P token `p0=1` | 下一拍P/F事件各1、完整映射恢复，再下一拍持续；恢复=baseline map |
| 持续反馈阻断 | step1 P=1/F=0，step2 P=0/F=0；无再生 |
| 负控：无就绪token | P事件0，无输出映射事件 |
| 负控：双生产单位输出映射冲突 | `M1_OUTPUT_CONFLICT_REJECT`，无P事件/输出映射，失败关闭 |
| 负控：全部单位位置抑制 | 无事件，无生产 |
| 观察器/检查点 | 观察5次不改digest/checkpoint；checkpoint restore逐字节一致；恢复后步进状态与事件一致 |
| 继承 U1-R legacy 回归 | `python -I bases/U1-R/tests/verify_single_engine.py` exit0，`BOUNDED_SINGLE_ENGINE_PASS`；冻结源文件哈希记录在结果；旧 `u1r.step` 保留 |
| 原件/来源完整性 | 未改 bases/U1-R、旧证据、CURRENT/HANDOFF；native0 |

### 新旧机器能力增量（M1-D 表）

| 能力 | 旧 U1-R/SMC固定域 | M1-FFFM 固定原型 |
|---|---|---|
| 继承旧U1-R单引擎回归 | PASS（legacy） | PASS（legacy未改，候选新层同时存在） |
| R22完整多目标功能在来源位置抑制下保持/反馈维持 | 0/12（D R22 accepted negative） | 1/1 engineered fixed fixture：原A位置全抑制后B每拍维持完整3目标映射，反馈实际消费输出并恢复token；反馈阻断停止再生，单键恢复恢复 |
| 身份/值/功能分层 | 身份/值/功能多处不匹配 | 替换身份B≠原A，材料值全匹配，完整目标映射全匹配；反馈token映射同步 |
| 值驻留 vs 再生 | 旧脉冲仅驻留/单次 | 每拍accepted P重写映射；反馈阻断后保留旧值但无生产事件，不算再生 |

**实际能力增量结论**：相对旧SMC固定域（完整功能反馈保持/替代/再生成0/12），本候选在固定合法夹具中首次实现**有序P→F复合单位的反馈握手**：原来源位置全部抑制后由另一复合单位维持完整3目标映射；反馈消费实际输出信号并再生生产token；精确反馈阻断停止再生、单键恢复恢复，且旧U1-R legacy单引擎回归保持。该替代表现来自新的组合法则（生产与再生产在单位内顺序耦合），不是增加预置角色/窗口/测试或修改旧SMC参数。

## 4. 必须保留的限制/反证（不夸大）

1. **替代单位B是固定合法初态中的第二复合单位**：本原型证明反馈握手可维持完整功能并耐受原来源A位置抑制，但**不是B由A输出或A缺失自发形成**，也没有证明无预置第二单位时的新机制起源；这是M1下一首要反证/扩展。
2. **单固定夹具/少量单位**：1/1 engineered fixed fixture，不是频率、全状态覆盖、自然谱系或一般定理；无Stage9/10、无自然/READY/D04/来源准入。
3. **候选模式继承范围有限**：候选直接使用冻结状态/检查点合法域并保留U1-R legacy入口/回归，但旧U1-R的完整物理输入/AGE/GATE/宽字符/关系derive/资源微动作尚未集成到候选新模式；本版是组合层原型候选，不宣称整机物理已全部替换/整合。
4. **复合单位P/F结构是研究者定义的基础架构**：无学习机制/预置语义结果，但角色/块结构本身仍是候选假设；需D/A审查其是否仍预置了功能边界。
5. **输出映射证书**：完整功能映射为原型定义的固定3输出通道+feedback token handshake；非全输入输出函数等价证明；重定位/更大网络需另预注册。
6. 旧SMC/ICR等所有资产和阴性保留；融合/标签负控保留；不可把本原型结果当Stage9/10或历史自然机制形成。

等待独立 D 审计与 A 最终裁决。
