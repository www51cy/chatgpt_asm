# §175 A · 旧新角色的跨代材料版本连接（限定零拍计算）

继承 HEAD a8191c07287f41f31e4f86d8cc2497f71bfcbb5d。§173原始开局固定候选，U1冻结，D待审，CI暂停。非新候选安装。RM1/RM3/RM4。直接消费§173的481与90条delivery事件、44末写copy_checks、原生trace、gate/provenance及全部68488个92格状态矩阵，接入§174真实CSV。未恢复完整检查点或执行任何机器拍。

## FACT（授权接口侧原件计算）
- events.json.gz Git blob 827438f8a740649df566bd2f4f26ca020a9a7aae，727201压缩字节，8510261展开字节，CRC32 1486707737；states.jsonl.gz blob 0231ca8dcf2550e15d2275e5992cfc162b671788，2680330压缩字节，52172663展开字节，CRC32 840843205。重新解压并校验CRC、长度和连续拍序；未在本轮重算压缩SHA256，§174清单已存在。原始文件不重复提交。
- UID12→13的481次推进，出生前末次程序写入44/44与出生矩阵一致；三READ收据64436 pc9/ptr6/v1→38格，64570 pc7/ptr27/v0→4格，64578 pc7/ptr38/v2→2格。UID13→14共90次真实READ供值，其中程序源34、内容源56。34条程序源READ都对应唯一真实trace，供值均匹配同拍末状态。20条出生后逐拍值未变，其中15条同时没有源程序格的门写提议及provenance记录，按保守日志标准作为版本保持候选；7个不同源格，8条写到子程序带、1条写到新角色格，全部追溯至64436同一READ。另19条不满足保守标准，不能笼统说实际被覆盖；5条值未变但有门提议记录。内容带不作同样版本判定。
- PC4出生字1111(SEAL)→实际67715字0121(READ)，PC5字0211(WRITE，归一化arg0)在出生、67492、67493、67716相同；67493候选门写69的2→1遭拒绝，若接受字为0111(READ)。67715→67716原生READ→WRITE真实发生。PC9旧READ出生字0111，67715为2100，不能把READ角色迁移当新增独立机制。旧WRITE与新READ共同表达是有限事实；候选已有显式角色规则/门拦截，未分离独立动力学因果。
- §174 90条供值中相同(source_address,value)有15组映射多个目的地址；不能以静态源址或源址+值映射代替状态相关加工。保留现有cursor/真实供值/角色及资源资产。单个与92互素的平移已生成全部Z92，增加其他互素步长不自动扩展地址可达群；功能扩展仍须以状态相关的新转换及实际选择/因果证据判定。

## 可执行组件
[role_history_join175.py](role_history_join175.py)；[fixture175.json](fixture175.json)。34行字段顺序：write_tick,read_tick,source,value,dest,old_write_tick,old_read_tick,old_source,old_value,provenance_count,gate_proposal_count,between_tick_value_changes,end_tick_value,prev_tick_value；90三元组(source,value,dest)直接继承projection174.csv。fixture系原件计算派生，非原始运行。完整Python fixture实际运行通过（输出38/4/2、20/15/7/8/1、15冲突组、四语义臂False/False/False/True）。四臂只对两条程序字进行native decode/归一化语义组合检查，固定现有角色路径，非合法整机反事实，不能证明反事实未来轨迹。原件提取版已实现但未本地端到端执行；容器DNS失败，原件由授权接口侧实际解压计算。原件版包含重新SHA256及CSV对齐义务。

```sh
python3 artifacts/U1_FUTURE_STATE_CLOSURE/native_successor_closure/role_history_join175.py --fixture artifacts/U1_FUTURE_STATE_CLOSURE/native_successor_closure/fixture175.json
python3 artifacts/U1_FUTURE_STATE_CLOSURE/native_successor_closure/role_history_join175.py --run-dir artifacts/U1_FUTURE_STATE_CLOSURE/waiting_source_writer/run173 --projection-dir artifacts/U1_FUTURE_STATE_CLOSURE/native_successor_closure
```

## DECISION
保留§173和§174及本次同历史版本连接；9a有限证据增强，9b/10未通过。停止把额外步长或历史标签数量当作机制积累；不增加历史表作为动态规则，不修UID14、不强制补格、SEAL、扩窗。新整机构造必须有旧材料/旧功能实际再用和另一可分离状态转换的生成与共同生产，不以READ地址/PC替换或同一供值复制多格充数。上述两角色组件作为下一构造回归验收输入，非机器安装；待建立合法完整前像与具体可分离新机制才批准新的固定试验。零新增机器拍、零新增验收整机能力、D独立审计待办。不声称完成用户要求的整机创造。
