# C · UH2 R21 后继消费反馈与生产机制保持/替代零原生报告

- 日期：2026-12-31
- 角色：C（零原生固定归档起点、受限一步观察与精确干预；B 判据见 `mathematics/UH2_R21_FEEDBACK_CONSUMPTION_AND_DEVELOPMENTAL_REPLACEMENT.md`）
- 任务：执行 A R21 开启裁决——以 D R20 的 12 个固定归档来源分离 join 为输入，检验新形成机制产出的实际 accepted 下游消费、对上游生产规则词的因果反馈，以及持续抑制原始来源后生产功能是否由反馈保持/替代。
- 输入提交：`4766747240b3037e7be7cd2e117ad7220b1dee02`
- 状态：**R21_ZERO_NATIVE_SUBMITTED_FOR_INDEPENDENT_D_AUDIT**；非自然候选、非准入、Stage 9/10 未通过。
- 未修改冻结 `bases/U1-R`、原始 68,488 拍证据、旧资产、CURRENT/HANDOFF/manifest；未修改 R20 已审计文件；`native_calls=[]`。

## 1. 交付与哈希

- 数学/判据：`mathematics/UH2_R21_FEEDBACK_CONSUMPTION_AND_DEVELOPMENTAL_REPLACEMENT.md`
  - SHA256：`b26e8284c9f021ce3b84fd612abe2d7c60f98c2e11a605ad66e484e62e106234`
- 程序：`science/Q-GAP13-5_UH2_CONTINUOUS/c_uh2_r21_feedback_consumption_replacement.py`
  - SHA256：`489a27dfb124be33d6cd3a1995bedcfe45aa75b34edad874f45bb55961eb59f6`
- 结果：`science/Q-GAP13-5_UH2_CONTINUOUS/c_uh2_r21_feedback_consumption_replacement_result.json`
  - SHA256：`7312369b499fd00d3358d9db6645d78e2c474d8b24d50aba4e298c4de135e46d`
  - 294,949 bytes；`native_calls=[]`。
- 绑定：R20 script `9cce615a...`、R20 result `7f9299d3...`、D R20 join gzip `ef8daaf8...`/logical `8be5a956...`、D R20 origins gzip `42d2f66b...`/logical `4b8e6f2c...`、R18/R12/core/D R9 哈希在启动时逐一校验；每 worker 显式 archive。

## 2. 范围与继承

- 继承 R20 **未改动** SMC 单规律（`t=(b+3*code+5) mod92`、`new=(old+1+(code mod2)) mod3`、目标孔跳过、单写/无侧表）与 D R20 的 12 个固定归档来源分离 join；不新增候选/角色/起点搜索。
- 唯一受限观察延伸：对 D 12 中 9 个在 step4 右删失的 join 输出，观察 step5 是否被接受规则 actual-GET 消费；并观察 step6 对上游词的反馈效应；未扩展 step7+，不将右删失当阴性。
- 固定 4 步 72 轨迹与 60 格首填回归复算一致：72/72 COMMIT/legal、463/396、267 not-in-start occurrences、365 changed keys、max cost 30402≤53248、label erasure 72/72；60/60 目标/base 接受/base committed 输出保持，36 材料例/213 非目标键、35 H 差异（局部保持非全等价）；无原生调用。

## 3. D12 下游实际消费（解决 9 个右删失）

| 指标 | 结果 |
|---|---:|
| D12 cases | 12 |
| 原 3 可观察（28309 F/C、37016 F）step r+1 actual-GET | 0 |
| 9 个原右删失 cases 在 step5 出现实际 accepted actual-GET follower | **9/9** |
| 立即 actual-GET followers 总数 | **17** |
| 其中 productive（提交目标材料值改变） | **16** |
| 非 productive actual-GET follower | **1**（37016 C case11 follower@33） |
| 精确移除消费者单关系后基线 new 值 followers | **0**（9/9 follower cases受影响；12/12 合法） |
| 移除后读取旧值的关系数（非基线消费，仅记录） | 19 |
| 输出值替换/阻断测试合法 | **36/36**（12×3） |
| 在有 follower 的 9 cases 的 27 个替换测试中 follower 存在/productive | **14/27 / 14/27** |
| 同上保持原基线 follower 身份 | 1/27 |
| 精确移除单 follower 目标改变 / 合法 | **16/17 / 17/17** |

- 9 个 step4 原右删失 join 的消费者输出在 step5 均被至少一个 accepted 规则以声明 `read=(k, new)` 实际读取，并且其提交写入改变下游目标材料值；此前 D R20 “3 个可观察零读者”确认；不将 step4 右删失误判为阴性。
- 精确移除消费者消除基线 new 值 followers（9/9 affected），移除后出现读取旧值的 19 条关系不计作原输出消费；对输出格替换/孔阻断 36 个全合法测试中，有 follower cases 的 27 个测试仅 14 个保留 productive follower，且仅1个保持原基线 follower 身份，显示消费对实际值/版本的依赖；单 follower 移除在16/17改变下游目标（非productive那条不变）。

## 4. 下游对上游生产规则词的因果反馈

按 D join 前驱/新 writer/consumer 去重上游词身份（6 个唯一反馈词关系）：

| 指标 | 结果 |
|---|---:|
| 具反馈到上游词跨度的 cases | **4/12**（36592 F case4；36592 C case7；37016 C cases10,11） |
| 唯一反馈到上游词 links | **6**（其中 productive **5**；1 条非productive） |
| 精确移除 follower：上游词内容改变 / 下一拍上游 accepted 加工改变 | **5/6 / 5/6**（productive links 5/5；非productive link 0） |
| 反馈词身份类型 | 来源 writer、新 writer、consumer 自身版本 |

- Case4 36592 F：follower@54 写进上游新 writer@35 word `[2,0,0,0]`（productive，词变更且下一拍上游加工变更）。
- Case7 36592 C：follower@54 同时写入上游 source writer@42 word `[2,2,2,0]` 与 consumer 自身@45 word `[2,1,0,1]`（两条均 productive、词变、下一拍加工变）。
- Case10 37016 C：follower@45 写入 source writer@42 word `[2,2,2,0]`（productive 词变加工变）。
- Case11 37016 C：follower@34 写入新 writer@45 word `[0,2,0,2]`（productive 词变加工变）；follower@33 写 source writer@37 但非 productive（词不变，加工不变）。
- 这是下游产出改变上游生产规则词/下一拍 accepted 加工的有限局部因果反馈；不等于反馈能维持/再生产原生产组织。

## 5. 持续来源组抑制与保持/替代（严格检验）

在步骤1–6持续排除每个 D join 前驱来源 writer 身份（原 source group），12/12 状态合法：

- 原 consumer 身份在 rstep 仍被接受：**0/12**；同 consumer 且有 follower：**0/12**；生产经反馈保持：**0/12**。
- **1/12 替代生产脉冲**（case10 37016 C）：原 source writer 被持续抑制后，替换 writer `offset54 word[2,2,2,0]` 在 rstep4 写同一输出材料键（相对 offset45）old0→new1；其产出在 step5 被 **3 个 accepted actual-GET productive followers**（offset42/44/45 同基线 follower 身份）消费；精确移除该替换 writer 使这 3 个新值 followers 从3变0（合法）。其余 11/12 无可比替代输出维护。
- 但严格保持/替代循环未成立：
  - 直接消费替换输出的 followers 没有把写入反馈到替换生产者词跨度（0/3）；
  - step5/6 有其他 accepted writers 写入替换生产者词跨度（4 次写入 occurrence），其中 step5 两个写入各自单独移除可改变替换词材料内容（2 个因果词变化），step6 两个写入同值冗余（单独移除不变）；这些不是替换输出消费者的反馈，且未证明由替换 producer 的输出反馈因果维持。
  - 替换输出键值在 step5/6 仅数值驻留（无再次 accepted 写者重新生产该键）；未观察到替换机制自身再次形成/再生产的完整闭环；step7+ 未在本次受限范围观察，不作推断。
  - 12/12 未达到“持续抑制原始来源后，经实际反馈保持或替代原生产功能”的严格 R21 判据。

## 6. 结论与待独立 D 审计

R21 在固定归档 D12 上取得三类有限局部证据：①此前 9 个右删失 join 输出在 step5 均有真实 accepted actual-GET 下游消费并改变下游目标（17 followers/16 productive，精确消费者移除使其消失）；②4 个案例存在下游写出对上游生产规则词的因果反馈（6 唯一 links，5 productive 实证改变词内容与下一拍上游加工）；③持续抑制原始来源后 1/12 出现替换 writer 输出同一材料键并被3个 productive followers 消费（移除替换 writer 使 followers 消失）。

但严格发展性“通过反馈保持/替代生产机制”的闭环**未成立**：12/12 无原 consumer 持续，1/12 替代输出仅为数值驻留且无消费者反馈到替换生产者词/无替换机制再生产的因果闭环；3 个原可观察仍无 step+1 读者。故任何“自主机制再生产/递归积累”主张仍不成立；本报告只提交有限消费/反馈与替代脉冲证据及全部阴性/边界，等待独立 D 审计与 A 裁决。

**边界**：全部为固定归档 SMC 合法反事实与一步受限窗口观察，非自然独立机制、非历史起源；SMC 固定元法则/融合标签负控沿用 R20（不主张不可归约）；无自然运行/READY/旧预算重用、D04/来源未闭合、Stage 9/10 未过。
