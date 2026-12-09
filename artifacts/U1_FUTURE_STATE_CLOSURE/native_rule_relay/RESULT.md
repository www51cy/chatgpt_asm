# §65 NATIVE-RULE-RELAY — Codex 纯状态律识别（NOT_IDENTIFIABLE）

角色：Codex（`artifacts/` 内有界工程计算）。本窗口**只用冻结状态律计算**，零 Pool 创建 / 零机器 step / 零 fetch / 零恢复 / 零自然或反事实运行 / 零输入搜索 / 零新增机器拍；未扫其它 UID 谱系、未扩窗、未换指标、未调用旧失败 runner、未改 `CURRENT.md`/`HANDOFF.md`、未合并 PR。
开工 HEAD `1181fde`（A §65 授权）。证据等级：FACT（本地实跑/账本）/DERIVED（局部代数）/BOUNDARY·UNKNOWN（全机因果未证）。

**判定：NOT_IDENTIFIABLE。** 在 §60 同一宽输入 base UID1 自然窗口 `[2246,3338]` 内，无任何 `(t,i,d)` 同时满足“非同值规则复制 + 旧加工关系继续 + 新非零路由形成”的联合义务。按协议返回 A 收口，不自动另派角色。

---

## 1. 先复算 A 的固定边界纤维（必须第一步）

运行 A 的 `reproduce_fixed_rule_fibres.py`（纯状态律，无 Pool）：三个固定入口（历史 s08133 tick8133 `丙`；宽 base tick2246 `A`、tick2247 `B`）逐字段与 A 证据 `evidence/manager_fixed_rule_fibres.json` **完全一致**（q/T/r/donor/injection/copy/output48/unique_outputs/one_coordinate_differences 全等；宽 base 两拍重建 48 输出 == 真实封存拍末）。内部 `assert` 全部通过，**无差异需先报**。

结论（FACT）：A 的固定背景纯状态律结果可独立复现；A 结论（供体2/注入2 两拍保持，无规则复制，r=120/122 48 输出碰撞）如实成立，非本轮新增。

## 2. 流身份 / 原料 / profile（原始包身份 OPEN）

| 项 | 值 |
|---|---|
| 状态流 | `register_relative_jump/runs/base_u1/base_u1_states.jsonl.gz` |
| 压缩字节 | `5310657`（与 A 一致） |
| 解压字节 | `52481030`（与 A 一致；gzip CRC32/ISIZE 读到 EOF 自动校验通过） |
| 解压 SHA256 | `86803a42…a5654d4` — **等于 base_u1 报告 `states_hash`**（同字节） |
| 输入前缀 | `u1_switch_shuffle51042_prefix68488.txt`，68488 Unicode 标量，SHA256 `12d8a919…b59b93`（= A / §60，`prefix_sha_matches_a=true`） |
| 真实 profile | `historical-bootstrap-path-b`，`input_law=widened`，`source_pin=510d1520f`，budget 68488 |
| 事件流 | `base_u1_events.json.gz`（仅按需读，未重写） |

结论（FACT）：所用原件身份与 A/§60 一致，未重建门禁；**原始压缩包身份仍 OPEN/UNKNOWN**，本轮不复核、不据此升级。

## 3. 状态律 vs 封存内容区（诚实边界）

窗口 `t=2246..3339`（1093 个状态律推进），以 `state@(t-1)` mem48 + `tape[t]` 直接算：

- `candidate_step` 与 `reference_step` **逐拍完全一致**（0 失配）：两独立语句序状态律自洽。
- 状态律输出 vs 封存 `state@t` mem48 **43 拍失配**：这些拍机器在内容区（mem[0:48]）另有写入，纯状态律不是该拍内容区的完整演化。失配拍号见 `evidence/native_rule_relay_scan.json:order_law.sealed_content_mismatch_ticks`（如 2299/2364/2441…）。

结论（FACT/BOUNDARY）：内容区不能一律当纯状态律；下面识别对每个候选**额外要求其两拍均为纯**（状态律 == 封存 48 末），否则复制输出可能已被机器改写入口覆盖，不予认证。端点相等**不**证明无 tick 内瞬时/同值写。

## 4. 联合识别扫描（核心判据）—— NOT_IDENTIFIABLE

对 `t∈[2246,3338]`、接收区 `i`、实际供体 `d≠i`，以真实入口 mem48 + 真实输入算 q/路由 D/注入 g/复制守卫/r⁺/T⁺。义务链（顺序漏斗）：

| 阶段（对 290 个“存在供体且非同值复制”候选） | 计数 |
|---|---|
| 候选复制事件（`copy[i]` 且 `r_d≠r_i`） | **290** |
| 失败A：封存 48 末未携带 `r_i⁺=r_d`（被机器覆写） | −2 → 剩288 |
| 失败B：供体 d 在 t **无旧加工角色**（无路由 e 或 `g_d=0`） | −272 → 剩16 |
| 失败C：t+1 供体 d 未持续同一 e 且 `g_d≠0` | −15 → 剩1 |
| 失败D：t+1 接收区 i 未形成“不同非空供体、`g_i≠0`”新路由 | −1 → 剩0 |
| 两拍交叉核验失败（候选/参考/封存 48 三者不齐） | −0 |
| **通过（witness）** | **0** |

失败结构（FACT/DERIVED）：290 次非同值规则复制中，**208** 次供体 `T_d=0` 或 `r_d=2`（无路由，无旧加工关系），**64** 次供体有路由但注入 `g_d=0`，**2** 次封存入口被机器覆写（`t=2760 i=1 d=2`、`t=3260 i=0 d=2`），仅 **16** 次供体在 t 真正活跃（e 非空且 `g_d≠0`）。这 16 次的 t+1 义务如下（近失证，均不满足联合）：

| t | i | d | e | g_d(t) | t+1: d→? (g_d) | t+1: i→? (g_i) | 供体持续 | i 新非零路由 |
|---|---|---|---|---|---|---|---|---|
| 2259 | 0 | 1 | 2 | 2 | 2 (1) | 1 (0) | ✓ | ✗ |
| 2312 | 1 | 0 | 2 | 2 | None (0) | 2 (1) | ✗ | ✓ |
| 2728 | 2 | 0 | 1 | 2 | None (0) | 1 (1) | ✗ | ✓ |
| 3079 | 1 | 0 | 2 | 2 | 1 (1) | 2 (1) | ✗ | ✓ |
| 其余12例 | | | | | | | ✗ | ✗ |

近失证要点（FACT）：**唯一**供体持续成立的是 `t=2259`，但同拍接收区 i 在 t+1 仍指向同一供体 d 且注入 `g_i=0`——未形成新非零路由；另有 3 例（2312/2728/3079）i 形成新非零路由但供体 d 在 t+1 已断（`donor_d=None` 或 `g_d=0`）。**“旧加工关系继续”与“新非零路由形成”在本窗口从不共同成立。** 逐例数据见 `evidence/native_rule_relay_scan.json:active_donor_near_misses`。

结论（FACT/DERIVED，限域）：在本封存窗口与冻结状态律下，联合形成/旧新共同表达**不可识别**；不是“同类路由再激活”冒充独立功能的问题（连再激活与旧关系并存都未出现），也未用出生数判定。

## 5. 未做（依协议的有界停止）

- **无 witness ⇒ 不计算两种局部代数对照**（`r_d→2` 区分旧注入+复制值；t+1 用原生非复制值 `(r_i+q_i[0]+q_i[7])%3` 替换 i 的 r）。这些义务只对 witness 定义；按 HANDOFF“无额外计算”不代对近失证外推。若需近失证的代数不满足性，须 A 另授权。
- **无 witness ⇒ 无“两拍逐事件内容区写通道”取证对象**；内容区机器写入已由 §3 的 43 失配拍与 §4 的 2 次覆写独立记录，作为全机因果 BOUNDARY。
- 未扩窗、未换指标、未扫其它 UID、未恢复机器、未做完整 step、未新增机器拍、未改输入/物理。

## 6. 证据等级与对下一决策的影响

- 阳性（限域）：状态律两序自洽；A 固定纤维可独立复现；290 次非同值规则复制真实存在。
- 阴性（FACT，限域）：**不存在**“供体旧加工持续 ∧ 接收区新非零路由形成”的联合见证（`[2246,3338]` UID1）。这改变 A 的下一步决定：本判据下 native rule relay 不成立，返回 A 收口，不自动派 C/B/D、不造新物理、不扩窗找其他状态差。
- 边界（BOUNDARY/UNKNOWN）：局部状态律代数 ≠ 全机因果；原始包身份 OPEN；9a 有限证据保持、9b/10 未过；工程/计算不提升阶梯。

## 7. 交付物

- `artifacts/U1_FUTURE_STATE_CLOSURE/native_rule_relay/scan_native_rule_relay.py` — 最小复用纯状态律扫描程序（无 Pool），可复算。
- `artifacts/U1_FUTURE_STATE_CLOSURE/native_rule_relay/evidence/native_rule_relay_scan.json` — 机器可读结果：流身份、状态律失配、漏斗、16 近失证、2 覆写、判定 NOT_IDENTIFIABLE。
- `artifacts/U1_FUTURE_STATE_CLOSURE/native_rule_relay/RESULT.md` — 本报告。

**复现**（纯状态律，无机器）：
```bash
python3 artifacts/U1_FUTURE_STATE_CLOSURE/native_rule_relay/reproduce_fixed_rule_fibres.py
python3 artifacts/U1_FUTURE_STATE_CLOSURE/native_rule_relay/scan_native_rule_relay.py
```
