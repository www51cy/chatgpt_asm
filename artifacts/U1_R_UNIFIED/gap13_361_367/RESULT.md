# Q-GAP13-4a · Formation 361—367 连续加工候选窗口的固定归档分层对照（A 实算）

- 角色：A；基线 HEAD：`006b9140dd56fd76f5181dd5f9e9d803448df1a8`。
- 脚本：[verify_361_367_controls.py](verify_361_367_controls.py)；结果：[controls_361_367_compat.json](controls_361_367_compat.json)（schema `gap13-361-367-controls-v2`）；校验：[SHA256SUMS](SHA256SUMS)。
- 输入：[formation_integration_world.jsonl.gz](../../artifacts/U1_R_UNIFIED/formation_integration_world.jsonl.gz)，gzip SHA256 `8c4f34afa8188087a519b03521f256d0229e9aa2889fbd1e4c39eb4d4656e2db`；窗口 `holdout / store/writer/segments/000000005985-000000006256.jsonl.gz / compat / 6137`；窗口根摘要 `7aae160706c2e0ea612054bd78f4b0828cb5faae1bc2f7b6230b813708361c71`；ticks 361—367。
- 操作：用冻结 formation 加工律与固定归档 token 逐拍推进；每个非 actual 臂在某拍原生转移后，仅从该拍状态中剥离指定字段类的关系写入，再继续下一个固定 token。不是新机器/自然运行，不改公开入口或冻结基座。脚本现于读取归档前强制匹配输入 SHA256、精确窗口 key，并对 actual 臂逐拍校验 before/after 摘要及完整原生 event 字段（canonical JSON，保留关系顺序/重复）。

## 实际各臂

| 臂 | 剥离的写入 | 361—367 首填序列 |
|---|---|---|
| actual | 无 | 361无；362 `[[1,1,0]]`；363 `[[1,2,0]]`；364 `[[1,3,0]]`；365 `[[1,4,1]]`；366 `[[1,5,1]]`；367 `[[1,6,1]]` |
| strip_pointer | actor 的指针字段 `P0` | 362 仅 `[[1,0,0]]`；363—367 无首填 |
| strip_supply | actor 的供值寄存器 `R0` | 362—367 均在地址 1—6 产生首填，但值全为 1：`[[1,1,1]]…[[1,6,1]]` |
| strip_material | 92 个材料格 `M..M+91` | 361—367 无任何首填 |
| strip_combo | `P0 + R0 + 材料格` | 361—367 无任何首填；`combo_equals_all=true` |
| strip_all | 全部 accepted 关系写入（next rows=X） | 361—367 无任何首填；`combo_equals_all=true` |

- actual 臂逐条与归档事件及 `after` 摘要对齐；六拍窗口内各臂所有 `status=COMMIT`。
- 指针/供值/材料的各臂 accepted 数及 `relation_changes` 数随状态变化；详见结果 JSON。
- 首填差异：actual-only 的连续 6 条（362—367）在窗口内连续出现；`strip_pointer` 只有第一个首填且地址停在 0；`strip_supply` 地址序列仍在 1—6 但值全部变成 1；`strip_material` 和两个全剥离臂无首填。
- `strip_material` 不写材料格而首填为零，部分由首填观察式 `X[HOLE] && after != HOLE` 定义决定，只能作为负控/观察一致性检查，不作为独立因果阳性。
- `record_scope=mixed_counterfactual_observation`：accepted/status 来自剥离前原生转移，firstfill/relation_changes 来自剥离后 custom rows；未重新执行完整 Q/提交。

## 有限结论与边界

- 在该固定窗口的有限分层反事实中：
  - 指针写入控制后继首填的地址推进；
  - 供值写入控制后继首填的值序列；
  - 材料写入是首填材料出现的必要载体；
  - `strip_combo` 与 `strip_all` 仅在七拍**摘要观察记录**相等（`combo_equals_all_observed_summary=true`），不证明完整状态/功能等价。
- 这支持该窗口的连续首填序列可由已归档原生指令的地址推进、供值、材料写入分工解释；`P0/R0/WRITE` 本身是预设指令语义，不证明新机制形成、组合新增性、旧功能保持、递归积累或自然演化。
- 该对照是在固定归档输入上对已接受写入做事后剥离的局部混合反事实，不是合法的新机器候选物理，也不是完整资源/Q/后继可达证书；结果待独立 D 复核。局部拆解路线至此收口。
- 下一阶段若研究“有效组织由历史形成并再入”，必须在此类局部因果证据基础上进一步提出版本化候选/具体匹配对照，并重新预注册、经独立 D 准入；不扩大同类归档搜索，不改冻结基座。


## 2026-12-23 AUD-46—AUD-50 收口修正

脚本已按 AUD-46—49 收紧：调用前输入SHA校验、actual完整原生event canonical比对（保留关系顺序/重复）、schema升为v2；结果统计不变。`combo_equals_all_observed_summary`仅七拍摘要/摘要记录相等，既非完整状态字节相等也非功能等价；材料剥离为观察定义负控。独立D准入缺口保留（AUD-50）。局部拆解路线正式收口，下一步须以能指导构造的数学/版本化候选为目标，先预注册和独立D准入；GAP-13 OPEN。
