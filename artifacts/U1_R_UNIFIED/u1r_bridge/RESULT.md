# MC-2 → U1-R 实际物理接口映射分析

- 角色：A；基线 HEAD：`ed8c24733fb868434023d4f7071b7e2413764d12`。
- 范围：只读 U1-R 源码 SHA 固定与既有固定归档；不执行 U1-R 转移，不新增机器/自然运行，不改 U1-R 源码或冻结件。
- 脚本/结果：[map_mc2_to_u1r.py](map_mc2_to_u1r.py)、[bridge_result.json](bridge_result.json)。

## 映射事实

| 对象 | U1-R 源码/归档实际机制 | 映射状态 |
|---|---|---|
| MC-2 两三元状态 | U1-R slot 的内含 48 内容格（trit）、44 程序格与控制字段；完整 `World`/`HistoryWorld` | 候选坐标存在，无嵌入证明 |
| MC-2 二元输入置换 | `physics.input_one` 调固定 1283-op `widened` 微程序改写活动槽 48 内容格；归档也无任意 S3 输入置换原语 | 无任意置换等价映射 |
| 内部联合谓词 D | `gate_one` 对48内容格 SHA48 摘要条件写；`derive` 的 active/S/child/owner/occupancy/word/old/v 等守卫；`_formation_permit`；`evolve_history` 的 `reads∩delta` | 原生条件类存在，无精确映射 |
| 条件耦合 K / 非单射合并 | `gate_one` 条件写与 S/FAULT 重置；`derive` 条件写入及冲突筛/许可；`_compose_derived` 冲突拒绝与 `patch` no-op | 原生条件写/合并类存在，无 K 同构 |
| 历史反馈/再入 | `evolve_history` 保存 `history=X`，下拍重算 `delta`，`keys=reads.intersection(delta)`，`decision=bool(r.writes and keys)`，注记补丁 | 原生跨拍反馈原语存在，无 MC-2 实例 |
| 旧/新功能分端口 | `verify_single_engine` 工程回归 + Q-GAP13-2a 1040×12旧 K/Y/D 域；候选回归未执行 | 测试合同已定义，候选未实现 |

既有归档中可读到原生状态依赖条件写：G1 含 `gate` 条目 30、其中 `old≠new` 22 条；formation 含条目 56、其中 `old≠new` 46 条；示例 tick40967 slot1列82 `1→0`、tick41062 slot1列66 `1→2`（均为 COMMIT）。固定事件冲突计数 G1 33、formation 98；`delta` 均非空。门条目计数按归档事件条目计，不当作独立自然样本或因果输出证明。

## 边界

- 上述证明 U1-R 原生已有“状态条件和写入/合并/跨拍历史反馈”这一**机制类别**，不等价于能实现 MC-2 的 9 状态构造。
- `input_one` 固定微程序和 `derive` 有限操作集不支持直接任意 S3 单元置换；没有建立 MC-2 状态、D、K 到 U1-R 字段/关系/规则的具体嵌入，也没有证明现有 92 格必然能或不能承载普遍联合加工/再入组织。
- 不得把 MC-2 的硬编码 `(2,1)` 或 swap K 移植进 U1-R；不得因原生机制类别存在就宣称 U1-R 已获得 MC-2 能力或新增状态必要/不必要已定。
