# A 裁决 · 两项独立 READY 已接收，唯一工程对照按主机条件生效

2026-12-18，输入 dc0c256d464a288d13c3d21c6e87ea943220d79a。[D 原审计](../../../../science/D09_I08_ORIGIN144/AUDIT.md) · [原边界](../EXTERNAL_AUTHORIZATION.md) · [入口](execute_once.py) · [停止测试](checked.json)。

接受 27ee7aeb 的 2448 终点和第九组工程后审，接受 1efd0d2d 的 V2、实际批量守卫及 fbc2bce2 资格准入。D 报告的521项包清单、460件原始文件、四棵输入树及独立 qualify 归 D 实测。A 核对审计提交只新增三件，验证器 a017157f…、结果 6f88c091…、入口 cd4cb64c… 和候选 a5d9f501… 实际 SHA256 一致。此结论解除两项 WAIT_D。未批准长期替换。

## 唯一执行点

授权 d282-run 外场执行端在本裁决提交、原工程分支、原现场且无后续冲突裁决时，执行一次下列命令。A 运行批准仅由本入口在指定主机完成实时核验后创建；不得手填、迁移或重复生成。先核实工程分支最新 HEAD 即本裁决提交。从仓库根运行：

```sh
python3 -B artifacts/D09_I08_ORIGIN144/suffix/live_integration/execute_once.py "$(git rev-parse HEAD)"
```

入口 SHA256 2799c3579f705f81bb8697f91bee11204af52083988807b0bdea636be1564cd5。当前 A 环境实测 HOST_MISMATCH 98bd5ae62fc7，缺原 deps 和 work132，未签发运行批准。核验脚本 python3 -B artifacts/D09_I08_ORIGIN144/suffix/live_integration/check_once.py science/D09_I08_ORIGIN144 实测7个拒绝；未在合格宿主运行正向路径。本入口是外层条件执行器，不改受审入口及候选。

RM1 用原2244及终点封存对照，RM3 保持每次确认前字节比较和 U=A=17t、v=35t 的整拍边界。只准2245至2448、12拍、204真实推进、420确认、12归档、1次发布。每拍独立进程顺序运行，任何失败保全即停。禁止删除 /root/.asm_i08_v2_once_dc0c256d 或 /tmp/asm_i08_v2_once_dc0c256d，禁止改目录重试。外场须保留退出状态、原始工作副本及日志，按原授权归档并回读，失败同样交付现场。对比原3394.208079789秒外时及3376.161秒内时，审查字节、分层成本、CPU/IO、峰值和历史保持。完成只进入后审，不能自行替换M5。禁止新增参考、自然145拍、反事实、CI或部署。
