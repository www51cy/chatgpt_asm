# A · UH-2长程运行器v2：中途失败回执与只创建结果修复（零原生）

- 日期2026-12-27；继承 main `102f4be6569a0a386d37e81ba65b75535e95e457`。S01不变；无其他代理，无新原生转移/step/预算或授权；冻结原件、根、物理不改。
- 裁决：**ZERO-NATIVE RUNNER HARDENING LIMITED ENGINEERING FIX — MID-RUN DISK/CAP/AUDIT FAILURES NOW WRITE CREATE-ONLY FAILURE RECEIPT AND STOP; QUARANTINE/NO-NATIVE PREFLIGHT REPEATED; STILL NOT EXECUTED OR ADMITTED**。

## 一、修复内容

旧提交 `102f4be6` 的 runner 草案存在工程边界缺陷：
- 循环内磁盘余量/校验/storage bound/audit失败使用 `refusal()`→`SystemExit`，会绕过 except 中失败回执，只留下 claim/前缀而无可读失败结果；
- 最终结果使用普通 `write_bytes`，不具备只创建（不覆盖）语义；
- 超限隔离路径把带 `.partial` 的名字再交给会创建内部临时文件的 `persist`，且超过内部CAP时可能写出空占位。

本轮修改 [uh2_origin200_long_runner.py](../science/Q-GAP13-5_UH2_CONTINUOUS/uh2_origin200_long_runner.py)：
- 循环内资源/校验/存储/远端audit失败改为 `RuntimeError`，由统一异常路径生成**只创建**失败回执并停止；claims/原始前缀保留且不重试。
- 最终结果与失败回执统一通过 `O_CREAT|O_EXCL` + fsync 创建，不覆盖既有文件。
- 超限event/boundary仅在不超过既有archive内部CAP时写入隔离文件，使用正常隔离文件名；不写空占位、不丢弃内存外其他信息、不自动继续。
- 原文root/物理/原件、旧提交证据与旧预检结果不覆盖；旧结果保留为 `uh2_origin200_long_runner_preflight_result.json`，v2写新文件 `uh2_origin200_long_runner_v2_preflight_result.json`。

## 二、v2预检结果

- runner SHA256：`93ecd16e1cbc68283c4799806f71e132ae4763f867e3e88ab35f343189a6ce5d`
- 预检程序：[verify_uh2_origin200_long_runner.py](../science/Q-GAP13-5_UH2_CONTINUOUS/verify_uh2_origin200_long_runner.py)，SHA256 `bfe8313cdf2bb0921caa207c44f56fe6f6762db5b08c7e0fd68089696913b7fb`
- v2结果：[uh2_origin200_long_runner_v2_preflight_result.json](../science/Q-GAP13-5_UH2_CONTINUOUS/uh2_origin200_long_runner_v2_preflight_result.json)，SHA256 `815dc48f90494cdcdb2bf4d34313355e59c4ec04529b9dbf0a44c00b2ac8adba`
- 静态 `--preflight-only`：18冻结锁、原根gzip/规范SHA、原始68488无ABSENT词带、caps/storage/预算/段拍均核验，内部原生调用0。
- 11项零原生负控通过（无参数/未知mode/缺执行参数；缺D/user、错schema、host不符、user-Dhash不符、D-runner哈希不符；同路径第二claim `FileExistsError`；event/attempt超caps `ValueError`），临时valid-shaped D+user只走 `--validate-authority-only` 返回valid=true，不进入execute、不建claim，未产生仓库claim/结果。
- 双 `PYTHONHASHSEED` 17/314结果逐字节一致；无原生机器转移。

## 三、边界与下一步

- 修复是宿主侧工程硬化，机器能力增量0；没有执行有效授权路径，未写真实claim/结果，未调用 `step_uh2`，未生成新机器证据。
- 有效授权完整执行回路、68488拍时长/成本、实际远端主机/挂载/网络与跨宿主唯一claim仍未验证；D回执和用户新一次性68488授权均空。
- 旧授权已消耗不重试；无新预算/准入。仍不能声称自主合法连接、真实完整出生、旧新贡献共同保持、递归积累或开放演化；S01/GAP13/U10/共同Φ OPEN，9b/10未过。
- 独立D应审查 v2 精确 runner SHA、修复差异、v2预检及有效授权执行路径/真实宿主与远端接口；D准入+用户新授权前保持零原生阻塞，不以继续外围工具替代授权和真实科学验收。

## 可复算命令

```sh
PYTHONHASHSEED=17 python -B science/Q-GAP13-5_UH2_CONTINUOUS/verify_uh2_origin200_long_runner.py
PYTHONHASHSEED=314 python -B science/Q-GAP13-5_UH2_CONTINUOUS/verify_uh2_origin200_long_runner.py
```
