# A · Q-GAP13-5 CLR-1 后继寿命边界（SCI-AUD-187）与 T8 执行器审查修正

- 角色：A（科研经理）；基线 HEAD：`d36a700a8275e148d537a0029914ef230e6cf81f`。
- 输入：最新独立审计（地图纠偏收口；SCI-AUD-187：T5后继状态处于TTL边界；T8旧能力验收进入独立准入审查）；[T5最终检查点](../artifacts/U1_R_UNIFIED/latent_history_combination_v1/small_validation_21_t5_final_checkpoint.json)、[实际21次结果](../artifacts/U1_R_UNIFIED/latent_history_combination_v1/small_validation_21_result.json)。
- 结论：**接受 SCI-AUD-187；T5最终检查点的直接下一拍在固定物理下预测先发生AGE释放，材料值2消失，不能把直接续算当作后继复用阳性。** 本轮只读核验+固定待D边界预注册+T8执行器工程修正；**零机器/自然转移、零自然运行、无地图结构改动**。

## 一、SCI-AUD-187 实测字段核验（零转移）

读取归档检查点（未执行 step）：
- 检查点 SHA256 `a07d456afd481ca8e4d64e427a7baf6df43a204595565573c2589bcd4b519e11`；digest `c2705c20aedf76bfe22559d76f28bf687adbb63fc81d1eaa54a55d95a0f29340`；
- `tick=40001`, `cursor=2`, `credit=28447`, `tape=(ABSENT,ABSENT,ABSENT)`，剩余下一 token=`ABSENT`；
- slot0 A：`E=1,S=2(LIVE),BORN=1,P0=0,R0=2,cell0=2`；history A.cell0=0；
- slot1/slot2 `S=0`；A 年龄 `tick-BORN=40000=TTL`，达到释放条件；
- 冻结物理顺序为 INPUT→AGE→GATE→derive/compose；正常下一拍 AGE 在组合前释放 A，因此当前程序材料/值2未获得后继消费机会。

证据文件：[small_validation_21_successor_lifecycle_evidence.json](../artifacts/U1_R_UNIFIED/latent_history_combination_v1/small_validation_21_successor_lifecycle_evidence.json)。

## 二、固定待D边界测试（不执行）

[successor_lifecycle_prereg.json](../artifacts/U1_R_UNIFIED/latent_history_combination_v1/successor_lifecycle_prereg.json) 固定：
- 种子即上述归档检查点，候选/legacy各1拍，共 **2 次**调用，待独立D准入+用户明确授权；本轮执行0次。
- 静态预期：`age_releases=[0]`，offered=0，accepted=[]，status COMMIT，三个槽均 S=0/free；A cell0 变 HOLE=3（值2被生命周期释放清除）；candidate requested/charged=18136、credit=35112；legacy cost=17860、credit=35388；`history_after=X`（free rows）。
- 科学边界：该测试只能确认直接续算的**寿命边界/阴性**；不得修改归档 BORN/TTL/tape/程序材料后冒充原检查点连续演化。任何要让值2跨越生命周期或形成后继消费的工程构造，必须作为新的版本化候选/明确标注的工程反事实，重新预注册、旧F/TTL回归、独立D与用户授权，不能在原检查点上偷偷延寿/植入消费者。

## 三、T8 执行器审查修正（未执行）

按此前 AUD-179—181 及独立准入审查要求修正 `t8_old_f_runner.py`（不改变旧源码/GRANT/固定域）：
1. **AUD-179**：将粗粒度 `production_present` 改名/限定为 `activity_proxy_present`，明确不等于功能身份或旧功能保持；计数改为 `strict_event_or_row_diff_total` 与“legacy/candidate/both/neither activity proxy”分栏，不再把粗代理分类称旧功能损失或新能力/替代等价。最终状态改为 `NO_STRICT_DIFF_IN_FIXED_DOMAIN` / `STRICT_DIFFERENCES_FOUND_IN_FIXED_DOMAIN`，并写清粗代理与 formation 额外许可/128费用的边界。
2. **AUD-180**：差异样例加入 `state_digest`（law/profile/rows/history/tick/credit canonical SHA256）、完整 `legacy_old_ports`/`candidate_old_ports`、完整原事件 `legacy_event`/`candidate_event`，最多20例，保留全量严格计数。
3. **AUD-181**：重放/候选/legacy调用在调用前计入 `*_calls_attempted`，完成后再计 completed；失败输出同时保留 attempted/completed、已完成probe数与部分样例，异常立即停并写 FAILED；明确普通异常保护不等于事务级中断恢复。
4. T8 仍未运行、未获正式D准入；25,880次固定预算不变；修正只降低误读风险，不替代旧能力验收。

## 四、下一步

- 地图纠偏收口，保持 v0.4 DRAFT、当前坐标 S01、U10 OPEN；本轮不改节点/边/GAP。
- T8 交独立D审查修正后的执行器与预算；未准入/授权不运行。
- 后继发展线：先由固定寿命边界测试（或独立工程反事实/新版本候选）明确是否/如何跨越生命周期；不得以修改T5原件获取阳性；综合BR-W/MC/SC/CF/UC、R5B、未来闭包、§159/178/180约束后再立精确有限命题。
- 冻结U1/L567/I08、公开入口、GRANT、旧证据不变；阶段9b/10未通过。
