# A I-08 真实增量确认链及整机协调成本裁决
2026-12-17，输入 be86649817eef4162eb9814ea3ef3afa0f3329e3；Draft PR #1；分支 engineering/e1-e2-u1-matrix-contract。继承实际2244起点（eb8ef9dd）、2448终点（27ee7aeb）、原九组归档读取候选。未见I06跨层补证新提交或2448 D终点后审；不重复派发既有任务、不扩大两个GATE材料格反事实。
## 本轮实际实现与计算
从已验收的Bridge原392成员快照提取真实2244 DB gzip，解压SHA 81aa9e4ecf69121fc76828f884d5ee9b41fbc0ab5f8d9ec504526c75c70356e0；使用现有真实2448原件目录、固定原RAW清单SHA 2771cd312279fabb8b6e108567a105aa9dc9ae8d500f59d9211b548e131f754a、终库SHA b0570b4d68f911ec46cf58b32500d915a753278cf1cef3576a76dd7a17be5b69、原g8包SHA 6499246edbf92071fc93aa65c6b5a11544efbb12f47080e4cb87766afb813771。两库以SQLite只读immutable打开实际完整性检查。两runs同一key，7张只追加表共11488旧行全部精确保持，冲突0；runs水位2244/2244/4620→2448/2448/5040。既有原件以只读方式消费，程序只在独立临时目录写DB副本，不调用原引擎或提交事务。
[verify_suffix.py](verify_suffix.py) 实际按原authority.confirm的 H(J([op,rid,expected,payload])) 重新构造每次请求摘要，不只读取终点计数。每拍17个实际unit及obs/issued双绑定、段清单和原段字节，原始前态/后态、原unit链、归档链、精确receipt、操作日志和实际cut全部交叉核验。12个拍边界、204 unit、204 obs、12 archive、420个真实历史请求逐条核验通过；650操作日志全覆盖（648个推进/确认/归档/回收动作加finish/publish），真实第9组承诺匹配。按原2244 token锚定，逐拍形成链式有限证书，共228个包内后缀对象、21487060B，终证书 d93c397ce814465c44a0604c3edd988d6a5434dfa7fedfe24c956473e49c50be。证书是派生校验链，不是新信任根/数字签名；先决条件仍是已可信旧边界和原件真实性。
实际两次复算：使用原Bridge ZIP及从其提取的同一原DB gzip两种输入入口，均1.44秒，峰值RSS分别169516/169280KiB，退出0；完整14330B结果字节同，原SHA 0bc7842a49706807120ea81f55a86d8d6e07a540ae7a87b3c64e1092a919e9f9。5项实际负例（旧行篡改、请求缺失、旧token、错payload、重复收据）在分离数据中拒绝。初版错误关闭SQLite上下文、将publish日志误当有i字段，实际失败后按原格式修正并完整复算；未改变原件。零新增advance、权威事务、参考。程序SHA 299440c696ff635aff707ec2b3a13743c216d8826d0dcba986200554769ce99a。
## 原运行真实成本（原12个tick原件而非新运行）
内部记录墙钟3376.1611255917232s，204次原advance worker wall总6.042256773s，全部worker调用wall总25.956749333s，full_auth记录93.968725583s；后两类可能嵌套，不能相加为独立耗时。其余时间未细分，不能断言瓶颈来自某一操作或据此推出长程耗时。上一轮整拍批量读取3.2—3.4s并无显著总耗时改善；不再单独减少文件检查次数。应在真实协调器中分离inspect/guard/DB查询、确认、源库存验证、归档/回收、参考、独立冷恢复的实际成本后，构造保留原语义的增量接续。此验证器仍实际读取两份完整DB并校验整个g8包，另与松散原件核对；不能作为实时O(1)证明、热恢复信任根或替代M3 guard。未复跑微动作语义、未完成并发/断电/独立持久域、长程成本或I1/I2验收。D后审仍待。科学9a有界、9b/10未过；M5保持唯一正式权威。
## 复算
在固定仓库根（新建输出路径，勿覆盖原文件）：
    python3 -B artifacts/D09_I08_ORIGIN144/suffix/verify_suffix.py artifacts/D09_M7_TAIL_ADMISSION_PREREG/live132_tf2/delta/integrated/authority/ledger.db.gz artifacts/D09_M7_TAIL_ADMISSION_PREREG/m7tg_2448 > /tmp/new_suffix.json
    gzip -dc artifacts/D09_I08_ORIGIN144/suffix/result.json.gz > /tmp/original_suffix.json
    cmp /tmp/new_suffix.json /tmp/original_suffix.json
本轮完整派生结果以单文件gzip入Git，RAW_SHA256SUMS列原文件身份；旧原件直接引用，不重复上传。D独立复算及I08候选审查以精确提交为准。
## 下一步
签发 [外部明确授权](EXTERNAL_AUTHORIZATION.md)，同一稳定宿主可先完成既有I06补证，再转本项，不要求调度两台；若已有另一台稳定科研主机，可并行本项零推进部分。A允许针对真实协调器的分层计时、同一原历史增量接续构造、真实非干扰与失败回归；仅在D独立后审和冻结候选明确READY及全部条件满足后允许一次独立工程对照复算（原2244→2448，204单元，不是新增自然历史）。禁止145拍及任何新反事实或改变物理/原始词带/旧权威。不得把A有限离线证书当作D批准或直接跳过冷恢复。