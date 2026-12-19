# M5-ORIGIN128 · 计算完成，待D独立复审及新增原件远端同步

输入HEAD 0b95fe75608fe79587286235dcbd07080094514b，M4正式D限域接受；M5授权提交 5a793adf3459428ea6ee5a701abb7dc147d5be9c（artifacts/D09_M5_ORIGIN128/PROTOCOL.md）。固定原始根、完整68488词带、物理和权威身份保持；从累计64拍/1088单元合法接续至128拍/2176单元。实际参照续算在本地固定预算后、远端授权提交前完成，候选续算在远端授权回读后进行。旧事务索引上界1217→2176，仅改变确认容量及外部预算；旧epoch/SPEC、全部旧回执和观察不重写。未证明任意长度恒定资源；2432密封件线性增长。全部新增1088真实单元/观察与参照一致，U=A=2176/v4480。无WRITE/SEAL/出生，科学9a有界、9b/10未过。A复算并非独立D签批。

## 完整CORE用法（解压后，在包根运行，Python 3.13、Node 22、Linux读租约）

```
sha256sum -c PACKAGE_SHA256SUMS
python engineering/d09/m5/restore_prefix.py . prefix_rebuilt
mkdir -p audit_recheck_shards
cp shards/0*.json audit_recheck_shards/
# 旧分片为0001-0136至0953-1088这八份；不要将新分片作为新复算。
for i in 1089 1225 1361 1497 1633 1769 1905 2041; do
  j=$((i+135))
  python engineering/d09/m5/audit_m5.py shard run "$i" "$j" "audit_recheck_shards/$i-$j.json" || exit 1
done
python engineering/d09/m5/audit_m5.py complete run prefix_rebuilt audit_recheck audit_recheck_shards
cmp audit/audit.json audit_recheck/audit.json
cmp audit/prefix.json audit_recheck/prefix.json
cmp audit/matrix.csv audit_recheck/matrix.csv
cmp audit/events.jsonl audit_recheck/events.jsonl
cmp audit/versions.jsonl audit_recheck/versions.jsonl
cmp audit/event_links.csv audit_recheck/event_links.csv
```

旧M4八份分片沿用正式D审计成果并按新旧观察哈希绑定，不重跑旧物理。`prefix_inventory.json` 与原M4完整运行2309个文件绑定，2308个不可变原件来自最终run，旧SQLite单列 `prefix_ledger.db`；`restore_prefix.py` 原名逐件复原。空目录依 `DIRECTORIES.json` 恢复：`run/integrated/writer/units`、`alternate` 必须存在，`inflight` 必须不存在。`summary.json`、`prepared.json`、`slice-*.json`、`operations.jsonl`、`run/reference128.json` 保留实际计算及恢复记录。原M4源及必要依赖来自已审计CORE；不得直接运行 `extend.py execute` 对已完成现场追加计算。新增原始数据另为RAW_GIT增量卷，依旧远端M4源 `artifacts/D09_M4_ORIGIN64/run64/final/` 复原完整历史；其 `SHA256SUMS` 是本轮新增/变化原件的解压SHA256，不复制旧M4不可变原件。正式独立审查待完成。
