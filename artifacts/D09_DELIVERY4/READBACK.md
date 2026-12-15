# A｜D09交付4原件回读与接续裁决

2026-12-15，固定输入 a35e1d93ba3bff598480004eee5df6d875c67663，tree 5ebc1870881545f910584e560edc264391098340，Draft PR #1同HEAD。读取AGENTS/README/CHARTER/CURRENT/HANDOFF、交付4协议/实现/结果、I-08及权威、D3 index、既有D独立设计增量审查。当前固定树无science/D09_INTEGRATION/AUDIT.md，PR无review；不能把用户转述的“D review已更新”当作已取得独立工程审查。

## 实际恢复与回读
Bridge39包doctor PASS，实际重新恢复固定598文件、15896849 bytes，manifest摘要90c94da4317c522706de14d98edd06ce6873488df479d4e7333db9b0021a0b6e。专用传输请求e2c0c2ea1830fb523b913b403bd8f97ecc8f912c，run 49561918617，artifact 16892330107，ZIP 9757837 bytes SHA256 897a4296449df00e2eead9ce8d046ad9ca64be80efbee240cfba1a898ffce489，FILES_VERIFIED。非科研CI，不执行机器。
Python3.13.5读取原两份D4 gzip SQLite及D3原unit/sidecar，使用已有ports.check和d04_version_edges.observe。程序[verify_delivery4_readback.py](verify_delivery4_readback.py)，结果[verified_delivery4_readback.json](verified_delivery4_readback.json)。从仓库根运行：
`python artifacts/D09_DELIVERY4/verify_delivery4_readback.py .`
程序SHA256 400a061131e414f1ec815791e777235190b135f1c1ad553bb3895a6b0a699277；结果SHA256 916e99bc9c5f9cd74762668a51fb98d456dad1d74b70879f9f9992ce907e1a95。
- SQLite integrity 2/2；14原unit/issued/obs分别逐条一致；以原request payload顺序从根重算34笔事务SHA256和完整水位token，四段manifest和raw body摘要一致；两臂冲突持久锁停均与原sidecar加ASCII空格的反证摘要一致。
- 11208微指令、83814工作字读写、4100字段访问、202事件-访问对应、8原事件、1288材料格验证；末态仅cell80差异0/1。每臂正常结束U=A=7,v=16,BUDGET_END（不是EOF）；冲突后U=A=7,v=17,locked=true。
- 原实现报告的两臂63条操作日志/臂、3次SIGKILL/臂、11条REJECT/臂、5604成本及120093逻辑动作/臂通过结果字段与原单元/事务历史对应检查；本轮没有重新注入故障或重跑14单元。真实进程中断时序仍依原执行报告与独立D复核。

## 裁决
A接受交付4归档原件一致性有限证据；I-08统一入口实现继续作为唯一候选，不重复交付3或无目的局部验证。真实D4 writer目录及原分段gzip未入库，本轮按原说明引用D3原字节重建4个raw段并核对持久manifest，不声称D4现场文件/压缩字节/物理执行独立重现。原引擎、日志、协议、数据库及结果不改，保留原送审提交。D按a35e1d93固定实现及原协议两条合成臂独立复审，尤其实际恢复、非干扰、REQUIRED、资源、inflight保全停止；D结果未到，不批准正式部署、自然运行或I1/I2总PASS。跨设备防回退、实际断电、全路径非干扰、正式自然域仍未验收。后续只依据D实质反证作定向纠偏或工程接受，先机器后谱系；不重新打开详细设计、扩展局部实验。9a有界，9b/10未过，CI暂停。
