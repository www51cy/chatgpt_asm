# A · UH-2打包分段流与有界INDEX零原生预检

- 日期2026-12-27；继承 main `54140de8bc4dac16bff534f4a4c26cb4f4707610`（[分段归档预检](A_UH2_SEGMENTED_ARCHIVE_PREFLIGHT.md)）。S01不变；无其他代理，无新原生转移/step/fetch/预算或授权；冻结物理、原件、零拍根与已消耗凭证不改。
- 裁决：**ZERO-NATIVE HOST PREFLIGHT LIMITED POSITIVE — PACKED JSONL-GZIP SEGMENTS WITH PER-SEGMENT MANIFESTS AND BOUNDED INDEX REPRODUCE THE SHORT REAL ARCHIVE, RESUME AND REJECT TAMPER/MISSING/CLAIM CONFLICTS; FILE-COUNT REDUCTION ONLY, NOT FULL-RUN THROUGHPUT/BUDGET OR NATIVE ADMISSION**。

## 一、为何继续本轮

上一轮[分段归档预检](A_UH2_SEGMENTED_ARCHIVE_PREFLIGHT.md)用每个事件/检查点单独gzip文件和单一全局清单验证了基本恢复/事务流程；该方法在68488拍上会约产生13.7万个小文件，并使全局清单随拍数增长。本轮不碰机器或输入，只改进归档层：一个段的事件与检查点各压成一条规范JSON-lines gzip流，段清单只记该段摘要/逐行哈希，全局INDEX只量大段清单哈希；实际仍在既有真实10事件/11检查点上复验。

程序：[uh2_packed_segment_preflight.py](../science/Q-GAP13-5_UH2_CONTINUOUS/uh2_packed_segment_preflight.py)，SHA256 `505d18e34b40c09fb213d32dc1d9a88d9030a9c71350ee32506944e27dae3ed8`。
结果：[uh2_packed_segment_preflight_result.json](../science/Q-GAP13-5_UH2_CONTINUOUS/uh2_packed_segment_preflight_result.json)，SHA256 `9f69e24bc7d51a4f575c314db9d87188856998976c58718fe5a121785691531b`；双 `PYTHONHASHSEED` 17/314逐字节一致，0原生入口。

## 二、实际打包归档、恢复与压缩

- 输入仍为既有真实JCC1b 10 events、10个段后检查点加根boundary_0000（共11检查点）和 `uh2_origin200_root.json.gz`；不新生成任何机器拍。
- 按4/4/2拍分3段；每段生成 `seg_XXXX_events.jsonl.gz`、`seg_XXXX_checkpoints.jsonl.gz`、不可变 `seg_XXXX.json` 段清单；根存 `root_checkpoint.json.gz`；最后原子写 `INDEX.json`（只列3个段清单SHA/起止）。
- 复验：index SHA256 `6a6b1c9d379c4674f97c7a1da936b7b1b0af37c7a38092d56daa9787e34150fa`，590字节；10事件逐tick0..9、每条event image经`uh.restore_uh2`身份复验；10个段后检查点+根检查点共11个均按规范checkpoint恢复；段前/段后链一致，末检查点SHA `c83874dd…`。验证输出10事件、10 stream checkpoints（加根共11）、3段。
- 同一短真实数据的压缩对比：上一轮逐文件gzip总字节14093；打包流总字节6760，少7333字节（仅为本短归档测量，不推全长压缩率/节省）。

## 三、事务负控与恢复

| 测试 | 结果 |
|---|---|
| 第二次O_EXCL领取claim | `FileExistsError`拒绝 |
| 改写打包流内一条event并重压缩 | 段流SHA校验拒绝 |
| 删除一个打包检查点流 | `FileNotFoundError`拒绝 |
| 仅写前两段、无INDEX即崩溃 | 不承认为完整事务，拒绝验收入口 |
| 从已有前两段resume补齐第三段并写INDEX | 得到与完整归档相同index SHA，复验结果完全相同 |

所有写入仍为临时文件+fsync+`os.replace`，INDEX最后原子落盘；失败残片保留为未提交隔离证据，不自动重试或覆盖claim。

## 四、全长结构规模（仅计数，不是实跑预算）

以当前原始零拍根词带 `N=68488`、规范字节 `361103` 计算，未构造全长归档：

| 段拍数 | 段数 | 预计文件数（根+INDEX+每段3文件） | 段内逐行哈希条目 |
|---:|---:|---:|---:|
| 4 | 17122 | 51368 | 68488事件 |
| 64 | 1071 | 3215 | 68488事件 |
| 256 | 268 | 806 | 68488事件 |
| 1024 | 67 | 203 | 68488事件 |

原词带逐事件+逐检查点未压缩重复下界仍为 `2*68488*361103 = 49,462,444,528` 字节（打包只减少文件数和短流压缩量，不改变信息下界）。未测全长gzip压缩后实际大小、写放大、fsync/解压耗时、目录/内存/宿主长期余量；表内数字不是预算批准。

## 五、裁决边界与下一步

**有限工程正证**：在既有短真实归档上确立了打包流、不可变段清单、有界INDEX、残留崩溃拒绝、resume一致与压缩后短样本体积下降；全部为宿主侧零原生工程预检，机器科学能力增量为0。

**严格阴性/未完成**：
- 未运行或构造68488拍完整归档；短样本压缩节省不能当全长预算或吞吐证明。
- 未获独立D对本轮及前序生命周期/归档工作的复核；未获用户新一次性原生实验预算或授权；既有授权已消耗不重试。
- 不改变真实出生覆盖0、自主合法连接/旧新贡献共同保持/递归积累未证；不将工程文件格式改进记作自然演化或机器内生能力。

**下一步**：独立D复核本轮打包归档、前轮生命周期/原根链及资源计数；若之后用户给出明确一次性原生预算与授权，再以选定有界段拍数、每段校验、磁盘/时间阈值、停止/回滚政策进入真实准入。资源或授权任一未齐时继续保持零原生阻塞；不以增加打包工具/诊断步数代替科学条件。

## 可复算命令

```sh
PYTHONHASHSEED=17 python -B science/Q-GAP13-5_UH2_CONTINUOUS/uh2_packed_segment_preflight.py
PYTHONHASHSEED=314 python -B science/Q-GAP13-5_UH2_CONTINUOUS/uh2_packed_segment_preflight.py
```

## 并行远端更新处置

在本地预检完成期间，远端已前进到 `b438a37b`，另一并行A提交新增了 `uh2_segment_archive.py`、`verify_uh2_segment_archive.py`、41原件分段原件/进程退出负控、1024词带压力测量及 `uh2_origin200_long_run_admission_draft.json`。该远端实现是本阶段唯一正式raw归档接口方向；本打包流预检仅是不同文件布局的宿主侧比较性证据（减少短样本文件数和短样本压缩字节），不主张并行维护第二套正式归档平台，也不并行建立另一预算或机器状态。保留所有并行原件与本预检文件；后续若执行长程runner，应使用/整合远端已有 `uh2_segment_archive.py` 接口及单一未授权准入草案。两套证据不得重复计为独立机器拍。
