# D · AUD-991—996 | JCC1b v61 独立预测链及一次性原生准入审计

受审 main HEAD `9dfda356a3d4d15be730a8ea106f83ed1fddfc1d`，继承 D v60 `493cab6e`。**LIMITED ACCEPTANCE OF MATHEMATICAL PREDICTIONS / RUNNER V1 BLOCKED / NO ADMISSION / ZERO NATIVE TRANSITIONS.** 接受坐标修正、既有条件预测的完整可反证化和预注册方向；拒绝 v1 执行器正式准入。并未运行机器，不签发D凭证，不生成用户授权或一次性claim。

## AUD-991 原件与可复算性

Git compare ahead1/behind0，变更8文件：CURRENT/HANDOFF/A裁决/分析源码JSON清单及新增prereg/runner；冻结物理、既有原始账本无改动。绑定：
- 分析源 SHA256 `d0c9b7c119cc95f8052de9afe0084b54bb25dca99e0cc70bc6f44a07a3e1dd70`，分析JSON `c96cfcd32783a84ccb4fded4df0c265a75677bd2535329cffce6c14ac9be46dc`。A完整分析按PYTHONHASHSEED17/314两次复算结果SHA256均与受审JSON相同。
- prereg SHA256 `a8f8931efb433964820ff20f2b0e349f14488ba2c50724b6923deccd6e25415f`，runner SHA256 `7e6f4655a54fff67d3abe1242e8614444aa94c6121db356001ac926947b54f6d`。
- 12/12冻结文件、2/2分析锁定文件、1/1分析证据（合计15/15）SHA256验证通过；独立D v60结果哈希 `d7219519a7665f815035cd75f3a3b097e25e95b3de529ae3b149086d8a094f11` 已绑定并用于交叉验证。

## AUD-992 全预测边界复核（不是原生机器轨迹）

独立程序使用D v60实际独立纯模型预测原件及A v61全链，重建规范checkpoint envelope，调用冻结restore_uh2及checkpoint_uh2，禁止原生step/advance/evolve/prepare/physical/_successor。两候选22/22完整image、22/22 world digest及checkpoint SHA256、20/20阶段成本逐项相同；JCC1b prereg的11/11完整边界和10/10成本亦相同。初态原件字节相同（JCC1b 1612 bytes）；两个hash seed结果一致。D v60的独立预测并非本轮实际执行所得原生事件；本轮是预测继承与serialization/准入独立核验。

| 预测对象 | JCC1三块 | JCC1b W4 syncH |
|---|---|---|
| 完整边界 | 11/11 | 11/11 |
| 阶段成本 | 10/10 | 10/10 |
| 预测终点 tick,cursor,credit | 10,10,12527 | 10,10,12527 |

JCC1b预注册初态digest `397143baa2b3cf51476d8dbbdc7b98353e5f3cca37caa197a8040c0f8c15cad3`，checkpoint SHA256 `fff0cbbebb4e21215834e157f62e832a5b72379dc982a340bea12fefa8b95681`。终态digest预测 `c1d9a071179df9763dda5b753c4a6fcb495c5826981c6426acbcd231de9aee3f`，checkpoint SHA256预测 `c83874dd161d4fcb70e74d0b717b83fcd5aa5d4355d4a593ad15c98994472675`。成本预测40704,40717,40717,40717,40717,40713,40704,40721,40704,40721；非原生实测。

## AUD-993 三处可确定复现的阻断性缺陷

1. **身份字段错层，原样必拒绝。** runner line 26读取 `d.get('locked_runner_sha256')`；实际在 `d['host_lock']['locked_runner_sha256']`。D加载原始runner定义，以不存在的D/U文件路径调用实际main，未创建任何凭证，确证在身份断言立即拒绝，actual=None，expected为已核对正确SHA256。该拒绝发生在宿主/准入/claim检查之前。
2. **项目根路径多退一层。** line 5 `ROOT=HERE.parents[2]`，HERE是repo/science/Q-GAP...；repo应为parents[1]。D单独调用原始runner比较函数验证line 30：预注册science/...实际被比较为repo目录名/science/...，确定不相等。修复第一处之后，会在合法宿主及其余前置条件满足时阻断；依赖路径亦错误。
3. **原生tuple与JSON list误用Python原始相等。** line 91 `eq(a.image(), chain['boundary_images'][i+1],...)` 不做规范化。通过恢复两个候选22个合法预测边界，D实证22/22原始对象不相等但规范JSON字节、digest及checkpoint均相等；JCC1b 11/11调用原runner eq确定误拒绝（含step1预测poststate）。前两处修复后，若实际第一拍吻合预测，仍将误失败，且已消耗一次性claim。不是机器科学反证。应比较规范完整image/封套字节并断言预注册sha；全11界含初态测试，不得改动冻结物理以迁就runner。

无参数直接执行原runner的拒绝测试也通过；全部审计零原生转移，claim文件保持不存在。

## AUD-994 预注册与真实证据契约不闭合

- prereg明示input/age/gate任何偏离即停，但runner只把 `input_changes/age_releases/gate` 记入摘要、无相应期望断言；各边界 `boundary_checkpoint_sha256` 未读（仅最终SHA与局部roundtrip）。补齐每拍完整image、world digest、checkpoint envelope SHA、status/cost及空input_changes/age_releases/gate的严格检查；绑定预期关系/实际写入/历史差异与D v60完整阶段证据，避免状态相同但真实因果事件不符。
- 原生调用在line 84，所有断言后line 93才append摘要，结果只在line108/110落盘。若断言失败，导致失败的原始event与poststate丢失，之前阶段也缺持久原件；若进程中断，可能只余claim。失败报告仍标executed=False，可误读为未调用；原生导入/初态restore在try外且claim已消耗。需要在claim前验证导入/恢复/输出位置及权限、每次调用前持久attempt索引与前像，调用返回立即持久化未筛选原始event/实际checkpoint，再断言；分别记attempted、returned、verified、unknown，不把无通过阶段说成零调用。中断后保留不重跑；不可保证硬故障时写完poststate，必须如实标未知并禁止重试。
- 正面：本地claim使用O_EXCL及文件/目录fsync，出现在第一次调用前；固定for range(10)，无重试。然而仅锁当前checkout文件；跨clone/删除/更换目录无法被此claim阻止。绑定单一受控宿主、执行路径、权威预算记录和认领凭据；原runner未检查host_lock.platform、locked_runner_path、隔离/禁字节码启动标志。输出路径任意且未先行验证，result写入非排他；保证原件唯一、有效路径、可靠落盘、防覆盖。
- D/U凭证目前仅检查传入JSON的自称schema、hash和scope字符串包含10与JCC1b（如100也会命中scope），D审计提交只验证40位hex形状，不验证远端权威审计、scope结构和真实签发；用户凭证未绑定runner、宿主及独立D准入身份。须与经过核验的远端D正式签发及真实用户明确的一次性授权绑定，结构化精确范围、宿主、prereg/runner SHA及唯一预算身份。D/U缺失应拒绝；不为测试创建伪授权，不消耗实际预算。须在认领前完成所有可预检项。claim写入需校验完整字节及durability。

## AUD-995 真正科学增量及证据边界

A接受D v60坐标纠错（归档W8明4/4、W12 A 3/4真实输入格变化，M=9；value_rescue替代误称equal-value sham）。既有单相位诊断非ABSENT时两构造材料变化71/72与68/72，不能把ABSENT窗口推广至宽字符连续加工。本轮的新科学贡献是将既有条件组织预测绑定为完整原生可证伪目标；**并没有新增自然生成、真实原生生产、后继生产性继承或递归机制积累结果**。JCC1b是外构（W4同步历史、三格改值），不是机器自行形成；10×ABSENT为有限固定测试，不等同机器发展孤立于外部输入；不能以周期、模型计算或工程改进冒充机器能力进化。GAP13/U10/Φ仍OPEN，Stage9递归积累及Stage10开放演化未证。

## AUD-996 裁决与下一步

数学预测链限定接受；**PREREG v1 的原生执行器不准入（BLOCKED）**。A先修上述三个确定阻断和审计证据契约，并以新版本锁定所有改变后的SHA；使用独立零原生转移检查（缺凭证、参数、宿主、路径、canon、不合规预算、日志/一次性本地模拟等，不伪造真实授权）。D对新版重新独立审计后才可决定是否签发准入；另需用户对该具体版本明确一次性10拍授权，且权威认领后禁止重跑、扩预算或改冻结物理。不能用既有授权替代。通过真实原生有限验收之后，再研究已形成的生产机制能否支持新非周期关系组织产生且保留旧生产贡献，及另行预注册真实宽字符连续输入。拒绝陷入单纯增加周期、单元数、重复计算或无关修补。

独立证据：
- `verify_jcc1b_prereg_v1_independent.py` SHA256 `e22c7a9364717399a3058d0f613051111aabe6e39b57d4490e9eecb2dcdfadce`
- `jcc1b_prereg_v1_independent_result.json` SHA256 `bd7c96a053cee6ae7aa2778db52b8305aca9ce9c25c9b703dfe8d26476a8c08b`，两个hash seed逐字节一致，含22个边界校验、实际拒绝、源码断言检查。
- 不改A文件、CURRENT/HANDOFF、冻结物理或原证据；不生成真实或伪准入凭证，不发生预算消耗。
