# §97 VERIFIED-RULE-CARRY

Fixed natural run complete. [A result](RESULT97.md), [evidence](evidence97.json), [verifier](verify97.py), [raw manifest](original/SHA256SUMS), [archive SHA256](archive97.sha256). Executed authorization `ba138e1156354e8b781c2d8f98cc056aab3727e6`. 60181 complete, 169 real carries, five retained rule trits through two successive births, three matching births overall, no full production preservation or proven recursive functional accumulation. D audit pending. No new run authorization.

## 可复算示例
[CSV](rule_effects.csv)由[夹具](verify_fixture.py)从封存§95第1462拍反事实双臂生成。设F_c为固定宽字符c的冻结局部状态律，s为原生写入后的48格子状态，s′仅第45格从1变2。在c∈{甲,乙,丙,丁}上，F_c(s′)−F_c(s)的GF(3)支持均为{6,42,45}，第6和42格是非规则输出。由此，构造验收需检查规则对实际非规则状态的传播，规则复制次数单独不能通过此项。适用域仅此固定前像与四字符、两人工ISA槽、零整机拍；非自然因果或一般定理。

## 增量检查点复用
复用[§75-A 复算程序](../u1_evo/verify75_delta.py)与 E5-S 的 JSON 差分原语，只替换原件目录为本任务的 original。原9哈希全匹配，0→4097→16385→60181 三段累计331个差分操作，四份检查点端点规范 JSON 完全一致。原始检查点 gzip 合计1347998字节，初始检查点与三段 JSON 差分 gzip 合计543266字节（未计清单与封装；本次未生成差分包）。[实测](delta_reuse.json)。保留原始输入、事件与尝试账本，端点验证不推出区间因果或继续运行等价。零整机拍。
