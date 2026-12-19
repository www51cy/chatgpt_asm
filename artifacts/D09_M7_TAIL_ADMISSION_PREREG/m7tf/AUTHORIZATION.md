# A 唯一正向授权｜M7-T-F 外部科研主机闭合第132拍
2026-12-17，输入 HEAD cd953fbae157170c2617b89c8e19a6ce57b96f97，Draft PR #1，分支 engineering/e1-e2-u1-matrix-contract。
D 限域 READY f4bab14724e18c71a6610dd09d22f9266b2c2129（science/D09_M7TF/AUDIT.md，Blob f727b359460521dfc8759ff0b66714114bc32793）解除 E-1：独立复原48原件、2359现场，原DELTA SHA5d1f0c54…，check_stopped/verify_candidate/preflight 三输出逐字节一致，静态无阻断。外部执行者提交 df3b7605dc330139b42d1d3d721c95816cf0df1f 完成44缺件及库存/清单直接镜像，报告48/48解压SHA，cd953fbae157170c2617b89c8e19a6ce57b96f97 实际d282-run独立180秒非ASM夹具退出0、外部180.061941秒、180状态/DB行、完整性ok，Python3.13.5/Node26.13.0，12逻辑CPU、约53GB可用内存、/tmp约45GB、仓库约930GB、FD524288、Git联网通过。A实际回读全部14前检清单文件并计算SHA256一致，另核冻结slice132.py/PROTOCOL.md及2359库存原SHA；沿用D独立复算及外部执行者原始解压复算，不在聊天容器重复180秒或全场恢复。外部宿主测试仅低负载同步执行资格，非满载/掉电/整机/I1/I2验收。执行前须同一宿主再次核实身份（environment.json中的hostname/machine_id/boot_id，若重启或换宿主停止报A）、资源和原依赖闭包，所有必需原件SHA原样核对。
## 正式决定
**AUTHORIZE ONCE：仅d282-run、同一新副本、冻结 27fd927062874b47d7df9f5881b030693aa352c3 的m7tf/slice132.py，明确切片0,1,2,3,4,5，依序且各仅一次。** 继承真实停止132 U2240/A2227/v4610，不重算参考；不改变机器物理、旧原件、旧停止标记、原候选和12/20秒守卫。旧 M7-T-E 批准永久STOPPED。禁止后204单元、第9组、扩窗、重复失败切片、删marker、并发写、替换M5、CI/部署。执行前确认最新分支仍含本授权且无撤销/冲突，确认唯一执行者。任一异常/超时/非预期水位/观测/摘要/超限，保全停止，禁止重试。即使新主机能运行180秒，冻结候选原12秒启动、20秒内部结束限制仍有效，外部每次实际墙钟也须小于20秒，超限保存并停止；外部同步调用时限至少120秒，不得以杀进程模拟20秒门。不得在原停止场写入。

|切片|操作|结束(U,A,v)|
|---|---|---|
|0|补交已存在observe2240|2240,2227,4611|
|1|advance/confirmUnit/observe 2241|2241,2227,4613|
|2|advance/confirmUnit/observe 2242|2242,2227,4615|
|3|advance/confirmUnit/observe 2243|2243,2227,4617|
|4|advance/confirmUnit/observe 2244|2244,2227,4619|
|5|packSegment/confirmArchive/reclaim 完整拍|2244,2244,4620|

唯一批准参数见 authorization_parameters.json。它刻意不含自引用提交a_authorization_commit。执行者读取本授权实际提交（首次新增本文件的提交），确认其parent=cd953fbae157170c2617b89c8e19a6ce57b96f97，文件及参数与该提交完全一致；从固定提交读取参数，添加a_authorization_commit=该40hex提交，生成一次approval.json，记录其SHA256。此为可信操作者传输，不是签名；禁止自行改变参数或签批D/A，禁止从旧批准生成。stopped_d_commit与d_review_commit指同一正式D补审，覆盖停止场及候选。
## 执行入口（在已验收的d282-run上）
复用外部前检实际依赖根ROOT、已精确恢复2359文件的只读来源SOURCE及原证据EVIDENCE，均为绝对路径，身份由verify_candidate/source_check校验；勿猜路径。使用Git现有m7tf目录F，先核冻结文件摘要与原依赖CORE清单、已审M5和closed2227，原证据目录SHA256SUMS与RAW_SHA256SUMS逐项核，按现有verify_candidate.py复算（如已在该宿主同一未变来源实际复算可复用）。新WORK与LOGDIR均不得在SOURCE/EVIDENCE内，WORK必须不存在，LOGDIR独立且全新。使用python3 -B，不用-O。执行每一段的命令（逐段单独调用，不自动循环；k从0按序到5）：
```sh
/usr/bin/time -v -o "$LOGDIR/slice-$k.time" python3 -B "$F/slice132.py" run "$ROOT" "$SOURCE" "$EVIDENCE" "$WORK" "$LOGDIR/approval.json" "$k" > "$LOGDIR/slice-$k.stdout" 2> "$LOGDIR/slice-$k.stderr"
```
每次记录真实exit、外部墙钟与RSS，检查stdout及TF_CUT-k.json原件、表水位、必需观察、原件和下一切点；仅在退出0、实际外部墙钟<20秒、无新TF_IN_PROGRESS/TF_FAILURE、原边界及预期token完全一致时才允许下一段。保留继承的TAIL_IN_PROGRESS等旧marker，不清理。第0段不新增物理，第1..4段各1单元且与已有plain参考逐字节同，第5段零advance、只完整拍归档；总4新增单元/10权威事务、0新参考、0冲突、旧8组保持，终点U=A2244/v4620。任一段失败立即归档实际终点及全部已发生事务/原件、时间和错误，不声称成功；不启动后续段。
## 交付和结束
执行者在本任务下新建live132_sliced（仅本次新增程序/结果/原件及必要依赖引用），保留实际批准、六段逐次退出/时间/RSS、TF_ORIGIN/TF_CUT/操作日志、每个实际新增unit/obs、数据库、完整拍归档段、库存、原状态检查、停止条件；以原文件名SHA256及单文件无损gzip入Git，旧原件按SHA引用、不重复上传ZIP。输出实际水位、4个字节对照、旧行/旧组/原marker保持和必要观察认证结果，记录本次所用依赖版本、资源；完整离线可复算包如需分卷≤100MB。失败也同样封存，不用报告替代原件。提交后回读，返回commit与路径；D独立后审，A另行裁决后204和第9组，禁止自升级。M5仍唯一正式权威；9a有界、9b/10、I1/I2未过，冻结物理。D09交付2收口后按详细设计进入I-06/07与I-08，非自然科学新证据。
