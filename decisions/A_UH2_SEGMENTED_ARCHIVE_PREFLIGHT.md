# A · UH-2分段归档与一次性事务零原生预检

- 日期2026-12-27；继承远端 main `aa6a7031cc85a04267790079acb964a5b152eec8`（[生命周期观察与归档预检](A_UH2_LIFECYCLE_OBSERVATION_AND_ARCHIVE_PREFLIGHT.md)）。S01不变；无其他代理，无新原生转移/step/fetch/预算或授权；冻结物理、既有原件、根与已消耗凭证不改。
- 裁决：**HOST-SIDE ZERO-NATIVE PREFLIGHT LIMITED POSITIVE — SEGMENTED GZIP ARCHIVE, CHECKPOINT CHAIN RESTORE, RESUME, ONE-SHOT CLAIM AND TAMPER/GAP NEGATIVES VERIFIED ON EXISTING REAL JCC1b EVENTS / NOT A FULL-RUN ARCHIVE, NOT A STORAGE/THROUGHPUT BUDGET OR NATIVE ADMISSION**。

## 一、本轮问题与输入

上一轮[生命周期观察预检](A_UH2_LIFECYCLE_OBSERVATION_AND_ARCHIVE_PREFLIGHT.md)确认：
- 21已有真实事件可只读复验，但无真实完整出生覆盖；
- 原根全词带规范长度361103字节，68488拍每拍事件与检查点未压缩重复词带的下界约49.46 GB；
- 尚缺分段持久化、压缩/恢复、一次性事务负控和真实资源准入。

本轮只在宿主侧对**既有真实归档**建立可复跑的零原生分段归档预检，不清空既有原件、不生成任何新机器拍。

程序：[uh2_segmented_archive_preflight.py](../science/Q-GAP13-5_UH2_CONTINUOUS/uh2_segmented_archive_preflight.py)，SHA256 `61be69cd906913dadab099cc92b0cf1ec0bdbd36c0e706f5f3818089741d8c79`。
结果：[uh2_segmented_archive_preflight_result.json](../science/Q-GAP13-5_UH2_CONTINUOUS/uh2_segmented_archive_preflight_result.json)，SHA256 `c14cd64cecad598ac4e9b65fcf76f52f3be5eaa2455345a040583151291b91d4`。双 `PYTHONHASHSEED` 17/314逐字节一致。

## 二、实际文件与恢复验证

- 输入：JCC1b真实归档10个event、11个boundary检查点（已核对冻结依赖/SHA）与零拍原根 `uh2_origin200_root.json.gz`；不运行 `step/advance/prepare`，全程监控原生调用0。
- 归档布局：每段4拍，共3段（tick0–3、4–7、8–9）；每段含规范JSON事件的确定gzip（`mtime=0`）与段末检查点；根checkpoint存于 `checkpoints/boundary_000000.json.gz`。共10事件+11检查点，三段manifest绑定根SHA、段起止tick、前后checkpoint SHA、逐文件SHA/raw/gzip字节数。
- 实测manifest规范SHA256 `c8729659ab907e45685a643265091aea00871e77d7b054713d13fb1300088f04`。
- 验证：所有event JSON可逐字节gzip解压复原、tick连续0..9；全部11检查点 `uh.restore_uh2` 恢复且规范checkpoint字节再相等；段前/段后checkpoint链（最后 `c83874dd…`）一致；验证事件10/检查点11/段3。
- 该验证只覆盖短真实归档10拍的归档格式/恢复，不等同68488拍实际归档已构造。

## 三、一次性事务与负控

在同一临时工作目录进行，全部在结束后清理；未提交临时文件到仓库：

| 负控/恢复 | 实测 |
|---|---|
| 第二次 `O_CREAT|O_EXCL` 领取同一claim | `FileExistsError`拒绝 |
| 改写一个event载荷并重新压缩 | manifest SHA/内容校验拒绝 |
| 删除一个event文件 | `FileNotFoundError`拒绝 |
| 替换为另一tick顺序的event | tick/哈希校验拒绝 |
| 只完成前两段后模拟崩溃、无最终MANIFEST | 拒绝作为已提交事务；不把残片当完成 |
| 从前两段已写内容resume补第三段并原子提交MANIFEST | 恢复的manifest规范SHA与原完整manifest完全相同，恢复验证10/11/3相同 |
| 归档写入使用临时文件+fsync+`os.replace`；MANIFEST最后原子落盘 | 正常完成 |

## 四、资源预检

- 原根词带 tokens `68488`，规范tape长度 `361103` 字节；每拍若原样保存事件与完整checkpoint两份tape，原始下界 `2*68488*361103 = 49,462,444,528` 字节。
- 当前工作区可用空间按100GiB桶记为 `858,993,459,200` 字节（800GiB），高于该原始下界；该桶化避免把动态free字节写入确定性结果。
- **不是实际运行预算**：下界未计算gzip压缩率、真实长程每事件大小、文件系统开销、fsync/吞吐、分段时间或宿主长期配额；当前只验证短10拍真实归档格式。若未来运行前实际磁盘余量、压缩后预估或宿主资源阈值不足，应停止并回A，不得静默扩大资源或改变输入/格数/物理。

## 五、裁决边界与下一步

**有限工程正证**：在既有真实归档上，初步验证了“分段gzip写入—manifest/checkpoint链验证—崩溃残片拒绝—resume—一次性claim/tamper/order负控”的宿主侧流程；机器自身能力增量为0，不是自然计算证据，也不增加U1/UH2科学阶段。

**严格阴性/未完成**：
- 未构造68488拍全量归档，未证明长程压缩后实际磁盘/IO/恢复时间在任意宿主上可行；49.46GB仅为未压缩重复下界，不能反过来当实际预算。
- 未获独立D对本轮观察/归档及本轮预检的复核；未获用户新一次性原生实验预算或运行授权；既有授权仍为已消耗不重试。
- 分段预检不改变生命周期观察中真实出生覆盖0、自主合法关系形成未证、旧新贡献共同保持与递归积累未证的状态；不外推任何新自然轨迹。

**下一步**：独立D复核本轮及前序生命周期/归档工作；之后若用户给出明确一次性预算与授权，先以流式分段写入、每段校验、磁盘/时间阈值和停止/回滚规则做实际单次准入；若资源/授权任何一项未齐，保持零原生阻塞。不得以归档/观察工具或动作数冒充机器能力积累。

## 可复算命令

```sh
PYTHONHASHSEED=17 python -B science/Q-GAP13-5_UH2_CONTINUOUS/uh2_segmented_archive_preflight.py
PYTHONHASHSEED=314 python -B science/Q-GAP13-5_UH2_CONTINUOUS/uh2_segmented_archive_preflight.py
```
