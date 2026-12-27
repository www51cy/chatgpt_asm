# A · UH2 v7 远端回读与限定复核

日期：2026-12-27（科研会话日期）。受审精确提交 `546138270e0b7281c3b9ef3b5ccb3af35955a472`（main），继承 85338c40。角色 A；本窗口独立复算 v7 作者的工程证据，**不是正式 D 最终准入**。

## 1. 远端原件与实际复算

- 对比 85338c40 → 54613827，ahead=1/behind=0，恰好6个路径：CURRENT/HANDOFF、A裁决、runner、verifier、v7 result。无物理/归档/观察器/根/旧证据变更。四项新/改原件字节哈希与 Git blob 已读回，runner/v7 verifier/v7 result SHA256 分别为 `63ca055f73b1e3ace51cd91a0b4f704739a444abd9bbf95f726c00a478912dc3`、`ca3db586361e6e3f0772b3bae259918a4dd048bfe9e40d4e795d07d037fe187c`、`d06e07d0584c4c77df1d7adccc6abe467d40d0c087b95aabf4e2fa1a91bffe3d`，一致。
- 15/15冻结资产的本地 SHA256 与冻结常量、计算的 Git blob 与远端精确提交的 blob 逐项一致；恢复根 tick/cursor=0，词带68488。复制到隔离目录，使用本次远端 runner/verifier 原件执行 PYTHONHASHSEED=1/2，退出均0，38/38 tests、16 guard、0 forbidden、0 native。两次结果字节一致，SHA256 `127bcf89f83b316356117a7858aefa4cf3eb8f3ff07bf24c99a7e9b6db43fca8`；对照远端 JSON 唯一差异为宿主身份（远端d282-run:9935e1ac4ec6c9c7，本次53273914663f:90f7ad191093bd0b），非同一宿主的容量/故障认证。真实 global claim 未创建。完整原件见 [复算与探针记录](../science/Q-GAP13-5_UH2_CONTINUOUS/a_v7_bounded_review_raw.json)。
- 现行准入草案保持 DRAFT_NOT_AUTHORIZED_NO_RUN，runner/host/D/user/claim 未签发；execute 硬阻断仍存在。NATIVE_BLOCKER 文案仍沿用 v6 强门禁；它不是重新开放原生的理由，最终单宿主集成后方可经 D 重新验收。

## 2. D v6 两反例增量复核

使用 [独立增量探针](../science/Q-GAP13-5_UH2_CONTINUOUS/a_v7_incremental_probe.py)（guard 代码及记录在原件 JSON；在隔离受审目录，以 PYTHONPATH 指向含该 sitecustomize.py 的目录、D_UH2_TRACE_LOG 指向临时日志，运行 python -B a_v7_incremental_probe.py <隔离受审仓库>）。没有真实授权或原生调用；仅人工夹具。

- **D3：接受拒绝路径的修复，保留计账边界。** 不只复算原38项：在完整 `run_authorized` 合成领取流程的本地领取文件 fsync 后，把实际父目录改名再创建原路径。返回 EIO，失败回执正确记录 global=DURABLE_VERIFIED/local=ATTEMPTED_UNCERTAIN_NO_RETRY/remote=NOT_ATTEMPTED，0尝试、0完成、0 fake调用；夹具global文件保留，移动目录中1107B领取原件与global等字节，原绑定文件不存在。**剩余边界：该移动残件实际分配4096B，但 `storage_before_receipt` 仅记录原路径可见的1107B global 文件，未将移动残件的1107B 加入逻辑计账**。因此不宣称失败快照等于包含已迁移文件的全域占用。此故障明确中止且不重领，不是原生逃逸；在最终真实单宿主集成时，以稳定目录及远端首次注册控制，失败回执必须明确计账不确定/保留已知分配与残件位置，不得以不完整计量冒充资源验收。合作式静止目录假设不等于抵御任意并发恶意改名的证明。
- **D4：限定本机通过。** 2MiB 数据真实创建 final/.partial 双硬链接，目录fsync注入 EIO 后保留；独立按(dev,inode)重扫，逻辑2097152B、分配2101248B，与账本一致（限3158016B）；主失败回执写入成功、errors=0，之后分配2105344B与独立重扫仍一致。此为本机夹具，不可外推其他FS/真实端点。两名称同inode的物理分配去重修复成立。

## 3. A 裁决与唯一下一任务

**LIMITED_ACCEPTANCE_V7_LOCAL_REMEDIATION / BLOCKED_NOT_ADMITTED**。接受路线B范围裁决、接受上述两反例的有限工程纠偏，不宣布正式D或自然演化增量。无需再开通用分布式门禁。下一步仅在指定实际候选执行宿主完成现有 GitHub 原件归档通道的专用非正式命名空间测试与最终单宿主集成：代表性段量实际上传、重新下载、逐字节核对、端点接受限制/容量/失联/本地ENOSPC与失败回执，精确宿主/目录/run_id 及合作式首次领取注册；纳入上述移动残件计账不确定边界。实际端点或容量未满足即停，保留证据，不在本机伪装真实远端。最终版须独立 D 绑定精确 SHA 正式准入，用户另行明确一次性68488授权，两者缺一禁止原生。未执行机器转移，未创建任何真实领取或签发凭证，未消耗预算，GAP13/U10/共同Φ OPEN、Stage9b/10未过。此轮机器自然能力增量0。
