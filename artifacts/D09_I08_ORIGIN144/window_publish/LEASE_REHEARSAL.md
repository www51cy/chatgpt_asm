# I08 外部CAS票据真实远端演练（限域）

预登记 6678cfe6139a06b3b6b243e409251b10465bbd0c。隔离分支 i08-window-lease-rehearsal-20261220 从真实 fixture 2177 PAUSED 发布 3e9acd56ceba42fb328c2e4e430ce1b05ac8c76e 建立。没有回滚科研主分支。原尝试登记 4be6bc6f；唯一模拟失场补票登记 9a0c2d99；同一可快进候选 9e48e235 用旧期望 HEAD 实际更新失败，fresh readback 仍为 9a0c2d99；改用正确期望 HEAD 实际成功，fresh readback 指向 9e48e235 且票据 blob 不变。工具拒绝返回通用 UNKNOWN，故同候选正负对照只证本次观察行为，不证明任意并发或服务安全。两次本地票据删除后从各确切远端 commit 重新下载，blob/SHA256 匹配；2/2 数学重建字节相同，12/12 本地负控拒绝。

原始数据及远端返回字段见 lease_evidence/。仓库根执行 python artifacts/D09_I08_ORIGIN144/window_publish/lease_evidence/verify.py。票据 2178..4352、模拟收费 2175，不是机器物理调用。远端提交和收据是真实的，基础设施失场分类是模拟的，不是自然数据。脚本仅校验 fixture 票据，外部 Git API 调用者负责验证实时提交与 blob；脚本不直接认证网络、不提供自然单写者锁、不证明实际旧进程退出。不得把演练票据当自然运行令牌。

零机器单元、不改冻结物理、自然 NOT_AUTHORIZED。待独立 D 审查 TAIL_BUDGET 与本次外部事务证据；真实运行前仍需确认宿主连续时间及 A 事前许可。M5 权威未变、9a 有界、9b/10 未过。
