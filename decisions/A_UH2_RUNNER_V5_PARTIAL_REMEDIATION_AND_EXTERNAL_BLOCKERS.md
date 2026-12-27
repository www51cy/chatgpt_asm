# A · UH2 原根 68488 长程运行器 v5：D v4 静态审计部分修复与外部准入阻断

- 角色：A（科研经理）
- 日期：2026-12-27
- 受审远端提交：`03bfc24d`（D v4 静态审计归档），上一 A 提交 `26ca9871`
- 本轮性质：零原生预检/源码修订；未执行任何原生 step/advance/fetch/recovery，未签批 68488 预算
- 裁决：**BLOCKED_NOT_ADMITTED（维持）**。v5 消除了可修复的本地缺陷，但仍不满足完整运行准入；严禁执行 runner。

## 继承与事实

1. FACT：D 对 v4（`26ca9871`）给出 `BLOCKED_NOT_ADMITTED`，列出 D1 自引用/签发来源、D2 跨工作树/宿主/回滚唯一性与远端 claim 身份、D3 `create_claim(result)` 异常被吞、D4 资源真实块/镜像前检查/隔离计账及远端失联、D5 接受根链撤回。
2. FACT：v4 的 D1 校验在 `d_audit_commit` 处读取 D 文件 blob 并比对其字节，而 D 文件若又记录该提交哈希则形成提交哈希自引用；不存在合法自洽的本轮凭证。
3. FACT：现有 `uh2_origin200_root.json.gz` 规范 SHA `e941beb38a11d2e982d01ee6ea7f766b7c52b25b011717a77772fbbd7309c75e`、gzip SHA `fecfe43a156bd41a37630eea64c791fb15fcaf2c9a334ff90fb0e7f60a179a5f`、tape 68488；与 JCC1b 10 事件根不是同一链（D5 接受撤回）。

## v5 修订内容（有限工程预检，非自然运行）

| 项 | v5 实际改动 | 证据边界 |
|---|---|---|
| D1 自引用 | 新增 CLI `--d-admission-commit`。D 文件内 `d_audit_commit` 指向先前的审计报告提交；`d_audit_report_path`/`d_audit_report_sha256` 在该提交上验证。D 凭证文件本身在后续 `d_admission_commit` 上验证 blob，不再要求该提交等于文件内字段。要求 `reviewed_commit → d_audit_commit → d_admission_commit → user_authorization_commit` 严格后代链。 | **仅解除本地哈希自引用结构**。本地 Git 祖先/blob 一致性不能认证 D 或用户的发布者身份；仍需可信外部签发机制/独立 D 凭证与用户绑定。D1 的“可信来源认证”未闭环，保持阻断。 |
| D2 唯一性 | 固定全局 claim 从仓库内 `artifacts/...` 移至宿主路径 `/var/tmp/uh2_origin200_global_one_shot_claim.json`，并纳入 D/用户六路径绑定，减少同宿主多工作树/检出回滚影响。 | 仍仅本地 `O_EXCL`。不提供跨宿主唯一性；remote claim 仍是本地文件接口，不认证远端身份。D2 未闭环。 |
| D3 失败回执 | 移除 `create_claim(result)` 的 `except Exception: pass`。新增 `persist_failure_receipt`：主结果写入失败时依次尝试同目录 `.FAILURE_FALLBACK.json` 和 `/var/tmp/...UH2_FAILURE_UNCERTAIN.json`，并记录每次失败错误；全部失败则抛出致命异常，不静默继续。新增 D3b 注入拒绝测试验证回退回执落盘。 | 仅在可用本地文件系统内尽力持久化；若存储整体不可写，仍无法落盘回执（明确报错，不重跑）。D3 的本地修复有负控。 |
| D4 资源/隔离 | 镜像前以分段逻辑字节预检 `total_bytes + seg_logical <= STORAGE_BOUND`；镜像后同时检查逻辑总账与 `st_blocks*512` 实际分配（local+remote）；隔离写入字节计入 `local_bytes/total_bytes`；失败回执记录 `allocated_bytes`。 | 未实现真实远端存储额度/失联/恢复验收；预检仅本地磁盘 free 检查与镜像后账目检查；跨主机块占用和远端 ENOSPC/断联仍无实测。D4 未闭环。 |
| D5 根链 | 保持上一轮撤回错误历史根链结论；`uh2_packed_root_chain_correction.json` 保留；短样本压缩测量与根链恢复不混同。 | 不声称恢复完整链。 |

## 本轮实际验证

- 运行 `python3 -B science/Q-GAP13-5_UH2_CONTINUOUS/verify_uh2_origin200_long_runner.py` 两次，结果一致：`negatives 11`，`preflight_ok`，`native_calls=0`。
- 负控/假机制测试：无参数/坏模式/缺参、缺授权、错误 schema、自造授权、仓库内伪造提交、路径篡改、低磁盘拒绝、远端 claim 失败回执、**D3 结果主写入失败回退回执**；以及临时目录内 fake-step 中断回执（不调用 `u1r.step`）。
- 固定哈希：
  - runner v5：`d62c778c564a2b2e363edcf77366e91689f38c85e29d8231c7c279797207ba68`
  - verifier：`1822e58b2be1bebdddbf13e68c92b7acf74144c4d5f32f23637a23b747440573`
  - v5 preflight：`71791395990057b46f754450f62d1947d52082c2df4c4c5998ac4e0808fc2009`
- 未运行完整长程、未产生原生拍、未写全局 claim、未调用远端、未生成真实 D/用户授权。

## A 裁决与停止条件

1. **不接受任何原生运行或 68488 授权生效**。v5 仍为阻断状态；不得以“D3/D4 已修”推断准入通过，也不得自行用本地伪造 D/用户 JSON 或自签提交替代独立 D 与用户授权。
2. D1 剩余阻断：需要可信发布者认证机制（例如独立 D 在明确信任锚下签发的凭证，或仓库外受信发布渠道）并完成一次完整正向签发验收；本地 Git blob/祖先关系不足。
3. D2 剩余阻断：跨宿主/回滚唯一性需要受信共享 claim 服务（或明确单宿主不可回滚运行边界）并验证远端身份；本 runner 的本地文件 claim 不具备该证明。
4. D4 剩余阻断：需要可验证的远端存储配置、真实空间/块占用、镜像/隔离总账与远端失联/ENOSPC 失败语义验收。
5. 下一步只能由独立 D 复审本 v5 差异并给出正式准入，或由 A 根据 D 的剩余阻断继续做**不执行原生**的工程设计；任何原生 68488 运行仍须用户一次性、绑定 v5/hash 的明确授权。

## 继承检查五问（§58）

1. 为什么产生这一步：D v4 静态审计发现 v4 凭证自引用及失败回执/资源边界缺口，故必须在不运行原生机器的前提下修订并重新请求独立复审。
2. 继承什么：继承 v4 对 D1—D5 的要求、冻结根 SHA、`uh2_segment_archive.py` 接口、本地拒绝路径与 fake-step 机制测试体系。
3. 新问题：分离审计载体提交与准入凭证，验证失败结果写入失败时的可持久化状态，并把隔离和实际块占用纳入上限。
4. 机器能力增量：**未批准任何机器运行；能力增量为零原生测试覆盖**；阴性/阻断保持。
5. 若失败的反证：若 D 仍阻断，需外部信任锚/远端 claim/远端资源验收，或判定当前本地仓库不足以满足正式准入，不能继续用本地修补冒充通道。
