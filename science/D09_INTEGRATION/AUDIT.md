# D｜D09 交付4独立工程复审

**限定 PASS。** 按[协议](../../artifacts/D09_DELIVERY4/PROTOCOL.md)接受 I-08 的本地独占合成装配与故障回归。GitHub engineering/e1-e2-u1-matrix-contract 开工 HEAD 及受审提交 a35e1d93ba3bff598480004eee5df6d875c67663。环境接续后核对 HEAD dac6c2d96e3ad254ea742e3261cdd94a7fc2c6a6、[经理回读](../../artifacts/D09_DELIVERY4/READBACK.md)和 HANDOFF，审查对象不变。无设计重开、部署、自然运行、科学升阶或 CI 授权。

## 实测

在 Python 3.12.16、Node 24.24.0 下从仓库根使用新的临时目录。核对[统一入口](../../engineering/d09/i08.py)、[隔离执行](../../engineering/d09/i08_worker.js)、权威事务及观察端口。先前同域复验遇环境中断，首臂已返回，次臂进度无完整证据，不与后续拼接。以下仅取重启后完整复验。[独立程序](audit_i08.py)另在每臂全新目录重复第1单元，开发与最终复验各一次。

```sh
d=$(mktemp -d)
PYTHONDONTWRITEBYTECODE=1 python -B engineering/d09/test_i08.py "$d/d4"
python -B science/D09_INTEGRATION/audit_i08.py "$d/d4" | cmp - science/D09_INTEGRATION/audit_i08.json
```

- d3-sham、d3-cf 各7单元。仅剔除秒数和峰值 RSS 后，[送审结果](../../artifacts/D09_DELIVERY4/result.json)全等。实测13.475及14.031秒，进程及子进程峰值50640及88180 KiB。14单元、14观察与交付3原字节相同，末态仅格80不同。两份新库与送审库解压字节相同，四段按1—4、5—7还原比对通过，另与 A 指定现场 test4b 的四个 gzip 逐字节相同，摘要见[独立结果](audit_i08.json)。
- 每臂63条日志，3次 SIGKILL 涵盖单元事务提交前后及观察提交后。未确认尾仅可确认，丢回复后可取原回执。提前回收、段截断、跳号、缺前缀观察及模拟资源不足均未推进。正常结束 U=A=7、版本16，预算结束不代表 EOF。冲突后版本17持续锁停。三项原设计反例回归一致。
- 独立通过公开 CLI 在预算尚余6个单元时检验锁停。改根被拒，残留 inflight 标记保全且无单元发布。隔离该测试标记后，首单元等于原件，截尾拒绝确认，复原可确认。缺观察时不能推进。原件确认后以同位置异摘要再次提交触发 CONFLICT。恢复原件、重启、读取两份成功旧回执均不能解除当前锁，版本保持3，无第2单元。两臂同结论。

## 边界

通过依据是可信独占目录与本地单库、固定根和词带、已确认链摘要及逐边界 Q+、未确认后缀复算。残留暂存的自动处置未实现，故障试验仅检验保全停止。真实断电、资源耗尽、独立设备防回退、全路径非干扰、自然生产及因果未验，I1/I2整体不升。9a有界，9b及10未过。交 A 统一提交及裁决。
