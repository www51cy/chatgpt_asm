# A 复审与跨拍修订 · 2026-12-18

输入 20997c0b8bfc4708249f6c967e61f8724289a561，原七项清单逐件核对一致。保留原交付与原清单。外部 d282-run 运行记录见 [RESULT.md](RESULT.md) 和 [timing.json](timing.json)。经理复核了提交的双臂数据和原历史，没有在本机重跑外部主机。2240 双臂 inspect 同为 OBSERVATION_INCOMPLETE，读取 2176 件 228699533 B，全域租约检查 335244→19852。9 类故障的拒绝原因对齐。一次测量 inspect 4.324→2.498 s、receipt 4.521→2.481 s、finish 7.926→2.511 s，recover 11.140→14.756 s。接受有界接口证据，保留冷恢复变慢的反例，完整运行总收益待测。

## 否决原入口参加正向回归

原 minimal_regression_entry.py 的 run_locked 复制 2244 源，封存对照单元只在内存中读取，新实际单元落在 writer，回收后由归档保持。原代码沿用了 len(plain)==u。第 t 拍开始时 u=17(t−1)，plain 固定为 2244，因此第134拍应为2261时即不相等。旧 qualify 只在起点验证，未覆盖第二拍。这是由实际库存和代码推导的失败条件，没有发生新的失败运行。

## 修订与实测

[regression_v2.py](regression_v2.py) SHA256 cd4cb64c7d3b239741d54b19e2a8036f07d6c81d6f359088ae06209768e1d1b1。保留原启动、锁、原件及失败保全。固定 plain 精确文件集，检查实际起始水位并在恢复后核对已确认后缀。去掉预写对照拍摘要。保留确认前新产出的 unit、obs 字节比较。每步核实操作结果，每笔确认核实 DB 原始收据，归档确认前比较清单和压缩原字节，核实动态发布摘要。记录每步墙钟、驱动 CPU、进程 IO 和峰值资源快照，外部主机仍应分别测量整个进程及 worker。新批准须绑定 regression_v2.py，原批准无效。批准字段依赖可信操作者及实际 Git 身份外部核对。

[check_cuts.py](check_cuts.py) 读取原库存、终库、操作日志及24份原段文件，直接调用新入口校验函数。两次 [cuts.json](cuts.json) 逐字节同，SHA256 b383826a6ef786cb61c796292e77d46c521f68af03d1a7a6f1149c8e2fd00f24。原计数条件满足1/12，新入口前缀条件12/12。原12段解压204行与封存plain摘要及终库一致，420原收据和第九组承诺匹配，9项负例拒绝。复算在仓库根执行

    python -B artifacts/D09_I08_ORIGIN144/suffix/live_integration/check_cuts.py artifacts/D09_M7_TAIL_ADMISSION_PREREG > /tmp/i08-cuts.json
    cmp /tmp/i08-cuts.json artifacts/D09_I08_ORIGIN144/suffix/live_integration/cuts.json

此为分支条件及原件复核。完整 run_locked、实际新事务、中断恢复及计时未验收。无新增推进、权威事务、参考、自然史或反事实。外部固定宿主及原场在本机不可用。D 对原2448和新入口的独立审查仍待。禁止启动旧入口或擅自生成批准。
