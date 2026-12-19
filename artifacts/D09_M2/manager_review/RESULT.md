# A · M2在途故障补验与发布恢复反证（非D签批）

输入 e9c0e56fb24746319a9e617f6c699c9d22258244，Draft PR #1。依据原M2协议及HANDOFF，使用原M1合成历史和原M2候选，不改物理、协调器、观察器或权威。离线原包SHA256 ea75b84981bd250b29c1ccb8b2dfd282c828d384add107a48c2cfe537a88c03d，590/590成员清单、M2 13/13清单通过，M2两臂现存原件用verify.py重新核验通过，14项M2文件本地Git Blob与固定远端一致。原95.576→13.394秒为已继承M2实测，本轮不重复计时或外推。

## 新实测

- check.py实际运行第一拍17个单位，原unit/实际观察17/17字节相同，首次确认及归档回收保持。以真实确认前快照为副本，在confirmUnit(1)、observe(1)、confirmArchive(17)各自SQL提交前后通过原cut接口注入SIGKILL，6/6达到真实信号退出，提交前水位不变、提交后水位完整推进，重开并重试两次的原完整回执均与M1权威请求表对应回执相同，无额外revision。见transactions.json。
- 另1个单位实际计算后、尚未发放之前杀死工作进程并注入控制端IO异常，权威(0,0,0)，issued/spool/obs均空，保留inflight；重启PRESERVED_STAGE且拒绝advance。不是完整发布原件的恢复试验。
- publication.py实际在M1单位1的issued插入后、观察put成功后、spool put成功后三个不同断点SIGKILL协调器，每臂同根同单元、零自然计算。3/3暂存unit及解压观察与原M1字节一致；已发布部分也与原件一致，权威水位(0,0,0)，重开均为PRESERVED_STAGE，advance和confirmUnit均拒绝。见publication.json。最后一臂issued/观察/spool全部已经持久发布且身份相同，但仍无法通过公开恢复/确认入口继续。

## A裁决

安全拒绝义务在已测断点成立；六个原子确认断点的恢复及幂等回执成立。新增可用性反证是完整已发布尾仍被残留inflight一律阻断。此为已知保守停机策略的具体实测边界，不是错误推进或物理差异。不得自动删除任意暂存，不得重新计算已经发布的unit，不把安全锁停冒充可恢复。下一项只在D独立复审后裁决：完整发布尾的认证接续，证明issued/观察/spool/权威身份、完整前缀、单在途、Q+及必需观察保持，原子确认后可恢复；部分发布及不一致继续锁停，保留原件。既有M2常驻候选及M1保留，D独立签批未到，不正式替换、不进入M3扩大窗口、不批准自然运行、部署或CI。长历史认证和有界存储尚未实现。I1/I2未过；科学9a有界、9b/10未过。

复算（仓库根，非-O Python；Linux独占临时目录；同M2固定物理）：

```sh
sha256sum -c artifacts/D09_M2/manager_review/SHA256SUMS
python -B artifacts/D09_M2/manager_review/check.py
python -B artifacts/D09_M2/manager_review/publication.py
```

Python 3.13.5、Node 22.16.0。check.py的fork给出多线程进程的DeprecationWarning，本次正常退出；publication.py使用独立子进程。新显式advance仅17+1+3个固定合成单元（含同一unit重复故障臂），另有恢复未确认尾重演；未测全故障空间、真实掉电或独立设备。故障副本为临时目录，运行结束已清理，新增原始证据为程序实际输出的两个JSON（含切点、水位、回执摘要、暂存/发布身份与拒绝状态），原相同机器/观察字节引用固定M1，未保留各副本SQLite/临时目录逐字节快照。经理补验不是独立D审查。
