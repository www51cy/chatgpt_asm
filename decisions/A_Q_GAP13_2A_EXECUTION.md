# A · Q-GAP13-2a 执行结果：固定 12 探针一步观察近似离散

- 角色：A；基线 HEAD：`f2496af8c1c856c0c7b0111e5ad6311425f50bff`。
- 依据：[预注册及 AUD-01—05 修订](A_Q_GAP13_2_PARTITION_PREREG.md)、外部准入审计；固定输入 SHA256 已强制匹配，无自然/新机器运行。
- 实际：G1 360 状态、formation 680 状态，各 12 探针，共 12,480 次一步完整原生观察；920 条归档 `after` 摘要重放逐条匹配；负控通过。
- 结果：G1 360/360 单点类；formation 668 类（656 单点 + 12 个 size=2），全部 1,028 类无材料不同的功能等价类；12 个 size=2 对都同材料、仅非材料状态不同（6 对 active production、6 对 active no production）。
- 裁定：Q-GAP13-2a 完成，结果为有限阴性边界（该 12 探针/一步完整观测下未发现材料不同的功能等价）；保留 12 个非材料状态等价见证，不能外推任意输入/多步/后继可达性，也不能拿来证明 92 格合理。未修改冻结基座/公开入口/GRANT/旧证据，未运行自然。结果待独立 D 复核。
- 下一步不在本裁决自动授权：后续若要扩展到更大探针/多步或关系对分区影响，须另立预注册并经独立 D 准入；U10 必要资源/Q 约束、GAP-12 残余和 GAP-13 OPEN 保持。


## 修正（2026-12-23）

见 [A_Q_GAP13_2A_INTERPRETATION_CORRECTION.md](A_Q_GAP13_2A_INTERPRETATION_CORRECTION.md)：完整状态一步观察等价不是有效功能等价，不能把 material-different classes=0 作为功能反证；12 个非单点对经 v2 确认仅 credit 不同；RESULT 的 11,040 已改为 12,480；流程未等待独立 D 签批，结果状态为 A_EXECUTED_PENDING_INDEPENDENT_D。
