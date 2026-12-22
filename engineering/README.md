> 说明（2026-12-22）：本页保留早期 E1/E2/E3/E4/E5/E5-S 工程记录；当前在研主线以 [CURRENT](../CURRENT.md) 与 [bases/U1-R/README](../bases/U1-R/README.md) 为准。下方“下一步”为当时计划，不再作为当前任务。

# 工程主线

工程优先：先恢复并明确真实机器如何计算，再建立输入/输出、状态矩阵、CSV、确定性重放与独立验证接口。工程构造不等于自然演化证据；观察器不得改变冻结物理。

## 已执行

- **E1：** 对上传的U1来源路径（G14-J / M6c16-A `historical-bootstrap-path-b`）恢复92-trit单元、节点执行字段、有效继承链、输入律、实际门写及单拍顺序。详见 `audits/U1_E1_SOURCE_AUDIT.md`。
- **E2：** 建立只读92格矩阵/CSV原型，包含输入、内存、执行状态和原始事件。
- **E3：** 由`state_runtime.py`补齐所检查路径的全局运行配置、MRO/RNG/输入游标、稀疏动态关系及全部list/dict/set观察账本导出。T3边界快照为48条runtime、41条relations、61,643条ledger记录；配对运行导出一致。
- **E4：** 保留两条独立检查点实现：`engineering/interfaces/checkpoint.py`为版本化JSON检查点，已有tick24,270恢复后续算至160,000拍的证据；`engineering/checkpoints/g14j/checkpoint.py`为CSV完整状态检查点，五个断点、2,112拍续算5/5通过。两者不混称为同一格式。

## E5：真实阶段观察原型（限定G14-J）
- 新增 `observation/phase_observer.py`，在真实G14-J DriftProbe MRO的五个方法边界回调：状态律后、TTL后、门写后、ISA后、整拍后。
- 24,271拍真实T3配对运行，121,355次回调；每拍Node slots及关键动态关系一致，终端全部Pool字段/RNG/事件一致。
- 160,000拍真实T3运行，800,000次回调；覆盖tick 106实际门写改变程序地址76并复活节点，以及tick 64,270 TTL删除UID1；events/copy_writes/removed与冻结基线指纹一致。
- 出生窗口、门写窗口、TTL窗口的原始矩阵/执行/事件CSV已逐文件提交，并完成远端SHA256核验。
- 测试只证明该G14-J MRO/T3窗口；不是所有U1/L567的通用观察器。

## E5-S：流式、统一转移与增量检查点原型
- `interfaces/streaming.py`：逐行追加CSV，固定schema、检查已有header、拒绝隐式覆盖和嵌套对象，支持flush。
- `interfaces/transitions.py`：统一memory/execution/runtime/relations为状态帧；变化账本区分node birth/death、None填充/清除、三态值变化、普通执行状态变化和关系变化。仅两端均为trit时提供mod3差分；事件账本按新增后缀独立流式输出。
- `interfaces/incremental_checkpoint.py`：初始完整检查点＋最大间隔检查点＋中间JSON-pointer增量CSV；列表后缀增长用append操作；每个检查点/增量段有SHA256；逐项校验before值后重建。
- G14-J T3实际tick106门写窗口转移输出通过：地址76由0→1，fault由1→0，PC由11→0；CSV流式写入通过。
- G14-J T3实际80拍增量检查点实验：每25拍保存，重建checkpoint与完整捕获SHA/载荷一致；恢复后继续40拍，逐拍节点及Pool状态一致。
- E5-S单元/集成总计39/39通过；仅限定G14-J路径。报告：`observation/E5S_STREAMING_TRANSITIONS_REPORT.md`。增量写入器目前为fresh-run原型，不支持未完成open segment原地续写；长时间/大账本内存压力测试仍待做。

## 远端自动验证（本轮新增）

- `.github/workflows/engineering-verify.yml` 在PR、main/engineering分支push及手动触发时运行。
- 唯一当前自动门禁执行 `python tools/verify_g14j_e4i.py`，使用Python 3.13.5；核验119项冻结G14-J镜像、工程/观察/GF(3)测试，以及五个CSV检查点切点的连续运行/恢复一致性。
- 该门禁只证明精确G14-J historical-bootstrap-path-b配置，不代表通用U1、L567或自然演化科学验收。CI绿灯须以实际Actions运行记录为准。

## 下一步
- **E5-S扩展：** 长窗口/大账本压力测试、断点日志恢复策略、其他TTL/门写场景及更多MRO覆盖。
- **E6：** 将统一转移矩阵与已有GF(3)/关系数学接口连接，形成可追溯的可达性与组织关系分析。
- **E4-I：** 仍需将精确冻结运行时依赖镜像到远端并完成干净克隆复算；E3/E4原始归档镜像也仍不完整。

本轮不修改U1/L567物理，不迁入全部历史归档。工程坐标按实际源码与验收逐步校准。
