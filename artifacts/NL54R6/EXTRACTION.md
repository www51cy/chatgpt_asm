# NL54-R6 自然臂 UID41→42 事务提取

角色 Codex。批准及输入分支 HEAD 为 `20e3638031d85bf68937109dc738f61486974569`，固定原计算提交为 `58feb942aebca55e7c728bff97ed32fc0b21a62b`。仅离线分析已有 `material20`，未执行机器拍、反事实或冻结物理变更。分析窗口为 608681–620112。 [批准交接](HANDOFF.md) · [固定原卷](https://github.com/www51cy/chatgpt_asm/blob/58feb942aebca55e7c728bff97ed32fc0b21a62b/artifacts/NL54R5B/uid41_function_evidence/material20.tar.zst)

## 实际事务

| 事件或计数 | 已核验记录 |
| --- | --- |
| 分配 | 608898，`events:1`。UID41 成功分配 UID42，其 92 格在 ISA 后全部为空，UID42 为 pending。后续有 412 次原位复用。 |
| 成功及失败 WRITE | UID41 对 UID42 的 500 次成功写入与 ISA 前后相应格及当时寄存器来源相符。37 次无子节点 WRITE 软失败均发生在分配前。UID41 的 73 次自写另记，不计入子节点写入。 |
| 内容区 | 456 次写入覆盖 48 个地址。48 次首次填孔，122 次改值覆盖，286 次同值覆盖。最后一个内容孔于 619847 填上。 |
| 程序区 | 44 次写入依次首次填充地址 48–91，每格写 2，无覆盖。整个事务有 92 次首次填孔、408 次覆盖。 |
| 满填及封存 | 620111 在 ISA 后首次达到 92/92，UID42 仍为 pending，`full_snapshots:2` 在拍末确认。620112 的 PC8 SEAL 通过，`events:2` 记录 UID41→UID42、gen32。封存前后 92 格相同。此前有 1,009 次因子节点未满填的 SEAL 软失败。 |

[带原账本序号和阶段行号的事务边表](transaction_edges.csv) · [计数与检查点摘要](transaction_summary.json)

## 六拍节律、数据与关系

- 44 条 `copy_checks` 都是 UID41→42，与程序区 44 次成功填孔和 44 条 `provenance` 逐项对应。每条记录的原生 `actual_read=false`，因为来源均是 UID41 在 616812 通过 PC9 读取地址 1 得到的 2，和程序区写入地址不同。全部 500 次子写可追溯到 248 次实际 READ，其中 410 次同址、90 次跨址。计数区分写入提交、改值、覆盖和原生检查。
- 原始指令及流程记录支持 43 个完整六拍循环，从 619853 起每六拍一次：PC7 WRITE、PC8 SEAL 软失败、PC9 NEXT、PC10 SEAL 软失败、PC0 JUMP、PC6 ALLOC 复用。第 44 次 WRITE 在 620111 满填，下一拍 PC8 成功封存，余下四步不在固定窗口内。 [逐循环证据](program_fill_cycles.csv)
- 六个完整检查点和增量重建终态的 `validated` 和 `leases` 映射完全相同，分别 32 键，均无 (41,42)。归档为 `pair_only=false`。冻结代码中 validated 只新增，且 `active_key` 先要求当前 pending 子节点的配对已验证，因此该事务没有激活或释放 (41,42) 租约。满填时释放保护的源码条件仍适用。实测无租约阻止或 TTL 移除记录。 [关系与保护逻辑](../NL54R5B/dependency/nl71/asm_core/_bootstrap/validated_copy_leases.py) · [满填条件](../NL54R5B/dependency/nl71/asm_core/_bootstrap/cyclic_construction.py)

数据来源来自实际 READ、写入和阶段状态。冻结守卫及原生字段共同支持软失败、复用和保护判定。归档截至 UID42 出生，未观察到 UID42 执行，也未建立该数据源跨上一生产周期的来源、独立旧新角色或各自生产贡献。候选身份交由 C 解释，科学阶段保持经理既有裁决。

## 复验

Python 3.13.5。脚本检查原卷 SHA256、17 个解包文件字节、68,592 行六阶段记录、6,420 行原账本及 6 个完整检查点、6 个增量分片。使用既有增量读取器重建归档终态，未运行 DriftProbe。两次解包独立提取的三份输出逐字节一致。 [核验日志](verification.log) · [输入 Git blob](input_git_blobs.json) · [交付 SHA256](SHA256SUMS)

从仓库根目录执行。解包目录须先存在，输出目录须尚未创建。

```bash
archive=artifacts/NL54R5B/uid41_function_evidence/material20.tar.zst
tar --zstd -xf "$archive" -C "$unpacked"
python3.13 -B -S artifacts/NL54R6/extract_uid41_uid42.py "$archive" "$unpacked/material20" "$output"
```
