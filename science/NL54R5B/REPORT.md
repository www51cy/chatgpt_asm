# NL54-R5B 机器与实验：源码与切点局部研究
角色 C；输入提交 625ac2c8ffbe5f4b75c25d5a7fbdbdd55af05f95；协议 ec1cc3420726d431aa178334b91d2389ac234a8a。数学依据 mathematics/NL54_R5B_HISTORICAL_CONTRIBUTION.md。
 
## 实际读取及分析
读取 UID41_checkpoint.json、birth_window.py、run.py、uid41_stream.py（上一锚点）、UID41_result.json、consumed_history_result.json（上一锚点）、依赖真实 _bootstrap/state.py、law.py、pool.py、fairpool.py、verify_transfer.py、validated_copy_leases.py、cyclic_construction.py、dataflow_leases.py、local_flow.py、combined_trial.py 及 DriftProbe、FollowProbe、NL52、NL15恢复源码。检查点 next_tick=608681，节点39/40/41；39与41 live，40 pending；39.child=41 已live，41.child=-1，40非活。validated 和 leases 各32个键；没有活节点满足 active_key 的必要条件（validated pair 且当前子代未live），所以这些历史关系在切点不能作为正在生效的门保护贡献。后续须实际追踪，不能从切点推出整个窗口无贡献。
 
TraceCombined.observe 在 yield uid 后才更新 reg_source；DriftProbe 在其单节点 super 返回后记 uid_after/copy_writes。因此 READ 返回诊断须在 source 更新后、后续消费者前，不能只改 reg 或在 yield 前改值。_fetch_code 可能扩大租约，禁止观察器额外调用。自然 READ28 两次、READ35 一次是继承证据，不是功能证书。所有48格每拍由状态律赋值，首读数值相同不等于写版本连续。
 
## 新局部计算（不是完整机器运行）
在工具内用 JS 按读取的 law.local 与 state.candidate_step 逐式转录，对真实检查点 UID41 内容和 NL52 固定字符“往”(UTF8 E5BE80，24bit)，计算首拍608681状态律的九个合法组合。没有运行 Python 原生状态律或 DriftProbe；未独立校验转录或与原生阶段哈希比对。以下仅为待原生核验的计算候选。自然输出48格 221202212202020102211210102222121010000010121211。
 
|28|35|输出28|输出35|相对自然差异地址|
|--|--|--|--|--|
|0|0|2|1|29,30,31,35,36,37,38,39,40,44,47|
|0|1|0|2|28,29,31,35,36,37,38,39,40|
|0|2|2|0|30,31,37,38,39,40|
|1|0|2|0|31|
|1|1|0|1|28,31,35,44,47|
|1|2|1|2|28,35,44,47|
|2|0|2|0|无|
|2|1|0|1|28,32,35,44,47|
|2|2|1|2|28,32,35,44,47|
 
关键可证伪预测： (1,0) 和 (0,2) 两臂首拍两目标格已经恢复自然值，但其他内容格仍有差异。若原生复算确认，则目标格共同覆盖并不消除首拍状态差异；仍需追踪哈希门与实际读取，不证明生产效应。八个非自然组合首拍内容均不同于自然。不得将转录计算视作原生实验阳性。
 
## 阻塞与交接
容器 git ls-remote https://github.com/www51cy/chatgpt_asm.git refs/heads/engineering/e1-e2-u1-matrix-contract 实际失败：Could not resolve host: github.com；/mnt/data 无仓库。GitHub connector 可读写文件但当前无直接原生计算/Codex启动接口。未获得完整可运行 checkout；未运行正式11,432拍各臂，未进行远端独立复算，未形成完整实验包。Codex 使用已验收 checkout 设施执行 PROTOCOL.md，并优先用原生 candidate_step 验证上述九行；旧贡献候选先查实际活性，不擅自扩展窗口。C阶段部分完成（源码/切点分析、局部转录计算、协议），功能及共同生产未验收；CURRENT/HANDOFF 未修改，不升级科学阶段。
