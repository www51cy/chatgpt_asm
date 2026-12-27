# A · UH2 v8 单宿主封段接合与目标宿主验收授权（零原生）

2026-12-27；A 科研经理。继承 main `19bb6b0dabf38037aa65d31f410bc194d49cf249`（I08有限工程继承、工程CI run 52121426809 success）、54613827/v7、f082f94d 真实通道结果。当前地图 S01 不变。裁决：**V8_CLOSE_INTEGRATION_LIMITED_PASS / BLOCKED_NOT_ADMITTED**。非独立D准入，非用户68488步授权。

## 1. 真实新增工程能力，不建立第三套归档平台

v7 的不足是实际封段后仅 mirror 到第二目录；I08 的 STAGED→冷读→PUBLISHED 逻辑尚未消费 runner 输出。本轮原位接合现有 runner 和冻结段归档器：[runner v8](../science/Q-GAP13-5_UH2_CONTINUOUS/uh2_origin200_long_runner.py)、[I08封段适配器](../science/Q-GAP13-5_UH2_CONTINUOUS/uh2_i08_segment_publication.py)。15个冻结物理/根/观察与段归档源码未改，新增 5 个明确的工程源码锁（适配器、旧 I08 的 4 个文件），受审提交核验同时校验两类锁。先前已实测的 I08 `pack` 分块循环只将枚举改为本次封段（首次含根与identity），`J/H/save/manifest/filebytes/status/put/cas` 从锁定源码提取原函数；旧 I08 物理、授权、跨job工作流不导入也不运行。

runner 仅在真正写入 CLOSE 后同步调用 publisher；在允许的测试 ref 上检查精确前序 Git head/close head/序号，非强推 STAGED；用不同浅层稀疏 Git 对象库重新获取该提交、manifest 和分块对象，恢复并逐件比较原始字节，才可 PUBLISHED 并再次独立读回 ref；没有返回成功则停止 runner、保留原件/失败回执，不继续下一拍。成功后只释放冗余、可由远端重取的本次传输 scratch；不删除本地科学原件、冷归档、claim、远端对象；失败 scratch 保留。Git scratch 纳入宿主逻辑/分配账本的实际扫描；不能据此宣称 Git 内部临时峰值或远端服务配额有严格上界。

补齐 v7 D4 残件反例：计账器持有操作父目录 fd；若绑定路径移动/替换，原目录 inode 和可观测残件通过 fd 读取并与已知 inode 去重，保留已知逻辑/分配，标记 accounting_uncertain，拒绝全部后继非应急写入。应急回执保留；不宣称未知迁移字节被完全计量，不允许自动续算。生产 CLI 仍硬阻断，没有 native default，注入 callback/factory 仅用于零原生回放；即使合成成功状态也明确 PASS_FIXTURE_REPLAY_ONLY_NOT_ADMITTED / executed=false。

## 2. 实测（本窗口非 d282 指定宿主）

- 15 冻结锁及 5 工程锁通过，原始根 tick/cursor=0、tape=68488；runner SHA256 `1c09ac82fd880625dd5261a2ba8cbc81882830cb487eed704971bd6e4b3b9626`。适配器 SHA256 `9ed081073926773f561195fcba9de708a6b382e421da66e4f6d61f33b5b56755`。
- 原38项 verifier 回归（两个 PYTHONHASHSEED=1/2）全部通过，输出逐字节一致，guard armed=16，forbidden=0，native_calls=0；[预检原件](../science/Q-GAP13-5_UH2_CONTINUOUS/uh2_origin200_long_runner_v8_preflight_result.json) SHA256 `7d8ca6b93c65469a9f492094f2a46aec24904cdb2a2a86738b631e0d669b222d`。
- [接合复算](../science/Q-GAP13-5_UH2_CONTINUOUS/verify_uh2_i08_segment_integration.py) 实际通过 runner `run_authorized` 的仅合成 callback 注入路径回放 JCC1b 已有十拍事件和完整记录后态（fixture root fff0cbbebb4e21215834e157f62e832a5b72379dc982a340bea12fefa8b95681，非 origin200）；独立观察器复核 470字段。phase INPUT/AGE/GATE 原语各102次仅出现在已记录事件验证调用栈；整机 step/advance 等入口 0 次，禁止任何新原生。回放重新编码 attempt/verified/gzip，不声称历史原件 byte equal；记录 event JSON、检查点、前像、已验证字段比较通过，当前回放 local/cold 45文件逐件 SHA 相同。
- 在隔离 file:// bare Git endpoint 上，真实 Git push/fetch/稀疏冷恢复，共3段，4/8/10边界，增量打包19/17/9文件，三次 PUBLISHED（各两次提交）；冷读 exact poststate，再释放每段 scratch。三个测得总账本分配峰值 1,503,232 / 1,589,248 / 1,470,464 B，仅本10拍夹具，非长程预算。临时 bare Git refs/测试目录仅夹具，局部 Git SHA 不是 GitHub commit。
- 故障：真实改名隔离 bare Git endpoint 导致冷读 ls-remote 实际非零退出，STAGED 头不动、4回放完成后没有第五次 attempt；本地 CLOSE、失败 scratch、失败回执保留，重复调用拒绝。这个是真实本地 Git 不可达而非真实外部 GitHub 失联。迁移 claim 残件 1107 B / 4096 B，保守保留 inode（含原目录共8192 B allocated），accounting_uncertain=true、下一非回执写拒绝、应急回执写入成功。
- [接合原件](../science/Q-GAP13-5_UH2_CONTINUOUS/uh2_i08_v8_segment_integration_result.json) SHA256 `6bbc3479eb4b665c49543ee96bde246648f8a5f6bef841070461e9c3025a67bd`；复算使用既有 JCC1b 原件。测试宿主 `731f3b494c56:90f7ad191093bd0b`，非 d282，20GiB工作区、可用约19.28GB，不具备指定宿主控制权；全部真实 claim 未创建，真实预算未消费。

## 3. 科研裁决及可直接在指定宿主执行的下一步

§58五问：继承旧 I08真实发布工程及UH2固定证据，解决最后一段执行接口与发布接口断开问题；有限转化为封段后实际非强推暂存、冷回读、发布、故障不进入下一拍的整机工程能力。此结果不产生新的机器内生能力或新增自然证据；新科学目标仍是 UH2 原始开局中形成、消费、保持、复用、递归积累有效加工机制。若目标端点故障或空间不满足，真实失败停在其最后已证边界，不以新平台开发、反复启动或降低证据要求绕过。

**A批准下一零原生验证任务 UH2-V8-TARGET-TRANSPORT-01**：在候选指定宿主 d282-run:9935e1ac4ec6c9c7（先实测核对身份；若不符停止，不默认迁移）从本轮精确 main 提交恢复代码、I08锁定源码与 JCC1b 原件。运行上述 verifier 的目标模式（必须指定全新、非生产、唯一 test ref）：

```sh
python -B science/Q-GAP13-5_UH2_CONTINUOUS/uh2_origin200_long_runner.py --preflight-only
python -B science/Q-GAP13-5_UH2_CONTINUOUS/verify_uh2_i08_segment_integration.py --target-test-branch test/uh2-i08-d282-v8-20261227-01 --expected-host 'd282-run:9935e1ac4ec6c9c7'
```

目标模式仅可创建一次上述隔离 GitHub ref（已存在拒绝），真实目标 Git push→独立冷 fetch→PUBLISHED 对10拍历史回放实际验证；留下该分支与本地夹具结果，不启动 native、不创建真实 claim、不改变 main 科学状态。目标模式在本窗口尚未实际运行，非目标宿主的本地 bare Git 与先前真实 GitHub API 样本不能替代该目标 Git 通道。目标宿主同时实际核对本地/冷归档/传输 scratch 容量、保留与配额口径，明确 Git 内部峰值与 536段传输长程量的约束；若真实端点、容量与持久性无法确认，报告实际阻塞。不将一次10拍样本视为全68488容量已证，不随意耗尽共享仓库。仍保留单宿主合作范围；不批准跨宿主、旧 I08 auth、通用分布式门禁、真实执行。之后独立D对精确最终生产候选、宿主、端点及容量复审，取得用户对版本/host/run_id/预算的新一次性明确授权后方可另行裁决启动；当前 adapter 仅测试 ref、CLI 仍 hard blocked、未接通正式 native 调用/生产 ref，草案保持 DRAFT_NOT_AUTHORIZED_NO_RUN。GAP13/U10/共同 Φ OPEN、Stage9b/10未通过。
