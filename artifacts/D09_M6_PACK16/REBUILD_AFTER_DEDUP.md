# M6 去重后复算入口（A，非D）
输入 ef9066f26869896e92b0ffa04cd7838200ba755e。保留清理提交；不恢复重复ZIP、派生组和源码副本。实际用本地已核验的M4前缀及M5解压增量新建独立run，逐项对照M5 CORE的run/清单4614/4614；新输出目录调用现有engineering/d09/m6/pack16.py的create，不使用旧组为构造输入。重建8组/2432对象，catalog pin及8个组SHA与既有可信catalog一致；第8组16字节前导之后的33300B索引等于m6c/last-index.json；第1组前16318464B哈希等于m6b/timeout_inventory.json的中断残留承诺。重建run前后4614文件SHA保持，DB SHA不变，零机器推进/权威写入。结果见[JSON](REBUILD_AFTER_DEDUP.json)。
## 远端继承关系
- M4原始前缀：artifacts/D09_M4_ORIGIN64/run64/final，Git树bb0378cc9dff80f20d0e8a9459b29470e1df8dd8。
- M5原始增量：artifacts/D09_M5_ORIGIN128/run128，Git树c0d40b1db90fa28bcfc095351c1ceb136e71967a。
- 两树与M5已独立D审查所用原件一致。此次为缓存复用与最新远端树身份核对，不是从空环境重新下载全部原件。
- 在独立工作目录复制前缀内容为run，再将run128/run内容覆盖run；按M5两轮原始清单及M5 CORE PACKAGE_SHA256SUMS中run/项校验。旧源不得修改。随后使用仓库现有源码（PYTHONPATH=engineering/d09/m6）：
```python
from pathlib import Path
import pack16
pin, objects = pack16.create(Path("run").resolve(), Path("reproduced").resolve())
assert pin == "1cab21daf71e35327754aa2b181da1c9c22c267c4aaea8dd158e7788fac31905"
assert len(objects) == 2432
```
对照catalog.json八组SHA；用原始索引及残留清单核对派生证据。reproduced不得预先存在。M6各离线README/清单仍用于离线包，不等于Git目录清单；源码统一取engineering/d09/m6，实际日志取本目录及m6b/m6c/dynamic_identity，派生组按本入口重建。完整离线包维持原哈希，不新增重复卷。Bridge doctor PASS但旧任务仍PLAN/§230，未取得新会话全量恢复证明。M6 D签批仍缺，未授权动态新组运行，保留M5主工程基座。无新物理或科学增量；停止无新变量的经理补验。
