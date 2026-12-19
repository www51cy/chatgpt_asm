# M4-ORIGIN64 完整计算交付（待D正式审计与Git原件入库）

原始协议：4513637724b6b6bf3f745ebe1abf5214775d1146 / artifacts/D09_M4_ORIGIN64/PROTOCOL.md（Blob 41b9e7915b53de43eeba242511b5b8fe1f7192d0）。初始断点：a062fa039f543c8ea429bcaccef9c187383bf1b1。恢复授权：5447d68e3da6d49e6425c14f55f002ca04d2661e / artifacts/D09_M4_ORIGIN64/RESUME_PROTOCOL.md。不得将本包视为新运行授权。

固定原始§200开局，完整68488宽字符词带，原物理不变。初始112确认，未发布113保全并经单次例外确定性重演，本轮976次实际advance，唯一确认历史1088；U=A=1088、v=2240。初始113未提交私有计算另记1，不隐藏为原预算内的1088次尝试。16个有推进时间片+终点零推进重启，18次全链认证，242.634秒为本轮续算及恢复累计时间，不是全程性能。64拍无WRITE/SEAL/完整新生；9a有界、9b/10未过。未进行正式D签批或长程扩窗。

## 结构
- `run/`：最终真实候选权威库、原始归档/观察、参照全部1088单位、根及参照终点。
- `continuation/`：全部实际操作、17段运行/恢复统计、原始残留保全文件及准备记录。`partial_source.zip`：本轮输入的完整未改动离线原件（原SHA256 037d557b5c8270fccdd8b811c32904670a5e53dcf8dcd825b6a15384076e5e9f）。
- `audit/`：最终全量只读复核，8个原端口复核分片在 `observation_shards/`，初始恢复准入 `zero_advance.json`，最终 `summary.json`。
- `engineering/d09/m4/`：原M4代码和本轮新增恢复、审计程序。`design/`、`bases/` 等仅继承原输入包必要依赖。

## 只读复算（从解包根执行；Python 3 与Node.js，原守卫需要Linux读租约）
```
sha256sum -c PACKAGE_SHA256SUMS
mkdir audit_recheck_shards
for i in 1 137 273 409 545 681 817 953; do
  j=$((i+135))
  python engineering/d09/m4/audit_observation_range.py run "$i" "$j" "audit_recheck_shards/$(printf '%04d-%04d' "$i" "$j").json" || exit 1
done
python engineering/d09/m4/audit_complete.py run audit_recheck audit_recheck_shards
cmp audit/audit.json audit_recheck/audit.json
cmp audit/event_links.csv audit_recheck/event_links.csv
cmp audit/events.jsonl audit_recheck/events.jsonl
cmp audit/matrix.csv audit_recheck/matrix.csv
cmp audit/versions.jsonl audit_recheck/versions.jsonl
```
对原断点复查：解开 partial_source.zip 到独立临时目录，在该目录运行 `sha256sum -c PACKAGE_SHA256SUMS`；从本包根运行 `python engineering/d09/m4/check_unissued_resume.py <原断点目录>/run`。仅在独立副本验证零advance恢复。禁止对已完成run再次执行resume或原run_origin64.py。

## Git原件入库
配套 RAW_GIT 包使用仓库路径 artifacts/D09_M4_ORIGIN64/run64/，原件单文件确定性gzip、SHA256SUMS列原文件名；另含目录清单（含空inflight）。解包后使用现有Git/Bridge流程同步，按原名解压核验，不把外层zip作为Git原件。远端同步与正式D验收尚未完成。
