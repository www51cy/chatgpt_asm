# 工程主线

工程优先：先恢复并明确真实机器如何计算，再建立输入/输出、状态矩阵、CSV、确定性重放与独立验证接口。工程构造不等于自然演化证据；观察器不得改变冻结物理。

## 已执行

- **E1：** 对上传的U1来源路径（G14-J / M6c16-A `historical-bootstrap-path-b`）恢复92-trit单元、节点执行字段、有效继承链、输入律、实际门写及单拍顺序。详见 `audits/U1_E1_SOURCE_AUDIT.md`。
- **E2：** 建立只读92格矩阵/CSV原型，包含 `memory.csv`、`execution.csv`、Unicode输入记录和事件记录。详见 `interfaces/README.md` 与 `interfaces/state_matrix.py`。

## 下一步

- **E3：** 完整导出全局运行状态及动态关系（validated、leases、reg_source、祖先/parent_map、调度器状态等），区分机器状态与观察账本。
- **E4：** 完整检查点序列化/恢复，并证明连续运行与断点续算逐拍等价。
- **E5：** 完成所有实际阶段的观察钩子和CSV流式输出；只记录真实可观测阶段，不伪造中间快照。

本轮不修改U1/L567物理，不迁入全部历史归档。工程坐标按实际源码与验收逐步校准。
