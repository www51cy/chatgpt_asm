# §97 VERIFIED-RULE-CARRY

Fixed natural run complete. [A result](RESULT97.md), [evidence](evidence97.json), [verifier](verify97.py), [raw manifest](original/SHA256SUMS), [archive SHA256](archive97.sha256). Executed authorization `ba138e1156354e8b781c2d8f98cc056aab3727e6`. 60181 complete, 169 real carries, five retained rule trits through two successive births, three matching births overall, no full production preservation or proven recursive functional accumulation. D audit pending. No new run authorization.

## 可复算示例
[CSV](rule_effects.csv)由[夹具](verify_fixture.py)从封存§95第1462拍反事实双臂生成。设F_c为固定宽字符c的冻结局部状态律，s为原生写入后的48格子状态，s′仅第45格从1变2。在c∈{甲,乙,丙,丁}上，F_c(s′)−F_c(s)的GF(3)支持均为{6,42,45}，第6和42格是非规则输出。由此，构造验收需检查规则对实际非规则状态的传播，规则复制次数单独不能通过此项。适用域仅此固定前像与四字符、两人工ISA槽、零整机拍；非自然因果或一般定理。
