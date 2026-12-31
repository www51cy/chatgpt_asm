# N1 报告：源消失后历史聚合贡献保持、实际下游材料生产与来源/版本不足界

- 任务：`N1_HISTORICAL_CONTRIBUTION_RETENTION_UNDER_SOURCE_LOSS_AND_SUCCESSOR_REUSE`
- 角色：C 机器/实验分析（B 数学文档同轮；Codex 工件）
- 输入提交：`main` `1a4a48bb4738844c46a3c80039dc7e8cfc110492`（A 开启 `24e556d9257d0c0a58c71e59c3093816ac863f1d`）
- 交付目录：`artifacts/N1_HISTORICAL_CONTRIBUTION_RETENTION_UNDER_SOURCE_LOSS/`
  - `n1_retention_checker.py` SHA256 `feb4f0788337d02b4e8e936fe1e158be852bb756e0bb78be81d1a8251f0b090b`
  - `n1_result.json` SHA256 `add87962212fa23b569c6b42b410ac4f2b2ff070a3f331c6ecade610a5689eaf`
  - `test_n1_retention.py` SHA256 `981849441ad385afa01bf5600fd07a258517147ce48d6e045f2231637825438a`
  - `N1_CONTRACT.md`
- 数学文档：`mathematics/N1_SOURCE_LOSS_HISTORICAL_CONTRIBUTION_RETENTION_AND_PROVENANCE_BOUND.md`
- 状态：`N1_SYNTHETIC_SOURCE_LOSS_RETENTION_WITH_PROVENANCE_BOUNDARY_DELIVERED`（有界合成失源聚合保持原型 + 实际下游材料 production/feedback + 来源/版本不足界；非完整来源/版本认证、非自然运行、非整机验收）。

## 1. 执行边界与证据门禁

实际运行：
1. `python3 -I artifacts/N1_HISTORICAL_CONTRIBUTION_RETENTION_UNDER_SOURCE_LOSS/test_n1_retention.py` → `N1_TESTS_PASS`；
2. `python3 -I .../n1_retention_checker.py` 生成 `n1_result.json`；
3. `tools/check_repository.py` 全 PASS，`tools/test_root_contracts.py` 5 tests OK。

`natural_run=false`、`ready_to_run=false`、`new_whole_machine_candidate=false`、`native_step_calls=0`、`fixed_archive_replay_steps=0`；54 个合成合法夹具全部标为非自然。未调用 `u1r.step`/M8 candidate step；未改冻结基座/旧证据/A 专属文件；未触碰未跟踪 `uh2_i08_v8_target_fixture_g8zr8pk8/`。

**47 项固定证据 pins 全通过**（含 D L1/L1/K1/D K1/M1–M8/F/G/H/J 原件与源码）；**D-L1-04 实际入口修复**：N1 main 对真实 `artifacts/U1_R_G1/world.jsonl.gz` 调用 `k1.check_archive` 通过（gzip/logical SHA、320 unique records）；临时仅保留首行的归档被 `check_archive` 明确拒绝；缺失归档结构化 `archive_missing` FAIL、空证据根/无关替换拒绝；继承严格 JSON/重复键/NaN/Inf 与冻结状态变异/恢复控制通过。

## 2. 合成源消失历史聚合原型

无侧块、无新格/槽/标签、无外部 R 参数、无 R 材料侧块：

1. 合成合法冻结 `HistoryWorld` 对由 M8 纯 `runtime_operand` 内部实际计算形成 R=(2,0,0) 或 (1,0,0)。
2. 形成阶段要求恰有两个 signed recognized source units，验证每个 source product 三格完整且等于实际 R 下冻结 `eval_rule(source_p,R)`；按 base 顺序取有序 x,y，写 signed successor unit `q=x+2y` 到现有空白 span（base24），更新全部 6 个 org markers；source units 局部 p/f/check/product 不变。
3. 源消失三模式：release（清除两 source units 24 格，仅留 successor）、hole（source product 置 HOLE）、replace（source product 置固定 `(0,0,0)` 对）；successor q 不变。formation/release/downstream 均通过冻结 `World/HistoryWorld` 合法性与严格 checkpoint 往返。
4. 下游生产使用**另一个**合成合法状态对内部计算实际 R：R200 形成 R=(2,0,0) → 下游实际 R=(0,0,1)；R100 形成 R=(1,0,0) → 下游实际 R=(0,1,0)。对 release 后唯一 successor 执行 M8 式 production+feedback：product 三格实际写入材料（非 HOLE）、feedback 接受、token/ack 写回、识别仍 `[24]`。

54 夹具结果（每 R 27 种变化）：
- `distinct_q_historical=27`、`distinct_historical_downstream_product=27`、材料 product 三格 distinct27 且全部非 HOLE、`feedback_accepted=true`；
- 源在场 direct reader q=历史 q 27/27；release/hole 后 direct reader 不可用 27/27；replace 后 direct reader 可用但仅 1 个常数 q（无历史依赖），successor 仍 27 历史值；
- 清除 successor 后识别空、输出丢失；交换有序源改变 q 计数 26/27（唯一相同为 x=y 对称）；
- 形成/源消失/下游全程合法+checkpoint 一致；source units 在形成阶段局部材料不变。
- 负控：第三完整 product 通道 54/54 拒绝；篡改 source product 相对实际 R 规则不符 54/54 拒绝；两 R 样本共 52 个错误实际 R 状态对接受 0；API 无 expected_R 参数、无 R 材料侧块。
- 成本（抽象材料赋值，非 D04）：形成 unit 9 + markers 全部6 + 下游 production 4 + feedback 2 = **21/夹具**；source-release 反事实清除24格另记；每次实际 R 扫描184材料/H格（形成+下游各一次368），M8 未计价/信用 D04 未闭合。

## 3. 来源/版本严格不足界（未完成完整认证）

本原型只保留形成时刻有序位置与实际 R 值匹配下的聚合 q 和 successor 材料，不保留源规则系数/形成 R/形成时间/生产版本/接受事件轨迹凭证：
- 有序产品对 729=3^6 状态 → q=27=3^3，纤维 **27**（每 q 有27个有序源对）；
- 精确认证有序源对至少还需 **3 trits=27状态**；canonical7 布局余 `[90,91]` 两格仅9态 <27；product 格被下游生产覆写；unit p/f/check/markers 均被 signed recognition/feedback 占用；冻结 H 是 legacy pre-rel 历史语义非免费存储，完整状态无事件日志/版本字段。
- 因此当前固定 M8 字段/语义下不存在可持久认证任意有序源对/生产版本/形成轨迹的通道；这是针对当前字段与 canonical7 的有界不足界，不一般性排除改变关系/状态/布局后实现版本认证，也不推出必须扩92格/槽/标签为唯一方案。加入源系数/上下文/版本/时间仅提高所需状态数。

## 4. 旧功能、容量与边界

- 形成阶段 source units 局部 p/f/check/product 与识别保持；successor 使用一个正常 signed unit span（base24），无侧块、无新格；release 后 source 空间释放但为显式反事实，不声称自然释放/旧功能继承已完成。
- 未解决/未证明：真实自然历史、合法自然前像可达性、实际 accepted production 事件历史、完整有序来源/版本/轨迹认证、满7-unit容量下后继 span 分配/旧 accepted footprint 仲裁、侧块/历史版本化持久存储、D04 全成本/信用闭合、任意长度递归/推理旧功能保持；原型 checkpoint 合法但非原生运行。
- 若 A 要升级真实机器构造，需另行设计显式来源/版本关系或版本化材料状态，明确定义旧足迹/释放/写入/仲裁/成本与满7容量策略，并另交精确候选提交、合法完整前像、固定预算/停止条件获单独授权；不能自动扩92格/加槽/标签/免费历史/旁路，无 `READY_TO_RUN`/M9/H2/Stage9/10/D04。
- 待 D 独立审计、A 最终裁决；本报告不代替审计/验收。
