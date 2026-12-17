# A｜I-07 实际材料形成后的微动作消费核验
2026-12-17，输入 3dd72c90a934365ea5d42431b1ebfcac9468ac94，Draft PR #1，分支 engineering/e1-e2-u1-matrix-contract。继承外部执行者 I06 [语义认证](../D09_I06_ORIGIN144/semantic/RESULT.md)，不代D签批。该提交24件，执行者实测2448原单元、856718微步骤、9156592访问、7089119派生记录、28325 I06绑定、27拒绝4正控、562文件保持；显式OPEN保留，不把逻辑记录数量冒充因果证书。D对2448终点和I06/I07完整后审尚未提交。
A使用既有Bridge专用文件传输请求0ac6cb97a0c2a203b5f0a04bba643be44924b407，run50063128779，artifact17120823296，实际下载ZIP4436583B、SHA256 30e3bca6a18a0754c3c922acca82fdb7ab6519f29c6cb4e60226c1b4ec6ccd2d、CRC通过。复用前一轮已验证的原M5 ZIP与原g8。A实际构造consume.py（SHA256 66be92ac409be5a2c0cd6923c3c49c5db39d9c4f586572ddf57590e8e2cb6d6d），直接消费4份新语义原件，固定其SHA；2448认证行/覆盖行逐一核对，所有2448原unit与原sidecar实际读出、原字节摘要与认证身份、前后链核对；9关键单元158776记录按原分段bytes/SHA核验，145 ALLOC/FETCH行与真实事件序列核对。从两个GATE_COMMIT绑定实际put步骤，按原sidecar的step数组序号和access数组序号逐端口跟踪槽0 epoch1 两格变化，逐单元与规范后像逐格相等。不是重新执行checker的全微动作语义，也未重建2515整机场；完整因果流及跨原件去重仍待。两次实际输出4861B逐字节一致，耗时7.97/7.15秒、RSS188700/188764KiB；四份输入各单字节篡改均实际拒绝。结果SHA256 5bd533e32c727a99c821497aa74d6b7a11877da5ff0320075ceda71fc1831906。
## 新事实与纠正
原production.py的observed_material_reads只计独立FETCH/READ/LOAD/GATE_READ类型，不覆盖INPUT_COMMIT.old_read或包含该格的块读取。不能从其零计数推断实际微动作未读。实际：
- 单元538程序49格由0变1，真实put步3929，后续1082/1728/2102/2425各在步3903有一次64位ld包含此格；2102步3926同值put，值1到2448仍在，最新写入身份改变而最后改变身份不变。已有关键记录1082和2102读取无I06独立材料记录（NO_I06_MATERIAL_READ_RECORD）；2102同值写回同样显式旗标。不能把整块保留/搬运当作该格被用于新机制生成。
- 单元2102内容33格由0变1，真实put步3924；2113步120精确ld(2765,2)=1，与原INPUT_COMMIT的old_read绑定，随后步1357 put(2765,2)=0。此为实际读取并覆盖的明确原件，不是无读取的简单覆盖。不能仅从读取证明该格改变了后继生产或功能。
- 144拍原事件仍1 ALLOC/144 FETCH（1 advance、143 refuse）/144 INPUT/144 GATE，无WRITE/SEAL；完整自然生产0，功能认证OPEN、严格扩张已证0、递归OPEN。不存在将本历史内缺少生产冒充无限自然失败的充分反证。旧统计文件不改，以上新细粒度事实限制其解释。
程序限定当前固定两格、同一epoch、2448历史；跟踪的是最后改变的值寿命，不将同值写回视为最新写身份保持，不把显式端口访问等同全消费者/因果依赖；尚未做角色匹配反事实、T3-R通用实现及ArmSpec完整验收。原5类OPEN计数从2448覆盖行实核，与执行者摘要同：862来源投影差异、639未绑定材料读、274未绑定材料写且同值写回、5040 pre-loop未跟踪（旗标可重叠）。I06尚未完整，不能省略证据或用净差分补造读者。
## 复算
在仓库根，使用原M5 ZIP与新提交的原文件：
    python3 -B artifacts/D09_I07_ORIGIN144/consume.py /actual/ASM_M5_ORIGIN128_complete_CORE.zip artifacts/D09_M7_TAIL_ADMISSION_PREREG/m7tg_2448 artifacts/D09_I06_ORIGIN144/semantic > /tmp/i07_consumed.json
    cmp /tmp/i07_consumed.json artifacts/D09_I07_ORIGIN144/consumption_result.json
结果由固定原件复现，不重复提交原历史；无新advance/事务/参考。M5保持唯一正式权威。下一步具体[外部补证授权](SEMANTIC_RECONCILIATION_AUTHORIZATION.md)与D独立终点/观察/科学验收后审并行。I-07必须使用实际完整证据，缺覆盖OPEN，不允许把原事件投影当作全微动作依赖。