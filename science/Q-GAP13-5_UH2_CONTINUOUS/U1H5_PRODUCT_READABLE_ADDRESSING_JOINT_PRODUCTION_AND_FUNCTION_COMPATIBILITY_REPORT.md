# U1H5 固定输入有界工程：真实产物材料读取、后继生产效应与预注册判据边界

- 任务：`U1H5_PRODUCT_READABLE_ADDRESSING_JOINT_PRODUCTION_AND_FUNCTION_COMPATIBILITY`
- 角色：B形式/结构 + C/Codex源码/独立候选/固定输入有界工程计算
- 输入基线：`main` `cc094d0d1adb243198973c208f9d5f9906b1dd7a`
- **预注册先提交**：`15a80e83c4f24d8882c27ea2ffd4562640763719`（`B/C/Codex: U1H5 pre-registration ... before execution`，含契约/候选/runner；在任何U1H5机器转移前已推送并回读）
- 执行结果后提交（本提交）：结果/ledger/测试/数学文/报告。
- 预注册runner状态：`U1H5_PREREGISTERED_PRODUCT_READABLE_CHAIN_POSITIVE`；独立判读：**positive标签仅opening288且为同值accept伪阳性；真实材料读取与后继状态效应在opening257，但字面C3失败；严格C1–C5闭环未成立/待D仲裁**（有界工程证据，非自然/Stage9/10）。

## 1. 交付文件与哈希

- `artifacts/U1H5_PRODUCT_READABLE_ADDRESSING_JOINT_PRODUCTION_AND_FUNCTION_COMPATIBILITY/U1H5_PREREGISTRATION.md` SHA256 `c1fabc017d61d73e278d6ddffd304243c468fc0df617c3e792b65fb6802dc909`
- `.../candidate/candidate_rt1.py` SHA256 `b54e7ff567aeacd0f281b74b724adae04da55f754d85668df8e8f81bf0c0609f`
- `.../u1h5_runner.py` SHA256 `3bd737d82050aef9b5cb699acdaf1acea0c3a7228d58fa1deafd48af35a4d4ea`
- `.../u1h5_result.json` SHA256 `47e26948b80fdd735be902311aa9e7f88ee36f404423708767cec6ebae75477e`
- `.../u1h5_events.jsonl.gz` SHA256 `8c001ce92e8fb02fb264059795a1d086630760fed2f8dc8d2c4e6e7211b17766`（18完整事件）
- `.../test_u1h5.py` SHA256 `c66e470447ea447d2b5efbf02903243e094db7146955d50a3650d4b15e735d42`（静态核验，`U1H5_TESTS_PASS`，不重跑机器）
- `mathematics/U1H5_PRODUCT_READABLE_ADDRESSING_JOINT_PRODUCTION_AND_FUNCTION_COMPATIBILITY.md`

## 2. 预注册与固定矩阵身份

- 预注册提交独立于执行结果提交，满足 D U1H4 对证据时序的纠正；runner 在任何转移前 fail-closed 核验 G1归档 SHA `4b938e58…` 与7个冻结U1-R源码SHA；起点合法性/cursor/tape长度预检；结果 `pins.g1_ok=true/sources_ok=true`。
- 固定输入：2个G1记录 image 起点——idx257（tick2242 compat seg38081 cursor2 rem6）、idx288（tick4449 compat seg75617 cursor1 rem7）；外部输入仅使用既有tape token，无新合成/拼接。
- 3臂各3拍，共 **18转移**，一次运行全归档、零错误；所有起点 baseline 3拍共6步与归档 idx+1..idx+3 的 tick/before/after/status/accepted/offered/relation_changes/pre_rel/activation/conflict/cost 逐项一致。
- 独立候选 `U1-R-RT-1`：第一轮完全冻结G1；第二轮仅对第一轮accepted材料改动 `W_t` 后以 `R_read` 重派生，接受非旧键、writes非空、实际读取W_t材料且值相对X变化、与旧/新无冲突且Q合法的新关系；旧第一轮accepted保持；附加成本 `sum(1+len(reads) for second offered)`显式计入（opening257 step1 cost20804 vs baseline20612，opening288 step0 cost29406 vs baseline29265；仍为抽象附加成本）。

## 3. 科学结果：opening257（真实材料读取与后继状态效应）与 opening288（同值伪阳性）

### 3.1 Opening257（idx257；tick2242）
- tick2243 step0：baseline/actual/withheld同态；accepted READ@48/64/72/76、LOAD@84写R0=0；无材料写入W_t，故第一轮状态 `rt_status=FIRST_NOT_COMMIT`? Wait actual step0 rt_status FIRST_NOT_COMMIT (since first_status COMMIT but changed_fields? First pass tick2243 writes R0 only = register, not material fields 9..101? Actually `relation_changes [[0,4],2,0]` register field4, no material; so changed_fields empty -> rt_status FIRST_NOT_COMMIT in code; label minor.)
- tick2244 step1：第一轮 A1 保留 READ@48/64/72/76、LOAD@84（R0=0）及 WRITE@56/80写 child `[1,9]`2→0（material W_t={(1,9)}）；第二轮actual读视图 `R_read=rows1` 中 SEAL@88读取 child `[1,9]=0`（`diff_material_reads [[1,9],2,0]`），接受SEAL写 `(1,1)=2`(S)与`(1,101)=2244`(BORN)；最终accepted=A1+SEAL(8条)，state child S1→2/BORN0→2244，seal[1]；无冲突拒绝旧关系。
- Withheld arm：同起点/输入/A1，仅第二轮把`(1,9)`恢复为X值2；无diff材料读→无第二轮accepted；三拍rows/accepted与baseline完同；C4材料反事实成立。
- tick2245 step2 continuation：actual child live后第一轮accepted 13条（actor0原READ/WRITE/LOAD 7条 + child actor1 READ@48/60/64/72/LOAD@84/NEXT0@88 5条等）；relation_changes `[0,4]0→2,[1,2]0→1`；baseline/withheld仍child pending S1，8条含SEAL@88在2245发生；actual的actor0旧生产关系全部保留、SEAL功能已于2244提前执行、无冲突拒绝旧关系；cost29189 vs withheld20612（活跃child增加）。
- 按预注册字面合取：C1/C2/C4/C5均成立；**C3在step2失败**（actual第一轮accepted13条 vs baseline8条，因state在step1已合法分歧child提前live；step0/1 C3成立）。因此runner `pre_registered_positive_chain=False`。科学判读：存在真实的产物材料读取→后继SEAL提前发生→状态/生产后果→后继child参与且旧actor0生产保持/无冲突拒绝的局部因果链；字面C3把所有后续状态当baseline同态，未按因果状态分歧/旧关系子集判定，属预注册判据缺陷。

### 3.2 Opening288（idx288；tick4449）
- tick4450 step0：第一轮A1 accepted actor0 WRITE@52/56写child `[2,9]`1→0与actor1 WRITE@56写自身 `[1,27]`0→2；W_t含(2,9),(1,27)。
- 第二轮actual：READ@64/68/72读取 `[1,27]=2`（diff read `[1,27]`0→2），写R0 `[1,4]=2`；三条接受无冲突；final accepted=A1+3 READs；cost29406 vs baseline29265。
- 但 baseline/withheld step0最终R0已为2（`[0,2,0]`）；三条READ写R0=2为同值写：actual vs withheld **三拍全部after digest相同、state差异为空、firstfill/seal/relation_changes相同**；仅step0 accepted列表多三条同值READs。runner C2仅因accepted_equal=False判positive，故opening288是**同值accept伪阳性，无有效材料/生产后果**；不满足U1H5“后继有效生产后果”科学要求。
- 独立静态测试明确记录该弱点（actual/withheld state diffs为空、after eq true all steps）。

## 4. 预注册判据缺陷与边界

- 本轮严格按流程完成：预注册先提交并回读（`15a80e83…`），执行一次18转移，不重跑/不扩窗/不改契约/不隐藏尝试；成本显式。
- 但预注册C2实现过宽（accepted差异即判后果，未排除同值accept；导致opening288伪阳性）；C3实现过严（要求状态分歧后每拍actual第一轮集合=baseline，而状态合法提前分歧后必不相等；导致opening257真实效应不判positive）。这是本轮获得的真实方法反例，按规则不修改/不重跑，原样交付待D/A裁决。
- 科学结论：预注册固定矩阵**获得真实局部材料读取因果证据（opening257：材料(1,9)=0被SEAL读取、提前seal、withheld材料反事实退回baseline、continuation旧actor0生产继续+child新关系）**；但严格预注册C1–C5闭环未成立（C3字面失败），runner positive标签opening288无状态/生产后果，不能据此宣称“完整旧新共同生产/联合功能保持/Stage9”。未做自然谱系/新原生物理冻结/长期递归；不改冻结基座/旧证据/A文件；无执行器/门禁/合成替代。

## 5. 验证与后续

- `python3 -I test_u1h5.py` → `U1H5_TESTS_PASS`（静态读取 result/ledger/hashes，不重跑机器）。
- `python3 tools/check_repository.py`、`PYTHONPATH=tools python3 tools/test_root_contracts.py` 待提交前最终检查。
- D 独立审计本提交，重点核验：预注册先提交SHA `15a80e83…`；18事件与ledger；opening257真实材料读取/SEAL/withheld/continuation及C3字面失败；opening288同值accept无状态效应；C2/C3判据实现边界；成本显式但未精化；强L4/Stage9/10仍未证。
