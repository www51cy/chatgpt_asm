# A · M2-T 完整发布尾接续隔离候选实测（待D）

输入 b15565a44f49fc95b8d3b0a82f6a92043c94387d，按[预注册](PROTOCOL.md)执行。A显式调整上一轮执行次序：仅允许独立候选同域试验先行，不豁免D独立审查、不替换原M2、不启动M3。原13项M2清单通过，实际使用的resident、worker、controller、authority、word journal、publication六源码Blob与固定远端一致。Python 3.13.5 / Node 22.16.0。原M1三槽四拍的首个合成unit，不是自然运行。

## 构造与实际结果

新增 TailResident（独立模块，原Resident不改）。仅recover可启动认证接续；检查权威锁/水位、根、完整真实历史、issued序列、已确认观察、唯一暂存的unit/压缩观察与spool/obs字节、资源守卫；调用原resident worker重开全链及Q+，认证未确认尾，再以原authenticate重放实际观察访问；仅认证成功且权威不变才在原独占目录原子rename暂存至保留目录并fsync父目录。保留原件，不自动删除；随后的confirmUnit/observe仍由原权威事务执行。

同一原M1 unit1三次实际SIGKILL：issued后、观察后、spool后。两种部分发布仍拒绝恢复，完整发布臂recover由原PRESERVED_STAGE变为PENDING_CONFIRM，暂存两份原件移动前后SHA相同，权威不提前变化。原journal对未确认尾进行1次确定性认证重演，重复recover无新增重演；不再次advance或发布。单元确认及观察确认完整回执分别与M1对应事务相等，重试不增加revision；最终(U,A,v)=(1,0,2)，再关闭/打开返回READY且回执不变。9项缺件、篡改、额外暂存/spool、issued观察不匹配及保留目录冲突的副本负例全部拒绝、暂存与权威不变，未启动认证worker。直接advance/confirm在原暂存未认证时拒绝。

[实际结果](result.json)记录真实切点、拒绝、保留原件SHA、原回执SHA、水位及复开结果。故障临时副本清理，未保留各数据库及暂存的独立原始副本；相同原机/观察按固定M1引用。3个同一首单元显式advance及完整尾一次认证重演；零自然拍。未实际执行READY后的下一单元，未测试非空确认前缀或rename/fsync间的第二次中断、锁定/水位冲突新增组合、真实掉电、外部设备或长程性能。历史读取和有界存储未解决。安全性论证限定于现有独占可信本地目录及原摘要/权威协议，非一般证明。

## A裁决

保留M1、M2与M2-T隔离候选。完整尾接续取得首单元有限工程阳性；原M2不改。D仍须独立复算原M2与补验、审查M2-T增量及非空历史/异常边界；不以经理测试替代D签批，不宣布I1/I2通过或正式替换。下一步D集中审查此构造和原M2，不再重复无新变量的经理补验。按D结论再裁决完整系统长历史认证与有界存储；9a有界、9b/10未通过，冻结物理、CI/部署/自然演化暂停。

复算（仓库根，Linux独占新临时目录，Python非-O）：

```sh
sha256sum -c artifacts/D09_M2/tail_candidate/SHA256SUMS
python -B artifacts/D09_M2/tail_candidate/check.py | cmp - artifacts/D09_M2/tail_candidate/result.json
```
