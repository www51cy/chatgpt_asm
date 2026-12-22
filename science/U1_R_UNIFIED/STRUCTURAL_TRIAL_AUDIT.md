# D 独立审计 · SR-01 结构反演候选与 packed trial 复核闭合

- 角色：D（独立审计，非 A）
- 受审 HEAD：`3c9d58735bc51ec422c84012c70a585b88694ef9`（提交标题：A record D packed-trial reaudit closure; test structural inversion SR-01 and reject on old-capability loss）
- 范围：`858ed2b5..3c9d5873` 的私有 `u1r.structural_trial` 候选、验证脚本、结果与 `PACKED_TRIAL_REAUDIT.md`；前次 packed trial 条件闭合复核。
- 工作树：审计前干净；本次仅写入本文件，不改其他文件、不提交。
- 结论：**CONDITIONAL PASS（限定）**——SR-01 的核心独立复算、旧能力丢失拒绝与“零自然授权/未改公开入口和冻结物理”边界全部成立；但报告/JSON 存在三处统计口径与数值表述需修正（均不推翻拒绝结论）。

## 1. 提交范围、身份与 PACKED_TRIAL_REAUDIT 闭合

- `git diff --name-only 858ed2b5..3c9d5873` 仅 8 个文件：`CURRENT.md`、`artifacts/U1_R_UNIFIED/HANDOFF.md`、`STRUCTURAL_TRIAL_RESULT.md`、`STRUCTURAL_TRIAL_SHA256SUMS`、`structural_trial_result.json`、`bases/U1-R/src/u1r/structural_trial.py`、`bases/U1-R/tests/verify_structural_trial.py`、`science/U1_R_UNIFIED/PACKED_TRIAL_REAUDIT.md`。未触及公开 `u1r.step`/`__init__.py`、`state.py`、`transition.py`、`relations.py`、`resources.py`、`physics.py`、`observe.py`，未触及冻结 U1/L567/I08、`GRANT=53248` 或 `FORMATION_PER_OFFER=128`。
- 核心源码 SHA256 独立核对与 `STRUCTURAL_TRIAL_SHA256SUMS`、JSON `source_sha256` 一致：`physics.py=2814b5ae…`、`relations.py=431f3f6e…`、`transition.py=fde052e5…`、`structural_trial.py=e0994146…`、`verify_structural_trial.py=6ed8d085…`、`structural_trial_result.json=da81701e…`、`STRUCTURAL_TRIAL_RESULT.md=4354ebd1…`。
- **PACKED_TRIAL_REAUDIT 条件闭合**：`git diff --stat 72e40c3e..858ed2b5` 仅 `CURRENT.md` 与 `science/U1_R_UNIFIED/PACKED_TRIAL_AUDIT.md`；`858ed2b5` 与 HEAD 的 `CURRENT.md` 均写“单步峰值35 offer/31关系/1178字加载”，无旧口径 70/62/2356；`packed_trial_result.json` 的 `maxima` 独立读出 `prepare_offers=35`、`compose_relations=31`、`compose_word_loads=1178`。
- 绑定说明：`PACKED_TRIAL_REAUDIT.md` 本身在 `3c9d5873` 才入库，但其复核范围 `72e40c3e..858ed2b5` 的源码/证据/`CURRENT.md` 修正行未被 `3c9d5873` 改动（该提交只在 `CURRENT.md` 新增 SR-01 段、在 HANDOFF 追加），故限定 PASS 闭合仍有效，不是越界扩权。

## 2. 实现与脚本独立检查

- `structural_trial.py` 为私有模块，未被 `__init__.py` 或公开路径导入；`u1r.step`/`advance_state` 仍仅走原 `transition.evolve_history` 与 `observe_history`。
- `baseline_widened` 与公开 `physics.widened` 独立逐值比较：A 脚本同种子 256 例全等；我另用 1000 例随机 48-trit/合法字符（含 `ABSENT=0x110000`、`0`、`0x10FFFF`、边界状态全0/全2及跨段状态）全部相等；非法 token（负值、`0x110001`、代理项 `0xD800`/`0xDFFF`、非整数）及非法 cell 均按 `ValueError` 拒绝。
- `candidate_widened` 相对基线只把 `newr` 的 donor rule 复制条件从 `donor is not None and snap[i][0]==0` 扩为 `donor is not None`；`out[i][6]` 的 donor 累加、T 更新、三段 7+7 局部律与 92 格格式不变；`_physical`/`_prepare`/`evolve_history` 复制原 transition 的 INPUT/AGE/GATE/derive/work_cost/arithmetic_usage/Q/formation_permit/Trace 语义，未改公共状态、检查点格式或观察器。未发现观察干扰或全局副作用。
- A 脚本的 `candidate_reverse_equal` 只比较事件编码 `st.enc(c_event)==st.enc(cr_event)`，未在脚本内比较逆序状态；我独立补核候选前向/逆序状态 `c_after==cr_after` 与完整 checkpoint restore，920/920 全等（见下），候选自身确定性与可恢复性成立。

## 3. 独立复算（不盲信 A 脚本）

- 全部 120 个窗口根构造均通过 `world.digest()==record.before`：G1 40×8=320 拍；formation 80 组（screen 40×8=320，holdout 40×7=280）共 600 拍。基线重放与归档事件**逐字段完全一致**：G1 320/320、formation 600/600（formation 参考流为 `formation_trial=True` 存储事件）。
- **按窗口累计口径（A 的 `sig` 定义）独立复现完全一致**：
  - default G1 320：baseline 19 → candidate 3，kept 1 / lost 18 / gained 2；不同事件拍 285/320；窗口末 LIVE 10→10。
  - formation 600（formation_trial 参考流）：baseline 39 → candidate 14，kept 12 / lost 27 / gained 2；不同事件拍 520/600；窗口末 LIVE 23→23。
  - 合计 baseline 58、candidate 17、kept 13、lost 45、gained 4；候选正逆与 restore 920/920。上述数字确为 A 脚本实际口径，可复算。
- **口径修正 1（formation 37 vs 39）**：`formation_integration_result.json` 公布的 formation `base` 为 screen 19 + holdout 18 = **37**，对应普通 `u1r.step` 基线；归档的 600 条 formation 事件实际是 `formation_trial=True`（含 128/offer 信用预留与 `_formation_permit`）参考流，普通 step 与其在 215/600 拍不同，其每窗口签名合计为 screen 20 + holdout 19 = **39**。候选也在 `formation_trial=True` 下运行，故 A 采用 39 是协议匹配的基线，但报告仅写“formation baseline 39”未说明不是公布的 37。若对比普通 37 基线，SR-01 每窗口为 kept 11 / lost 26 / gained 3。
- **口径修正 2（跨 profile/窗口重复计数）**：`sig` 元组为 `(tick, j, E, k, x)`，不含 profile/label；compat/unified 配对窗口及 default/formation-screen 共享大量相同签名。58/13/45 是**按窗口累计的签名实例数**（每窗口集合大小求和），不是 920 拍中不重复的物理签名数。独立去重结果：default baseline 11→candidate 2，kept 1 / lost 10 / gained 1；formation（trial 基线）24→11，kept 10 / lost 14 / gained 1；formation（普通基线 23）→11，kept 9 / lost 14 / gained 2；全 920 拍去重并集 baseline 24、candidate 11、kept 10 / lost 14 / gained 1。两种口径均显示旧首填大量丢失，拒绝结论不变，但 JSON 字段 `old_signature_total/kept/lost` 与报告“旧首填签名58/13/45”必须标注“按窗口累计”或并列去重数，不能暗示 58 个不同物理签名。
- **数值修正 3（候选 law 差异例数）**：报告称“候选 law 在样本中有 138 例与基线不同”，但 `verify_structural_trial.py` 并未计算或保存该值；按其同一种子 `random.Random(20261223)` 与 256 次抽样独立复算，候选与基线不同为 **113/256**（基线==`physics.widened` 为 256/256）。138 不可复现，应改为 113/256（或删除并保存真实计数）。
- 另注：LIVE 10/23 是 40/80 个窗口各自终态 LIVE 行数之和，不是单条连续自然轨迹的全局 LIVE；报告应保持“窗口终态合计”的限定，数值本身复算一致。

## 4. 裁决边界

- **SR-01 应因旧能力丢失被拒绝**：按窗口累计丢失 45/58（default 18/19、formation 27/39），按去重签名丢失 14/24（default 10/11、formation 14/24），且候选只在私有 law 变体生效后产生 285/320 + 520/600 事件差异，LIVE 无任何提升（10→10、23→23）。拒绝成为下一机器构造候选、保留为结构反演反证成立。
- 候选自身正逆/恢复 920/920 只证明工程实现确定性与可恢复，**不构成**旧能力保持、新增整机能力或自然演化证据。
- 不签：自然运行/自然谱系、D09/B2、冻结物理或基座修改、公开入口 `u1r.step` 切换、92 格结构或 `GRANT`/`128-per-offer` 调整、D04 完整成本/Q/独立前像闭合、9b/10 或科学阶段升级。`PACKED_TRIAL_REAUDIT` 的限定 PASS 亦不导入任何新授权。

## 5. 门禁、旧回归与残余

- `python3 -B tools/test_root_contracts.py`：5 tests OK，exit 0（注意 `-I` 会因 `import check_repository` 找不到同目录模块而失败；文档命令为不带 `-I`）。
- `python3 -B -I tools/check_repository.py`：11 项检查全部 PASS（含 `root_object_contracts`、`package_manifest`、`raw_gzip_manifest`、`entry_and_links`、`map_provenance`），exit 0。
- `/tmp/u1r_source_pins` 存在：`verify_formation_integration.py /tmp/u1r_source_pins` exit 0（600 拍、`credit_reject=0`、credit reserved 330240、matched 46、positive_effect 24、positive_firstfill 1、screen/holdout 均 `LIMITED_ENGINEERING_PASS`、base 19/18、candidate 20/19）；`verify_expression_holdout.py /tmp/u1r_source_pins` exit 0（`LIMITED_HOLDOUT_PASS`、280 reverse/restore、5440 native records、40 old roots、gained 1/lost 0）。与 `PACKED_TRIAL_REAUDIT.md` 所列一致，前次旧回归缺口维持关闭。
- 残余（非阻断核心结论，须由相应责任者在证据文本修正）：(1) 将 `old_signature_total/kept/lost` 标注为按窗口累计并补充去重数；(2) 说明 formation 39 是 formation_trial 参考基线（公布普通基线为 37，对应 kept11/lost26/gained3）；(3) 将 138 更正为 113/256 或移除；(4) 明确 LIVE 10/23 为窗口终态合计。修正前本审计仅给限定 CONDITIONAL PASS，不升级为无保留 PASS。
