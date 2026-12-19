# D09 I-08 送审说明

固定协议 a8f751814222c0f7653972dd6f0e47e517d3f8a0。仓库根执行 python engineering/d09/test_i08.py ./fresh-i08 （全新路径，Python 3.12、Node 24）。按下列命令单步验证，epoch为外部提供的演示标识。每次命令单进程独占，Node仅作私有工作进程。

```sh
python engineering/d09/i08.py ./fresh-one d3-sham DemoEpoch1 configure
python engineering/d09/i08.py ./fresh-one d3-sham DemoEpoch1 advance 1
python engineering/d09/i08.py ./fresh-one d3-sham DemoEpoch1 confirmUnit 1
python engineering/d09/i08.py ./fresh-one d3-sham DemoEpoch1 observe 1
python engineering/d09/i08.py ./fresh-one d3-sham DemoEpoch1 recover
```

依次推进到7，packSegment、confirmArchive、reclaim均传末序号，receipt传原序号。finish仅确认预算结束且已全部归档，不等于物理EOF。configure拒绝非登记合成根。原件来自交付3，运行只用固定根与身份，比较器在末端使用原结果。真实原件及观察与交付3逐字节一致，故按result.json各序号引用。每臂仅一个权威数据库，最终保留注入冲突后的状态。冲突副本为该臂观察1原字节加一个ASCII空格。测试钩子不在CLI开放。

版本化接入交付2事务实现，隔离加载绑定本次根、策略和访问核验器。增加issued表固定发布时两份原件摘要。交付3的固定观察器只载入观察库部分，旧单独确认库及夹具驱动不加载。每次恢复从原ADMIT重建，原open复算未确认尾，Q+检查全前缀。原件只在核验后发布。写入中途异常遗留inflight则保全停机，未实现该目录的自动处置。新单元提交与观察登记分开，每次返回重判全前缀。每一op/index唯一，重试返回原回执及当前状态。仅受信独占本地目录，数据库和writer同卷，不提供跨设备认证或防回退。资源测试为模拟statvfs拒绝，首次测试未写单元但返回普通状态，改为显式拒绝后全量复验。没有断电、自然实验或正式部署授权。

D请针对实际提交复核。重点核对重试与水位、观察原件缺失或异摘要、全前缀、原引擎非干扰、工程域边界。复算限制在协议两条合成臂。I1/I2不预判。
