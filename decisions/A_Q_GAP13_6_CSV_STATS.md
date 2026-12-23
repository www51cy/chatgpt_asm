# A · Q-GAP13-6 用 CSV 做固定归档统计发现

- 角色：A；基线 HEAD：`3898033c9c70b12c40e540d6f6eee356f2a96d87`。
- 本轮为什么存在：按初衷校正 CSV 的工具职责——CSV 不只是保存/展示，而应提供可统计、可聚合、可发现规律的分析数据集。本轮以固定 G1/formation 归档为输入，生成事件与关系特征 CSV，完成第一轮描述性统计；零新机器/自然运行。
- 实际文件：`artifacts/U1_R_UNIFIED/statistical_discovery/build_csv_views.py`、`event_features.csv`、`relation_features.csv`、`summary.json`、`RESULT.md`、`SHA256SUMS`。
- 主要结果：920 事件/120 窗口/3,544 条事件-关系并集记录；accepted>0 仅219（G1 71、formation 148）；首填事件58；offered→activated→accepted 中 ALLOC 752→30→6、SEAL 38→4→4，READ 1022→746→345、WRITE 517→344→280、HALT 314→277→190，profile 分布差异明显；同窗口后续 offered 对先前 accepted 写字段的 read-key 重叠 497 条事件级链接（141 事件）。所有这些为描述性统计，非因果/非功能消费。
- 用途与边界：形成后续构造/因果假设的统计基线；CSV 由原始 JSONL 派生，不替代权威原件；不把相关当因果、不把 profile/窗口复用当独立样本、不升级机制/组合新增/自然；GAP-13 OPEN，冻结 U1/L567/I08/公开入口/GRANT/旧证据不变；新阶段预注册+D准入前不执行新机器/自然计算。
