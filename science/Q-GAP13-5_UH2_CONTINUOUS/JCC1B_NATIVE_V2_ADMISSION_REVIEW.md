# A · JCC1b v2 单次原生整机验收准入复核（委方明确接受经理复核）
受审主线 e731ea77ce67685f267665b6a2906e76433f552f；执行身份 SHA256：
- runner fd9a2246fb4a6dec6aa31188852d95c280988568610bae15e90ad7da41696a66
- prereg 8810dd9f3d0c2e9e468b0ff457306de818a77925493c12c8e16aedbe5138e0b4
- 零转移复核证据 9ec3997d9507780ca42081670e1a9d03926ae826b0030b56413af991df0f7f5c

裁决 ADMIT_JCC1B_NATIVE_10，review_mode=MANAGER_REVIEW_USER_ACCEPTED。**不是独立第三方D签发，不是已经执行机器。** 委方此前明确要求不依赖其他代理；在本轮紧前确认请求中，明确展示以下完整条件：“接受科研经理亲自复核，授权 JCC1b v2 原生计算固定10拍，仅执行一次，冻结物理不变，异常中断不得重跑。” 并要求回复“确认授权”。委方本轮真实回复原文为“**确认授权**”。该确认明确接受经理自复核限制及该具体版本的一次性运行；不推断其他授权。

- 继承[D v1阻断审计](JCC1B_PREREG_V1_ADMISSION_BLOCKED_AUDIT.md)、[经理裁决](../../decisions/A_UH2_AUD991_996_JCC1B_V2_ZERO_RETEST.md)、[实际零原生转移复核结果](jcc1b_native_acceptance_v2_zero_result.json)、[v2预注册](jcc1b_native_acceptance_prereg_v2.json)。三项确定性阻断已在v2纠正；双种子11个完整恢复/11 hash负控/270合成事件负控/41合成原字节清单均通过，软件夹具不等同机器实测。
- 本轮再次在锁定实际宿主执行 --check，11/11边界restore及18文件身份通过；runner/prereg/复核结果 SHA256 与已归档精确相同；固定远端review/report/user/claim路径在受审HEAD均404、本地固定认领/运行目录不存在。
- 单一候选 JCC1b_W4_synced_H、U1-R-UH-2冻结物理、D认证构造初始checkpoint fff0cbbebb4e21215834e157f62e832a5b72379dc982a340bea12fefa8b95681；10×ABSENT、固定10次转移、仅一次、不得重跑。实际宿主及绝对路径身份已由v2绑定。预测终点 c1d9a071179df9763dda5b753c4a6fcb495c5826981c6426acbcd231de9aee3f 绝非事先实测。
- 先归档真实审阅和用户授权，回读，实际runner从权威主线核验；仅启动同一活进程、固定本地排他claim、远端唯一claim创建并回读、逐步实际调用与持久化。任何缺证、失败、中断禁止重新启动或增加预算。缺失的原始证据如实记未知。
- 工程性质：构造初态有限整机验收，不是自然生成、连续宽字符生产、递归积累或开放演化。只以实际返回、实际日志以及完整状态的逐拍验收决定科学结论。未修改冻结物理或历史证据。
