# A · UH-2原始开局长程运行器：D/用户门控、唯一claim与拒绝路径零原生预检

- 日期2026-12-27；继承 main `40ff2b8e61c8e7dadd0bd48dece5be3685cd6079`（并行 [原根分段归档裁决](A_UH2_ORIGIN200_SEGMENT_ARCHIVE_AND_RESOURCE_ADMISSION.md)、[打包分段预检](A_UH2_PACKED_SEGMENT_PREFLIGHT.md)）。S01不变；无其他代理，无任何原生机器转移/step/advance、预算或授权；冻结物理、原始根、原件、既有凭证不改。
- 裁决：**ZERO-NATIVE RUNNER/REFUSAL/CLAIM PREFLIGHT — D-ADMISSION AND USER-AUTHORIZATION SCHEMAS, EXACT BINDINGS, HOST/CAP/RESOURCE CHECKS AND DUAL ONE-SHOT CLAIM REFUSAL VERIFIED; EXECUTE ROUTE NOT RUN; NO NATIVE ADMISSION OR BUDGET AUTHORIZATION**。

## 一、本轮对象

[uh2_origin200_long_runner.py](../science/Q-GAP13-5_UH2_CONTINUOUS/uh2_origin200_long_runner.py)（SHA256 `10d06bae7f77fcd5a9244312c6d6e628a369c95e5e80a93ec1f02dfa3862937d`）是基于冻结合同和既有 `uh2_segment_archive.py` 布局的 D/用户门控运行器草案：
- 任何未带精确 D 回执+用户授权+host_identity+路径绑定的调用在导入/恢复/取得claim前拒绝；
- 授权有效时执行路径才循环 `uh2.step_uh2`（本机最多68488次）；每次调用前先持久化 `attempt{step,before,before_checkpoint,ABOUT_TO_CALL_NO_RETRY}`，原始 event/boundary 先写入不可变文件，再经 `check_unit` 校验并写 `verified`；每128步关闭段并镜像到远端根；
- 本地和远端各创建一次 `O_CREAT|O_EXCL` claim；任一 claim/根/结果已存在即拒绝、不重试；资源余量、caps和storage bound检查；异常/超限保留已写前缀并停止，不自动重跑。

预检程序：[verify_uh2_origin200_long_runner.py](../science/Q-GAP13-5_UH2_CONTINUOUS/verify_uh2_origin200_long_runner.py)（SHA256 `defb95b26d6aabb8819e09f0b6dd78acd7417a91096832ad674defc73e415d9e`）。
预检结果：[uh2_origin200_long_runner_preflight_result.json](../science/Q-GAP13-5_UH2_CONTINUOUS/uh2_origin200_long_runner_preflight_result.json)（SHA256 `1cb19affba05d5065899b5643c75a0451b0ac0c5e6b74c87c207bfead84e3723`）。双 `PYTHONHASHSEED` 17/314逐字节一致。

## 二、零原生预检结果

1. **静态预检**：`--preflight-only` 核验18项冻结锁、原根gzip/canonical SHA、tick0/cursor0、68488原词带无ABSENT、profile/预算/段拍数/caps/storage bound；内部guard记录原生调用0，正常返回JSON。
2. **拒绝路径**（均在临时目录，未写入仓库claim/结果）：
   - 无参数、未知mode、缺execute参数：非零退出，无机器调用；
   - 缺失D/user文件：拒绝；无归档/claim/结果创建；
   - 错误D/user schema：拒绝；无claim/归档创建；
   - 临时构造绑定到实际runner SHA/root/archive接口/预算/段拍/caps/storage的valid-shaped D+user只走 `--validate-authority-only` 返回 `valid=true`（不进入execute、不创建claim）；
   - host_identity不符、user中D-admission哈希不符、D中runner哈希不符：均拒绝。
3. **claim/cap helper**：同路径第二次 `O_CREAT|O_EXCL` 抛 `FileExistsError`；不同本地/远端路径首claim哈希一致；event cap 65536与attempt cap4096超限抛 `ValueError`。预检共11项负控全部通过，原生调用0，未生成仓库claim/结果。
4. **未执行**：没有对有效授权调用 `--execute-after-d-admission`；没有生成或运行长程runner，没有写真实claim，没有调用68488拍，没有产生任何新机器证据或自然历史。

## 三、D/用户绑定合同（草案）

D回执 schema `u1r-uh2-origin200-d-admission-v1`，decision `ADMIT_UH2_ORIGIN200_LONG_68488`，须精确绑定：
- runner SHA256、root SHA256、archive interface SHA256、budget=68488、segment_size=128；
- `reviewed_commit`与`d_audit_commit`各40位hex、非空`host_identity`；
- caps `{attempt:4096,event:65536,boundary:16384,verified:4096}`、storage_bound_bytes=9546563584、one_shot/no_retry为真。
用户授权 schema `u1r-uh2-origin200-user-authorization-v1`，authorized为真，须精确绑定runner/root、D文件SHA256、budget/host_identity、one_shot/no_retry，scope含UH2/68488。实际D/user文件当前均不存在；任何缺项/错哈希/host不符都在claim和native前拒绝。

## 四、严格边界与未完成项

- 运行器是**待独立D审查的工程草案**；预检只验证拒绝/绑定/claim helper/上限检查，未验证完整有效授权的执行回路、实际 `step_uh2` 68488拍成本/时长、每段写入/镜像/回读、异常中途退出后的真实前缀或资源监控表现。不得把预检当原生验收。
- 远端接口目前是两个不同路径+双claim+逐段复制镜像与最终audit；尚未接入实际远端主机/挂载/网络不变量；“本地claim成功而远claim失败”会保留本地已消费claim并拒绝，属于保守不重试但不是跨宿主分布式唯一性证明。
- 实际宿主身份、真实可用空间/配额、远端容量/回传时延、D回执和用户新一次性授权仍缺；旧一次性授权已消耗不重试、不得继承。
- 未证明完整生命周期、自主连接、旧新功能共同保持、递归积累或开放演化；S01/GAP13/U10/共同Φ仍 OPEN，9b/10未通过。

## 五、下一步

1. 独立D审查精确 runner SHA、预检程序和D/user合同（按[原准入草案](A_UH2_ORIGIN200_SEGMENT_ARCHIVE_AND_RESOURCE_ADMISSION.md)要求补齐实际有效授权执行路径/宿主/远端/异常回执审查）。
2. 用户在D给出有效准入后另行明确一次性68488拍预算与绑定提交授权；A不自行签发、不将草案当授权。
3. 在获得上述两项前保持零原生；不以继续增加工具或运行器草案替代授权/科学验收。

## 可复算命令

```sh
PYTHONHASHSEED=17 python -B science/Q-GAP13-5_UH2_CONTINUOUS/verify_uh2_origin200_long_runner.py
PYTHONHASHSEED=314 python -B science/Q-GAP13-5_UH2_CONTINUOUS/verify_uh2_origin200_long_runner.py
```
