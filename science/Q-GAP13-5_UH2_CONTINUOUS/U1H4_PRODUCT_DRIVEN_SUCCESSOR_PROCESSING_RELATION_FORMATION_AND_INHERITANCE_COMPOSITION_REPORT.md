# U1H4 固定输入有界工程：产物驱动的后继加工关系形成与旧生产共存（源码+独立候选+72转移）

- 任务：`U1H4_PRODUCT_DRIVEN_SUCCESSOR_PROCESSING_RELATION_FORMATION_AND_INHERITANCE_COMPOSITION`
- 角色：B 形式/结构分析 + C/Codex 源码、独立候选与固定输入有界工程计算
- 输入基线：`main` `25bd1c0c76d365bc1d227ce5296f075a03d324bb`（A 开启 `554ca32a27fc6257e8e97a4f15f907bc12e9f768`/绑定 `25bd1c0c...`）
- 状态：`U1H4_PREREGISTERED_BOUNDED_CHAIN_POSITIVE`（固定8起点×3臂×3拍唯一阳性 opening240；有界工程证据，非自然/整机全局/Stage9/10）
- 产物目录：`artifacts/U1H4_PRODUCT_DRIVEN_SUCCESSOR_PROCESSING_RELATION_FORMATION_AND_INHERITANCE_COMPOSITION/`
  - `U1H4_CONTRACT.md` SHA256 `2ab236d192cf7cdd8136e39591209a814b6f21021479a956cf230b8a8ba25f6f`
  - `candidate/candidate_wpc1.py` SHA256 `4967574da652e9faf6d779c52e85a03fd164c4bdf7280c952f33270cdf44cef6`
  - `u1h4_runner.py` SHA256 `779f91ee56083dd1540dea73750eab34f9119cd753a334dff0fa2d5ef75dd21f`
  - `u1h4_result.json` SHA256 `e754c621b29cc8e00ad616594a36d6f710c21298a59d35db892667ccd219f2d2`
  - `u1h4_events.jsonl.gz`（72完整事件，mtime=0）SHA256 `829f09af1845ca1f37d70e81e2ef5ebdf8a3728f638f650e883fc5127d5f6a30`
  - `test_u1h4.py` SHA256 `f0bde589abf90f6f2c3fdfb32d08234576995875ed682b62f9172c7f2baaf009`（静态验证，`U1H4_TESTS_PASS`，不重跑机器）
- 数学/结构文：`mathematics/U1H4_PRODUCT_DRIVEN_SUCCESSOR_PROCESSING_RELATION_FORMATION_AND_INHERITANCE_COMPOSITION.md`
- 依据：A U1H4 裁决；U1H3方向纠偏与 `3b863ce1` 供址依赖取证（UID8→9纯 next_empty rule0/1/2 均选49，目标由唯一空格+既有覆盖层强制）；冻结 U1-R 源码 pins（见契约/结果，source pins 全通过）；G1归档 `artifacts/U1_R_G1/world.jsonl.gz` SHA `4b938e58…`。

## 1. 源码结构问题与候选唯一增量

冻结 U1-R：所有关系从同一 pre_rel 快照 derive；READ(op1) 读 cell(j,P0) 写 R0；WRITE(op2) 用同一 pre_rel 的 P0/R0 写目标材料但不重写 P0/R0；SET0 由 material offset0..4 算 P0，但 active 行 offset0..47 下一拍会被固定输入改写；NEXT0/ZERO0/LOAD/ALLOC/SEAL/HALT 各司其职。故单个 WRITE 不能直接把产物值变成后继供址，旧覆盖层自动异址不可由冻结现律单条 WRITE 继承；需要检验“产物→后继供址/选择”的通用物理耦合，而不继续加专用条件/覆盖搜索/执行器门禁。

独立候选 `U1-R-WPC-1`（`candidate_wpc1.py`，不改 `bases/U1-R`）：只读继承冻结 state/physics/resources/G1 activation/compose/observe；唯一增量规则：**每个 accepted WRITE(op2) 在原 material write `(target,M+p)=v` 之外，同时提出 actor 自身 `P0 := (P0+v) mod 92`**；若与其他关系对 P0 异值冲突，沿用冻结 whole-writer 冲突拒绝；无新字段/格/槽/opcode/目标/扫描/公式选择器。控制臂 `candidate_control0` 用同一实现与物写，仅令供址增量=0（`(P0+0)%92`），匹配撤回“产物值→后继供址”贡献。

## 2. 预注册有界矩阵与身份核验

- 契约在任何候选执行前写入工作区（随后记录实现纠错，见 §5）；固定8个G1块首记录 image 起点（idx=8,240,256,264,272,288,296,304；各完整合法World+固定 tape 剩余7 token），三臂各3拍，共72转移，一次完成并全部归档。
- 三臂：`baseline_current`（冻结当前 u1r.evolve_history）、`candidate_actual`（WPC-1贡献=v）、`candidate_control0`（WPC-1贡献=0）。
- **基线身份全通过**：8起点×3拍=24个 baseline 事件 `before/after/status/tick/accepted/offered/relation_changes/pre_rel` 与 G1归档 idx+1..idx+3 逐项一致（结果 `all_baseline_identity_ok=true`）。
- 固定 pins 全通过：G1归档SHA与7个冻结U1-R源码SHA匹配契约/结果；未改冻结基座/旧证据/A文件。

## 3. 唯一预注册阳性链：opening idx240（compat, segment 5985, tick353）

起点：G1记录 idx240 image（after tick353），外部输入仅用其固定 tape 剩余 token，无新合成/无拼接。三臂实测：

- **tick354（step0）**：三臂完全相同：accepted `(0,48,READ)`,`(0,72,READ)`,`(0,84,LOAD)`，均写 R0=`[0,4]=2`；P0保持`[0,0,0]`；after digest `9050f5b4…`。
- **tick355（step1）**：
  - 三臂均保留旧生产 READ@48/72、LOAD@84（写 R0=1）及既有 WRITE@56 写 child `[1,9]=2`（firstfill `[1,0,2]`，旧生产产物，同状态物写）；
  - candidate_actual 中该 WRITE 额外令 actor0 P0 `(0+2)%92=2`（P0 after `[2,0,0]`）；control0/baseline 中 P0保持`[0,0,0]`（control0 同值P0写0不改变状态，after digest与baseline同为`9258ebc6…`）；C1成立（产物值2→供址P0=2 vs0）。
- **tick356（step2）**：
  - candidate_actual：P0=2 使关系 address/目标选择改变；actor0 WRITE@56 写 child `[1,11]=1`（material offset2）并写 P0=2→3；material/relation_changes `[[0,2],2→3],[[1,11],3→1]`；首填 `[[1,2,1]]`；原 child `[1,9]=2` 保留不被覆盖。
  - control0/baseline：P0=0；accepted READ@48/72、LOAD@84 及 WRITE@56 写 P0=0、child `[1,9]=1`（relation_changes `[[1,9],2→1]`，无首填）；旧产物被覆盖。
  - actual vs control0差异：P0行0 diff 2 vs0；non-P0/R0状态差 `[[1,9], control1->actual2]`、`[[1,11], control3->actual1]`；accepted集合/关系写/首填不同（C2成立）。旧生产 READ/LOAD与tick355 WRITE child `[1,9]=2` 在 actual/control0 同值真实发生（C3成立，且 actual 保留旧产物）；baseline与control0三拍完整 after digest 逐拍相同，证明控制只撤回供址贡献；C4成立；step2新首填`[1,11]=1`为后继新生产，3拍窗结束无第4拍，C5有限延续仅记此边界。
- 因果解释：step1 的既有 WRITE 产物值2既作为 material child `[1,9]=2` 保留，又经唯一候选规则成为后继 P0 地址增量；step2 同一合法历史/输入下，后继 WRITE 读取/使用新地址偏移，将生产写到不同目标并生成新首填，而旧生产产物不被覆盖并保持；control0撤去该供址增量后回到旧目标覆盖旧产物。旧/新生产同历史共存、供值与供址贡献可分开。

## 4. 其他7起点与阴性边界

- 其余7起点基线身份均通过；无预注册阳性：
  - idx304 compat tick4497：step2有 P0 actual1/control0差异、2个 c1（tick4500），但差异发生在末拍，无窗内后继消费步，故无C2，不判阳性；
  - idx8/256/264/272/288/296：矩阵3拍内无 C1/C2差异（baseline=actual=control0或仅有于非供址无关的control同值写；所有事件存档）。
- 未发现其他预注册链，未扩窗/未加起点/未调候选；不将1个有界正例推为普遍机制或Stage；不宣称冻结U1-R所有多步状态不可能，也不宣称WPC-1是唯一最小物理变化。

## 5. 实现纠错与透明记录（预注册矩阵/标准不变）

初次执行后自检发现并修正：
1. 契约/runner 中 `relations.py` SHA256 手工转写少2字符（实际冻结文件 `431f3f6e...feb408...`）；已按实际文件修正 pin，冻结源码未改；
2. baseline与G1归档比较直接 `==` 未规范化 tuple/list，造成伪不等（after/before/status均同）；已改为比较前 JSON 规范化，事件/归档不改；
3. 候选初版 derive 对空写关系错误返回 None（冻结 derive 返回空 writes 的 offered Rel），导致 offered/cost/credit 额外偏差；已改回与冻结语义一致，只保留 WRITE→P0 唯一 delta。
以上均为 pin/比较/实现一致性纠错，未改变8起点×3臂×3拍矩阵、候选规则、控制臂或5项判据；修正后同矩阵重跑一次并仅采用最终结果；初次偏差未作科学结论。详见 `U1H4_CONTRACT.md §5`。最终 runner 结果 `pins.g1_ok=true`、`pins.sources_ok=true`、`all_baseline_identity_ok=true`、ledger72条目哈希一致。

## 6. 结论与边界

- 结果：固定8起点×3臂×3拍有界工程矩阵唯一阳性 opening240：候选单条通用规则使既有 WRITE 产物值2进入后继 P0 供址，下一拍后继 WRITE 目标由 offset0 改为 offset2并产生新首填 `[1,11]=1`，旧生产 READ/LOAD/R0 与 child `[1,9]=2` 保持；matched control0撤去产物供址贡献后回到旧目标覆盖；baseline身份与control中性均验证。记 `U1H4_PREREGISTERED_BOUNDED_CHAIN_POSITIVE`。
- 边界：固定输入3拍工程证据，非新自然原始开局/自然谱系/Stage9/10；候选是独立版本模块，未改冻结U1-R/旧证据/A文件；未证明唯一最小物理、长期递归、旧新机制联合最优或全局能力；新增 P0 write 未精化额外成本（沿用冻结 abstract cost）；若需自然原始开局、更广过程、新候选或物理冻结需 D/A 与用户另行授权。
- 交付：契约/候选/runner/result/ledger/test/数学文/本报告；静态 `test_u1h4.py` → `U1H4_TESTS_PASS`；D 独立审计、A 最终裁决。
