# 可复算证据入口

按仓库规范原件唯一存放于 artifacts，避免复制后出现两份权威。

- [R0来源锁](../../../artifacts/U1_R_R0/source_pins.json) · [R0计算](../../../artifacts/U1_R_R0/result.json)
- [R1结果](../../../artifacts/U1_R_R1/RESULT.md) · [原始组合/因果账本](../../../artifacts/U1_R_R1/rounds.jsonl.gz)
- [G0预注册](../../../artifacts/U1_R_G0/HANDOFF.md) · [AGE补充预注册](../../../artifacts/U1_R_G0/AGE_BOUNDARY_PROTOCOL.md)
- [G0实际结果](../../../artifacts/U1_R_G0/result.json) · [AGE释放实证](../../../artifacts/U1_R_G0/age_boundary.json) · [逐拍账本](../../../artifacts/U1_R_G0/world.jsonl.gz) · [复算命令和裁决](../../../artifacts/U1_R_G0/RESULT.md) · [SHA](../../../artifacts/U1_R_G0/SHA256SUMS)

- [G1预注册](../../../artifacts/U1_R_G1/HANDOFF.md) · [实际计算](../../../artifacts/U1_R_G1/result.json) · [裁决及复算](../../../artifacts/U1_R_G1/RESULT.md) · [真实账本含干预](../../../artifacts/U1_R_G1/world.jsonl.gz) · [SHA](../../../artifacts/U1_R_G1/SHA256SUMS)

- [统一整机收口](../../../artifacts/U1_R_UNIFIED/SINGLE_ENGINE_RESULT.md) · [单一工程实际回归](../../../artifacts/U1_R_UNIFIED/single_engine_result.json) · [历史原SHA](../../../artifacts/U1_R_UNIFIED/SINGLE_ENGINE_SHA256SUMS)
- [现行源码修复及待裁决](../../../artifacts/U1_R_UNIFIED/REPAIR_REVIEW.md) · [实际修复回归](../../../artifacts/U1_R_UNIFIED/repair_result.json) · [宿主基准](../../../artifacts/U1_R_UNIFIED/repair_benchmark.json) · [修复版本SHA](../../../artifacts/U1_R_UNIFIED/REPAIR_SHA256SUMS)

历史源码SHA必须在对应冻结提交核验；现行修复不覆盖旧manifest或旧实验结果。


## 源码历史与当前回归

旧源码及其专用验收器从[删除前固定版本 38577b24](https://github.com/www51cy/chatgpt_asm/tree/38577b24f293277aa5e8b9b217251dde58411b5c/bases/U1-R)恢复。上列历史报告与SHA清单保持原件，不应在清理后的工作树直接执行已归档的旧命令。当前回归入口见 [README](../README.md)。

- [SHA48及实际消费审查](../../../artifacts/U1_R_UNIFIED/REMAINING_RESULT.md) · [可信锚与紧凑原事件](../../../artifacts/U1_R_UNIFIED/ANCHOR_RESULT.md) · [最新源码复审](../../../artifacts/U1_R_UNIFIED/JOURNAL_REVIEW.md) · [复审SHA](../../../artifacts/U1_R_UNIFIED/JOURNAL_REVIEW_SHA256SUMS)。
