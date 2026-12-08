# U1未来状态闭包：Codex定向补证与多组增量兼容修复

当前唯一角色Codex。实际开工读取最新HEAD、AGENTS、README、CHARTER、CURRENT、本HANDOFF、A裁决第29节。D审计锚点 1d43a65e0c8c0f6eed044f1dfe57eec86192540c，blob 5e86161ee69cc83c2957155f8b8f5d4d23a00e5f；受审工程提交4d073ec5e94fca40a5324042df6496dd1f0dc57a。

[A完整批准协议及验收条件](../../decisions/U1_FUTURE_STATE_CLOSURE.md) 第29节；[D最新审计](../../science/U1_FUTURE_STATE_CLOSURE_AUDIT.md) 最后章节；[旧RUN](RUN.md)。

P0：复现正常多组增量段被拒绝，最小修复_segment_row_stats，保留原四负例并严格记录实际拒绝原因；多组正例、从中间checkpoint恢复、恶意组边界/ordinal/rows/run_id负例。P1：补固定historical local/ref_local输入类测试、WRITE/SEAL/出生后父写结构fixture、TTL删除后恢复、逐拍逐相位拒绝及实际MRO/profile/tape身份；强化现有静态校验器和正负样本测试，避免字符串假阳性与旧OPEN锁死。完整要求见§29。

新独立硬预算：所有真实机器尝试≤2000步，每实例≤400；local/ref_local调用≤10000另计，MiniPool另计。预先列命令/步数并硬门禁；禁止canonical verifier、全量discover、长程/DriftProbe重放。旧预算违规（已知至少44377拍）永久保留，不追认。不得修改U1/L567、B/C权威文件或CURRENT/HANDOFF，不搜索输入、不做自然因果反事实。优先P0；不足记录OPEN，绝不追加预算。保留旧11项证据，新证据放任务定向补证子目录，实际提交回读，A再裁决C及D。第8阶局部因果保持，第9阶未通过，第10阶未证。Draft PR #1不合并。
