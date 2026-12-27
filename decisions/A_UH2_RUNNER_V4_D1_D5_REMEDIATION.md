# A · UH-2长程运行器v4：接受D阻断并修复D1—D4、纠正D5归档链

- 日期2026-12-27；继承远端 main `c133b9064630da627a16c442f8467798ac012c7e`（[D AUD-1057—1062后D阻断审计](../science/Q-GAP13-5_UH2_CONTINUOUS/D_UH2_ORIGIN200_RUNNER_V3_ADMISSION_AUDIT.md)，SHA256 `f25b4aa20c95e911eb08f44c59c52c1581ac313b6d7d4a4f442f649138da1cf9`）。S01不变；无其他代理，无新原生转移/step/预算或授权；冻结物理、原件、根、授权凭证不改。
- 接受 D 的 **BLOCKED_NOT_ADMITTED** 裁决及 D1—D5 阻断项；本轮只做 A 侧必要工程修订与零原生反证，不自行签发D准入。

## 一、D1—D4代码修订

新 [uh2_origin200_long_runner.py](../science/Q-GAP13-5_UH2_CONTINUOUS/uh2_origin200_long_runner.py) SHA256 `e0c1107726ad418866c956585f4827272e1201891f842e6422372c015417ec89`：

- **D1 信任锚/实际宿主**：`validate_authority` 现在要求D/user授权文件位于仓库内且分别为 `d_audit_commit` / `user_authorization_commit` 实际提交Blob逐字节相同；commit必须存在，`reviewed_commit`为`d_audit_commit`祖先，`d_audit_commit`为`user_authorization_commit`祖先；runner/archive接口/原根在`reviewed_commit`的Blob必须与当前运行文件一致；实际宿主身份由hostname+`/etc/machine-id`摘要计算并与D/user/CLI精确匹配；要求唯一非空`run_id`及D/user共同绑定。自造形状文件、全0/全1假commit、假host均拒绝。
- **D2 唯一路径/实验绑定**：D与user必须绑定同一`run_id`及六个精确规范化路径（archive、remote archive、local claim、remote claim、result、固定`GLOBAL_CLAIM_PATH`）；CLI解析路径若与D绑定不同即拒绝。除local/remote两个O_EXCL claim外，新增固定路径 `artifacts/U1_R_UNIFIED/unified_history_v2/UH2_ORIGIN200_GLOBAL_ONE_SHOT_CLAIM.json` 全局claim，同一授权换路径不能再次进入；同路径/global claim已存在同样拒绝。
- **D3 claim失败回执**：global/local/remote claim与archive初始化全部纳入统一异常处理；若local/global成功而remote claim失败，仍创建只创建失败回执，记录已创建claim哈希、`attempt_count=0, completed=0`并停止；不得重试或覆盖。
- **D4 资源/镜像/隔离**：启动前要求local/remote父目录free≥`STORAGE_BOUND + RESERVE`（9.546GB+2GiB），任一不足在claim/调用前拒绝；循环前每步按`剩余预算+RESERVE`检查；`mirror_segment`返回镜像字节并计入总写预算，超过总storage bound停止；超限event/boundary按4MiB块写完整隔离chunks+manifest，不再空占位。
- 仍保持固定68488拍、128段拍、D/user/caps/storage绑定、attempt先持久化、原始event/boundary先写后语义校验、pass/fail结果均只创建。

## 二、零原生预检与失败路径反证

预检程序：[verify_uh2_origin200_long_runner.py](../science/Q-GAP13-5_UH2_CONTINUOUS/verify_uh2_origin200_long_runner.py)，SHA256 `ecd1eb209127b67ef63c0081af1a3fb5070efe746834d2eb1aca4cd5e9a7efa6`。
v4结果：[uh2_origin200_long_runner_v4_preflight_result.json](../science/Q-GAP13-5_UH2_CONTINUOUS/uh2_origin200_long_runner_v4_preflight_result.json)，SHA256 `08ec0eec8c530eab95bc39ad443eac30da4acd85639a15fbbbcd9d52b523e232`；双 `PYTHONHASHSEED` 17/314逐字节一致；0原生。

10项负控通过：
1. 无参数/未知mode/缺execute参数拒绝；
2. 缺D/user、错schema拒绝且不创建archive/claim/result；
3. **D1** 自造valid-shaped文件（假commit/假host）拒绝；放在仓库路径但commit不存在亦拒绝；
4. **D2** 同一D绑定路径仅改一个CLI路径：`check_bound_paths` `ValueError`拒绝；
5. **D4** 模拟可用空间3GiB>2GiB reserve但<9.546GB存储预算：claim/调用前`SystemExit`拒绝，fake step0；
6. **D3** remote claim父路径普通文件导致remote claim失败：global/local claim已创建保留、无fake/native调用、结果只创建FAILED回执且`claim_remote_sha256=None/attempt_count=0/completed=0`；
7. temp fake-step harness（仅in-process monkeypatch授权，不进入CLI/仓库）：在模拟足够资源下global/local/remote claims创建、attempt先持久化、fake step1次、无event、失败回执只创建、原生0。

## 三、D5打包根链纠正

旧 packed 结果/程序保留为历史短样本压缩证据，但**撤销**“UH2原根可接到JCC1b 10事件完整链”的结论。新增追加纠正：[uh2_packed_root_chain_correction.json](../science/Q-GAP13-5_UH2_CONTINUOUS/uh2_packed_root_chain_correction.json) SHA256 `196c4e2e25bda94221d1da7224ac28163a0a5f167f2f8773aa5a795b88c8332f`：
- UH2原根checkpoint SHA `e941beb3…`，world digest `4bd77a2f…`，tape 68488 tokens；
- 真实JCC1b boundary0 checkpoint SHA `fff0cbbebb4e…`，digest `397143ba…`，tape 10 tokens；首event.before=`397143ba…`与UH2原根digest不等；
- 独立observer `verify_event`从原根读首事件以`before digest`拒绝。此前packed短样本压缩6760 vs14093字节的测量保留；不再作为完整历史链/正式归档接口，正式raw接口仍为唯一方向。

## 四、严格边界与下一步

- 本轮仍为**零原生工程修订**；机器能力增量0；未执行任何原生step、未写真实claim/结果、未调用68488拍。
- **未被A宣称为D1—D4全部闭合**：D1的git仓库提交锚与实际host machine-id是本地信任锚，不等于外部签名/受信远端证明；D2全局claim固定在当前仓库工作树路径，不等于跨独立宿主/网络共享原子执行；D4资源按逻辑字节与free余量控制，仍未测块分配/fsync/吞吐/真实ENOSPC及远端失联；D应复核这些残留边界，不能由A自行签发ADMIT。
- 正式D复审应针对v4 runner精确SHA和本轮差异；只有D重新签发正向准入+用户新明确一次性68488授权+真实受信host/remote配置后，才可进入原生。旧授权已耗不重试。
- 真实自然生命周期的出生、旧新贡献共同保持、递归积累与开放演化仍未证；S01不变，GAP13/U10/共同Φ OPEN，9b/10未通过。

## 可复算命令

```sh
PYTHONHASHSEED=17 python -B science/Q-GAP13-5_UH2_CONTINUOUS/verify_uh2_origin200_long_runner.py
PYTHONHASHSEED=314 python -B science/Q-GAP13-5_UH2_CONTINUOUS/verify_uh2_origin200_long_runner.py
```
