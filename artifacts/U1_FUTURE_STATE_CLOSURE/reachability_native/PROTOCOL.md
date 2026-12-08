# §35 原生 historical candidate 有界可达性负证 — 冻结协议（运行前预注册）

- 角色：Codex（有限工程计算；不改冻结物理，不做科学裁决，不动 C/B 权威件，不动 CURRENT/HANDOFF）。
- 授权：decisions/U1_FUTURE_STATE_CLOSURE.md §35（A，2026-12-08）。
- 实际开工 HEAD：以运行脚本运行时 `git rev-parse HEAD` 实测写入 `logs/run.log` 与 `RESULT.md`，不在本文硬编码。
- 目的：对**一次**原生 historical candidate 合法构造做 B 定理 A / 定理 B / 推论 B1 的**有界负证验证**（negative certificate），不是寻找阳性、不是自然积累证据。

## 1. 冻结对象与参数（不调参、不搜输入、不注入、不反事实）

构造复用 `artifacts/U1_FUTURE_STATE_CLOSURE/tests/bounded_real_machine.py`（blob `6703b313d49a4216396e66254ee9fef2de10daeb`）的 TTL 构造：

| 项 | 冻结值 |
|---|---|
| 池类 | `asm_core.bootstrap.BootstrapPool`（原生，MRO 见运行日志）|
| 初态 | `"0"*48`（48 零状态）|
| 初始程序 | 44 零 trit（由构造器生成，未安装任何程序）|
| capacity | 3 |
| ttl | 20 |
| budget | 400 |
| input_law | `historical/candidate`（BootstrapPool 默认 historical 机制）|
| scheduler | `uid`（BootstrapPool 默认）|
| tape | `"乙丙丁甲"*100` |
| tape 标量长度 | 400 |
| tape UTF-8 字节长度 | 1200 |
| tape SHA256（UTF-8）| `1aef1d97daefad0086cddc31790b425a4ce027f4afcb280bd6026530f59d2d88` |
| tape codepoints | U+4E59 U+4E19 U+4E01 U+7532（乙丙丁甲）|

运行前脚本**实测**上述身份（含 SHA/编码/长度/budget/机制/profile_record/MRO/冻结源清单），任一不符即停止并保留证据。

## 2. 执行纪律

- **仅一个**原生实例。
- **严格最多 21 次 `step()` 调用**（tick 0..20）。失败/拒绝也计入调用计数。
- 提前停止仅在**异常**或**无 live 节点**（此后 pending 结构冻结）。
- 不执行全套基线测试、不恢复续算、不新增观察取指、不注入、不反事实、不延长预算、不扩窗。
- 复用既有 `checkpoint.capture_checkpoint`，且**仅在 step 正常返回后**捕获（不 mid-tick、不 after-run）。
- 每完成拍封存：完整 checkpoint payload（写入 `checkpoints/`）+ 事件新增后缀 + 全节点身份/`parent`/`child`/`live`/`born`/`pc`/`ptr`/`reg`/92 格 + `removed` + 输入游标（`_next_tick`）+ 计数器（reused/denials/faults/allocation_attempts/max_nodes）+ TTL 删除记录。

## 3. 首个合法 pending 的选择规则（运行中数据驱动，预注册）

- “合法 pending” ⟺ 节点满足 `live == False`、`mem` 中存在 `None` 孔、且其 `parent = p` 存在于 `nodes` 且 `p.child == c.uid`（即定理 A 未触发）。
- 选择**最早出现**的合法 pending；若同一拍出现多个，取最小 `uid`。确定后**固定 UID**，不再改选。
- 首次出现边界 `s` = 该 pending 首次被观测到的那次 step 正常返回后的 `_next_tick`（初始边界为 0）。
- 若整段运行**从未出现任何 pending**：只报告 B1 有界见证与事务 OPEN，不再选目标。

## 4. 证书量（B 定义，从实测状态计算，不硬编码）

固定目标 `c`（UID `u`）、父 `p`，在边界 `s`：

- 孔集 `M(c) = { j : mem_c[j] is None }`，`m = |M(c)|`。
- `r = p.ptr`；`d_p = p.born + ttl`；`d_c = c.born + ttl`（ttl 有限）。
- 窗口剩余 `h = min(21 - s, 400 - s, len(tape) - s)`。
- 可用拍上界 `A = max(0, min(s + h, d_p, d_c) - s)`。
- 孔槽需求 `L(m, r) = 1`（m=0）；否则 `L = 2*m + (0 if r in M(c) else 1)`。
- 松弛 `S = A - L`。
- 孤儿（定理 A）：`p not in nodes` 或 `p.child != c.uid` → 永久无出生证书。
- 定理 B 期限不可出生：`A < L`。
- 永久事务障碍：`min(d_p, d_c) - s < L` 且 ttl 有限 → 任意延长 h 也不能令该 c 出生。
- 最早可能出生 tick 下界：`s + L - 1`（必要下界，非承诺）。

对目标在每个存在边界计算上述量，构成**逐拍证书表**；将**首次出现边界**的证书作为指定证书。

## 5. 出生与 B1 检查

- 全窗扫描 `events` 中的 `('BIRTH', t, p, uid, gen, code)`；统计全 BIRTH 数、目标 UID 的 BIRTH（后续同 UID BIRTH）。
- 若目标证书禁止区间内出现同 UID BIRTH → 记为**反证**，保留证据并停止（核查 TTL 边界/写者身份/槽数，不靠重定义证书规避）。
- B1 全机首出生边界：从合法空程序单创始态出发，第一笔 BIRTH 的 tick 下界为 ≥184。在 21 拍窗口内若实测 BIRTH=0，且 ttl=20 ≤ 184，则 `tick20` 后创始者（born=0）被 TTL 删除；若此后**无 live 节点**，结合吸收论证（无 live ⇒ 无 ALLOC/SEAL ⇒ pending 冻结）可推断该参数轨迹在任意延长预算下亦无 BIRTH。
- **严格区分**：实测有限窗口（0..20 观测） vs 数学推论（吸收）。若到 tick20 后仍有 live 节点则不宣称永久，仅报有限窗口阴性。

## 6. 界限与不宣称

- 不把预设短 TTL（ttl=20）的阴性当作默认机器（capacity=3/ttl=20000）障碍或历史贡献。
- 实际合法原生轨迹属**人为选定环境/参数的数学验证**，**不是**第 9 阶自然积累证据；第 8 阶局部因果保持、第 9 阶未通过、第 10 阶未证。
- 不证明 §4 正证、不宣称任何自然可达性/功能/积累结论。
- 若工具或环境不可执行，记录真实阻塞，不用报告代替运行。

## 7. 交付（`artifacts/U1_FUTURE_STATE_CLOSURE/reachability_native/`）

- `PROTOCOL.md`（本文）
- `run_reachability_native.py`（运行脚本）
- `logs/run.log`（实际 stdout/stderr 与退出码、开工 HEAD、源身份实测）
- `checkpoints/checkpoint_s*.json`（初态 s=0 与每完成拍 s=1..N 的完整 checkpoint）
- `input_tape.txt`（完整 tape）与 tape 身份
- `certificates.json`（逐拍证书表 + 汇总）
- `RESULT.md`（结果与证据边界）
- `SHA256SUMS`（本目录证据清单）
