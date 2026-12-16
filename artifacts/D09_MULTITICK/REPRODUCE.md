# M1 三槽四拍复算

固定协议 f3ba77b9285a0cbb1acee6b8bf90fbdfb2465c07，受信Linux独占工作目录，Node 24及Python 3.12标准库，禁用Python -O。版本化实现位于engineering/d09/multi，保留交付4旧模块和校验清单。端口核验限M1已声明类型，未知事件拒绝。合成根由fixture.js生成并与root.json的摘要匹配。原ADMIT起点、每条JSON中的完整StatePacket及全词带生成式共同保存恢复所需信息。每拍17单元，首末为ADMIT和FINISH，中间5阶段各遍历3槽。

在仓库根只读核验已提交原件，不执行引擎。

```sh
sha256sum -c artifacts/D09_MULTITICK/SHA256SUMS
python engineering/d09/multi/evidence.py artifacts/D09_MULTITICK
```

按协议在全新目录复算。

```sh
node engineering/d09/multi/fixture.js ./m1-run
python engineering/d09/multi/run.py ./m1-run
mkdir ./m1-export
python engineering/d09/multi/evidence.py ./m1-export ./m1-run
python engineering/d09/multi/evidence.py ./m1-export
```

时间、内存受宿主和进程状态影响。对照在同一Node进程内连续调用原journal，观察路径按单元隔离，两个计时均包含advance、原文件读取与Q+检查，排除历史重建及sidecar压缩。两种进程热身与缓存条件不同，差额不能单独归因于观察。控制器计时包括所有运行阶段、启动与重复全前缀校验、提交、观察、回收、失败注入、原件比对。共用旧权威的序号上限，M1仅授权固定68个单元。没有自然根、任意输入、自由预算或在线修改接口。

按拍归档的四个数字命名文件为原gzip段，ledger.db.gz为终态SQLite，archives.m内存原manifest。obs文件每条为原始观察字节追加LF，按实际序号切分。raw/SHA256SUMS核解压内容，外层清单核Git存储字节。events.csv保存完整原事件，links.csv以原事件ordinal与子项对应实际微步和访问序号。ALLOC和AGE按发布首字中的epoch与状态绑定，WRITE按暂存目标和实际后态绑定。matrix.csv按起点及每个FINISH保存(slot,epoch)下的92格，区分未驻留、空缺与三值。首尾epoch不同不能按同一驻留相减。measured.json含原调用次序及分项计时，result.json为派生结果。
