# NL54-R5B UID41 原生功能因果实验

角色 Codex 计算。输入提交 `220bff7871775c23e00dbbf4a0f6d1f7719015b1`，检出树 `85ba5bbfdc07121b3cb8f90cbcb17865e28fcd72`。执行范围为冻结 U1 DriftProbe、原 NL52 输入、UID41 切点 608681 至 620112（含）。未推进 P11 前缀，未改 U1、L567、协议与管理文件。

## 基准、实测与复算

- [继承核验](inherited.log)与 [214 拍恢复门禁](uid41.log)通过，后者输出与仓库摘要逐字节相同。真实 `pool.step_fn` 为 `asm_core.state:candidate_step`，widened。D 的九条完整 48 格结果与原生状态更新逐条一致。[九组输出、输入及源码指纹](widened_first_tick.json)
- 自然、三组材料同值 sham、三组 READ 同值 sham 共七个配对基准，各 11,432 拍按原生字段逐拍比较，均与未加观察包装的自然臂相等，满足全部历史投影和 UID42 的完整 92 格出生记录。[控制结果](controls.json)
- 正式记录 21 臂，每臂 11,432 拍，共 240,072 拍，含材料九臂、材料 sham 三臂及 READ 九臂。各臂复算固定终点，在独立检出的进程中重算终态。21/21 终态完整检查点与归档增量重建及独立复算一致。[正式结果](results.json) · [复算证据](independent-results.json)

## 功能与生产结果

- 按地址 28 的初始值分行、地址 35 的初始值分列，直接后继指标 Y 为 `0,0,0 / 1,0,0 / 1,0,0`。仅 (1,0) 与自然 (2,0) 在 620112 产生 UID41→UID42、gen32，92 格一致。其余七臂为固定窗口生产阴性。首拍 (0,0) 和 (1,0) 的目标格都恢复至自然值，前者仍在其他两格分歧且生产阴性，后者仅余一格分歧并保持产出。门写首分歧入账，未识别任何单次门写的独立生产中介。
- 608852 和 608894 的 READ 返回值确实改变下一次 WRITE 的入参。608853 和 608895 的 WRITE 都因无子节点而软失败，没有实际写入。608854 的 READ 返回在 608855 被 TEST/LOAD 覆盖。三个端口的三值组均保持同拍、同 92 格的 UID42 出生。端口替换后节点及来源记录分别在 608854、608855、608896 的拍末与自然重合，六个非同值诊断臂的终态原生字段差异仅为 trace。三个返回值未显示独立生产作用，未加做联合端口臂。实际首个子节点分配为 608898。[原生消费者、门写及拍末比较](effects.json)
- 本轮未识别满足合法分离、实际活性及独立正生产贡献的 P/Q，因此未执行共同贡献四臂。这里的材料总作用与三个 READ 返回值的窗口结果分开报告。没有外推到该窗口以前、UID42 后续表达或科学阶段 9b。科研裁决待角色 A/D。

## 原始 evidence 与命令

每个臂卷包含每拍六个观察边界的完整节点槽位和寄存器来源、增量事件/执行账本、按 2,048 拍保存的全状态检查点及边界间增量、矩阵转移和臂结果。已逐文件比对解包内容与原始输出。 [SHA256SUMS](SHA256SUMS) · [归档读回](archive-readback.log)

在 `artifacts/NL54R5B` 内以 Python 3.13.5 运行。为全部卷执行 `tar --zstd -xf <arm>.tar.zst -C <output>`，将 `results.json` 与臂目录放在同一输出目录即可复验。

```bash
python3.13 -B -S verify.py
python3.13 -B -S uid41_stream.py <inheritance-output>
python3.13 -B -S uid41_first_tick.py <first-tick.json>
python3.13 -B -S uid41_function.py gate <existing-output-dir>
python3.13 -B -S uid41_function.py formal <existing-output-dir> --workers 4
python3.13 -B -S verify_uid41_function.py <output> <independent-results.json>
python3.13 -B -S summarize_uid41_function.py <output> <effects.json>
```
