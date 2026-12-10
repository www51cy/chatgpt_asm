# §74 RESULT — U1-EVO collision-v1 engineering integration (Codex)

一句话结论：**候选 `EvoCollisionPool` 已接入真实继承引擎，五项聚焦集成测试全部 PASS**。真实原生拒写发生时，被拒的程序区提案经 SHA 尾段选中一个内容 trit 并被改写；同一 tick 的 ISA 槽照常执行；程序区不变、内容区恰好改一个 trit；检查点可存/取/续跑，且跨类恢复被拒。**这是合成工程夹具，不是自然史证据，`natural_computation=false`**。

## 做了什么（受 MANAGER_74 约束）

- 继承冻结 U1：`BootstrapPool`（`asm_core.bootstrap`，profile `historical-bootstrap-path-b`），冻结 widened 输入律 `asm_core.state.candidate_step`；沿用现有检查点/序列化接口 `engineering/interfaces/checkpoint.py`。候选 `engineering/candidates/u1_evo_collision.py::EvoCollisionPool`，纯原语 `engineering/candidates/evo_collision.py::collision_update`。
- 合成边界：用纯搜索（0 次 `pool.step`）找到种子 `x0`，使**冻结 widened 律**推进后的 `x2` 命中冻结门触发（程序址 50，值 2，程序区原值 0），并预置一个「已验证复制 + 未完成死子」边界，使 tick 0 真实发生一次原生拒写。拒写与内容改写均由真实引擎代码产生，只有起始边界是合成的。
- 每步 `pool.step` 调用前先落账（`attempts.jsonl`，attempt-before / done-after），累计封顶 128。

## 五项聚焦测试（evidence/integration74_run2/evidence.json）

| 测试 | 内容 | 结果 |
|---|---|---|
| identity_inheritance | MRO 父类=BootstrapPool；step_fn=`asm_core.state:candidate_step`；profile=`U1/G14-J/evo-collision-v1` | PASS |
| A no-block native parity | 无验租边界，Base/Candidate 各 10 tick；节点快照、共享账目、rng 全等；`blocks=0`、`collision_events=0` | PASS |
| B block identity + one content change | halt 隔离，tick0：1 次真实 block（addr 50, old 0, new 2）；1 个 collision_event；内容区 diff=`[44]`；程序区 `[0]*44` 不变；无 ISA | PASS |
| C real execution slot | 同一合成边界下 Base vs Candidate：两边同一 ISA 槽都执行（`active_steps={0:1}`，冻结 persistent-reuse `reused=1`，events 相同）；内容区仅 addr44 不同；Base 内容==`x2` | PASS |
| D checkpoint + event stream | tick0 后 `collision_events` 入检查点；write/read/restore 到同构自定义类全等；续跑 t=1..3 全等；跨类双向恢复均 `TypeError` | PASS |
| E candidate/reference phase parity | 纯律 12288 例（2048 状态 × 6 字符）candidate≡reference，0 机器 tick | PASS |

关键数：合成门址 50、collision 内容址 44、`old 0 → new 2`；`x2 = widened_law(x0, tape[0])`；搜索 150 次纯迭代。

## 预算与失败保留

- 实际 `pool.step`：run1 = 23、run2 = 30，累计 **53 ≤ 128**。
- run1（`evidence/integration74_run/`，仅 attempts.jsonl，无 evidence.json）在 Test C 断言处中止：我最初误期望出现 `ALLOC` 事件；真实冻结 `CombinedPool._instr_loop` 对「op0 + 未完成死子」走 persistent-reuse 短路（`reused+=1`、`active_steps+=1`、不产生 ALLOC）。**这是测试期望缺陷，不是候选/引擎缺陷**；已据实修正为断言真实执行槽，run1 证据原样保留，run2 为修正后独占重跑。

## 边界（诚实标注）

- 合成工程夹具；`synthetic=true`、`natural_computation=false`。不计为自然史、stage-9/10、组织/因果证据。
- 未改冻结物理/基座/预算；未注入自然输入；未跑自然比较（无自然预算）。
- 真机 tick 合计 53（工程），非自然 tick。

## 文件（sha256 见 evidence.json）

- `artifacts/.../u1_evo/verify_u1_evo.py`
- `evidence/integration74_run2/{evidence.json,attempts.jsonl,checkpoint.json}`
- `evidence/integration74_run/attempts.jsonl`（保留的失败运行）

## 下一步

交 **D** 精确提交审（限本提交范围）→ **A** 决定是否授权自然比较。候选不因工程通过自动成为科学基线；不宣告 9b/10。
