# G0A 架构纠偏实际结果

依据源提交 0568fff8d21be9bce0ab15902c7bf10d9ae442b9 和预注册 74b7819e91938bef96eb2c9e0a0c6185d1c10ffa。旧G0源码、测试、旧账本及原manifest不改；ARCHITECTURE.md更新为当前架构，G0旧版本文档及其SHA在原提交核验。结构分解明确状态/固定物理/关系/资源/唯一转换/只读观察，不改物理或试验。G0A不另复制原始账本；三项验证输出与已入库原G0完全相同，以实际SHA引用。

实算：全部旧历史回归复算（INPUT/GATE各960、AGE1056、数据84、软守卫7、ALLOC26、SEAL8、HALT15），G0两个profile各160拍，完全相同的 result.json、world.jsonl.gz、age_boundary.json（逐字节）。逐拍另将原G0和G0A同边界实际调用对比，320/320完整checkpoint及事件对象相等；不观察的 advance_state 320/320相等、重复观察320/320相等、篡改导出观察对象320/320不改变机器边界和再次导出（含实际关系字典）。观察不进入transition依赖。首次机械提取遗漏两个dataclass装饰器，初次路径在计算比较前报错；恢复原装饰器后完整执行。未改变法则或样本。

新结构验证为有界工程等价，不代表建立了动态关系身份或组织形成，原G0负结果不变。下一候选科学构造须改变材料态→激活和绑定→加工→后继材料态的实际转换，不再加管理文档或扩大解释范围代替科学。

复算：
```sh
python bases/U1-R/tests/verify_architecture.py --segments <原段目录...> --old <旧观测目录> --objects <AGE对象目录> --output <新目录>
```
依赖：G0固定原账本、R0 source_pins.json 对应20个历史原段/旧三件观测、AGE固定两段原对象和D04微程序blob。结构复算结果 [architecture_result.json](architecture_result.json)，原始三份输出沿用 [G0](../U1_R_G0/RESULT.md)，记录哈希见JSON。无新增U1/I08自然拍，不冻结/不发自然预算；独立D待审，9b/10未通过。
