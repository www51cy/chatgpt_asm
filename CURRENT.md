# 当前科研与工程现场
更新：2026-12-07；仓库架构v0.1；工程E1/E2首轮执行完成，变更位于待审PR分支。

## 北极星与科学坐标
北极星：固定元法则与持续输入/资源下，内生形成、保留、复用、重组有效加工机制并改变后继生成条件，最终开放进化。
科学第九阶“持续递归机制积累”未通过；第十阶“开放演化”未通过。历史存在多条限域证据，但不能跨基座拼接成一条连续自然谱系。

## 工程与自然研究基座分账
- **U1来源路径：** 本轮工程计算与数学来源审查对象。已核验G14-J/M6c16-A `historical-bootstrap-path-b` 的96个共同源码文件及具体配置；这不是对所有历史U1变体的统一声明。
- **L567：** NorthStar Recovery Pack v4（2026-11-30）中的最新科研经理裁决仍将L567列为优先自然研究基座并保持冻结。本轮U1工程审查不替换L567，也不跨基座合并证据。
- **候选工程：** 独立设计、测试和冻结；不改原始基座。

## E1结果：实际计算结构恢复
- 单元92 trit：48状态 + 44程序；11条4-trit指令。
- 48状态布局：3×14-trit section + 3 selector + 3 rule。
- Node状态：UID/parent/gen/mem/born/live/PC/ptr/reg/child/halt/fault。
- 另有global与动态历史：容量、TTL、输入与游标、nextid、validated、leases、reg_source、scheduler及事件/账本。
- G14-J T3实际配置、继承链、有效门写语义及单拍顺序见 `engineering/audits/U1_E1_SOURCE_AUDIT.md`。
- 96源文件哈希核验通过；G14-V2-R verify通过；T3 160,000拍基线重放实际PASS。
- M6c16-A相对状态包只覆盖48格内容子律数学，不等于完整ISA机器复算。

## E2结果：CSV/矩阵原型
- `engineering/interfaces/state_matrix.py`：只读92格内存矩阵、Node执行状态、Unicode输入行和事件行。
- 矩阵为 `n_nodes × 92`，按UID标识行；pending None用 `\N`，不等于0。
- 8项单元测试通过。
- G14-J T3双实例观察非干扰测试24,271拍通过，首个BIRTH在24,270拍；观察器未改变已比较的物理/动态状态及最终账本。
- 160,000字符输入CSV流式往返通过，SHA256与原始T3输入一致。
- 当前仅支持post_tick快照；不是完整checkpoint。

## 当前任务
E1已在G14-J path-b范围完成；E2完成首版只读接口。下一步E3：完整全局状态与动态关系导出；E4：完整checkpoint/restore及连续运行—断点续算等价验证。之后再恢复NL54大规模复算。

## 科学任务
NL54保留：P10—P16连续自然组织变化及因果贡献复核。NL54尚未执行新的动力学实验；本轮160,000拍是既有G14-J T3基线复算，不是NL54结果。

## 依赖与材料边界
本轮已上传NorthStar、M6c16-A、G14-H、G14-V2-R等包。若下一阶段转入L567源码级研究，需要完整读取 `ASM_L567_mainline_recovery_D225v10_complete_v1(1).zip`；当前仅在NorthStar审查文件中见到其名称与摘要，尚未在本轮上传并复核。
